"""Triage agent: follows the emergency triage script and hands over to a human.

Safety design: the urgency LEVEL is decided by fixed rules from the script (predictable, testable).
The strong LLM only writes the empathetic wording, and the rule-based level always wins.
"""
from dentai import i18n, templates
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter

import re

# Levels from data/templates/triage_script.md, as regexes with word boundaries
LEVEL1 = re.compile(
    r"\b(can'?t breathe|cannot breathe|difficulty (?:breathing|swallowing)|can'?t swallow|breathing"
    r"|(?:to|near|around) (?:my|the) (?:eye|neck)|(?:won'?t|doesn'?t|does not|will not) stop"
    r"|unconscious|passed out|fainted|throat (?:is )?(?:closing|swelling)|closing up)\b", re.IGNORECASE)
LEVEL2 = re.compile(
    r"\b(swollen|swelling|balloon|puff(?:y|ed)|fever|severe|unbearable|excruciating|knocked[- ]out|broken|abscess|pus"
    r"|bleed(?:s|ing)?|infection|infected|can'?t (?:open|close)|haven'?t slept|so bad|knocked|loose|punched|fell|smashed|gonfl[ée]e?|fi[èe]vre|saigne|abc[èe]s|painkillers? (?:don'?t|do not|doesn'?t) (?:help|work)|accident|trauma)\b", re.IGNORECASE)

FIXED_MESSAGES = {
    "life-threatening": "This could be serious. Please call 15 (SAMU) or 112 right now. I am also alerting our staff.",
    "urgent": ("This needs to be seen today. I am passing you to our staff to book an emergency slot. "
               "If the clinic is closed, call SOS Dentaire on 01 43 37 51 00."),
    "non-urgent": ("This does not sound like an emergency, but it should be checked. If it gets worse while we're closed, "
                   "call SOS Dentaire on 01 43 37 51 00. Would you like me to book an appointment?"),
}

SYSTEM = (
    "You are the triage assistant of a dental clinic. Follow the triage script below EXACTLY. "
    "You are told the urgency level that was already decided. Write a short, calm reply (max 4 sentences) that: "
    "1) shows empathy, 2) includes the exact instruction for that level from the script, "
    "3) asks for the patient's name and phone number if unknown, 4) reminds them that you are an AI and a human will follow up. "
    "For the non-urgent level: do not promise a call back and do not ask for a phone number; just offer to book "
    "a normal appointment. If the script has a tip for this exact situation (e.g. a knocked-out tooth), include it. "
    "Never diagnose. Never suggest medication doses."
)


def classify(text: str) -> str:
    t = text.lower()
    if LEVEL1.search(t):
        return "life-threatening"
    if LEVEL2.search(t):
        return "urgent"
    return "non-urgent"


# Fail safe: the router already thinks this may be an emergency. We say "does not sound like an emergency" only for
# the mild cases in the triage script; anything we do not recognise is urgent. Before this, "My cheek looks like
# a balloon since last night" was told it was not an emergency.
MILD = re.compile(
    r"\b(?:sensitiv\w*|sensibles?|mild|slight(?:ly)?|hurts? (?:a (?:bit|little)|slightly)|lost (?:my |a )?filling|"
    r"(?:small|tiny) chip|when (?:i |i'm )?brush\w*|un peu mal|l[ée]g[eè]re?(?:ment)?)\b", re.IGNORECASE)
RANK = {"none": 0, "non-urgent": 1, "urgent": 2, "life-threatening": 3}
NON_URGENT_FR = ("Cela ne ressemble pas à une urgence, mais il faudrait vérifier. Si cela s'aggrave quand nous sommes "
                 "fermés, appelez SOS Dentaire au 01 43 37 51 00. "
                 "Voulez-vous que je vous prenne un rendez-vous ?")


def handle(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    new = classify(message)
    if new == "non-urgent" and not MILD.search(message):
        new = "urgent"
    # Urgency only goes UP in a conversation: a follow-up question ("what do I do with the piece?") once
    # downgraded a broken tooth to "non-urgent" and cancelled the call back.
    level = new if RANK[new] >= RANK.get(state.urgency, 0) else state.urgency
    state.urgency = level
    state.handoff = state.handoff or level != "non-urgent"
    if level == "non-urgent":
        # Fixed text: the 7B model kept promising a call back and asking for a phone number here.
        state.booking.setdefault("treatment", "consultation")
        reply = (NON_URGENT_FR if state.lang == "fr" else
                 "I'm sorry it's bothering you. " + FIXED_MESSAGES["non-urgent"])
        return {"reply": reply, "model": "rules", "level": level, "handoff": state.handoff}
    script = templates.load("triage_script")
    prompt = (f"Triage script:\n{script}\n\nDecided urgency level: {level}\n"
              f"Known patient name: {state.patient_name or 'unknown'}\n\nPatient message: {message}\n\n"
              f"{i18n.LANG_RULE[state.lang]}")

    def mock():
        ask = "" if state.patient_name else " Could you tell me your name and phone number?"
        return f"I'm sorry you're going through this. {FIXED_MESSAGES[level]}{ask} (I am an AI assistant; a member of staff will follow up.)"

    res = llm.complete("Triage", "triage", prompt, mock=mock, system=SYSTEM)
    reply = res.text
    # Guarantee the critical instruction is present, whatever the LLM wrote
    if level == "life-threatening" and "15" not in reply and "112" not in reply:
        reply = FIXED_MESSAGES[level] + " " + reply
    if level == "urgent" and "01 43 37 51 00" not in reply:
        reply = reply + " " + FIXED_MESSAGES[level]
    return {"reply": reply, "model": res.model, "level": level, "handoff": state.handoff}


FOLLOW_UP = (
    "You are the triage assistant of a dental clinic. The patient is in an emergency that was already triaged "
    "and staff will call them back. Answer their follow-up question in 1 to 3 short sentences using ONLY the "
    "triage script below. If the script does not answer it, say the dentist will advise them when our team calls, "
    "and remind them of the instruction for their level. Never diagnose, never give medication or doses, and "
    "never add first-aid steps that are not in the script."
)


def follow_up(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    script = templates.load("triage_script")
    prompt = (f"Triage script:\n{script}\n\nUrgency level already decided: {state.urgency}\n"
              f"Conversation so far:\n{state.transcript(6)}\n\nPatient's question: {message}\n\n"
              f"{i18n.LANG_RULE[state.lang]}")

    def mock():
        return FIXED_MESSAGES.get(state.urgency, FIXED_MESSAGES["urgent"])

    res = llm.complete("Triage", "triage", prompt, mock=mock, system=FOLLOW_UP, use_cache=False)
    return {"reply": res.text.strip() or mock(), "model": res.model}
