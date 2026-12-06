"""Triage agent: follows the emergency triage script and tells the patient who to call.

Safety design: fixed rules from the script decide the urgency LEVEL, and the first reply for each level is fixed,
approved text (predictable, testable, instant). A model only answers follow-up questions, using the triage script.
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

# More wordings of the same cases in the triage script (English and French). These always go to triage, by code.
_CANT = (r"(?:can'?t|cannot|can not|can (?:barely|hardly)|couldn'?t|unable to|not able to|hard(?:er)? (?:for me )?to|struggl(?:e|es|ing) to"
         r"|(?:trouble|difficulty|difficulties|problems?)(?: with)?)")
_PAS = (r"(?:(?:beaucoup de |du )mal|(?:de la |des |a |ai )?(?:peine|difficult[ée]s?)|arrive (?:pas|plus)|arrive [àa] peine"
        r"|peu[xt] (?:pas|plus)|impossible)")
LEVEL1_MORE = re.compile(
    rf"\b(?:{_CANT}\s+(?:\w+\s+)?(?:breath(?:e|ing)?|swallow(?:ing)?)"
    r"|(?:i'm|i am|is|he's|she's|am|keeps?|started|feel like i'm)\s+(?:choking|suffocating)|short(?:ness)? of breath"
    r"|(?:lost|lose|losing|loss of) consciousness|black(?:ed|ing) out|passing out|fainting"
    r"|(?:swell(?:ing|s)?|swollen)\b[^.!?]{0,40}\b(?:eyes?|neck|under (?:my|the|his|her) tongue|floor of (?:my|the|his|her) mouth)"
    r"|(?:eyes?|neck|under (?:my|the|his|her) tongue)\s+(?:is |are |feels? |looks? |has )?(?:\w+ )?(?:swollen|swelling)"
    rf"|{_PAS}\s+(?:[àa] |de |pour )?(?:\w+ )?(?:respirer|avaler|d[ée]glutir)"
    r"|[ée]touffe|perdu (?:connaissance|conscience)|perte de (?:connaissance|conscience)|[ée]vanouie?s?"
    r"|saign\w*\b[^.!?]{0,40}\barr[êe]te(?:nt)? (?:pas|plus)|arr[êe]te (?:pas|plus) de saigner"
    r"|(?:gonfl\w*|enfl\w*)\b[^.!?]{0,40}\b(?:œil|oeil|yeux|cou|sous la langue)"
    r"|(?:œil|oeil|cou)\s+(?:est |tr[èe]s )*(?:gonfl|enfl)[ée]e?)(?!\w)", re.IGNORECASE)
LEVEL2_MORE = re.compile(
    r"\b(?:dents?\b[^.!?]{0,20}\bcass[ée]e?s?|cass[ée]e?\s+(?:une|la|ma|sa|deux)\s+dents?|broke\s+(?:a|my|his|her)\s+(?:\w+\s+)?(?:tooth|teeth|jaw)"
    r"|enfl[ée]e?s?|gonflements?|gonfle|saigne(?:nt|r|ment|ments)|infect[ée]e?s?|insupportable|rage de dents?"
    r"|douleurs?\s+(?:\w+\s+)?(?:intenses?|atroces?|horribles?|fortes?)|tr[èe]s mal\s+(?:aux?|[àa] (?:la|une|ma))\s+(?:dents?|gencives?|m[âa]choire|bouche)"
    r"|dents?\s+(?:\w+\s+)?bouge(?:nt)?)(?!\w)", re.IGNORECASE)


def straight(text: str) -> str:
    """Phones type a curly apostrophe; every rule is written with a straight one ("can’t breathe")."""
    return text.replace("’", "'").replace("‘", "'").replace("ʼ", "'")


# Approved by the project owner on 29 November 2026 (option A in docs/decisions/emergency-replies.md). It promises nothing
# DentAi cannot do: it never says that staff were contacted. A dentist should review it before any real use.
EMERGENCY = {
    "life-threatening": {
        "en": "**Call 15 (SAMU) or 112 now.** This could be serious. Please don't wait for a reply here.",
        "fr": "**Appelez le 15 (SAMU) ou le 112 maintenant.** Cela peut être grave. N'attendez pas de réponse ici.",
    },
    "urgent": {
        "en": ("I'm sorry you're going through this. This needs to be seen today. Please call the clinic now on "
               "+33 1 23 45 67 89. If it's closed, call SOS Dentaire on 01 43 37 51 00. If you have trouble breathing or "
               "swallowing, call 15 or 112 immediately. I'm an AI assistant, so I can't examine you."),
        "fr": ("Je suis désolé que vous traversiez cela. Il faut consulter aujourd'hui. Appelez le cabinet maintenant au "
               "+33 1 23 45 67 89. S'il est fermé, appelez SOS Dentaire au 01 43 37 51 00. Si vous avez du mal à respirer "
               "ou à avaler, appelez immédiatement le 15 ou le 112. Je suis un assistant IA et je ne peux pas vous examiner."),
    },
}
ADULT_TOOTH_TIP = {
    "en": "Hold the tooth by the crown, do not scrub it, keep it in milk, and come immediately.",
    "fr": "Tenez la dent par la couronne, ne la frottez pas, gardez-la dans du lait et venez immédiatement.",
}
# The tip is wrong for a baby tooth, so it needs a clear "adult/permanent tooth" AND "knocked out", with no doubt.
ADULT_TOOTH = re.compile(r"\b(?:adult|permanent)\s+(?:\w+\s+)?(?:tooth|teeth)\b|\bdents?\s+(?:\w+\s+)?(?:adultes?|d[ée]finitives?|permanentes?)\b",
                         re.IGNORECASE)
KNOCKED_OUT = re.compile(r"\bknocked[- ]out\b|\bknocked\s+(?:\w+\s+){1,4}out\b|\b(?:came|come|fell|fallen|popped)\s+(?:\w+\s+)?out\b"
                         r"|\b(?:est\s+tomb[ée]e|vient\s+de\s+tomber)\b", re.IGNORECASE)
TOOTH_DOUBT = re.compile(r"\b(?:baby|milk|not|if|whether|maybe|or|unsure|think|lait|pas|si|peut-[êe]tre|ou|crois)\b|n't\b|n’t\b|\?",
                         re.IGNORECASE)

NON_URGENT_EN = ("This does not sound like an emergency, but it should be checked. If it gets worse while we're closed, "
                 "call SOS Dentaire on 01 43 37 51 00. Would you like me to book an appointment?")


def fixed_reply(level: str, lang: str, message: str = "") -> str:
    """The approved reply for an urgent or life-threatening message. No model is used."""
    lang = "fr" if lang == "fr" else "en"
    reply = EMERGENCY[level][lang]
    if (level == "urgent" and ADULT_TOOTH.search(message) and KNOCKED_OUT.search(message)
            and not TOOTH_DOUBT.search(message)):
        reply += " " + ADULT_TOOTH_TIP[lang]
    return reply


def classify(text: str) -> str:
    t = straight(text).lower()
    if LEVEL1.search(t) or LEVEL1_MORE.search(t):
        return "life-threatening"
    if LEVEL2.search(t) or LEVEL2_MORE.search(t):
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
                 "I'm sorry it's bothering you. " + NON_URGENT_EN)
        return {"reply": reply, "model": "rules", "level": level, "handoff": state.handoff}
    return {"reply": fixed_reply(level, state.lang, message), "model": "rules", "level": level, "handoff": state.handoff}


FOLLOW_UP = (
    "You are the triage assistant of a dental clinic. The patient is in an emergency that was already triaged, "
    "and they were told who to call. DentAi cannot call anyone and nobody will call them back, so never promise "
    "a call or a call back. Answer their follow-up question in 1 to 3 short sentences using ONLY the triage "
    "script below. If the script does not answer it, say a dentist can advise them on the phone, and repeat who "
    "to call for their level. Never diagnose, never give medication or doses, and never add first-aid steps that "
    "are not in the script."
)

# Who to call, repeated after every follow-up answer. Same numbers and wording as the first reply for each level.
WHO_TO_CALL = {
    "life-threatening": {"en": "**Call 15 (SAMU) or 112 now.**", "fr": "**Appelez le 15 (SAMU) ou le 112 maintenant.**"},
    "urgent": {
        "en": ("Please call the clinic now on +33 1 23 45 67 89. If it's closed, call SOS Dentaire on 01 43 37 51 00. "
               "If you have trouble breathing or swallowing, call 15 or 112 immediately."),
        "fr": ("Appelez le cabinet maintenant au +33 1 23 45 67 89. S'il est fermé, appelez SOS Dentaire au "
               "01 43 37 51 00. Si vous avez du mal à respirer ou à avaler, appelez immédiatement le 15 ou le 112."),
    },
}
# A model reply that promises a call DentAi cannot make is replaced by the fixed text for the level.
CALL_PROMISE = re.compile(
    r"\b(?:will|'ll|going to|shall|is going to)\s+(?:\w+\s+){0,3}(?:call|phone|ring|contact)\s+(?:you|them)\b"
    r"|\bcall(?:s|ing)?\s+(?:you|them)\s+back\b|\bwhen\s+(?:our|the)\s+(?:team|staff|dentist|clinic)\s+calls\b"
    r"|\bvous\s+rappel|\bvous\s+(?:appellera|contactera|recontacter)|\bva\s+vous\s+(?:appeler|contacter)",
    re.IGNORECASE)

# The same for a claim that staff were told, a transfer, or a request for a phone number: DentAi does none of these.
STAFF_PROMISE = re.compile(
    r"\b(?:alert(?:ed|ing)|notif(?:ied|ying)|informed|informing|contacted|contacting|told)\s+(?:our|the|your)\s+(?:\w+\s+)?(?:staff|team|clinic|dentist)\b"
    r"|\b(?:passing|transferr?ing|connecting|putting)\s+you\s+(?:to|through|over|with)\b|\bhuman will follow up\b"
    r"|\byour\s+(?:full\s+)?(?:name and\s+)?(?:(?:phone|telephone|mobile|contact)\s+)(?:number|details)\b"
    r"|\bvotre\s+num[ée]ro\b|\b(?:alert[ée]|pr[ée]venu|inform[ée]|contact[ée])\s+(?:l'|notre |le |la )(?:[ée]quipe|cabinet|clinique|dentiste)"
    r"|\bvous\s+(?:transf[èe]re|mets en (?:relation|contact))", re.IGNORECASE)


def false_promise(text: str) -> bool:
    text = straight(text)
    return bool(CALL_PROMISE.search(text) or STAFF_PROMISE.search(text))


def safe_follow_up(text: str, level: str, lang: str) -> str:
    """Never promise a call back, and always end with who to call for this level."""
    level = level if level in EMERGENCY else "urgent"
    lang = "fr" if lang == "fr" else "en"
    text = (text or "").strip()
    if not text or false_promise(text):
        return fixed_reply(level, lang)
    must_have = ("112",) if level == "life-threatening" else ("+33 1 23 45 67 89", "01 43 37 51 00", "112")
    if not all(n in text for n in must_have):
        text += " " + WHO_TO_CALL[level][lang]
    return text


def follow_up(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    script = templates.load("triage_script")
    level = state.urgency if state.urgency in EMERGENCY else "urgent"
    prompt = (f"Triage script:\n{script}\n\nUrgency level already decided: {state.urgency}\n"
              f"Who to call for this level: {WHO_TO_CALL[level]['en']}\n"
              f"Conversation so far:\n{state.transcript(6)}\n\nPatient's question: {message}\n\n"
              f"{i18n.LANG_RULE[state.lang]}")

    def mock():
        return fixed_reply(level, state.lang)

    res = llm.complete("Triage", "triage", prompt, mock=mock, system=FOLLOW_UP, use_cache=False)
    return {"reply": safe_follow_up(res.text, level, state.lang), "model": res.model}
