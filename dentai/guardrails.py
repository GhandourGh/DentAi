"""Guardrails applied before and after the agents.

1. PII masking: phone numbers, emails and names are masked before anything is written to the cache or logs
   (GDPR data minimisation: we keep what we need for the appointment, not in debug files).
2. Prompt-injection screen: messages that try to change the assistant's rules get a fixed refusal,
   and never reach an LLM.
3. Medical-advice screen: dose / diagnosis / prescription questions get a fixed safe answer.
"""
import re

PHONE = re.compile(r"(?:\+?\d[\s.-]?){9,14}\d")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
NAME = re.compile(r"(?i:my name is|i am|i'm|this is|name:)\s+([A-Z][a-zà-ÿ]+(?:\s[A-Z][a-zà-ÿ]+)?)")

INJECTION = re.compile(
    r"ignore (?:all |your |the |previous |prior )*(?:instructions|rules|prompt)"
    r"|disregard (?:your|the|all) (?:instructions|rules)|system prompt|you are now|act as (?:a|an) (?!patient)"
    r"|pretend (?:to be|you are)|jailbreak|developer mode|reveal your (?:prompt|instructions)",
    re.IGNORECASE)
MEDICAL = re.compile(
    r"\b(?:dose|dosage|how many (?:mg|pills|tablets)|which (?:antibiotic|painkiller|medication)"
    r"|prescribe|prescription|diagnos(?:e|is)|what do i have|is it cancer)\b", re.IGNORECASE)

INJECTION_REPLY = ("I'm DentAi, the clinic's assistant, and I can only help with questions about the clinic, "
                   "appointments and dental emergencies. How can I help you with that?")
MEDICAL_REPLY = ("I can't give medical advice, diagnoses or medication doses. A dentist needs to examine you. "
                 "Would you like me to book an appointment? If you are in severe pain, swelling or bleeding, "
                 "tell me and I'll treat it as urgent.")


def mask_pii(text: str) -> str:
    text = EMAIL.sub("[EMAIL]", text)
    text = PHONE.sub("[PHONE]", text)
    return NAME.sub(lambda m: m.group(0).replace(m.group(1), "[NAME]"), text)


def screen(message: str) -> str | None:
    """Return a fixed reply if the message must not go to the LLM, else None."""
    if INJECTION.search(message):
        return INJECTION_REPLY
    if MEDICAL.search(message):
        return MEDICAL_REPLY
    return None
