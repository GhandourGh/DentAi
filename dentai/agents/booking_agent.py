"""Booking agent: collects name, treatment, date and time, then fills the confirmation template.

GUESS: there is no real calendar. We only create a *request* that staff confirm.
A real clinic would connect this to its scheduling software.
"""
import json
import random
import re

from dentai import templates
from dentai.agents import schedule
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter
from dentai.rag.retriever import retrieve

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


def handle(message: str, state: ConversationState, llm: LLMRouter) -> dict:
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

    # Turn "next Thursday" / "3pm" into a real date and time, and check opening hours
    b = state.booking
    if b.get("date"):
        d = schedule.parse_date(b["date"])
        if d is None:
            b.pop("date")
            return {"reply": "Sorry, I didn't understand the date. Could you give a day like 'Thursday' or '03/12'?",
                    "model": res.model, "done": False}
        b["date_obj"] = d.isoformat()
    t = schedule.parse_time(b["time"]) if b.get("time") else None
    if b.get("time") and t is None:
        b.pop("time")
    if b.get("date_obj"):
        problem = schedule.check_slot(schedule.date.fromisoformat(b["date_obj"]), t)
        if problem:
            if t is not None and "closed on" not in problem:
                b.pop("time", None)
            else:
                b.pop("date", None)
                b.pop("date_obj", None)
            return {"reply": problem, "model": res.model, "done": False}
    if t is not None:
        b["time"] = t.strftime("%H:%M")

    missing = [k for k in REQUIRED if not state.booking.get(k)]
    if missing:
        return {"reply": QUESTIONS[missing[0]], "model": res.model, "done": False}

    ref = f"DA-{random.randint(1000, 9999)}"
    confirmation = templates.fill(
        "booking_confirmation", patient_name=b["patient_name"], treatment=b["treatment"],
        date=schedule.pretty(schedule.date.fromisoformat(b["date_obj"])), time=b["time"], price=_price_for(b["treatment"]), reference=ref,
    )
    state.booking_done = True
    state.booking["reference"] = ref
    return {"reply": confirmation, "model": res.model, "done": True}
