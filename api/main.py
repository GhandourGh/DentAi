"""Optional REST API.   Run:  uvicorn api.main:app --reload   then open http://localhost:8000/docs"""
import uuid

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from dentai import config
from dentai.orchestrator import Receptionist

app = FastAPI(title="DentAi API", description="AI receptionist for DentAi Dental Clinic")
SESSIONS: dict[str, Receptionist] = {}  # in memory only (assumption: single-process demo; production needs a session store)


class ChatIn(BaseModel):
    message: str
    session_id: str | None = None


@app.get("/health")
def health():
    return {"status": "ok", "mock": config.MOCK, "cheap_model": config.CHEAP_MODEL, "strong_model": config.STRONG_MODEL}


@app.post("/chat")
def chat(body: ChatIn):
    sid = body.session_id or str(uuid.uuid4())
    bot = SESSIONS.setdefault(sid, Receptionist())
    out = bot.chat(body.message)
    out["sources"] = [{"source": h["source"], "distance": h["distance"]} for h in out.get("sources", [])]
    return {"session_id": sid, **out, "cost_usd": bot.total_cost()}


@app.get("/summary/{session_id}")
def summary(session_id: str):
    if session_id not in SESSIONS:
        raise HTTPException(404, "unknown session")
    return {"summary": SESSIONS[session_id].summary()}
