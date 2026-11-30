"""Router agent: decides what the patient wants (info / booking / emergency / other)."""
import json
import re

from dentai.agents import schedule, triage_agent
from dentai.agents.booking_agent import CANCEL_EXACT, find_treatment, is_full_name, parse_pending, wants_to_stop
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter
from dentai.rag import facts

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
# Two kinds of emergency the model sent to Info in our tests. A lost filling, a baby tooth, food stuck in the gap and
# straightening teeth are left out on purpose: the normal routing handles them.
_KEEPS = r"(?:keeps?\s+(?:on\s+)?(?:filling|oozing|leaking)|fills?\s+(?:back\s+)?up\s+again)(?!\s+(?:up\s+)?(?:again\s+)?with\s+food)"
_TAKEN_OUT = r"(?:extraction|socket|pulled|removed|taken\s+out|took\s+out)"
_NEAR = r"\b(?:(?!\b(?:slots?|appointments?)\b)[^.!?]){0,60}\b"
TOOTH_CAME_OUT = (
    r"(?<!baby )(?<!milk )(?:tooth|teeth)\s+(?:that\s+)?(?:(?:just|got|has|have|had|completely)\s+)*"
    r"(?:(?:came|fell|fallen|popped|knocked)|(?<=has )come|(?<=have )come|(?<=just )come)\s+(?:right\s+|straight\s+)?out"
    r"|(?:put|push|stick|pop|place)\s+(?:a|my|the|his|her|their)\s+(?!(?:false|fake|baby|milk)\b)(?:\w+\s+)?(?:tooth|teeth)\s+"
    r"back\s+in(?!\s+(?:line|shape|alignment))"
    r"|(?:reattach|re-attach|replant|reimplant)\s+(?:a|my|the|his|her|their)\s+(?:\w+\s+)?tooth"
    r"|knocked\s+(?:a|my|the|his|her|their)\s+(?!(?:baby|milk)\b)(?:\w+\s+){0,2}(?:tooth|teeth)\s+out"
    r"|dents?(?:\s+de\s+(?!lait)\w+|\s+(?:d[ée]finitives?|permanentes?|adultes?))?\s+(?:qui\s+)?(?:est\s+tomb[ée]e|vient\s+de\s+tomber)"
    r"|remettre\s+(?:ma|une|la|sa)\s+dent(?!\s+de\s+lait)")
SOCKET_BLEEDING = (rf"{_TAKEN_OUT}{_NEAR}{_KEEPS}|{_KEEPS}{_NEAR}{_TAKEN_OUT}"
                   r"|extraction\b[^.!?]{0,60}\bse\s+remplit(?!\s+(?:encore\s+)?de\s+nourriture)")

RED_FLAGS = re.compile(
    r"\b(swollen|swelling|swell|fever|bleed(?:s|ing)?|abscess|pus|knocked[- ]out|broken (?:tooth|teeth|jaw)"
    r"|can'?t breathe|cannot breathe|difficulty (?:breathing|swallowing)|severe pain|unbearable|excruciating"
    r"|trauma|accident|gonfl[ée]e?|saigne|fi[èe]vre|infection|infected|throat|closing up"
    r"|can'?t (?:open|close) my (?:mouth|jaw)|(?:pain|ache)\b[^.!?]*\b(?:so bad|worst|can'?t sleep|haven'?t slept)"
    rf"|{TOOTH_CAME_OUT}|{SOCKET_BLEEDING})\b",
    re.IGNORECASE,
)
BOOKING = re.compile(
    r"\b(?:book|schedule|reserve|reschedule|rendez-vous)\b|\bcancel my\b|\bmove my\b"
    r"|\b(?:need|want|like|get|have)\b[^.?!]*\bappointment\b"
    r"|\b(?:want|like|need)\b[^.?!]*\b(?:check-?up|cleaning|filling|whitening|extraction|consultation|crown)\b"
    r"[^.?!]*\b(?:monday|tuesday|wednesday|thursday|friday|saturday|tomorrow|today|next|\d{1,2}[:h/.]\d{2})",
    re.IGNORECASE)

REF_ACTION = re.compile(r"\b(?:cancel|move|reschedule|change|annuler|d[ée]placer)\b[^.?!]*\bda-\d{4}\b", re.I)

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


# While a booking waits for an answer, "my face hurts since Monday" also looks like "Monday". A symptom comes first,
# and code decides it: in that context a model could call it a booking too.
SYMPTOM = re.compile(
    r"\b(?:hurts?|hurting|pain(?:s|ful)?|ache|aches|aching|toothache|sore|throbb?(?:s|ing)?|numb|killing me"
    r"|can'?t (?:eat|sleep|chew|open)|douleurs?|j'ai (?:(?:tr[èe]s|trop|tellement|si) )?mal(?! (?:compris|entendu|lu|not[ée]|vu))"
    r"|me fait (?:(?:tr[èe]s|trop|tellement|si) )?mal)\b", re.IGNORECASE)
NOT_BODY = re.compile(r"\b(?:website|site|app|page|link|chat|form|button|booking system)(?:'s| is| was| seems)?\s+(?:\w+\s+)?broken\b", re.I)
TOOTHACHE = re.compile(r"\b(?:toothaches?|tooth ache|mal (?:aux|de) dents?|mal [àa] (?:la|une|ma) (?:dent|gencive|m[âa]choire))\b", re.I)
NO_SYMPTOM = re.compile(
    r"\b(?:no|without|not|isn'?t|doesn'?t|don'?t|pas de|sans)\s+(?:(?:any|more|really|have any)\s+)?(?:pain(?:ful)?|hurt|ache|sore|numb|douleurs?)\b"
    r"(?!\s+(?:less|relief|killers?))", re.IGNORECASE)


def red_flag(message: str) -> bool:
    """Always goes to triage, whatever a model says."""
    text = triage_agent.straight(message)
    return bool(RED_FLAGS.search(text) or triage_agent.LEVEL1_MORE.search(text) or triage_agent.LEVEL2_MORE.search(text))


def has_symptom(message: str) -> bool:
    """Any symptom the rules know. Code decides it, without a model."""
    message = NOT_BODY.sub(" ", triage_agent.straight(message))      # "your website is broken"
    text = NO_SYMPTOM.sub(" ", message)      # "no pain, Monday is fine" is a booking answer
    return bool(red_flag(message) or SYMPTOM.search(text) or triage_agent.classify(text) != "non-urgent"
                or (MOUTH.search(text) and PROBLEM.search(text)))


def symptom_during_booking(message: str, state: ConversationState) -> bool:
    return bool(state.booking) and not state.booking_done and has_symptom(message)


def keyword_intent(text: str, state: ConversationState) -> str:
    t = triage_agent.straight(text).lower()
    if red_flag(t):
        return "emergency"
    if BOOKING.search(t) or REF_ACTION.search(t):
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


# Any hint of a symptom, injury, body part, worry or urgency: the model must read the message.
MAYBE_MEDICAL = re.compile(
    r"pain|hurt|ach(?:e|ing)|sore|swe?oll|bl(?:ood|eed)|brok|chip|crack|snap|loose|lost|fell|fall|\bhit\b|punch|injur|"
    r"accident|fever|balloon|numb|puff|lump|bump|ooz|infect|absces|emergenc|urgen|asap|right now|tonight|\bnight|"
    r"\bhelp|worr|scared|wrong|weird|sensitiv|throb|sleep|breath|swallow|chok|faint|dizzy|"
    r"cheek|\bface|jaw|\bgums?\b|throat|tongue|\blips?\b|mouth|\bneck|\beye|my (?:front |back |wisdom )?t(?:ooth|eeth)\b|"
    r"\bmy (?:son|daughter|kid|child|baby|husband|wife|mum|mom|dad)|"
    r"\bmal\b|douleur|cass[ée]|tomb[ée]|saign|gonfl|fi[èe]vre|urgen|joue|visage|m[âa]choire|gencive|bouche|gorge|"
    r"\bma dent|mes dents|mon fils|ma fille|maintenant|cette nuit|inqui|aide", re.IGNORECASE)
PLAIN_INFO = re.compile(
    r"\b(?:how much (?:is|are|does|for)|price|cost|combien (?:co[uû]te|pour)|prix|tarif|opening hours|"
    r"(?:are you|[êe]tes[- ]vous|vous [êe]tes) (?:open|ouverts?)|horaires|where are you|your address|parking|wheelchair|"
    r"pay by card|instal?ments?|carte vitale|ehic|insurance)\b", re.IGNORECASE)
ASKS_TO_BOOK = re.compile(
    r"^\W*(?:hi|hello|hey|bonjour)?[\s,!.]*(?:i want to|i'd like to|i would like to|can i|could i|please|je voudrais|je veux)\s+"
    r"(?:book|schedule|reserve|prendre (?:un )?rendez-vous)\b", re.IGNORECASE)


# Words that cannot describe a symptom, even combined. Left out on purpose: my, it, tooth, put, back, out, off,
# stop, gone, half, came, fix... ("are you open? it won't stop", "how much to put a tooth back in").
SAFE_WORDS = set("""hi hello hey bonjour please thanks thank svp the a an and or is are do does you your i i'd to for of on at by
how much many what when where can could would like want book schedule reserve appointment price prices cost costs
teeth cleaning cleanings check up checkup filling root canal crown whitening extraction consultation aligners x-ray
open opening hours located address parking wheelchair access accessible pay card cash instalments installments
carte vitale ehic insurance cover covers covered clinic today tomorrow next week
monday tuesday wednesday thursday friday saturday sunday
combien coûte coute pour un une le la les de du prix tarif vous êtes etes ouvert ouverts horaires je voudrais veux
prendre rendez-vous détartrage detartrage contrôle controle couronne dévitalisation blanchiment est-ce que
lundi mardi mercredi jeudi vendredi samedi dimanche demain""".split())


LATE = re.compile(
    r"\b\d+\s*(?:min(?:ute)?s?|mn)\s+late\b|\b(?:be|am|i'm|running|arrive|arriving|come|coming)\s+(?:\S+\s+){0,3}late\b"
    r"|\b(?:en|de)\s+retard\b", re.IGNORECASE)


def is_running_late(message: str, state: ConversationState) -> bool:
    """A plain "I'm running late" (no symptom, booking request or emergency): gets the fixed late-policy reply.
    Written by the model, it became "I'll hold your spot", then "we can usually fit you in"; neither is our policy."""
    return bool(LATE.search(message) and not MAYBE_MEDICAL.search(message) and not red_flag(message)
                and not BOOKING.search(message) and state.urgency not in ("urgent", "life-threatening"))


def only_safe_words(text: str) -> bool:
    text = re.sub(r"\bcovers? it\b", "cover", text, flags=re.I)   # the only safe use of "it"
    return all(w in SAFE_WORDS for w in re.findall(r"[a-zà-ÿ0-9]+(?:['’-][a-zà-ÿ0-9]+)*", text.lower().replace("’", "'")))


def sure_intent(message: str, state: ConversationState) -> str | None:
    """The intent when rules alone are safe (Free and Gemini mode), else None (ask the model).

    An allow-list of WORDS, not a block-list of symptoms: our first version blocked about 90 medical hints and
    still sent "are you open? it won't stop" to Info. MAYBE_MEDICAL stays as a second check."""
    text = message.strip()
    if SMALL_TALK.fullmatch(text.lower().strip(" !.?")):
        return "other"
    if MAYBE_MEDICAL.search(text) or len(text.split()) > 16 or state.urgency in ("urgent", "life-threatening"):
        return None
    if state.booking.get("_awaiting") == "patient_name" and not state.booking_done and is_full_name(text):
        return "booking"   # "Lina Haddad", but not "it stings badly"
    if CANCEL_EXACT.fullmatch(text.strip(" .!?")):
        return "booking"   # the booking agent still looks the reference up before cancelling
    if not only_safe_words(text):
        return None
    asks_to_book, plain_info = ASKS_TO_BOOK.search(text), PLAIN_INFO.search(text)
    if asks_to_book and not plain_info:
        return "booking"
    if plain_info and not (asks_to_book or BOOKING.search(text)):
        return "info"
    return None


def router_prompt(message: str, state: ConversationState) -> str:
    return f"Conversation so far:\n{state.transcript(6)}\n\nLast patient message: {message}"


# A question to or about the clinic ("do you...", "is there...", "your...") may need a fact, so it is never streamed.
ASKS_CLINIC = re.compile(
    r"\b(?:do|does|did|are|is|have|has|will|were)\s+(?:you|your|the|there|they|any|we)\b|\byours?\b|\bwe\b|"
    r"\b(?:vous|votre|vos|est-ce|y a-t-il|avez|[êe]tes)\b|language|speak|langue|parl", re.IGNORECASE)
CLINIC_TOPIC = re.compile(
    r"\b(?:pric|cost|fee|pay|insur|cover|reimburs|open|clos|hour|address|phone|e-?mail|appointment|book|cancel|resched|"
    r"dentist|doctor|dr\b|clinic|treat|tooth|teeth|dent|implant|botox|brace|x-?ray|medic|pill|drug|antibio|"
    r"prix|tarif|co[uû]t|rembours|horaire|ouvert|ferm|rendez|rdv|annul|cabinet|docteur|soin)", re.IGNORECASE)


def may_stream(message: str, state: ConversationState) -> bool:
    """Small talk may be shown while it is written only if nothing in the message suggests symptoms, urgency or a
    clinic fact (treatments, prices, hours, numbers): those replies wait until they are complete."""
    return not (MAYBE_MEDICAL.search(message) or red_flag(message) or CLINIC_TOPIC.search(message)
                or ASKS_CLINIC.search(message)
                or find_treatment(message) or re.search(r"\d", message) or state.handoff
                or state.urgency in ("urgent", "life-threatening"))


def route(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    rule = keyword_intent(message, state)
    if rule == "emergency":
        return {"intent": "emergency", "by": "safety rule", "model": "-"}
    if symptom_during_booking(message, state):
        return {"intent": "emergency", "by": "safety rule (symptom during a booking)", "model": "-"}
    if wants_to_stop(message, state):
        return {"intent": "booking", "by": "booking context rule", "model": "-"}
    # A short direct answer to the booking question we just asked ("11", "tomorrow", "Friday"): no LLM needed
    if parse_pending(message, state):
        return {"intent": "booking", "by": "booking context rule", "model": "-"}
    # "My name is ..." right after a booking: a correction of that booking, not small talk
    if state.booking.get("reference") and re.search(r"(?i)\bmy name is\b|\bje m'appelle\b", message):
        return {"intent": "booking", "by": "booking context rule", "model": "-"}

    if facts.find(message, state):
        return {"intent": "info", "by": "exact-fact rule", "model": "-"}
    sure = sure_intent(message, state)
    if sure:
        return {"intent": sure, "by": "clear-case rule", "model": "-"}

    # Exactly the prompt the emergency routing was tested with: do not shorten it. Leaving out the repeated message
    # (about 10 tokens) sent "Do you speak Arabic?" to small talk in 3 of 3 runs, so it could also change how
    # emergencies without warning words are recognised.
    prompt = router_prompt(message, state)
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
    if intent in ("other",) and (TOOTHACHE.search(message) or (MOUTH.search(message) and PROBLEM.search(message))):
        intent = "emergency"
    # (Plain small talk never gets here: sure_intent already returned "other" without a model call.)
    # An unfinished booking + small talk ("hello", "thanks") stays "other": the Chat agent replies and
    # repeats the pending booking question, so the booking is not lost and the patient gets a real answer.
    return {"intent": intent, "by": res.model, "model": res.model, "confidence": confidence}
