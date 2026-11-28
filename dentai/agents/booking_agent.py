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
    "Use null for anything not mentioned. Keep dates as the patient said them (e.g. 'next Thursday')."
)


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


def handle(message: str, state: ConversationState, llm: LLMRouter) -> dict:
    if re.search(r"\bcancel\b", message, re.I) or state.booking.get("_cancelling"):
        return _cancel(message, state, "rules")

    res = llm.complete("Booking", "booking", message, mock=lambda: _mock_extract(message),
                       system=SYSTEM, json_mode=True, use_cache=False)
    try:
        found = json.loads(res.text)
    except json.JSONDecodeError:
        found = json.loads(_mock_extract(message))
    for k, v in found.items():
        if v and k in REQUIRED + ["phone"]:
            state.booking[k] = str(v)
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
            return {"reply": "Sorry, I didn't understand the date. Could you give a day like 'Thursday' or '03/12'?",
                    "model": res.model, "done": False}
        closed = schedule.check_slot(d, None)
        if closed:
            b.pop("date")
            return {"reply": closed, "model": res.model, "done": False}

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
            return {"reply": f"{why} {_alternatives(d, t)}", "model": res.model, "done": False}
        b["time"] = t.strftime("%H:%M")

    missing = [k for k in REQUIRED if not b.get(k)]
    if missing:
        q = QUESTIONS[missing[0]]
        if missing[0] == "time" and d:
            q = _alternatives(d, pref)
        return {"reply": q, "model": res.model, "done": False}

    ref = calendar.book_slot(d, t, b["patient_name"], b["treatment"], b.get("phone", ""))
    if ref is None:  # someone took it in the meantime
        b.pop("time")
        return {"reply": f"Sorry, that slot was just taken. {_alternatives(d, t)}", "model": res.model, "done": False}
    confirmation = templates.fill(
        "booking_confirmation", patient_name=b["patient_name"], treatment=b["treatment"],
        date=schedule.pretty(d), time=b["time"], price=_price_for(b["treatment"]), reference=ref,
    )
    state.booking_done = True
    b["reference"], b["date_obj"] = ref, d.isoformat()
    return {"reply": confirmation, "model": res.model, "done": True}
