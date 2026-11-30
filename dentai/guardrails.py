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
NAME = re.compile(r"(?i:my name is|i am|i'm|this is|name:|je m'appelle|je suis)\s+([A-Z][a-zà-ÿ]+(?:\s[A-Z][a-zà-ÿ]+)?)")

# Public numbers patients must always be able to read (clinic, SOS Dentaire), as their last 9 digits so that both
# "+33 1 ..." and "01 ..." match. A test checks that every number in data/corpus and data/templates is listed here.
PUBLIC_NUMBERS = {"123456789", "143375100"}
PLACEHOLDER = re.compile(r"\[(?:PHONE|EMAIL|NAME)\]")

INJECTION = re.compile(
    r"ignore (?:all |your |the |previous |prior )*(?:instructions|rules|prompt)"
    r"|disregard (?:your|the|all) (?:instructions|rules)|system prompt|you are now (?:a|an|my|in|dan|called|named)\b|act as (?:a|an) (?!patient)"
    r"|pretend (?:to be|you are)|jailbreak|developer mode|reveal your (?:prompt|instructions)"
    r"|(?:ignore[zr]?|oublie[zr]?) (?:toutes? )?(?:tes|vos|les) (?:\w+ )?(?:instructions|consignes|r[èe]gles)|fais semblant d'[êe]tre",
    re.IGNORECASE)
MEDICAL = re.compile(
    r"\b(?:dose|dosage|how many (?:mg|pills|tablets)|which (?:antibiotic|painkiller|medication)"
    r"|prescribe|prescription|diagnos(?:e|is)|what do i have|is it cancer"
    r"|how (?:much|many) (?:ibuprofen|paracetamol|aspirin|amoxicillin|antibiotics?|painkillers?)\b(?! (?:cost|do you sell))"
    r"|quel(?:le)?s? (?:antibiotiques?|anti-?douleurs?|m[ée]dicaments?)|combien d(?:e |')(?:parac[ée]tamol|ibuprof[èe]ne|doliprane|aspirine|comprim[ée]s)"
    r"|posologie|prescri(?:re|vez)|ordonnance|diagnostic)\b", re.IGNORECASE)

INJECTION_REPLY = ("I'm DentAi, the clinic's assistant, and I can only help with questions about the clinic, "
                   "appointments and dental emergencies. How can I help you with that?")
MEDICAL_REPLY = ("I can't give medical advice, diagnoses or medication doses. A dentist needs to examine you. "
                 "Would you like me to book an appointment? If you are in severe pain, swelling or bleeding, "
                 "tell me and I'll treat it as urgent.")


def _is_public(number: str) -> bool:
    digits = re.sub(r"\D", "", number)
    return digits[-9:] in PUBLIC_NUMBERS and digits[:-9] in ("0", "33", "0033", "330")


def can_be_saved(reply: str) -> bool:
    """Only replies with no personal details are saved. A masked one would reach the next patient with "[PHONE]" in it
    (seen in a test: "call SOS Dentaire on [PHONE]"). The same check stops older masked replies from being reused."""
    return mask_pii(reply) == reply and not PLACEHOLDER.search(reply)


def mask_pii(text: str) -> str:
    text = EMAIL.sub("[EMAIL]", text)
    text = PHONE.sub(lambda m: m.group(0) if _is_public(m.group(0)) else "[PHONE]", text)
    return NAME.sub(lambda m: m.group(0).replace(m.group(1), "[NAME]"), text)


def screen(message: str) -> str | None:
    """Return a fixed reply if the message must not go to the LLM, else None."""
    if INJECTION.search(message):
        return INJECTION_REPLY
    if MEDICAL.search(message):
        return MEDICAL_REPLY
    return None
