"""DentAi HTTP API, used by the web app in web/.   Run:  uvicorn api.main:app --reload   (docs at /docs)

The server decides which models answer (DENTAI_MODEL_MODE: "local" or "cloud"); clients cannot change it.
With DENTAI_DEV_TOOLS=1, each reply also carries its trace, model calls, timings and cost for the inspector.
"""
import os
import threading
import time
import uuid
from contextlib import asynccontextmanager
from dataclasses import asdict, dataclass, field

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from api.knowledge import router as knowledge_router
from api.lunex import router as lunex_router
from dentai import config
from dentai.llm.providers import ollama_available, prime_ollama
from dentai.orchestrator import GREETING, Receptionist

@asynccontextmanager
async def lifespan(_: FastAPI):
    """Load the local model and read the fixed prompts in the background, so the first patient doesn't wait."""
    if config.FREE_MODEL and not config.MOCK:
        threading.Thread(target=prime_ollama, args=(config.FREE_MODEL,), daemon=True).start()
    yield


app = FastAPI(title="Lunex.ai API", description="AI receptionist for service businesses", lifespan=lifespan)
app.include_router(knowledge_router)
app.include_router(lunex_router)
# In development the Vite server proxies /api, so CORS only matters when the web app is served from another origin.
_DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173"
app.add_middleware(CORSMiddleware, allow_methods=["*"], allow_headers=["*"],
                   allow_origins=[o.strip() for o in os.getenv("DENTAI_CORS_ORIGINS", _DEFAULT_ORIGINS).split(",") if o.strip()])
SESSION_IDLE_S = 3600
LOCAL = config.MODEL_MODE == "local"


@dataclass
class Session:
    """Kept in this process's memory: a restart ends every conversation. Several server processes would need a
    shared session store."""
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
    message: str = Field(max_length=4000)
    session_id: str | None = Field(None, max_length=100)

    @field_validator("message")
    @classmethod
    def _not_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("the message is empty")
        return value


@app.get("/health")
def health():
    out = {"status": "ok", "mode": config.MODEL_MODE, "mock": config.MOCK, "dev_tools": config.DEV_TOOLS,
           "local_ready": bool(config.FREE_MODEL) and ollama_available(config.FREE_MODEL), "greeting": GREETING}
    if config.DEV_TOOLS:
        out.update(local_model=config.FREE_MODEL, cheap_model=config.CHEAP_MODEL, strong_model=config.STRONG_MODEL)
    return out


def _source(hit: dict) -> dict:
    out = {"source": hit["source"], "title": hit.get("title"), "heading": hit.get("heading"), "text": hit.get("text", "")}
    if config.DEV_TOOLS:
        out.update(distance=hit.get("distance"), bm25=hit.get("bm25"))
    return out


@app.post("/chat")
def chat(body: ChatIn):
    sid = body.session_id or str(uuid.uuid4())
    session = _session(sid)
    with session.lock:
        bot = session.bot
        bot.llm.local_only, bot.llm.last_error = LOCAL, ""
        before, t0 = len(bot.llm.session_log), time.perf_counter()
        out = bot.chat(body.message)
        elapsed_ms = round((time.perf_counter() - t0) * 1000)
        calls = [asdict(r) for r in bot.llm.session_log[before:]]
        cost, error = bot.total_cost(), bot.llm.last_error
    trace = out.pop("trace", [])
    out["sources"] = [_source(h) for h in out.get("sources", [])]
    # session_id comes after **out on purpose: out has its own log ID, and the client must get the conversation's ID.
    reply = {**out, "session_id": sid}
    if config.DEV_TOOLS:
        reply.update(trace=trace, mode=config.MODEL_MODE, cost_usd=cost, calls=calls, elapsed_ms=elapsed_ms,
                     llm_error=error, mock=config.MOCK)
    return reply


@app.get("/summary/{session_id}")
def summary(session_id: str):
    if session_id not in SESSIONS:
        raise HTTPException(404, "unknown session")
    session = _session(session_id)
    with session.lock:
        bot = session.bot
        bot.llm.local_only = LOCAL
        before, t0 = len(bot.llm.session_log), time.perf_counter()
        text = bot.summary()
        out = {"summary": text}
        if config.DEV_TOOLS:
            out.update(mode=config.MODEL_MODE, cost_usd=bot.total_cost(),
                       calls=[asdict(r) for r in bot.llm.session_log[before:]],
                       elapsed_ms=round((time.perf_counter() - t0) * 1000))
        return out


@app.delete("/session/{session_id}")
def end_session(session_id: str):
    with _sessions_lock:
        SESSIONS.pop(session_id, None)
    return {"ok": True}
