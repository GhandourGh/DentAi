"""Booking agent: collects name, treatment, date and time, checks the calendar, books, and confirms.

Flow:  LLM extracts fields  ->  code validates (opening hours, lunch, Sundays)
       ->  tool: check_availability / book_slot / cancel_booking  ->  confirmation template.
The LLM never touches the calendar itself (see dentai/tools/calendar.py).
The calendar is a local demo; a real clinic would plug in its scheduling software here.
"""
import json
import re

from dentai import templates
from dentai.agents import schedule
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter
from dentai.rag.retriever import retrieve
from dentai.tools import calendar

REQUIRED = ["patient_name", "treatment", "date", "time"]
QUESTIONS = {
    "patient_name": "May I have your full name, please?",
    "treatment": "What is the appointment for (for example a check-up, cleaning, filling, whitening)?",
    "date": "Which day would you like to come?",
    "time": "What time suits you? We are open 09:00–19:00 on most weekdays (see our opening hours).",
}
TREATMENTS = ["check-up", "cleaning", "filling", "root canal", "extraction", "whitening", "crown", "aligners", "consultation"]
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
    out["treatment"] = next((tr for tr in TREATMENTS if tr.split()[0] in t), None)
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


def _slots_text(slots: list[str]) -> str:
    return ", ".join(slots[:-1]) + (" or " if len(slots) > 1 else "") + slots[-1]


def _alternatives(d, around=None) -> str:
    same_day = calendar.check_availability(d, around)
    if same_day:
        return f"Free times on {schedule.pretty(d)}: {_slots_text(same_day)}. Which one suits you?"
    days = calendar.next_free_days(d)
    opts = "; ".join(f"{schedule.pretty(x)} at {_slots_text(sl)}" for x, sl in days)
    return f"{schedule.pretty(d)} is fully booked. Next free slots: {opts}. Which one suits you?"


def _cancel(message: str, state: ConversationState, model: str) -> dict:
    m = REF.search(message)
    if not m:
        state.booking["_cancelling"] = "yes"
        return {"reply": "I can cancel it for you. What is your booking reference (it looks like DA-1234)?",
                "model": model, "done": False}
    info = calendar.cancel_booking(m.group(0))
    state.booking.pop("_cancelling", None)
    if not info:
        return {"reply": f"I couldn't find booking {m.group(0).upper()}. Could you check the reference? "
                         "You can also call us on +33 1 23 45 67 89.", "model": model, "done": False}
    state.booking_done = True
    return {"reply": f"Your {info['treatment']} appointment on {info['date']} at {info['time']} "
                     f"({m.group(0).upper()}) is cancelled. Thank you for letting us know in advance.",
            "model": model, "done": True}


def _looks_like_name(text: str) -> str | None:
    t = re.sub(r"(?i)^\s*(?:my name is|i am|i'm|it's|this is|name:?)\s+", "", text).strip(" .!")
    words = t.split()
    if 1 <= len(words) <= 4 and all(re.fullmatch(r"[A-Za-zÀ-ÿ'-]+", w) for w in words):
        return " ".join(w[:1].upper() + w[1:] for w in words)
    return None


def parse_pending(message: str, state: ConversationState) -> tuple[str, str] | None:
    """If the message is a short, direct answer to the question we asked, return (field, value).

    This is plain code, not the LLM: "11", "11h", "at 3", "tomorrow" or "Friday" must never be lost
    because the extractor returned null for a one-word message.
    """
    field = state.booking.get("_awaiting")
    t = message.strip()
    if not field or state.booking_done or len(t.split()) > 5 or "?" in t:
        return None
    if field == "time" and re.search(r"\d", t) and schedule.parse_time(t):
        return "time", t
    if field == "time" and re.search(r"(?i)\b(morning|afternoon|evening)\b", t):
        return "time", re.search(r"(?i)morning|afternoon|evening", t).group(0).lower()
    if field == "date" and schedule.parse_date(t):
        return "date", t
    if field == "treatment":
        tr = next((x for x in TREATMENTS if x.split()[0] in t.lower()), None)
        if tr:
            return "treatment", tr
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
            if schedule.HOURS[d.weekday()] and calendar.check_availability(d, limit=1):
                out.append({"label": d.strftime("%a %d %b"), "value": f"{d.strftime('%A')} {d.day} {d.strftime('%B')}"})
            if len(out) == DATE_CHOICES:
                break
        return {"field": "date", "options": out} if out else None
    d = schedule.date.fromisoformat(b["_date_iso"]) if b.get("_date_iso") else None
    if not d:
        return None
    slots = calendar.check_availability(d, limit=100)
    return {"field": "time", "label": schedule.pretty(d),
            "options": [{"label": s, "value": s} for s in slots]} if slots else None


def _ask(reply: str, state: ConversationState, model: str) -> dict:
    """Every 'not done yet' answer goes through here, so we always know which field we are waiting for."""
    b = state.booking
    missing = [k for k in REQUIRED if not b.get(k)]
    b["_awaiting"] = missing[0] if missing else ""
    return {"reply": reply, "model": model, "done": False, "choices": choices_for(state)}


def handle(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    if re.search(r"\bcancel\b", message, re.I) or state.booking.get("_cancelling"):
        return _cancel(message, state, "rules")

    asked = next((t.text for t in reversed(state.history) if t.role == "assistant"), "")
    prompt = f"Receptionist's last question: {asked[:300]}\nPatient's answer: {message}" if asked else message
    res = llm.complete("Booking", "booking", prompt, mock=lambda: _mock_extract(message),
                       system=SYSTEM, json_mode=True, use_cache=False)
    try:
        found = json.loads(res.text)
    except json.JSONDecodeError:
        found = json.loads(_mock_extract(message))
    for k, v in found.items():
        if v and k in REQUIRED + ["phone"]:
            state.booking[k] = str(v)
    # Short direct answer to our last question: fill it even if the LLM returned null
    pending = parse_pending(message, state)
    if pending:
        # Code beats the LLM for short direct answers and clicked buttons: a small model read
        # "Wednesday 2 December" as "2023-12-02" (a past date) in 4 of 4 runs.
        state.booking[pending[0]] = pending[1]
    if found.get("date") and schedule.parse_date(message) and not schedule.parse_date(str(found["date"])):
        state.booking["date"] = message
    llm_date = schedule.parse_date(str(found.get("date") or ""))
    if llm_date and llm_date < schedule.date.today() and schedule.parse_date(message):
        state.booking["date"] = message  # LLM picked a past year; our own reading of the message wins
    if state.booking.get("_awaiting") == "patient_name" and not state.booking.get("patient_name"):
        name = _looks_like_name(message)
        if name:
            state.booking["patient_name"] = name
    if state.booking.get("patient_name"):
        state.patient_name = state.booking["patient_name"]
    state.booking.setdefault("_started", "yes")
    b = state.booking

    # 1. Date: words -> real date, closed days rejected
    d = None
    if b.get("date"):
        d = schedule.parse_date(b["date"])
        if d is None or d < schedule.date.today():
            b.pop("date")
            return _ask("Sorry, I didn't understand the date. Could you give a day like 'Thursday' or '03/12', "
                        "or pick one below?", state, res.model)
        closed = schedule.check_slot(d, None)
        if closed:
            b.pop("date")
            return _ask(closed, state, res.model)
        b["_date_iso"] = d.isoformat()

    # 2. Time: "morning"/"afternoon" are preferences, not times
    pref = None
    if b.get("time") and b["time"].strip().lower() in ("morning", "afternoon", "evening"):
        pref = schedule.time(10, 0) if b["time"].lower() == "morning" else schedule.time(16, 0)
        b.pop("time")
    t = schedule.parse_time(b["time"]) if b.get("time") else None
    if b.get("time") and t is None:
        b.pop("time")

    # 3. Tools: opening hours + calendar
    if d and t:
        problem = schedule.check_slot(d, t)
        if problem or not calendar.is_free(d, t):
            b.pop("time")
            why = problem.split(".")[0] + "." if problem else f"Sorry, {t.strftime('%H:%M')} is already taken."
            return _ask(f"{why} {_alternatives(d, t)}", state, res.model)
        b["time"] = t.strftime("%H:%M")

    missing = [k for k in REQUIRED if not b.get(k)]
    if missing:
        q = QUESTIONS[missing[0]]
        if missing[0] == "time" and d:
            q = _alternatives(d, pref)
        if missing[0] == "date" and b.get("time"):
            q = f"Noted, {b['time']}. Which day would you like to come?"
        return _ask(q, state, res.model)

    ref = calendar.book_slot(d, t, b["patient_name"], b["treatment"], b.get("phone", ""))
    if ref is None:  # someone took it in the meantime
        b.pop("time")
        return _ask(f"Sorry, that slot was just taken. {_alternatives(d, t)}", state, res.model)
    confirmation = templates.fill(
        "booking_confirmation", patient_name=b["patient_name"], treatment=b["treatment"],
        date=schedule.pretty(d), time=b["time"], price=_price_for(b["treatment"]), reference=ref,
    )
    state.booking_done = True
    b["_awaiting"] = ""
    b["reference"], b["date_obj"] = ref, d.isoformat()
    return {"reply": confirmation, "model": res.model, "done": True}
