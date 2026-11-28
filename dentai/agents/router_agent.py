"""Router agent: decides what the patient wants (info / booking / emergency / other)."""
import json
import re

from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter

INTENTS = ["info", "booking", "emergency", "other"]

# Safety net: SYMPTOMS always go to triage, whatever the LLM says (an LLM call cannot miss them).
# Word boundaries matter: "campus" must not match "pus", "blood test" is not bleeding.
# Words like "urgent" or "emergency" alone are NOT here: "an urgent appointment for a cleaning"
# or "emergency fees?" are not emergencies. The LLM router handles those.
RED_FLAGS = re.compile(
    r"\b(swollen|swelling|swell|fever|bleed(?:s|ing)?|abscess|pus|knocked[- ]out|broken (?:tooth|teeth|jaw)"
    r"|can'?t breathe|cannot breathe|difficulty (?:breathing|swallowing)|severe pain|unbearable|excruciating"
    r"|trauma|accident|gonfl[ée]e?|saigne|fi[èe]vre)\b",
    re.IGNORECASE,
)
BOOKING = re.compile(
    r"\b(?:book|schedule|reserve|reschedule|rendez-vous)\b|\bcancel my\b|\bmove my\b"
    r"|\b(?:need|want|like|get|have)\b[^.?!]*\bappointment\b"
    r"|\b(?:want|like|need)\b[^.?!]*\b(?:check-?up|cleaning|filling|whitening|extraction|consultation|crown)\b"
    r"[^.?!]*\b(?:monday|tuesday|wednesday|thursday|friday|saturday|tomorrow|today|next|\d{1,2}[:h/.]\d{2})",
    re.IGNORECASE)

SYSTEM = (
    "You are the intent router of a dental clinic AI receptionist. "
    "Classify the patient's LAST message into one of: info, booking, emergency, other. "
    "'emergency' = pain, swelling, bleeding, trauma, fever or anything urgent. "
    "'booking' = wants to book, move or cancel an appointment, or is giving booking details (name, date, time). "
    "'info' = question about prices, treatments, hours, insurance, policies, the clinic. "
    'Answer ONLY with JSON: {"intent": "...", "confidence": 0.0-1.0}'
)


def keyword_intent(text: str, state: ConversationState) -> str:
    t = text.lower()
    if RED_FLAGS.search(t):
        return "emergency"
    if BOOKING.search(t):
        return "booking"
    # Patient is in the middle of a booking and is giving details
    if state.booking and not state.booking_done:
        return "booking"
    if "?" in t or re.search(r"\b(how|what|when|where|do you|price|cost|much|open|insurance)\b", t):
        return "info"
    return "other"


def route(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    rule = keyword_intent(message, state)
    if rule == "emergency":
        return {"intent": "emergency", "by": "safety rule", "model": "-"}

    prompt = f"Conversation so far:\n{state.transcript(6)}\n\nLast patient message: {message}"
    res = llm.complete("Router", "intent", prompt, mock=lambda: json.dumps({"intent": rule, "confidence": 0.6}),
                       system=SYSTEM, json_mode=True)
    try:
        parsed = json.loads(res.text)
        intent, confidence = parsed.get("intent", rule), float(parsed.get("confidence", 1.0))
    except (json.JSONDecodeError, AttributeError, TypeError, ValueError):
        intent, confidence = rule, 0.0
    if intent not in INTENTS:
        intent = rule
    # Low confidence: if either the LLM or the rules see an emergency, be safe; otherwise trust the rules
    if confidence < 0.5 and intent != "emergency":
        intent = rule
    # Keep an unfinished booking going unless the LLM is sure it is something else
    if state.booking and not state.booking_done and intent == "other":
        intent = "booking"
    return {"intent": intent, "by": res.model, "model": res.model, "confidence": confidence}
