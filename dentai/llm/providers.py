"""The actual model calls: Gemini (cloud), Ollama (local Llama) and Mock (offline)."""
import json
import re
import time
from typing import Callable

import requests

from dentai import config

_gemini_client = None


def call_gemini(model: str, prompt: str, system: str = "", json_mode: bool = False,
                temperature: float = 0.2) -> tuple[str, int, int]:
    global _gemini_client
    from google import genai
    from google.genai import types

    if _gemini_client is None:
        _gemini_client = genai.Client(api_key=config.GOOGLE_API_KEY)
    cfg = types.GenerateContentConfig(
        system_instruction=system or None,
        temperature=temperature,
        response_mime_type="application/json" if json_mode else None,
    )
    for attempt in range(4):  # retry busy / rate-limited calls with backoff (free tier: 429, overloaded: 503)
        try:
            resp = _gemini_client.models.generate_content(model=model, contents=prompt, config=cfg)
            break
        except Exception as e:  # noqa: BLE001
            code = getattr(e, "code", None)
            if code == 429 and "PerDay" in str(e):
                raise  # daily free quota used up: retrying is pointless, let the router fall back now
            if code in (429, 500, 503) and attempt < 3:
                time.sleep(2 ** attempt * 3)  # 3s, 6s, 12s
                continue
            raise
    usage = resp.usage_metadata
    tin = getattr(usage, "prompt_token_count", 0) or 0
    # Thinking tokens are billed as output but are NOT part of candidates_token_count. On gemini-3.6-flash one
    # call used 402 of them for a 30-token answer, so leaving them out hid most of the strong model's cost.
    tout = (getattr(usage, "candidates_token_count", 0) or 0) + (getattr(usage, "thoughts_token_count", 0) or 0)
    return (resp.text or "").strip(), tin, tout


def call_ollama(model: str, prompt: str, system: str = "", json_mode: bool = False,
                temperature: float = 0.2, max_tokens: int | None = None,
                on_text: Callable[[str], None] | None = None) -> tuple[str, int, int]:
    """on_text(text so far) is called for every new piece of text: only pass it when unchecked text may be shown."""
    body = {"model": model, "prompt": prompt, "system": system, "stream": True, "keep_alive": config.OLLAMA_KEEP_ALIVE,
            "options": {"temperature": temperature, **({"num_predict": max_tokens} if max_tokens else {})}}
    if json_mode:
        body["format"] = "json"
    text, end = "", None
    with requests.post(f"{config.OLLAMA_URL}/api/generate", json=body, timeout=120, stream=True) as r:
        r.raise_for_status()
        for line in r.iter_lines(chunk_size=1):    # larger chunks would hold tokens back
            if not line:
                continue
            data = json.loads(line)
            if data.get("error"):
                raise RuntimeError(f"Ollama: {data['error']}")
            if data.get("response"):
                text += data["response"]
                if on_text:
                    on_text(text)
            if data.get("done"):
                end = data
    if end is None:
        raise RuntimeError("Ollama closed the connection before the answer was complete")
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
        (triage_agent.SYSTEM, f"Triage script:\n{templates.load('triage_script')}\n\nDecided urgency level: "),
        (info_agent.SYSTEM, info_agent.LOCAL_PROMPT_START),
        (router_agent.SYSTEM, "Last patient message: "),
        (chat_agent.SYSTEM, "Patient's last message: "),
    ):
        try:
            call_ollama(model, start, system, max_tokens=1)
        except (requests.RequestException, RuntimeError, ValueError):
            return  # only a speed-up: real calls have their own fallbacks


def warm_up_ollama(model: str) -> None:
    """Load the model into memory (no text is generated), so the first message does not wait for it."""
    try:
        requests.post(f"{config.OLLAMA_URL}/api/generate", timeout=120,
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
    if time.time() - checked_at < 30:
        return ok
    try:
        r = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=1)
        names = {m["name"] for m in r.json().get("models", [])} if r.ok else set()
        ok = model in names or f"{model}:latest" in names
    except (requests.RequestException, ValueError):
        ok = False
    _ollama_checked[model] = (time.time(), ok)
    return ok
