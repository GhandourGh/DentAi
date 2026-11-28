"""Triage agent: follows the emergency triage script and hands over to a human.

Safety design: the urgency LEVEL is decided by fixed rules from the script (predictable, testable).
The strong LLM only writes the empathetic wording, and the rule-based level always wins.
"""
from dentai import templates
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter

import re

# Levels from data/templates/triage_script.md, as regexes with word boundaries
LEVEL1 = re.compile(
    r"\b(can'?t breathe|cannot breathe|difficulty (?:breathing|swallowing)|can'?t swallow|breathing"
    r"|(?:to|near|around) (?:my|the) (?:eye|neck)|(?:won'?t|doesn'?t|does not|will not) stop"
    r"|unconscious|passed out|fainted|throat (?:is )?(?:closing|swelling)|closing up)\b", re.IGNORECASE)
LEVEL2 = re.compile(
    r"\b(swollen|swelling|fever|severe|unbearable|excruciating|knocked[- ]out|broken|abscess|pus"
    r"|bleed(?:s|ing)?|infection|infected|can'?t (?:open|close)|haven'?t slept|so bad|knocked|loose|punched|fell|smashed|gonfl[ée]e?|fi[èe]vre|saigne|abc[èe]s|painkillers? (?:don'?t|do not|doesn'?t) (?:help|work)|accident|trauma)\b", re.IGNORECASE)

FIXED_MESSAGES = {
    "life-threatening": "This could be serious. Please call 15 (SAMU) or 112 right now. I am also alerting our staff.",
    "urgent": ("This needs to be seen today. I am passing you to our staff to book an emergency slot. "
               "If the clinic is closed, call SOS Dentaire on 01 43 37 51 00."),
    "non-urgent": "This does not sound like an emergency, but it should be checked. Would you like me to book an appointment?",
}

SYSTEM = (
    "You are the triage assistant of a dental clinic. Follow the triage script below EXACTLY. "
    "You are told the urgency level that was already decided. Write a short, calm reply (max 4 sentences) that: "
    "1) shows empathy, 2) includes the exact instruction for that level from the script, "
    "3) asks for the patient's name and phone number if unknown, 4) reminds them that you are an AI and a human will follow up. "
    "Never diagnose. Never suggest medication doses."
)


def classify(text: str) -> str:
    t = text.lower()
    if LEVEL1.search(t):
        return "life-threatening"
    if LEVEL2.search(t):
        return "urgent"
    return "non-urgent"


def handle(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    level = classify(message)
    state.urgency = level
    state.handoff = level != "non-urgent"
    script = templates.load("triage_script")
    prompt = (f"Triage script:\n{script}\n\nDecided urgency level: {level}\n"
              f"Known patient name: {state.patient_name or 'unknown'}\n\nPatient message: {message}")

    def mock():
        ask = "" if state.patient_name else " Could you tell me your name and phone number?"
        return f"I'm sorry you're going through this. {FIXED_MESSAGES[level]}{ask} (I am an AI assistant; a member of staff will follow up.)"

    res = llm.complete("Triage", "triage", prompt, mock=mock, system=SYSTEM)
    reply = res.text
    # Guarantee the critical instruction is present, whatever the LLM wrote
    if level == "life-threatening" and "15" not in reply and "112" not in reply:
        reply = FIXED_MESSAGES[level] + " " + reply
    return {"reply": reply, "model": res.model, "level": level, "handoff": state.handoff}
