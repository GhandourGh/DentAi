"""REST API, used by the React app in web/.   Run:  uvicorn api.main:app --reload   then open http://localhost:8000/docs

Free mode (local model, $0) is the default. Paid Gemini is used only when a request says "mode": "cloud"
(or the older "free_mode": false).
"""
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from typing import Literal

import json

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from dentai import config
from dentai.llm.providers import ollama_available, prime_ollama
from dentai.llm.router import LLMRouter
from dentai.orchestrator import GREETING, Receptionist
from dentai.plan import pipeline as clinic_plan

app = FastAPI(title="DentAi API", description="AI receptionist for DentAi Dental Clinic")
# The Vite dev server proxies /api, so CORS is only needed when the web app is served from another port.
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173",
                                                  "http://localhost:4173", "http://127.0.0.1:4173"],
                   allow_methods=["*"], allow_headers=["*"])
SESSION_IDLE_S = 3600
Mode = Literal["local", "cloud"]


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


def _free(mode: Mode | None, free_mode: bool | None) -> bool:
    """Gemini only when it is clearly asked for. If the two fields disagree, the free one wins."""
    return free_mode is True or mode == "local" or (mode is None and free_mode is None)


class ChatIn(BaseModel):
    message: str = Field(max_length=4000)
    session_id: str | None = Field(None, max_length=100)
    mode: Mode | None = None         # "local" = Free mode (default), "cloud" = paid Gemini
    free_mode: bool | None = None    # older name for the same choice: False = paid Gemini

    @field_validator("message")
    @classmethod
    def _not_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("the message is empty")
        return value


@app.on_event("startup")
def _warm_up() -> None:
    """Load the local model and read the fixed prompts in the background, like the Streamlit app."""
    if config.FREE_MODEL and not config.MOCK:
        threading.Thread(target=prime_ollama, args=(config.FREE_MODEL,), daemon=True).start()


@app.get("/health")
def health():
    return {"status": "ok", "mock": config.MOCK, "default_mode": "free", "free_model": config.FREE_MODEL,
            "local_ready": bool(config.FREE_MODEL) and ollama_available(config.FREE_MODEL),
            "cheap_model": config.CHEAP_MODEL, "strong_model": config.STRONG_MODEL, "greeting": GREETING}


@app.post("/chat")
def chat(body: ChatIn):
    sid = body.session_id or str(uuid.uuid4())
    free = _free(body.mode, body.free_mode)
    session = _session(sid)
    with session.lock:
        bot = session.bot
        bot.llm.local_only, bot.llm.last_error = free, ""
        before, t0 = len(bot.llm.session_log), time.perf_counter()
        out = bot.chat(body.message)
        elapsed_ms = round((time.perf_counter() - t0) * 1000)
        calls = [asdict(r) for r in bot.llm.session_log[before:]]
        cost, error = bot.total_cost(), bot.llm.last_error
    out["sources"] = [{"source": h["source"], "distance": h.get("distance"), "title": h.get("title"),
                       "heading": h.get("heading"), "bm25": h.get("bm25"), "text": h.get("text", "")}
                      for h in out.get("sources", [])]
    # session_id comes after **out on purpose: out has its own log ID, and the client must get the conversation's ID.
    return {**out, "session_id": sid, "mode": "free" if free else "gemini", "cost_usd": cost, "calls": calls,
            "elapsed_ms": elapsed_ms, "llm_error": error, "mock": config.MOCK}


@app.get("/summary/{session_id}")
def summary(session_id: str, mode: Mode | None = None, free_mode: bool | None = None):
    if session_id not in SESSIONS:
        raise HTTPException(404, "unknown session")
    free = _free(mode, free_mode)
    session = _session(session_id)
    with session.lock:
        bot = session.bot
        bot.llm.local_only = free
        before, t0 = len(bot.llm.session_log), time.perf_counter()
        text = bot.summary()
        return {"summary": text, "mode": "free" if free else "gemini", "cost_usd": bot.total_cost(),
                "calls": [asdict(r) for r in bot.llm.session_log[before:]],
                "elapsed_ms": round((time.perf_counter() - t0) * 1000)}


@app.delete("/session/{session_id}")
def end_session(session_id: str):
    with _sessions_lock:
        SESSIONS.pop(session_id, None)
    return {"ok": True}


# ---------------------------------------------------------------- Clinic plan (staff view)
class PlanIn(BaseModel):
    case: str | None = Field(None, max_length=8000)   # empty = the clinic's own business case
    mode: Mode | None = None


@app.get("/clinic-plan/case")
def clinic_plan_case():
    return {"case": clinic_plan.case_text()}


@app.post("/clinic-plan")
def clinic_plan_stream(body: PlanIn):
    """Streams one JSON line per step, then {"step": "result", "plan": {...}}."""
    free = _free(body.mode, None)

    # No lock held across yields: a browser that leaves mid-plan would keep it forever. The local model already
    # takes one request at a time (providers._ollama_turn).
    def events():
        llm = LLMRouter(local_only=free)
        run_id, t0 = None, time.time()
        try:
            for event in clinic_plan.run(llm, body.case):
                run_id = event.get("run_id", run_id)
                if event["step"] == "result":
                    plan = event["plan"]
                    plan["markdown"] = clinic_plan.to_markdown(plan)
                    plan["mode"] = "free" if free else "gemini"
                    plan["cost_usd"] = round(sum(r.cost_usd for r in llm.session_log), 6)
                    plan["mock"] = config.MOCK
                yield json.dumps(event, ensure_ascii=False) + "\n"
        except Exception as e:  # noqa: BLE001 - shown on the page instead of a broken stream
            print(f"[DentAi] clinic plan failed: {type(e).__name__}: {e}")
            # The trace events already sent stay valid; this line says where and why the run stopped.
            yield json.dumps({"step": "error", "status": "failed", "type": "run_failed", "v": clinic_plan.PROTOCOL,
                              "run_id": run_id, "ts": round(time.time(), 3), "t_ms": round((time.time() - t0) * 1000),
                              "failed_stage": getattr(e, "dentai_stage", None), "error_type": type(e).__name__,
                              "error": f"{type(e).__name__}: {str(e)[:300]}"}, ensure_ascii=False) + "\n"

    return StreamingResponse(events(), media_type="application/x-ndjson")
