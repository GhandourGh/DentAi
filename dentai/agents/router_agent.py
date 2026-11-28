"""Router agent: decides what the patient wants (info / booking / emergency / other)."""
import json
import re

from dentai.agents import schedule
from dentai.agents.booking_agent import find_treatment, parse_pending
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter

INTENTS = ["info", "booking", "emergency", "other"]
_ST = (r"(?:hi|hey|hello|hello there|good (?:morning|afternoon|evening|night)|bonjour|bonsoir|salut|thanks?|thank you|"
       r"thanks a lot|thank you so much|many thanks|merci(?: beaucoup)?|ok|okay|ok great|great|perfect|parfait|super|cool|"
       r"lol|haha|i love you|love you|you're (?:great|cute|funny|the best)|how are you|bye|goodbye|bye bye|see you|"
       r"have a (?:nice|good) day|au revoir|bonne journ[ée]e|à bient[ôo]t|that's all|c'est tout|no thanks|non merci)")
# One or more small-talk pieces: "thanks a lot, bye", "ok thanks", "merci, au revoir"
SMALL_TALK = re.compile(_ST + r"(?:[\s,!.]+(?:" + _ST + r"))*", re.IGNORECASE)

# Safety net: SYMPTOMS always go to triage, whatever the LLM says (an LLM call cannot miss them).
# Word boundaries matter: "campus" must not match "pus", "blood test" is not bleeding.
# Words like "urgent" or "emergency" alone are NOT here: "an urgent appointment for a cleaning"
# or "emergency fees?" are not emergencies. The LLM router handles those.
RED_FLAGS = re.compile(
    r"\b(swollen|swelling|swell|fever|bleed(?:s|ing)?|abscess|pus|knocked[- ]out|broken (?:tooth|teeth|jaw)"
    r"|can'?t breathe|cannot breathe|difficulty (?:breathing|swallowing)|severe pain|unbearable|excruciating"
    r"|trauma|accident|gonfl[ée]e?|saigne|fi[èe]vre|infection|infected|throat|closing up"
    r"|can'?t (?:open|close) my (?:mouth|jaw)|(?:pain|ache)\b[^.!?]*\b(?:so bad|worst|can'?t sleep|haven'?t slept))\b",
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
    "'emergency' = pain, swelling, bleeding, fever, an injury or accident to the mouth/teeth/face "
    "(a fall, a hit, a broken/chipped/lost tooth), or anything that sounds urgent, even without the word 'emergency'. "
    "When in doubt between emergency and anything else, choose emergency. "
    "'booking' = wants to book, move or cancel an appointment, or is giving booking details (name, date, time). "
    "'info' = question about prices, treatments, hours, insurance, policies, the clinic, or about this assistant "
    "itself (are you a bot / a real person, is my data safe). "
    "'other' = greetings, thanks, compliments, jokes or requests for jokes, small talk, and anything unrelated "
    "to the clinic (weather, sport, homework...). Thanks or a greeting in the middle of a booking is 'other'. "
    "Examples: 'I fell off my bike and half my front tooth is gone' -> emergency; "
    "'my kid bit through his lip and it won't stop' -> emergency; 'how much is a crown' -> info; "
    "'can I come thursday' -> booking; 'are you open on Saturday?' -> info (a question about hours, not a booking); 'I need an urgent appointment for a cleaning' -> booking (no symptom); "
    "'am I talking to a real person?' -> info; 'hello' -> other; 'tell me a joke' -> other; 'thanks!' -> other. "
    'Answer ONLY with JSON: {"intent": "...", "confidence": 0.0-1.0}'
)

# Second safety net, used when the LLM says "other": a message about the mouth that also mentions
# an injury or a problem is never left without help. Being wrong here costs a triage question;
# being wrong the other way costs a missed emergency.
MOUTH = re.compile(r"\b(?:tooth|teeth|gum|gums|jaw|mouth|lip|lips|face|cheek|tongue|filling|crown|dent|joue|bouche)\b", re.I)
PROBLEM = re.compile(r"\b(?:fell|fall|hit|crash|punched|kicked|gone|missing|lost|chipped|cracked|split|hurts?|hurting"
                     r"|pain|ache|aching|throbbing|killing me|can'?t (?:eat|sleep|open)|loose|wobbly|numb)\b", re.I)


def keyword_intent(text: str, state: ConversationState) -> str:
    t = text.lower()
    if RED_FLAGS.search(t):
        return "emergency"
    if BOOKING.search(t):
        return "booking"
    wants = re.search(r"\b(?:i want|i need|i'd like|i would like|can i (?:get|have|come)|je voudrais|je veux)\b", t)
    if find_treatment(t) and (wants or schedule.parse_date(t) or re.search(r"\d{1,2}[:h]\d{0,2}", t)):
        return "booking"

    # Patient is in the middle of a booking and is giving details (but "hello" / "thanks" is small talk)
    if state.booking and not state.booking_done:
        return "other" if SMALL_TALK.fullmatch(t.strip(" !.?")) else "booking"
    if "?" in t or re.search(r"\b(how|what|when|where|do you|price|cost|much|open|insurance)\b", t):
        return "info"
    return "other"


def route(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    rule = keyword_intent(message, state)
    if rule == "emergency":
        return {"intent": "emergency", "by": "safety rule", "model": "-"}
    # A short direct answer to the booking question we just asked ("11", "tomorrow", "Friday"): no LLM needed
    if parse_pending(message, state):
        return {"intent": "booking", "by": "booking context rule", "model": "-"}
    # "My name is ..." right after a booking: a correction of that booking, not small talk
    if state.booking.get("reference") and re.search(r"(?i)\bmy name is\b|\bje m'appelle\b", message):
        return {"intent": "booking", "by": "booking context rule", "model": "-"}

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
    # Safety net 2: the LLM said "other"/"info" but the message describes a mouth problem
    if intent in ("other",) and MOUTH.search(message) and PROBLEM.search(message):
        intent = "emergency"
    if SMALL_TALK.fullmatch(message.lower().strip(" !.?")):
        intent = "other"
    # An unfinished booking + small talk ("hello", "thanks") stays "other": the Chat agent replies and
    # repeats the pending booking question, so the booking is not lost and the patient gets a real answer.
    return {"intent": intent, "by": res.model, "model": res.model, "confidence": confidence}
