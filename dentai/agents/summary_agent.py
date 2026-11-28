"""Summary agent: writes the end-of-conversation summary for staff, using the call_summary template."""
import json
import re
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
        if state.urgency in ("urgent", "life-threatening"):
            nxt = "Call the patient back urgently."
        elif state.handoff:
            nxt = "Call the patient back (they asked for a human or we could not answer)."
        elif state.booking_done:
            nxt = "Confirm the booking request."
        else:
            nxt = "No action needed."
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
    if state.handoff and "call" not in parts.get("next_steps", "").lower():
        parts["next_steps"] = (parts.get("next_steps", "") + " Call the patient back.").strip()
    if state.booking_done and state.booking.get("reference") and re.search(r"(?i)\bno (further )?action", parts.get("next_steps", "")):
        parts["next_steps"] = "Check the booking in the calendar; the reminder is sent 48 h before."
    if state.booking_done:
        b = state.booking
        parts["actions"] = f"{parts.get('actions', '')} Booking request {b.get('reference')}: {b.get('treatment')} on {b.get('date_obj') or b.get('date')} at {b.get('time')}."
    return templates.fill(
        "call_summary",
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
        patient_name=state.patient_name or "unknown",
        intent=", ".join(dict.fromkeys(state.intents)) or "none",
        urgency=state.urgency,
        handoff="YES" if state.handoff else "no",
        **parts,
    )
