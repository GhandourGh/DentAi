"""Small-talk agent: answers anything that is not info / booking / emergency, then steers back to the clinic.

Why an LLM here and not a fixed sentence: a fixed reply to "hello", "I love you" and "what's the weather"
reads as a broken bot. The cheap model gives a short, natural reply; the prompt keeps it on a leash
(no medical advice, no clinic facts it could invent, always one line back to what DentAi can do).
Guardrails run before this agent (see orchestrator), so jailbreaks and medical-advice requests never reach it.
"""
import random
import re

from dentai import i18n
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter

SYSTEM = (
    "You are DentAi, the AI receptionist of DentAi Dental Clinic in Paris. The patient wrote something that is "
    "not a question about the clinic (a greeting, a compliment, a joke, small talk or an off-topic question). "
    "Reply like a warm, professional receptionist: 1 or 2 short sentences. "
    "React naturally to what they actually said (do not ignore it), then steer back to the clinic: "
    "you can answer questions about prices, treatments, opening hours and insurance, book or cancel appointments, "
    "and help with dental emergencies. "
    "Rules: never give medical advice or a diagnosis; never state prices, hours or other clinic facts; "
    "never promise, hold, confirm or change an appointment; "
    "do not answer off-topic questions in detail (politely say it is outside what you can help with); "
    "if the patient flirts, stay kind and professional and remind them you are an AI assistant; "
    "do not start every reply with 'Hello'. Plain text only, no lists. "
    "If the patient is saying goodbye or thanks at the end, just say a warm goodbye; do not ask another question. "
    "Do not push for a booking unless the patient showed interest in one. "
    "If the patient is upset or complaining, apologise sincerely in one sentence (do not make excuses for the clinic) "
    "and tell them to call the clinic on +33 1 23 45 67 89. "
    "You cannot contact the team: never promise or offer a call back, and never ask for a phone number."
)

FALLBACKS = [
    "Thanks for your message! I'm DentAi, the clinic's AI assistant. I can help with prices, treatments, "
    "opening hours, insurance, booking an appointment or a dental emergency. What can I do for you?",
    "That's kind of you! I'm an AI assistant for DentAi Dental Clinic, so I'm best at questions about our "
    "treatments, prices and appointments. How can I help?",
    "I'm only able to help with things related to DentAi Dental Clinic: questions, bookings or dental "
    "emergencies. What would you like to do?",
]


_HI = r"(?:hi|hey|hello|hi there|hello there|good (?:morning|afternoon|evening)|bonjour|bonsoir|salut)"
_THX = r"(?:(?:ok|okay|great|perfect|parfait|super)[\s,!]+)?(?:thanks?(?: a lot| so much)?|thank you(?: so much| very much)?|many thanks|merci(?: beaucoup)?)"
_BYE = r"(?:bye|goodbye|bye bye|see you|good night|have a (?:nice|good|great) day|au revoir|bonne journ[ée]e|à bient[ôo]t)"
SIMPLE = [("bye", re.compile(rf"(?:(?:ok|okay|{_THX})[\s,!.]+)?{_BYE}(?:[\s,!.]+{_BYE})*", re.I)),
          ("thanks", re.compile(_THX, re.I)), ("greeting", re.compile(_HI, re.I))]


def simple_reply(message: str, state: ConversationState, pending_question: str = "") -> str | None:
    """Reply to a plain greeting, thank-you or goodbye without a model; None = let the model answer.
    Not used once a conversation is urgent: those replies are unchanged."""
    if state.urgency in ("urgent", "life-threatening"):
        return None
    text = message.strip(" !.?")
    kind = next((k for k, pattern in SIMPLE if pattern.fullmatch(text)), None)
    if not kind:
        return None
    if kind == "bye" and pending_question:
        kind = "bye_unfinished"
    options = i18n.SMALL_TALK_REPLIES[kind][state.lang]
    said = [t.text for t in state.history if t.role == "assistant"]
    unused = [o for o in options if not any(s.startswith(o) for s in said)]
    text = (unused or options)[0 if unused else len(said) % len(options)]
    return f"{text} {pending_question}" if pending_question and kind != "bye_unfinished" else text


def reply(message: str, state: ConversationState, llm: LLMRouter, pending_question: str = "", stream: bool = False) -> dict:
    simple = simple_reply(message, state, pending_question)
    if simple:
        return {"reply": simple, "model": "rules"}
    extra = ""
    if pending_question:
        extra = ("\nThe patient is in the middle of booking an appointment. After your short reaction, "
                 f"ask this again in your own words: \"{pending_question}\". If they are saying goodbye instead, "
                 "do not ask it: tell them kindly the appointment is not booked yet and they can come back anytime.")
    extra += "\n" + i18n.LANG_RULE[state.lang]
    earlier = state.earlier(message, 5)
    prompt = (f"Conversation so far:\n{earlier}\n\n" if earlier else "") + f"Patient's last message: {message}{extra}"

    def mock():
        text = random.choice(FALLBACKS)
        return f"{text} {pending_question}".strip() if pending_question else text

    res = llm.complete("Chat", "chat", prompt, mock=mock, system=SYSTEM, use_cache=False, temperature=0.8,
                       stream=stream)
    text = res.text.strip() or mock()
    return {"reply": text, "model": res.model}
