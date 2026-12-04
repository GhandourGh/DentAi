"""Multi-LLM routing: pick the cheapest model that is good enough for each task.

Rules (Routing/cost lead: this is the place to explain and tune in the report):
  - intent detection            -> rules for clear cases, else CHEAP model (local if LOCAL_ROLE=intent)
  - FAQ / info answers, booking -> CHEAP model (fast, low cost)
  - triage, summary, evaluation -> STRONG model (safety-critical or needs reasoning)
  - escalate=True               -> STRONG model (e.g. the Evaluator rejected a cheap answer)
If a call fails, we fall back: strong -> cheap -> local -> mock, so the demo never crashes.
"""
import time
import uuid
from dataclasses import dataclass, field
from typing import Callable

from dentai import config, guardrails
from dentai.llm import cache, costs, providers

# Circuit breaker: a model that just failed hard (daily quota, overloaded) is skipped for a while,
# so patients don't wait through retries on every message.
_UNAVAILABLE: dict[str, float] = {}
COOLDOWN_S = {"quota": 3600, "other": 120, "local": 30}


def _mark_down(model: str, err: Exception, tier: str = "") -> None:
    kind = "local" if tier == "local" else "quota" if "PerDay" in str(err) or "RESOURCE_EXHAUSTED" in str(err) else "other"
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
    # Clinic plan page (digital transformation roadmap, staff view)
    "plan": "cheap",       # Planner: reads the case and lists what to look up
    "canvas": "strong",    # Canvas Analysis: judging gaps against the frameworks needs reasoning
    "strategy": "strong",  # Strategist: choosing the projects is the key decision
    "roadmap": "cheap",    # Roadmap Generator: lays the chosen projects into the template (escalated if it fails)
    "critique": "strong",  # Critic: judging a whole plan for gaps and contradictions needs the best reasoning
}


PROVIDER = {"local": "Ollama", "cheap": "Google Gemini", "strong": "Google Gemini", "mock": "Mock (offline rules)"}


def error_kind(err: Exception) -> str:
    """A short, stable name for a provider failure, for the clinic plan trace."""
    text = f"{type(err).__name__}: {err}".lower()
    if isinstance(err, providers.GeminiBlocked):
        return "blocked"
    if isinstance(err, providers.OllamaBusy):
        return "busy"
    if isinstance(err, TimeoutError) or "timeout" in text or "timed out" in text:
        return "timeout"
    if "not found" in text and ("model" in text or "404" in text):
        return "model_not_installed"
    if "connection" in text or "refused" in text or "max retries" in text:
        return "unavailable"
    if "perday" in text or "resource_exhausted" in text or "429" in text:
        return "quota"
    return "error"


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
    session_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])   # one per conversation
    request_id: str = ""                                                     # one per message (set by the orchestrator)
    # on_event("status", text) / on_event("text", reply so far): set by the orchestrator for the current message
    on_event: Callable[[str, str], None] | None = field(default=None, repr=False)
    # on_call(event): one dict per provider attempt (start, end, or skipped because the provider is unavailable).
    # Set by the clinic plan pipeline for its "Behind the scenes" trace; the receptionist leaves it empty.
    on_call: Callable[[dict], None] | None = field(default=None, repr=False)
    _calls_made: int = field(default=0, repr=False)

    @property
    def scope(self) -> str:
        """Mode and models. Saved answers are only reused in the same scope: never a Free-mode answer in Gemini mode."""
        if config.MOCK:
            return "mock"
        return f"free:{config.FREE_MODEL}" if self.local_only else f"gemini:{config.CHEAP_MODEL}+{config.STRONG_MODEL}:{self.strategy}"

    def emit(self, kind: str, value: str) -> None:
        if self.on_event:
            self.on_event(kind, value)

    def trace(self, kind: str, **fields) -> None:
        """Reports one provider attempt to on_call. Only facts known at this point: nothing is estimated here."""
        if self.on_call:
            self.on_call({"type": kind, **fields})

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
        self._calls_made += 1
        call_id = f"{task}-{self._calls_made}"
        base = {"call_id": call_id, "agent": agent, "task": task, "planned_tier": tier, "planned_model": model,
                "route_reason": reason, "escalated": escalate, "json_mode": json_mode}

        if use_cache and tier != "mock":
            hit = cache.get(model, full_prompt, self.scope)
            if hit is not None and guardrails.can_be_saved(hit):
                self.trace("llm_start", **base, attempt=1, tier=tier, model=model, provider=PROVIDER[tier],
                            fallback=False, cache="hit")
                res = self._record(agent, task, model, tier, full_prompt, hit, True, 0.0, reason + " (cache hit)")
                rec = self.session_log[-1]
                self.trace("llm_end", **base, attempt=1, tier=tier, model=model, provider=PROVIDER[tier],
                            fallback=False, cache="hit", outcome="cache_hit", latency_s=0.0,
                            input_tokens=rec.input_tokens, output_tokens=rec.output_tokens, tokens_measured=False,
                            cost_usd=0.0, output_chars=len(hit))
                return res

        # Fallback chain: chosen tier -> the other Gemini model -> local Ollama -> offline rules
        order = [tier] + [t for t in ("strong", "cheap", "local", "mock") if t != tier]
        if tier == "cheap":
            order = ["cheap", "local", "strong", "mock"]  # don't spend the strong quota on cheap tasks
        if self.local_only:
            order = ["local", "mock"]  # a failing or missing Ollama falls back to offline rules, never to Gemini
        last_err = None
        skip_note = ""      # why a provider was not even tried (no request sent), for the fallback note
        attempt = 0
        cache_state = ("miss" if use_cache and tier != "mock" else "off")
        for t in order:
            t0, stats = time.time(), {}
            attempt += 1
            fallback = t != tier
            if t == "local":
                model = config.FREE_MODEL if self.local_only else config.LOCAL_MODEL
                why_not = ("local model not allowed for this task" if not allow_local
                           else f"{model or 'local model'} marked unavailable after a recent failure (cool-down)" if _is_down(model)
                           else None if providers.ollama_available(model)
                           # the precise reason costs one more request to Ollama: only when a trace is listening
                           else providers.ollama_problem(model) if self.on_call else "local model unavailable")
                if why_not:
                    skip_note = skip_note or why_not
                    self.trace("llm_unavailable", **base, attempt=attempt, tier="local", model=model or None,
                                provider=PROVIDER["local"], fallback=fallback, reason=why_not)
                    continue
            elif t in ("cheap", "strong"):
                model = config.STRONG_MODEL if t == "strong" else config.CHEAP_MODEL
                if _is_down(model):
                    why_not = f"{model} marked unavailable after a recent failure (cool-down)"
                    skip_note = skip_note or why_not
                    self.trace("llm_unavailable", **base, attempt=attempt, tier=t, model=model,
                                provider=PROVIDER[t], fallback=fallback, reason=why_not)
                    continue
            else:
                model = "mock"
            self.trace("llm_start", **base, attempt=attempt, tier=t, model=model, provider=PROVIDER[t],
                        fallback=fallback, cache=cache_state if t != "mock" else "off",
                        fallback_from=(str(last_err)[:200] if last_err else skip_note) if fallback else None)
            try:
                if t == "mock":
                    text, tin, tout = mock(), 0, 0
                elif t == "local":
                    text, tin, tout = providers.call_ollama(
                        model, prompt, system, json_mode, temperature, max_tokens=config.MAX_TOKENS.get(task),
                        total_timeout=config.OLLAMA_TOTAL_TIMEOUT_TASK.get(task),
                        on_text=(lambda text: self.emit("text", text)) if stream and self.on_event else None,
                        on_wait=lambda: self.emit("status", "busy"))
                    stats = providers.last_ollama_stats()
                else:
                    with providers.gemini_deadline(config.GEMINI_TIMEOUT_TASK.get(task)):
                        text, tin, tout = providers.call_gemini(model, prompt, system, json_mode, temperature)
            except (providers.GeminiBlocked, providers.OllamaBusy) as e:   # the model itself is fine: do not skip it later
                last_err = e
                print(f"[DentAi] {type(e).__name__}: {e}")
                self.trace("llm_end", **base, attempt=attempt, tier=t, model=model, provider=PROVIDER[t],
                            fallback=fallback, outcome="error", error_kind=error_kind(e),
                            error=guardrails.mask_pii(f"{type(e).__name__}: {str(e)[:300]}"), latency_s=round(time.time() - t0, 3))
                continue
            except Exception as e:  # noqa: BLE001 - we want the fallback for any provider error
                last_err = e
                _mark_down(model, e, t)
                self.last_error = guardrails.mask_pii(f"{model}: {type(e).__name__}: {str(e)[:300]}")
                print(f"[DentAi] {self.last_error}")  # visible in the terminal running streamlit
                self.trace("llm_end", **base, attempt=attempt, tier=t, model=model, provider=PROVIDER[t],
                            fallback=fallback, outcome="error", error_kind=error_kind(e),
                            error=self.last_error, latency_s=round(time.time() - t0, 3))
                continue
            if use_cache and t != "mock" and guardrails.can_be_saved(text):
                cache.put(model, full_prompt, text, self.scope)
            cause = str(last_err)[:120] if last_err else skip_note
            note = reason if t == tier else f"{reason} -> fell back to {t} ({cause})"
            measured = bool(tin) and t != "mock"        # the provider reported token counts (else chars / 4)
            rec = self._record(agent, task, model, t, full_prompt, text, False, time.time() - t0, note, tin, tout, stats)
            last = self.session_log[-1]
            self.trace("llm_end", **base, attempt=attempt, tier=t, model=model, provider=PROVIDER[t],
                        fallback=fallback, cache=cache_state if t != "mock" else "off",
                        outcome="mock" if t == "mock" else "ok", latency_s=last.latency_s,
                        input_tokens=last.input_tokens, output_tokens=last.output_tokens, tokens_measured=measured,
                        cost_usd=last.cost_usd, output_chars=len(text or ""), note=note,
                        timings={k: getattr(last, k) for k in ("queue_s", "first_token_s", "load_s", "read_s", "write_s")}
                        if t == "local" else None)
            return rec
        raise RuntimeError(f"All providers failed: {last_err}")

    def forget(self, model: str, prompt: str, system: str = "") -> None:
        """Drop a cached answer the caller rejected (e.g. not JSON), so the next try asks the model again."""
        cache.delete(model, f"{system}\n---\n{prompt}", self.scope)

    def log_cache_hit(self, agent: str, task: str, reason: str) -> None:
        rec = costs.CallRecord(agent, task, "cache", "cache", 0, 0, 0.0, True, 0.0, reason, **self._ids())
        costs.log(rec)
        self.session_log.append(rec)

    def _ids(self) -> dict:
        return {"session_id": self.session_id, "request_id": self.request_id, "mode": self.scope.split(":")[0]}

    def _record(self, agent, task, model, tier, prompt, text, cached, latency, reason, tin=0, tout=0, stats=None):
        if not tin:
            tin, tout = costs.estimate_tokens(prompt), costs.estimate_tokens(text)
        key = model if model in config.PRICES else tier
        cost = 0.0 if cached else costs.cost_of(key, tin, tout)
        rec = costs.CallRecord(agent, task, model, tier, tin, tout, cost, cached, round(latency, 2), reason,
                               **self._ids(), **{k: round(v, 3) for k, v in (stats or {}).items()})
        costs.log(rec)
        self.session_log.append(rec)
        return LLMResult(text, model, tier, cached, cost, reason)
