"""The actual model calls: Gemini (cloud), Ollama (local Llama) and Mock (offline)."""
import time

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
                temperature: float = 0.2) -> tuple[str, int, int]:
    body = {"model": model, "prompt": prompt, "system": system, "stream": False, "keep_alive": config.OLLAMA_KEEP_ALIVE,
            "options": {"temperature": temperature}}
    if json_mode:
        body["format"] = "json"
    r = requests.post(f"{config.OLLAMA_URL}/api/generate", json=body, timeout=120)
    r.raise_for_status()
    data = r.json()
    return data["response"].strip(), data.get("prompt_eval_count", 0), data.get("eval_count", 0)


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
