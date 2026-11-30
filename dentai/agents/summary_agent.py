"""Summary agent: writes the end-of-conversation summary for staff, using the call_summary template."""
import json
import re
from datetime import datetime

from dentai import templates
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter

SYSTEM = (
    "You write the end-of-conversation note that clinic staff read. Use the VERIFIED FACTS block as the truth: "
    "an appointment is booked ONLY if the facts say 'Booking: confirmed'. Never invent a booking, a time, an email "
    "or a form. Return ONLY JSON with three keys, each 1-2 short factual sentences in English:\n"
    '"request_summary": what the patient wanted (e.g. "Asked the price of a crown and whether it is covered.");\n'
    '"actions": what DentAi told them or did, in the past tense (e.g. "Gave the price (800 €) and explained the '
    '100% Santé option.");\n'
    '"next_steps": what a staff member should do now, or "None." if nothing (e.g. "Call the patient back today '
    'on 06 12 34 56 78 to book an emergency slot.").'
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

    b = state.booking
    booking = (f"confirmed {b.get('reference')} ({b.get('treatment')} on {b.get('date_obj')} at {b.get('time')})"
               if state.booking_done and b.get("reference") else
               "cancelled" if state.booking_done else
               f"NOT completed (still missing: {b.get('_awaiting')})" if b.get("_started") else "none requested")
    facts = (f"VERIFIED FACTS\nPatient name: {state.patient_name or 'unknown'}\nPhone: {state.phone or 'not given'}\n"
             f"Urgency: {state.urgency}\nHuman follow-up needed: {'yes' if state.handoff else 'no'} (DentAi cannot contact staff and promised no call back)\nBooking: {booking}\n"
             f"Other actions: {'; '.join(state.events) or 'none'}")
    res = llm.complete("Summary", "summary", f"{facts}\n\nConversation:\n{state.transcript(30)}", mock=mock,
                       system=SYSTEM, json_mode=True, use_cache=False)
    try:
        parts = json.loads(res.text)
    except json.JSONDecodeError:
        parts = None
    if not isinstance(parts, dict):
        parts = json.loads(mock())
    parts = {k: "; ".join(map(str, v)) if isinstance(v, list) else str(v or "")
             for k, v in parts.items() if k in ("request_summary", "actions", "next_steps")}
    if state.handoff and "call" not in parts.get("next_steps", "").lower():
        steps = re.sub(r"(?i)^\s*none\.?\s*", "", parts.get("next_steps", ""))
        phone = f" on {state.phone}" if state.phone else ""
        parts["next_steps"] = (steps + f" Call the patient back{phone}.").strip()
    if state.booking_done and state.booking.get("reference") and re.search(r"(?i)\bno (further )?action", parts.get("next_steps", "")):
        parts["next_steps"] = "Check the booking in the calendar."
    if state.booking_done and b.get("reference") and b.get("time") and b["reference"] not in parts.get("actions", ""):
        parts["actions"] = (f"{parts.get('actions', '')} Booked {b['reference']}: {b.get('treatment')} on "
                            f"{b.get('date_obj')} at {b.get('time')}.").strip()
    return templates.fill(
        "call_summary",
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M"),
        patient_name=state.patient_name or "unknown",
        intent=", ".join(dict.fromkeys(state.intents)) or "none",
        urgency=state.urgency,
        handoff="YES" if state.handoff else "no",
        **parts,
    )
