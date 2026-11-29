"""Multi-LLM routing: pick the cheapest model that is good enough for each task.

Rules (Routing/cost lead: this is the place to explain and tune in the report):
  - intent detection            -> local Llama if available, else CHEAP model
  - FAQ / info answers, booking -> CHEAP model (fast, low cost)
  - triage, summary, evaluation -> STRONG model (safety-critical or needs reasoning)
  - escalate=True               -> STRONG model (e.g. the Evaluator rejected a cheap answer)
If a call fails, we fall back: strong -> cheap -> local -> mock, so the demo never crashes.
"""
import time
from dataclasses import dataclass, field
from typing import Callable

from dentai import config, guardrails
from dentai.llm import cache, costs, providers

# Circuit breaker: a model that just failed hard (daily quota, overloaded) is skipped for a while,
# so patients don't wait through retries on every message.
_UNAVAILABLE: dict[str, float] = {}
COOLDOWN_S = {"quota": 3600, "other": 120}


def _mark_down(model: str, err: Exception) -> None:
    kind = "quota" if "PerDay" in str(err) or "RESOURCE_EXHAUSTED" in str(err) else "other"
    _UNAVAILABLE[model] = time.time() + COOLDOWN_S[kind]


def _is_down(model: str) -> bool:
    return _UNAVAILABLE.get(model, 0) > time.time()


TASK_TIER = {
    "intent": "cheap",
    "rewrite": "cheap",
    "info": "cheap",
    "booking": "cheap",
    "triage": "strong",
    "summary": "strong",
    "evaluate": "strong",
}


@dataclass
class LLMResult:
    text: str
    model: str
    tier: str
    cached: bool
    cost_usd: float
    reason: str


@dataclass
class LLMRouter:
    session_log: list = field(default_factory=list)  # records of this conversation, for the UI
    last_error: str = ""                              # last provider error, shown in the UI
    # "routed" (default) | "always_strong" | "always_cheap": baselines for the evaluation
    strategy: str = "routed"
    cache_enabled: bool = True
    local_only: bool = False      # free mode: Ollama or offline rules only, never a paid Gemini call
    # on_event("status", text) / on_event("text", reply so far): set by the orchestrator for the current message
    on_event: Callable[[str, str], None] | None = field(default=None, repr=False)

    @property
    def scope(self) -> str:
        """Mode and models. Saved answers are only reused in the same scope: never a Free-mode answer in Gemini mode."""
        if config.MOCK:
            return "mock"
        return f"free:{config.FREE_MODEL}" if self.local_only else f"gemini:{config.CHEAP_MODEL}+{config.STRONG_MODEL}:{self.strategy}"

    def emit(self, kind: str, value: str) -> None:
        if self.on_event:
            self.on_event(kind, value)

    def choose(self, task: str, escalate: bool = False) -> tuple[str, str, str]:
        """Return (tier, model_name, reason)."""
        if config.MOCK:
            return "mock", "mock", "mock mode (no API key or DENTAI_MOCK=1)"
        if self.local_only:            # checked first so escalation and baselines cannot bypass it
            return "local", config.FREE_MODEL or "local", f"{task}: free mode, local model only"
        if escalate:
            return "strong", config.STRONG_MODEL, f"{task}: escalated after a failed check"
        if self.strategy == "always_strong":
            return "strong", config.STRONG_MODEL, f"{task}: baseline, always strong model"
        if self.strategy == "always_cheap":
            return "cheap", config.CHEAP_MODEL, f"{task}: baseline, always cheap model"
        tier = TASK_TIER.get(task, "cheap")
        if task == "intent" and config.LOCAL_ROLE == "intent" and providers.ollama_available():
            return "local", config.LOCAL_MODEL, "intent: simple classification, local model is free"
        model = config.STRONG_MODEL if tier == "strong" else config.CHEAP_MODEL
        why = "safety-critical / reasoning" if tier == "strong" else "simple task, cheap model is enough"
        return tier, model, f"{task}: {why}"

    def complete(
        self,
        agent: str,
        task: str,
        prompt: str,
        mock: Callable[[], str],
        system: str = "",
        json_mode: bool = False,
        escalate: bool = False,
        use_cache: bool = True,
        temperature: float = 0.2,
        allow_local: bool = True,
        stream: bool = False,
    ) -> LLMResult:
        """stream=True shows the local model's text as it is written, BEFORE any check: conversational replies only."""
        tier, model, reason = self.choose(task, escalate)
        use_cache = use_cache and self.cache_enabled
        full_prompt = f"{system}\n---\n{prompt}"

        if use_cache and tier != "mock":
            hit = cache.get(model, full_prompt, self.scope)
            if hit is not None:
                return self._record(agent, task, model, tier, full_prompt, hit, True, 0.0, reason + " (cache hit)")

        # Fallback chain: chosen tier -> the other Gemini model -> local Ollama -> offline rules
        order = [tier] + [t for t in ("strong", "cheap", "local", "mock") if t != tier]
        if tier == "cheap":
            order = ["cheap", "local", "strong", "mock"]  # don't spend the strong quota on cheap tasks
        if self.local_only:
            order = ["local", "mock"]  # a failing or missing Ollama falls back to offline rules, never to Gemini
        last_err = None
        for t in order:
            t0 = time.time()
            try:
                if t == "mock":
                    text, tin, tout = mock(), 0, 0
                    model = "mock"
                elif t == "local":
                    model = config.FREE_MODEL if self.local_only else config.LOCAL_MODEL
                    if not allow_local or not providers.ollama_available(model):
                        continue
                    text, tin, tout = providers.call_ollama(
                        model, prompt, system, json_mode, temperature, max_tokens=config.MAX_TOKENS.get(task),
                        on_text=(lambda text: self.emit("text", text)) if stream and self.on_event else None)
                else:
                    model = config.STRONG_MODEL if t == "strong" else config.CHEAP_MODEL
                    if _is_down(model):
                        continue
                    text, tin, tout = providers.call_gemini(model, prompt, system, json_mode, temperature)
            except Exception as e:  # noqa: BLE001 - we want the fallback for any provider error
                last_err = e
                _mark_down(model, e)
                self.last_error = guardrails.mask_pii(f"{model}: {type(e).__name__}: {str(e)[:300]}")
                print(f"[DentAi] {self.last_error}")  # visible in the terminal running streamlit
                continue
            if use_cache and t != "mock":
                cache.put(model, full_prompt, guardrails.mask_pii(text), self.scope)
            note = reason if t == tier else f"{reason} -> fell back to {t} ({str(last_err)[:120]})"
            rec = self._record(agent, task, model, t, full_prompt, text, False, time.time() - t0, note, tin, tout)
            return rec
        raise RuntimeError(f"All providers failed: {last_err}")

    def log_cache_hit(self, agent: str, task: str, reason: str) -> None:
        rec = costs.CallRecord(agent, task, "cache", "cache", 0, 0, 0.0, True, 0.0, reason)
        costs.log(rec)
        self.session_log.append(rec)

    def _record(self, agent, task, model, tier, prompt, text, cached, latency, reason, tin=0, tout=0):
        if not tin:
            tin, tout = costs.estimate_tokens(prompt), costs.estimate_tokens(text)
        key = model if model in config.PRICES else tier
        cost = 0.0 if cached else costs.cost_of(key, tin, tout)
        rec = costs.CallRecord(agent, task, model, tier, tin, tout, cost, cached, round(latency, 2), reason)
        costs.log(rec)
        self.session_log.append(rec)
        return LLMResult(text, model, tier, cached, cost, reason)
