"""Optional REST API.   Run:  uvicorn api.main:app --reload   then open http://localhost:8000/docs

Free mode (local model, $0) is the default. Paid Gemini is used only when a request says "free_mode": false.
"""
import threading
import time
import uuid
from dataclasses import dataclass, field

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from dentai import config
from dentai.orchestrator import Receptionist

app = FastAPI(title="DentAi API", description="AI receptionist for DentAi Dental Clinic")
SESSION_IDLE_S = 3600


@dataclass
class Session:
    """In memory only (assumption: single-process demo; production needs a session store and authentication)."""
    bot: Receptionist = field(default_factory=Receptionist)
    lock: threading.Lock = field(default_factory=threading.Lock)   # one message at a time per conversation
    used: float = field(default_factory=time.time)


SESSIONS: dict[str, Session] = {}
_sessions_lock = threading.Lock()


def _session(sid: str) -> Session:
    now = time.time()
    with _sessions_lock:
        for old in [k for k, s in SESSIONS.items() if now - s.used > SESSION_IDLE_S and not s.lock.locked()]:
            del SESSIONS[old]
        session = SESSIONS.setdefault(sid, Session())
        session.used = now
    return session


class ChatIn(BaseModel):
    message: str
    session_id: str | None = None
    free_mode: bool = True      # False uses paid Gemini


@app.get("/health")
def health():
    return {"status": "ok", "mock": config.MOCK, "default_mode": "free", "free_model": config.FREE_MODEL,
            "cheap_model": config.CHEAP_MODEL, "strong_model": config.STRONG_MODEL}


@app.post("/chat")
def chat(body: ChatIn):
    sid = body.session_id or str(uuid.uuid4())
    session = _session(sid)
    with session.lock:
        session.bot.llm.local_only = body.free_mode
        out = session.bot.chat(body.message)
        cost = session.bot.total_cost()
    out["sources"] = [{"source": h["source"], "distance": h["distance"]} for h in out.get("sources", [])]
    return {**out, "session_id": sid, "mode": "free" if body.free_mode else "gemini", "cost_usd": cost}


@app.get("/summary/{session_id}")
def summary(session_id: str, free_mode: bool = True):
    if session_id not in SESSIONS:
        raise HTTPException(404, "unknown session")
    session = _session(session_id)
    with session.lock:
        session.bot.llm.local_only = free_mode
        return {"summary": session.bot.summary(), "mode": "free" if free_mode else "gemini"}
