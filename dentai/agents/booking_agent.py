"""Booking agent: collects name, treatment, date and time, checks the calendar, books, and confirms.

Flow:  LLM extracts fields  ->  code validates (opening hours, lunch, Sundays)
       ->  tool: check_availability / book_slot / cancel_booking  ->  confirmation template.
The LLM never touches the calendar itself (see dentai/tools/calendar.py).
The calendar is a local SQLite file; a clinic's own scheduling software would plug in here.
"""
import json
import re

from dentai import i18n, templates
from dentai.agents import schedule
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter
from dentai.rag.retriever import retrieve
from dentai.tools import calendar

REQUIRED = ["patient_name", "treatment", "date", "time"]
QUESTIONS = {  # English versions; question() gives the conversation's language
    "patient_name": i18n.t("ask_name"),
    "treatment": i18n.t("ask_treatment"),
    "date": i18n.t("ask_date"),
    "time": i18n.t("ask_time"),
}
QKEY = {"patient_name": "ask_name", "treatment": "ask_treatment", "date": "ask_date", "time": "ask_time"}


def question(field: str, lang: str = "en") -> str:
    return i18n.t(QKEY[field], lang)
TREATMENTS = ["check-up", "cleaning", "filling", "root canal", "extraction", "whitening", "crown", "aligners", "consultation"]
TREATMENT_WORDS = {  # words a patient may use -> our treatment name (checked in this order)
    "root canal": "root canal", "dévitalisation": "root canal", "devitalisation": "root canal",
    "check": "check-up", "contrôle": "check-up", "controle": "check-up", "visite": "check-up",
    "clean": "cleaning", "détartrage": "cleaning", "detartrage": "cleaning", "scale": "cleaning",
    "fill": "filling", "carie": "filling", "plombage": "filling", "cavity": "filling",
    "extract": "extraction", "pull": "extraction", "arracher": "extraction", "wisdom": "extraction",
    "whiten": "whitening", "blanchi": "whitening", "crown": "crown", "couronne": "crown",
    "aligner": "aligners", "brace": "aligners", "appareil": "aligners", "consult": "consultation",
}


PART_OF_DAY = re.compile(r"\b(morning|afternoon|evening|matin|apr[eè]s-midi|apres-midi|soir)\b", re.I)
PART_EN = {"morning": "morning", "matin": "morning", "afternoon": "afternoon", "après-midi": "afternoon",
           "evening": "evening", "soir": "evening"}


def recent_treatment(state: ConversationState, message: str, turns: int = 3) -> str | None:
    """The treatment the patient named in one of their last few messages (not this one), most recent first."""
    said = [t.text for t in state.history if t.role == "patient"]
    if said and said[-1] == message:
        said = said[:-1]
    return next((tr for tr in map(find_treatment, reversed(said[-turns:])) if tr), None)


def find_treatment(text: str) -> str | None:
    t = text.lower()
    return next((v for k, v in TREATMENT_WORDS.items() if k in t), None)
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "tomorrow", "today"]

SYSTEM = (
    "Extract appointment details from the patient's message. "
    'Return ONLY JSON with keys "patient_name", "treatment", "date", "time", "phone". '
    "Use null for anything not mentioned. Keep dates as the patient said them (e.g. 'next Thursday'). "
    "Use the receptionist's last question to interpret short answers: a bare number like '11' or '11h' "
    "answering a time question is the time '11:00'; a bare day like 'Friday' answering a date question is the date."
)
DATE_CHOICES = 7


def _mock_extract(msg: str) -> str:
    t = msg.lower()
    out = {"patient_name": None, "treatment": None, "date": None, "time": None, "phone": None}
    m = re.search(r"(?i:my name is|i am|i'm|this is|name:)\s+([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)", msg)
    if m:
        out["patient_name"] = m.group(1)
    out["treatment"] = find_treatment(msg)
    d = re.search(r"((?:next\s)?(?:" + "|".join(DAYS) + r")|\d{1,2}[/.]\d{1,2}(?:[/.]\d{2,4})?)", t)
    if d:
        out["date"] = d.group(1)
    tm = re.search(r"\b(\d{1,2}(?::\d{2})?\s?(?:am|pm|h)|\d{1,2}:\d{2})\b", t)
    if tm:
        out["time"] = tm.group(1)
    elif "morning" in t:
        out["time"] = "morning"
    elif "afternoon" in t:
        out["time"] = "afternoon"
    ph = re.search(r"(\+?\d[\d\s]{8,})", msg)
    if ph:
        out["phone"] = ph.group(1).strip()
    return json.dumps(out)


def _price_for(treatment: str) -> str:
    for h in retrieve(f"price of {treatment}", k=2):
        for line in h["text"].splitlines():
            if treatment.split()[0].lower() in line.lower() and "€" in line:
                return line.split("|")[2].strip() if line.count("|") >= 3 else line.strip()
    return "see price list"


REF = re.compile(r"\bDA-\d{4}\b", re.IGNORECASE)


LISTED = 4      # up to this many times are written out; with more, the reply gives the number and the buttons show them
PERIODS = {"morning": ("00:00", "12:00"), "afternoon": ("12:00", "17:00"), "evening": ("17:00", "24:00")}
PERIOD_FR = {"morning": "matin", "afternoon": "après-midi", "evening": "soir"}


def _free_times(d, pref: str = "") -> list[str]:
    """Every free time on day d, or only in one part of the day. The reply AND the buttons both use this list:
    they used to be separate, so the text named 4 times while 11 were offered."""
    start, end = PERIODS.get(pref, ("00:00", "24:00"))
    return [s for s in calendar.check_availability(d, limit=100) if start <= s < end]


def _offer_times(intro: list[str], d, state: ConversationState, model: str, around=None) -> dict:
    """Ask for a time on day d. `around` = the time the patient wanted but cannot have."""
    lang, b = state.lang, state.booking
    intro, day = list(intro), i18n.day(d, lang)
    if around:
        b.pop("_pref", None)            # they named an exact time, so show the whole day
    if not _free_times(d):              # nothing that day: ask for another day, with the day buttons
        for k in ("date", "_date_iso"):
            b.pop(k, None)
        opts = "; ".join(f"{i18n.day(x, lang)} : {i18n.join(sl, lang)}" for x, sl in calendar.next_free_days(d))
        return _ask(" ".join(intro + [i18n.t("day_full", lang, day=day, opts=opts)]), state, model, "date")
    pref = b.get("_pref", "")
    period = PERIOD_FR.get(pref, pref) if lang == "fr" else pref
    if pref and not _free_times(d, pref):
        intro.append(i18n.t("none_in_period", lang, pref=period, day=day))
        b.pop("_pref")
        pref = ""
    times = _free_times(d, pref)
    if len(times) <= LISTED:
        text = i18n.t("free_times_pref" if pref else "free_times", lang, pref=period, day=day, slots=i18n.join(times, lang))
    elif around:
        text = i18n.t("closest_times", lang, day=day, slots=", ".join(calendar.check_availability(d, around, 3)))
    else:
        text = i18n.t("many_times_pref" if pref else "many_times", lang, pref=period, day=day, n=len(times))
    return _ask(" ".join(intro + [text]), state, model, "time")


# "don't cancel DA-1234", "I do not want to cancel", "n'annulez pas", "ne pas annuler"
NOT_CANCEL = re.compile(r"\b(?:don'?t|do not|did ?n[o']t|didn'?t|never|not)\b[^.?!]{0,30}\bcancel"
                        r"|\bn['e]\s*annul\w*\s+(?:surtout\s+)?pas\b|\bpas\s+(?:l['e]\s*)?annul", re.I)
# The only cancellations handled without any model call: the whole message is a cancel request with a reference.
CANCEL_EXACT = re.compile(
    r"(?:(?:hi|hello|bonjour)[\s,!]+)?(?:(?:please|can you|could you|i want to|i'd like to|i would like to|i need to|"
    r"je veux|je voudrais|pouvez-vous)\s+)*(?:cancel|annuler|annulez)\s+(?:(?:my|the|mon|ma|le|la)\s+)?"
    r"(?:(?:appointment|booking|rendez-vous|rdv|r[ée]servation)\s+)?DA-\d{4}"
    r"(?:[\s,]+(?:please|thanks|thank you|svp|merci|s'il vous pla[iî]t))?", re.I)
MOVE = re.compile(r"\b(?:move|reschedule|change|postpone|bring forward|d[ée]placer|changer|reporter|d[ée]caler)\b", re.I)
CANCEL = re.compile(r"\b(?:cancel|annuler|annulation)\b", re.I)


def _cancel(message: str, state: ConversationState, model: str) -> dict:
    """Cancel or move a booking. The reference can come in any earlier message: we remember it."""
    lang, b = state.lang, state.booking
    m = REF.search(message)
    if m:
        b["_ref"] = m.group(0).upper()
    if NOT_CANCEL.search(message):
        for k in ("_mode", "_ref", "_cancelling"):
            b.pop(k, None)
        return {"reply": i18n.t("not_cancelled", lang), "model": model, "done": False}
    if MOVE.search(message):
        b["_mode"] = "move"
    elif CANCEL.search(message):
        b["_mode"] = "cancel"
    mode = b.get("_mode")
    if not mode:  # a reference alone is not a request to cancel: "what time is DA-1234?" used to delete the booking
        b["_cancelling"] = "yes"
        return {"reply": i18n.t("which_action", lang, ref=b.get("_ref", "")), "model": model, "done": False}
    if not b.get("_ref"):
        b["_cancelling"] = "yes"
        return {"reply": i18n.t("ask_ref_move" if mode == "move" else "ask_ref_cancel", lang), "model": model, "done": False}
    ref = b["_ref"]
    info = calendar.find_booking(ref) if mode == "move" else calendar.cancel_booking(ref)
    b.pop("_cancelling", None)
    if not info:
        state.events.append(f"{mode} requested, reference {ref} not found")
        b.pop("_ref", None)
        b["_cancelling"] = "yes"
        return {"reply": i18n.t("ref_not_found", lang, ref=ref), "model": model, "done": False}
    when = dict(treatment=i18n.treatment(info["treatment"], lang), date=i18n.day(schedule.date.fromisoformat(info["date"]), lang),
                time=info["time"], ref=ref)
    if mode == "move":
        # Start a new booking with what we already know; ask for the new day (with day buttons)
        for k in ("_mode", "_ref", "date", "time", "_date_iso", "_pref"):
            b.pop(k, None)
        b.update(treatment=info["treatment"], _started="yes", _replaces=ref)  # old one cancelled after rebooking
        if info.get("patient"):
            b["patient_name"] = info["patient"]
        out = _ask(i18n.t("moving", lang, **when) + " " + question("date", lang), state, model)
        return out
    state.booking_done = True
    b.pop("_mode", None)
    state.events.append(f"cancelled booking {ref}")
    return {"reply": i18n.t("cancelled", lang, **when), "model": model, "done": True}


NOT_NAMES = set("""ok okay yes yeah no nope sure fine great thanks thank please hi hello hey then next this that
actually instead maybe morning afternoon evening today tomorrow week book booking appointment cleaning filling
monday tuesday wednesday thursday friday saturday sunday lundi mardi mercredi jeudi vendredi samedi dimanche
oui non merci bonjour salut demain après-demain apres-demain matin soir rendez-vous plutôt d'accord
never mind nevermind stop forget cancel tant pis laisse laissez tomber annuler after before day noon midi in dans""".split())
# The whole message says to stop: nothing is booked, cancelled or moved.
STOP_ALL = re.compile(r"(?:(?:ok|no|actually|sorry|non|en fait)[\s,]+)*(?:never ?mind|forget (?:it|about it)|stop|cancel(?: it| that| this)?"
                      r"|don'?t bother|leave it|tant pis|laissez? tomber|oubliez?(?: [cç]a)?|annulez?(?: [cç]a| tout)?)"
                      r"(?:[\s,]+(?:please|thanks|thank you|merci|svp))?", re.I)
# "not 10", "after 3": not a choice of that time, so it is never booked
NOT_A_CHOICE = re.compile(r"\b(?:not|except|before|after|pas|sauf|avant|apr[èe]s)\s+(?:at |by |[àa] )?(?=\d{1,2}\s*(?:$|[:.hap,?!]|heures?\b|o'clock))", re.I)


SPOKEN_TIME = re.compile(r"\b(?:half past|quarter (?:to|past))\s+\d{1,2}(?:\s*[ap]m)?\b|\b\d{1,2}\s*heures?\s+(?:\d{2}|et demie|et quart)\b", re.I)
UNSURE = re.compile(r"\b(?:not|instead|rather|or|but|except|pas|ou|mais|sauf|plut[ôo]t)\b|n't\b", re.I)


def _looks_like_name(text: str) -> str | None:
    t = re.sub(r"(?i)^\s*(?:my name is|i am|i'm|it's|this is|name:?|je m'appelle|je suis|c'est)\s+", "", text).strip(" .!,")
    words = t.split()
    if not (1 <= len(words) <= 4) or not all(re.fullmatch(r"[A-Za-zÀ-ÿ'-]+", w) for w in words):
        return None
    if any(w.lower() in NOT_NAMES for w in words) or find_treatment(t):
        return None  # "ok Monday then" is not a name (it was booked as "Ok Monday Then" in our test)
    return " ".join(w[:1].upper() + w[1:] for w in words)


TIME_WORDS = re.compile(r"\d|\b(?:morning|afternoon|evening|noon|matin|apr[eè]s-midi|soir|midi)\b", re.I)


def _grounded(found: dict, message: str) -> dict:
    """Keep only what the patient actually said in THIS message. A 7B extractor copied '10:00' from the
    list of free times in our own question and booked a slot the patient never chose."""
    out = dict(found)
    if out.get("time") and not TIME_WORDS.search(message):
        out["time"] = None
    if out.get("date") and schedule.parse_date(message) is None:
        out["date"] = None
    if out.get("patient_name"):
        low = message.lower()
        if not all(w.lower() in low for w in str(out["patient_name"]).split()):
            out["patient_name"] = None
    if out.get("treatment") and not find_treatment(message):
        out["treatment"] = None
    return out


def parse_pending(message: str, state: ConversationState) -> tuple[str, str] | None:
    """If the message is a short, direct answer to the question we asked, return (field, value).

    This is plain code, not the LLM: "11", "11h", "at 3", "tomorrow" or "Friday" must never be lost
    because the extractor returned null for a one-word message.
    """
    field = state.booking.get("_awaiting")
    t = message.strip()
    if not field or state.booking_done or len(t.split()) > 5 or "?" in t:
        return None
    if field == "time" and re.search(r"\d|\b(?:noon|midi)\b", t, re.I) and not NOT_A_CHOICE.search(t) \
            and not re.search(r"apr[èe]s-midi", t, re.I) and schedule.parse_time(t):
        return "time", t
    m = re.search(r"(?i)\b(morning|afternoon|evening|matin|après-midi|apres-midi|soir)\b", t)
    if field == "time" and m:
        return "time", m.group(0).lower()
    if field == "date" and schedule.parse_date(t):
        return "date", t
    if field == "treatment":
        tr = find_treatment(t)
        if tr:
            return "treatment", tr
    return None


def is_full_name(text: str) -> bool:
    """'Lina Haddad', but not 'it stings badly': two or more capitalised words that can be a name."""
    words = text.split()
    return len(words) >= 2 and all(w[:1].isupper() for w in words) and _looks_like_name(text) is not None


_DAY = "(?:" + "|".join(schedule.DAYS + schedule.DAYS_FR) + ")"
EXACT_DATE = re.compile(rf"(?:on |le )?(?:(?:next )?{_DAY}(?: prochain)?|today|tomorrow|demain|aujourd'hui"
                        rf"|(?:{_DAY} )?\d{{1,2}} [a-zéû]{{3,9}}|\d{{1,2}}/\d{{1,2}}(?:/\d{{2,4}})?)", re.I)
EXACT_TIME = re.compile(r"(?:at |à )?\d{1,2}(?:(?::|h)\d{2}|h)?\s?(?:am|pm)?", re.I)


def direct_fields(message: str, state: ConversationState) -> dict | None:
    """Booking fields when code can read the WHOLE message on its own; None = let the model extract them.

    Used for clicked day/time buttons, a bare day or time, a full name, and requests made only of safe words
    ("I'd like to book a cleaning"). The values still go through the same checks (opening hours, lunch, calendar).
    Before this, every click cost a 3-4 s model call whose result was thrown away."""
    from dentai.agents.router_agent import ASKS_TO_BOOK, MAYBE_MEDICAL, only_safe_words
    text, awaiting = message.strip(), state.booking.get("_awaiting")
    if state.booking_done or MAYBE_MEDICAL.search(text):
        return None
    if awaiting in ("date", "time"):
        offered = choices_for(state) or {"field": "", "options": []}
        if offered["field"] == awaiting and text in {o["value"] for o in offered["options"]}:
            return {awaiting: text}
        if awaiting == "date" and EXACT_DATE.fullmatch(text) and schedule.parse_date(text):
            return {"date": text}
        if awaiting == "time" and EXACT_TIME.fullmatch(text) and schedule.parse_time(text):
            return {"time": text}
    if awaiting == "patient_name" and is_full_name(text):
        return {"patient_name": _looks_like_name(text)}
    if ASKS_TO_BOOK.search(text) and only_safe_words(text):
        low = text.lower()
        treatments = {v for k, v in TREATMENT_WORDS.items() if k in low}
        days = re.findall(rf"\b(?:{_DAY}|today|tomorrow|demain)\b", low)
        if len(treatments) <= 1 and len(days) <= 1 and not re.search(r"\b(?:or|ou|and|et)\b", low):
            return {"treatment": next(iter(treatments), None), "date": text if days else None}
    return None


def choices_for(state: ConversationState) -> dict | None:
    """Clickable options for the field we are waiting for (dates or free times); the UI/API render them."""
    b = state.booking
    field = b.get("_awaiting")
    if state.booking_done or field not in ("date", "time"):
        return None
    if field == "date":
        out, d = [], schedule.date.today()
        for _ in range(calendar.DAYS_AHEAD):
            d += schedule.timedelta(days=1)
            if calendar.check_availability(d, limit=1):
                label = (f"{i18n.DAY_FR[d.weekday()][:3]}. {d.day} {i18n.MONTH_FR[d.month - 1][:4]}."
                         if state.lang == "fr" else d.strftime("%a %d %b"))
                out.append({"label": label, "value": i18n.day(d, state.lang)})
            if len(out) == DATE_CHOICES:
                break
        return {"field": "date", "options": out} if out else None
    d = schedule.date.fromisoformat(b["_date_iso"]) if b.get("_date_iso") else None
    if not d:
        return None
    slots = _free_times(d, b.get("_pref", ""))
    return {"field": "time", "label": i18n.day(d, state.lang),
            "options": [{"label": s, "value": s} for s in slots]} if slots else None


def _ask(reply: str, state: ConversationState, model: str, field: str | None = None) -> dict:
    """Every 'not done yet' answer goes through here, so we always know which field we are waiting for.
    `field` = what the reply actually asks for (e.g. a new day after "we're closed on Sundays"); a mismatch
    made "ok Monday then" be read as the patient's name."""
    b = state.booking
    missing = [k for k in REQUIRED if not b.get(k)]
    b["_awaiting"] = field or (missing[0] if missing else "")
    return {"reply": reply, "model": model, "done": False, "choices": choices_for(state)}


def _after_booking(message: str, state: ConversationState) -> dict | None:
    """The appointment is already booked and the patient writes again: a name correction updates it,
    a new day/time moves it, anything else starts a fresh booking. Before this, "My name is Eva Klein"
    after the confirmation got "Sorry, 09:30 is already taken"."""
    b, lang = state.booking, state.lang
    ref = b.get("reference")
    if not state.booking_done:
        return None
    name = _looks_like_name(message) if re.search(r"(?i)my name|je m'appelle|name is|c'est", message) else None
    if ref and name:
        calendar.update_patient(ref, name)
        b["patient_name"] = state.patient_name = name
        return {"reply": i18n.t("name_updated", lang, name=name.split()[0], ref=ref), "model": "rules", "done": True}
    keep = {k: b[k] for k in ("patient_name", "phone") if b.get(k)}
    if ref and not find_treatment(message) and (schedule.parse_date(message) or TIME_WORDS.search(message)):
        # same appointment, new day or time: move it (the old slot is freed only once the new one is booked)
        keep.update(treatment=b["treatment"], date=b.get("date_obj", ""), _date_iso=b.get("date_obj", ""), _replaces=ref)
    state.booking.clear()
    state.booking.update(keep)
    state.booking_done = False
    return None


def wants_to_stop(message: str, state: ConversationState) -> bool:
    """"Never mind" during a booking or a cancellation. The router uses it too: a 7B model called it small talk."""
    b = state.booking
    return bool(not state.booking_done and (b.get("_cancelling") or b.get("_started"))
                and STOP_ALL.fullmatch(message.strip(" .!"))
                and not (b.get("_cancelling") and CANCEL.search(message)))      # "cancel it" then means the booking


def handle(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    known = state.booking.get("reference") if state.booking_done else None
    done = _after_booking(message, state)
    if done:
        return done
    lang, b = state.lang, state.booking
    if known and MOVE.search(message) and not REF.search(message) and not CANCEL.search(message) and calendar.find_booking(known):
        b["_ref"] = known      # just booked here: do not ask for a reference we gave them
    if wants_to_stop(message, state):
        keep = {k: b[k] for k in ("patient_name", "phone") if b.get(k)}
        b.clear()
        b.update(keep)
        return {"reply": i18n.t("stopped", lang), "model": "rules", "done": False}
    if (CANCEL.search(message) or b.get("_cancelling") or (MOVE.search(message) and "appointment" in message.lower())
            or (MOVE.search(message) and re.search(r"rendez|rdv", message, re.I)) or (REF.search(message) and not b.get("_replaces"))):
        return _cancel(message, state, "rules")

    direct = direct_fields(message, state)
    if direct is not None:
        found, model = direct, "rules"
    else:
        asked = next((t.text for t in reversed(state.history) if t.role == "assistant"), "")
        prompt = f"Receptionist's last question: {asked[:300]}\nPatient's answer: {message}" if asked else message
        res = llm.complete("Booking", "booking", prompt, mock=lambda: _mock_extract(message),
                           system=SYSTEM, json_mode=True, use_cache=False)
        model = res.model
        try:
            found = json.loads(res.text)
        except json.JSONDecodeError:
            found = json.loads(_mock_extract(message))
        found = _grounded(found if isinstance(found, dict) else json.loads(_mock_extract(message)), message)
    if NOT_A_CHOICE.search(message):
        found["time"] = None
    before = {k: b.get(k) for k in REQUIRED}
    for k, v in found.items():
        if v and k in REQUIRED + ["phone"]:
            b[k] = str(v)
    # "Book me one" right after asking about a cleaning: the treatment is the one they were just talking about
    carried = None
    if not b.get("treatment") and not find_treatment(message):
        carried = recent_treatment(state, message)
        if carried:
            b["treatment"] = carried
    # "Thursday afternoon": keep the part of the day even if the extractor dropped it
    if not b.get("time") and not b.get("_pref"):
        part = PART_OF_DAY.search(message)
        if part:
            b["_pref"] = PART_EN[part.group(1).lower().replace("apres", "après")]
    # The LLM may say "teeth cleaning" or "détartrage": normalise to our treatment names
    if b.get("treatment"):
        b["treatment"] = find_treatment(b["treatment"]) or find_treatment(message) or b["treatment"]
    # Short direct answer to our last question: fill it even if the LLM returned null
    pending = parse_pending(message, state)
    if pending:
        # Code beats the LLM for short direct answers and clicked buttons: a small model read
        # "Wednesday 2 December" as "2023-12-02" (a past date) in 4 of 4 runs.
        b[pending[0]] = pending[1]
    if found.get("date") and schedule.parse_date(message) and not schedule.parse_date(str(found["date"])):
        b["date"] = message
    llm_date = schedule.parse_date(str(found.get("date") or ""))
    if llm_date and llm_date < schedule.date.today() and schedule.parse_date(message):
        b["date"] = message  # LLM picked a past year; our own reading of the message wins
    if model != "rules" and not UNSURE.search(message):      # one clear date or spoken time: code reads it
        if schedule.exact_date(message):
            b["date"] = schedule.exact_date(message).isoformat()
        spoken = SPOKEN_TIME.search(message)
        if spoken:
            b["time"] = spoken.group(0)
    if b.get("_awaiting") == "patient_name":
        name = _looks_like_name(message)
        if name and len(name) >= len(b.get("patient_name") or ""):  # "Marc Dubois" beats the LLM's "Marc"
            b["patient_name"] = name
    if b.get("phone"):
        state.phone = b["phone"]
    if b.get("patient_name"):
        state.patient_name = b["patient_name"]
    b.setdefault("_started", "yes")

    # A receptionist acknowledges what you just told them before asking the next thing
    ack = []
    if b.get("patient_name") and not before["patient_name"]:
        ack.append(i18n.t("thanks_name", lang, name=b["patient_name"].split()[0]))
    if carried:
        ack.append(i18n.t("noted_treatment", lang, treatment=i18n.treatment(carried, lang)))
    if before["treatment"] and b.get("treatment") and b["treatment"] != before["treatment"]:
        ack.append(i18n.t("noted_treatment", lang, treatment=i18n.treatment(b["treatment"], lang)))

    # 1. Date: words -> real date, closed days rejected
    d = None
    if b.get("date"):
        d = schedule.parse_date(b["date"])
        if d is None or d < schedule.date.today():
            b.pop("date")
            key = "past_date" if d else "bad_date"
            return _ask(" ".join(ack + [i18n.t(key, lang)]), state, model, "date")
        closed = schedule.check_slot(d, None, lang)
        if closed:
            b.pop("date")
            return _ask(" ".join(ack + [closed]), state, model, "date")
        b["_date_iso"] = d.isoformat()

    # 2. Time: "morning"/"afternoon" are preferences, not times
    raw_time = (b.get("time") or "").strip().lower()
    for word, en in (("morning", "morning"), ("matin", "morning"), ("afternoon", "afternoon"), ("après-midi", "afternoon"),
                     ("apres-midi", "afternoon"), ("evening", "evening"), ("soir", "evening")):
        if raw_time == word or (raw_time and word in raw_time and not re.search(r"\d", raw_time)):
            b["_pref"] = en          # kept until a time is chosen, also while we still ask for the day
            b.pop("time")
            break
    t = schedule.parse_time(b["time"]) if b.get("time") else None
    if b.get("time") and t is None:
        b.pop("time")

    # 3. Tools: opening hours + calendar
    if d and t:
        problem = schedule.check_slot(d, t, lang)
        if not problem and calendar.has_passed(d, t):
            problem = i18n.t("past_time", lang, time=t.strftime("%H:%M"))
        if problem or not calendar.is_free(d, t):
            b.pop("time")
            key = "taken" if t.minute % calendar.SLOT_MINUTES == 0 else "no_slot"
            why = problem if problem else i18n.t(key, lang, time=t.strftime("%H:%M"))
            return _offer_times(ack + [why], d, state, model, around=t)
        b["time"] = t.strftime("%H:%M")
        b.pop("_pref", None)

    missing = [k for k in REQUIRED if not b.get(k)]
    if missing:
        q = question(missing[0], lang)
        if missing[0] != "time" and b.get("time") and b["time"] != before["time"]:
            ack.append(i18n.t("noted_time", lang, time=b["time"]))
        if missing[0] not in ("date", "time") and d and b.get("date") != before["date"]:
            ack.append(i18n.t("noted_day", lang, day=i18n.day(d, lang)))
        if missing[0] == "patient_name" and b.get("treatment") and not before["treatment"]:
            ack.append(i18n.t("noted_treatment", lang, treatment=i18n.treatment(b["treatment"], lang)))
        if missing[0] == "time" and d:
            return _offer_times(ack, d, state, model)
        return _ask(" ".join(ack + [q]), state, model)

    ref = calendar.book_slot(d, t, b["patient_name"], b["treatment"], b.get("phone", ""))
    if ref is None:  # someone took it in the meantime
        b.pop("time")
        return _offer_times([i18n.t("taken", lang, time=t.strftime("%H:%M"))], d, state, model, around=t)
    price, replaced = _price_for(b["treatment"]), b.pop("_replaces", None)
    confirmation = templates.fill(
        "booking_confirmation_fr" if lang == "fr" else "booking_confirmation",
        patient_name=b["patient_name"], treatment=i18n.treatment(b["treatment"], lang),
        date=i18n.day(d, lang) + f" {d.year}", time=b["time"], price=price, reference=ref,
    )
    if replaced:  # rescheduling: the old appointment is released only now that the new one exists
        calendar.cancel_booking(replaced)
        confirmation = i18n.t("moved", lang, ref=replaced) + "\n\n" + confirmation
    state.booking_done = True
    b["_awaiting"] = ""
    b["reference"], b["date_obj"] = ref, d.isoformat()
    return {"reply": confirmation, "model": model, "done": True, "appointment": {   # for the web app's appointment card
        "reference": ref, "patient": b["patient_name"], "treatment": i18n.treatment(b["treatment"], lang),
        "date": d.isoformat(), "time": b["time"], "price": price, "replaces": replaced, "lang": lang,
        "free_until": calendar.free_cancel_until(d, t)}}
