"""Summary agent: writes the end-of-conversation summary for staff, using the call_summary template."""
import json
from datetime import datetime

from dentai import templates
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter

SYSTEM = (
    "You summarise a conversation between a dental clinic AI receptionist and a patient for clinic staff. "
    'Return ONLY JSON with keys "request_summary", "actions", "next_steps" (each 1-3 short sentences). '
    "Be factual. Do not add anything that was not said."
)


def summarize(state: ConversationState, llm: LLMRouter) -> str:
    def mock():
        patient = [t.text for t in state.history if t.role == "patient"]
        agents = sorted({t.agent for t in state.history if t.agent})
        nxt = "Call the patient back urgently." if state.handoff else (
            "Confirm the booking request." if state.booking_done else "No action needed.")
        return json.dumps({
            "request_summary": " / ".join(patient)[:400] or "No messages.",
            "actions": f"Handled by: {', '.join(agents) or 'none'}.",
            "next_steps": nxt,
        })

    res = llm.complete("Summary", "summary", f"Conversation:\n{state.transcript(30)}", mock=mock,
                       system=SYSTEM, json_mode=True, use_cache=False)
    try:
        parts = json.loads(res.text)
    except json.JSONDecodeError:
        parts = json.loads(mock())
    if state.booking_done:
        b = state.booking
        parts["actions"] = f"{parts.get('actions', '')} Booking request {b.get('reference')}: {b.get('treatment')} on {b.get('date')} at {b.get('time')}."
    return templates.fill(
        "call_summary",
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
        patient_name=state.patient_name or "unknown",
        intent=", ".join(dict.fromkeys(state.intents)) or "none",
        urgency=state.urgency,
        handoff="YES" if state.handoff else "no",
        **parts,
    )
