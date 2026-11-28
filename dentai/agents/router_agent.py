"""Router agent: decides what the patient wants (info / booking / emergency / other)."""
import json
import re

from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter

INTENTS = ["info", "booking", "emergency", "other"]

# Safety net: these words ALWAYS go to triage, whatever the LLM says (no LLM call can miss them).
RED_FLAGS = [
    "swollen", "swelling", "fever", "bleeding", "blood", "can't breathe", "cannot breathe", "breathing",
    "swallow", "knocked out", "broken tooth", "abscess", "pus", "severe pain", "unbearable", "accident",
    "emergency", "urgent", "trauma", "gonflé", "saigne", "fièvre",
]
BOOKING_WORDS = ["book", "appointment", "schedule", "reserve", "slot", "rendez-vous", "available on", "cancel", "reschedule"]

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
    if any(w in t for w in RED_FLAGS):
        return "emergency"
    if any(w in t for w in BOOKING_WORDS):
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
        intent = json.loads(res.text).get("intent", rule)
    except (json.JSONDecodeError, AttributeError):
        intent = rule
    if intent not in INTENTS:
        intent = rule
    # Keep an unfinished booking going unless the LLM is sure it is something else
    if state.booking and not state.booking_done and intent == "other":
        intent = "booking"
    return {"intent": intent, "by": res.model, "model": res.model}
