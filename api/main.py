"""REST API, used by the React app in web/.   Run:  uvicorn api.main:app --reload   then open http://localhost:8000/docs"""
import threading
import time
import uuid
from dataclasses import asdict
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from dentai import config
from dentai.llm.providers import ollama_available, warm_up_ollama
from dentai.orchestrator import GREETING, Receptionist

app = FastAPI(title="DentAi API", description="AI receptionist for DentAi Dental Clinic")
# The Vite dev server proxies /api, so CORS is only needed when the web app is served from another port.
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173",
                                                  "http://localhost:4173", "http://127.0.0.1:4173"],
                   allow_methods=["*"], allow_headers=["*"])
SESSIONS: dict[str, Receptionist] = {}  # in memory only (assumption: single-process demo; production needs a session store)


class ChatIn(BaseModel):
    message: str
    session_id: str | None = None
    # "local" = Free mode (Ollama only, never a paid Gemini call), "cloud" = routed Gemini.
    # Left out, the old behaviour is kept (routed Gemini), so existing clients don't change.
    mode: Literal["local", "cloud"] | None = None


@app.on_event("startup")
def _warm_up() -> None:
    """Load the local model in the background, so the first Free-mode reply is not slower."""
    if config.FREE_MODEL and not config.MOCK:
        threading.Thread(target=warm_up_ollama, args=(config.FREE_MODEL,), daemon=True).start()


@app.get("/health")
def health():
    return {"status": "ok", "mock": config.MOCK, "cheap_model": config.CHEAP_MODEL, "strong_model": config.STRONG_MODEL,
            "free_model": config.FREE_MODEL, "local_ready": bool(config.FREE_MODEL) and ollama_available(config.FREE_MODEL),
            "greeting": GREETING}


@app.post("/chat")
def chat(body: ChatIn):
    sid = body.session_id or str(uuid.uuid4())
    bot = SESSIONS.setdefault(sid, Receptionist())
    if body.mode:
        bot.llm.local_only = body.mode == "local"
    before = len(bot.llm.session_log)
    bot.llm.last_error = ""
    t0 = time.perf_counter()
    out = bot.chat(body.message)
    elapsed_ms = round((time.perf_counter() - t0) * 1000)
    # "source" and "distance" are kept as before; the rest is for the "Behind the scenes" panel.
    out["sources"] = [{"source": h["source"], "distance": h["distance"], "title": h.get("title"),
                       "heading": h.get("heading"), "bm25": h.get("bm25"), "text": h.get("text", "")}
                      for h in out.get("sources", [])]
    calls = [asdict(r) for r in bot.llm.session_log[before:]]
    return {"session_id": sid, **out, "cost_usd": bot.total_cost(), "calls": calls, "elapsed_ms": elapsed_ms,
            "llm_error": bot.llm.last_error, "mock": config.MOCK}


@app.get("/summary/{session_id}")
def summary(session_id: str, mode: Literal["local", "cloud"] | None = None):
    if session_id not in SESSIONS:
        raise HTTPException(404, "unknown session")
    bot = SESSIONS[session_id]
    if mode:
        bot.llm.local_only = mode == "local"
    before = len(bot.llm.session_log)
    t0 = time.perf_counter()
    text = bot.summary()
    return {"summary": text, "calls": [asdict(r) for r in bot.llm.session_log[before:]],
            "elapsed_ms": round((time.perf_counter() - t0) * 1000), "cost_usd": bot.total_cost()}


@app.delete("/session/{session_id}")
def end_session(session_id: str):
    SESSIONS.pop(session_id, None)
    return {"ok": True}
