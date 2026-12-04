"""The actual model calls: Gemini (cloud), Ollama (local Llama) and Mock (offline)."""
import json
import re
import threading
import time
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Callable

import requests

from dentai import config

_gemini_client = None                          # the client with the default deadline (GEMINI_TIMEOUT)
_gemini_clients: dict[int, object] = {}       # clients with a longer deadline (clinic plan steps), by seconds
_gemini_blocked: ContextVar[bool] = ContextVar("gemini_blocked", default=False)
_gemini_deadline: ContextVar[int | None] = ContextVar("gemini_deadline", default=None)


@contextmanager
def gemini_deadline(seconds: int | None):
    """Longer Gemini deadline for the calls inside this block (clinic plan steps). None keeps GEMINI_TIMEOUT."""
    token = _gemini_deadline.set(seconds)
    try:
        yield
    finally:
        _gemini_deadline.reset(token)


class GeminiBlocked(RuntimeError):
    """Free mode tried to reach the paid API. This is a bug, so it is refused here as well as in LLMRouter."""


class OllamaBusy(RuntimeError):
    """DentAi's other requests kept the local model busy for too long."""


@contextmanager
def block_gemini(active: bool = True):
    """Second lock for Free mode: inside this block, call_gemini refuses to run whatever asked for it."""
    token = _gemini_blocked.set(active or _gemini_blocked.get())
    try:
        yield
    finally:
        _gemini_blocked.reset(token)


def call_gemini(model: str, prompt: str, system: str = "", json_mode: bool = False,
                temperature: float = 0.2) -> tuple[str, int, int]:
    global _gemini_client
    if _gemini_blocked.get():
        raise GeminiBlocked("Free mode: paid Gemini calls are blocked")
    from google import genai
    from google.genai import types

    timeout = _gemini_deadline.get()
    if not timeout or timeout == config.GEMINI_TIMEOUT:
        if _gemini_client is None:
            _gemini_client = genai.Client(api_key=config.GOOGLE_API_KEY,
                                          http_options=types.HttpOptions(timeout=config.GEMINI_TIMEOUT * 1000))
        client = _gemini_client
    else:
        if timeout not in _gemini_clients:
            _gemini_clients[timeout] = genai.Client(api_key=config.GOOGLE_API_KEY,
                                                    http_options=types.HttpOptions(timeout=timeout * 1000))
        client = _gemini_clients[timeout]
    cfg = types.GenerateContentConfig(
        system_instruction=system or None,
        temperature=temperature,
        response_mime_type="application/json" if json_mode else None,
    )
    for attempt in range(3):  # two short retries for busy / rate-limited calls, then the router's next model answers
        try:
            resp = client.models.generate_content(model=model, contents=prompt, config=cfg)
            break
        except Exception as e:  # noqa: BLE001
            code = getattr(e, "code", None)
            if code == 429 and "PerDay" in str(e):
                raise  # daily free quota used up: retrying is pointless, let the router fall back now
            if code in (429, 500, 503) and attempt < 2:
                time.sleep((1, 3)[attempt])   # it was 3 + 6 + 12 s: 21 s of waiting before any fallback
                continue
            raise
    usage = resp.usage_metadata
    tin = getattr(usage, "prompt_token_count", 0) or 0
    # Thinking tokens are billed as output but are NOT part of candidates_token_count. On gemini-3.6-flash one
    # call used 402 of them for a 30-token answer, so leaving them out hid most of the strong model's cost.
    tout = (getattr(usage, "candidates_token_count", 0) or 0) + (getattr(usage, "thoughts_token_count", 0) or 0)
    return (resp.text or "").strip(), tin, tout


# Ollama runs one request at a time (-np 1), so DentAi sends one at a time and can tell the patient when they wait.
# Other apps can still use Ollama: that wait is inside Ollama and shows up as a slow first token.
_slot = threading.Lock()
_waiting = 0
_count_lock = threading.Lock()
_stats = threading.local()


def last_ollama_stats() -> dict:
    """Timings (seconds) of this thread's last successful local call."""
    return dict(getattr(_stats, "value", {}))


@contextmanager
def _ollama_turn(on_wait: Callable[[], None] | None = None):
    """Wait for DentAi's turn; yields the seconds waited."""
    global _waiting
    t0 = time.perf_counter()
    if not _slot.acquire(blocking=False):
        with _count_lock:
            _waiting += 1
        try:
            if on_wait:
                on_wait()
            if not _slot.acquire(timeout=config.OLLAMA_QUEUE_TIMEOUT):
                raise OllamaBusy("the local model is still busy with another request")
        finally:
            with _count_lock:
                _waiting -= 1
    try:
        yield time.perf_counter() - t0
    finally:
        _slot.release()


def call_ollama(model: str, prompt: str, system: str = "", json_mode: bool = False,
                temperature: float = 0.2, max_tokens: int | None = None,
                on_text: Callable[[str], None] | None = None,
                on_wait: Callable[[], None] | None = None,
                total_timeout: float | None = None) -> tuple[str, int, int]:
    """on_text(text so far) is called for every new piece of text: only pass it when unchecked text may be shown.
    on_wait() is called if another DentAi request is using the local model."""
    _stats.value = {}
    body = {"model": model, "prompt": prompt, "system": system, "stream": True, "keep_alive": config.OLLAMA_KEEP_ALIVE,
            "options": {"temperature": temperature, **({"num_predict": max_tokens} if max_tokens else {})}}
    if json_mode:
        body["format"] = "json"
    text, end, first = "", None, None
    limit = total_timeout or config.OLLAMA_TOTAL_TIMEOUT
    with _ollama_turn(on_wait) as waited, requests.post(
            f"{config.OLLAMA_URL}/api/generate", json=body, stream=True,
            timeout=(config.OLLAMA_CONNECT_TIMEOUT, config.OLLAMA_SILENCE_TIMEOUT)) as r:
        t0 = time.perf_counter()
        r.raise_for_status()
        for line in r.iter_lines(chunk_size=1):    # larger chunks would hold tokens back
            if time.perf_counter() - t0 > limit:
                raise TimeoutError(f"the local model took longer than {limit} s")
            if not line:
                continue
            data = json.loads(line)
            if data.get("error"):
                raise RuntimeError(f"Ollama: {data['error']}")
            if data.get("response"):
                first = first or time.perf_counter() - t0
                text += data["response"]
                if on_text:
                    on_text(text)
            if data.get("done"):
                end = data
    if end is None:
        raise RuntimeError("Ollama closed the connection before the answer was complete")
    _ollama_checked[model] = (time.time(), True)    # it just answered, so it is available
    _stats.value = {"queue_s": waited, "first_token_s": first or 0.0,
                    **{name: end.get(key, 0) / 1e9 for name, key in (("load_s", "load_duration"),
                       ("read_s", "prompt_eval_duration"), ("write_s", "eval_duration"))}}
    if end.get("done_reason") == "length" and not json_mode:
        text = _whole_sentences(text)
    return text.strip(), end.get("prompt_eval_count", 0), end.get("eval_count", 0)


def _whole_sentences(text: str) -> str:
    """Drop an unfinished last sentence when the token limit cut the reply (keeps the text if there is no full one)."""
    ends = [m.end() for m in re.finditer(r"[.!?](?=\s|$)", text)]
    return text[:ends[-1]] if ends else text


def prime_ollama(model: str) -> None:
    """Load the model, then let it read the fixed start of the long prompts. Ollama can reuse an unchanged start, so
    the first real message only has to read what is new. Nothing generated here is used or shown."""
    from dentai.agents import chat_agent, info_agent, router_agent, triage_agent
    from dentai import templates
    warm_up_ollama(model)
    for system, start in (
        (triage_agent.FOLLOW_UP, f"Triage script:\n{templates.load('triage_script')}\n\nUrgency level already decided: "),
        (info_agent.SYSTEM, info_agent.LOCAL_PROMPT_START),
        (router_agent.SYSTEM, "Conversation so far:\npatient: "),
        (chat_agent.SYSTEM, "Patient's last message: "),
    ):
        if _waiting:
            return  # a patient is waiting: their message comes first
        try:
            call_ollama(model, start, system, max_tokens=1)
        except (requests.RequestException, RuntimeError, ValueError, TimeoutError):
            return  # only a speed-up: real calls have their own fallbacks


def warm_up_ollama(model: str) -> None:
    """Load the model into memory (no text is generated), so the first message does not wait for it."""
    try:
        requests.post(f"{config.OLLAMA_URL}/api/generate", timeout=(config.OLLAMA_CONNECT_TIMEOUT, config.OLLAMA_SILENCE_TIMEOUT),
                      json={"model": model, "keep_alive": config.OLLAMA_KEEP_ALIVE})
    except requests.RequestException:
        pass  # the first real call will load it, or fall back


_ollama_checked: dict[str, tuple[float, bool]] = {}


def ollama_available(model: str = "") -> bool:
    """Is the local Ollama server up with this model (default LOCAL_MODEL)? Cached for 30 s."""
    model = model or config.LOCAL_MODEL
    if not model:
        return False
    checked_at, ok = _ollama_checked.get(model, (0.0, False))
    if time.time() - checked_at < (30 if ok else 5):   # a "no" is rechecked soon: Ollama can be slow right after a long answer
        return ok
    try:
        r = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=3)
        names = {m["name"] for m in r.json().get("models", [])} if r.ok else set()
        ok = model in names or f"{model}:latest" in names
    except (requests.RequestException, ValueError):
        ok = False
    _ollama_checked[model] = (time.time(), ok)
    return ok


def ollama_problem(model: str = "") -> str:
    """Why the local model cannot be used, in words for the clinic plan trace. Asks Ollama once (3 s timeout);
    only called after ollama_available() said no."""
    model = model or config.LOCAL_MODEL
    if not model:
        return "no local model configured (set FREE_MODEL or LOCAL_MODEL in .env)"
    try:
        r = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=3)
    except requests.RequestException as e:
        return f"Ollama is not reachable at {config.OLLAMA_URL} ({type(e).__name__})"
    if not r.ok:
        return f"Ollama at {config.OLLAMA_URL} answered HTTP {r.status_code}"
    try:
        names = sorted(m["name"] for m in r.json().get("models", []))
    except (ValueError, KeyError, TypeError):
        return f"Ollama at {config.OLLAMA_URL} sent an unreadable model list"
    if model in names or f"{model}:latest" in names:
        return f"{model} was reported unavailable a moment ago (rechecked after 5 s)"
    shown = ", ".join(names[:6]) + (" …" if len(names) > 6 else "") if names else "none"
    return f"model '{model}' is not installed in Ollama (installed: {shown}); run: ollama pull {model}"
