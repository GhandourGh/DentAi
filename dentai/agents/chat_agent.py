"""Small-talk agent: answers anything that is not info / booking / emergency, then steers back to the clinic.

Why an LLM here and not a fixed sentence: a fixed reply to "hello", "I love you" and "what's the weather"
reads as a broken bot. The cheap model gives a short, natural reply; the prompt keeps it on a leash
(no medical advice, no clinic facts it could invent, always one line back to what DentAi can do).
Guardrails run before this agent (see orchestrator), so jailbreaks and medical-advice requests never reach it.
"""
import random

from dentai import i18n
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter

SYSTEM = (
    "You are DentAi, the AI receptionist of DentAi Dental Clinic in Paris. The patient wrote something that is "
    "not a question about the clinic (a greeting, a compliment, a joke, small talk or an off-topic question). "
    "Reply like a warm, professional receptionist: 1 or 2 short sentences, in the same language as the "
    "patient's last message (English unless that message is clearly in another language). "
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
    "and offer to have a member of the team call them back."
)

FALLBACKS = [
    "Thanks for your message! I'm DentAi, the clinic's AI assistant. I can help with prices, treatments, "
    "opening hours, insurance, booking an appointment or a dental emergency. What can I do for you?",
    "That's kind of you! I'm an AI assistant for DentAi Dental Clinic, so I'm best at questions about our "
    "treatments, prices and appointments. How can I help?",
    "I'm only able to help with things related to DentAi Dental Clinic: questions, bookings or dental "
    "emergencies. What would you like to do?",
]


def reply(message: str, state: ConversationState, llm: LLMRouter, pending_question: str = "") -> dict:
    extra = ""
    if pending_question:
        extra = ("\nThe patient is in the middle of booking an appointment. After your short reaction, "
                 f"ask this again in your own words: \"{pending_question}\". If they are saying goodbye instead, "
                 "do not ask it: tell them kindly the appointment is not booked yet and they can come back anytime.")
    extra += "\n" + i18n.LANG_RULE[state.lang]
    prompt = f"Conversation so far:\n{state.transcript(6)}\n\nPatient's last message: {message}{extra}"

    def mock():
        text = random.choice(FALLBACKS)
        return f"{text} {pending_question}".strip() if pending_question else text

    res = llm.complete("Chat", "chat", prompt, mock=mock, system=SYSTEM, use_cache=False, temperature=0.8)
    text = res.text.strip() or mock()
    return {"reply": text, "model": res.model}
