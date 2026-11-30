"""DentAi cannot call, text or email anyone, so it must not say it will. Booking is closed on public holidays."""
import re
from datetime import date, time

import pytest

from dentai import config, i18n
from dentai.agents import schedule
from dentai.agents.state import ConversationState
from dentai.agents.triage_agent import WHO_TO_CALL
from dentai.orchestrator import Receptionist
from dentai.tools import calendar

PROMISE = re.compile(r"call(?:s|ed)? you|rappel|flagged|asked a member|signalé|J'ai demandé|your (?:name and )?phone number"
                     r"|votre num[ée]ro|\bSMS\b", re.I)


@pytest.mark.parametrize("level,lang", [(lv, la) for lv in WHO_TO_CALL for la in ("en", "fr")])
def test_after_an_emergency_every_fixed_reply_repeats_the_approved_instructions(level, lang):
    messages = {"en": ["Can I speak to a human please?", "this is ridiculous", "my name is Tom", "my name is Tom, 06 12 34 56 78"],
                "fr": ["c'est inadmissible", "je m'appelle Tom", "je m'appelle Tom, 06 12 34 56 78"]}[lang]
    for message in messages:
        bot = Receptionist()
        bot.state.urgency, bot.state.handoff, bot.state.lang = level, True, lang
        reply = bot.chat(message)["reply"]
        assert reply.endswith(WHO_TO_CALL[level][lang]) and not PROMISE.search(reply), (message, reply)


def test_without_an_emergency_patients_are_told_to_call_the_clinic():
    for messages in (["Can I speak to a human please?", "my name is Tom, 06 12 34 56 78"], ["this is ridiculous"],
                     ["Are you a robot?"], ["c'est inadmissible", "je m'appelle Tom"]):
        bot = Receptionist()
        for message in messages:
            reply = bot.chat(message)["reply"]
            assert "+33 1 23 45 67 89" in reply and not PROMISE.search(reply), (message, reply)


def test_fixed_text_and_documents_promise_no_call_or_reminder():
    texts = [v for entry in i18n.TEXT.values() for v in entry.values()]
    texts += [f.read_text(encoding="utf-8") for f in config.CORPUS_DIR.glob("*.md")]
    for text in texts:
        assert not re.search(r"call you back|will call you|vous rappel|by SMS|reminder by", text, re.I), text[:120]


def test_summary_does_not_mention_a_reminder_or_a_promised_call(monkeypatch):
    import json
    from dentai.agents import summary_agent
    seen = {}

    class LLM:
        def complete(self, agent, task, prompt, **k):
            seen["prompt"] = prompt
            return type("R", (), {"text": json.dumps({"request_summary": "x", "actions": "y", "next_steps": "No action needed."})})()

    state = ConversationState()
    state.booking_done = True
    state.booking.update(reference="DA-1234", treatment="cleaning", date_obj="2026-12-01", time="10:00")
    text = summary_agent.summarize(state, LLM())
    assert "reminder" not in text and "Check the booking in the calendar." in text
    assert "Call back promised" not in seen["prompt"]


def test_french_public_holidays():
    assert schedule.public_holidays(2026) == {date(2026, m, d) for m, d in (
        (1, 1), (4, 6), (5, 1), (5, 8), (5, 14), (5, 25), (7, 14), (8, 15), (11, 1), (11, 11), (12, 25))}
    for year, month, day in ((2024, 4, 1), (2025, 4, 21), (2027, 3, 29), (2028, 4, 17)):    # Easter Monday
        assert date(year, month, day) in schedule.public_holidays(year)


def _next_holiday() -> date:
    """A coming 25 December or 1 January that is not a Sunday."""
    today = date.today()
    days = [date(y, m, d) for y in range(today.year, today.year + 4) for m, d in ((1, 1), (12, 25))]
    return min(d for d in days if d > today and d.weekday() != 6)


def test_a_public_holiday_cannot_be_booked_even_if_its_slots_were_already_saved():
    d = _next_holiday()
    with calendar._conn() as c:
        c.execute("INSERT INTO slots VALUES (?,?,?,?,?,?,?)", (d.isoformat(), "10:00", "free", None, None, None, None))
    assert calendar.check_availability(d) == [] and not calendar.is_free(d, time(10))
    assert calendar.book_slot(d, time(10), "Tom Martin", "cleaning") is None


def test_an_existing_booking_on_a_public_holiday_can_still_be_cancelled():
    d = _next_holiday()
    with calendar._conn() as c:
        c.execute("INSERT INTO slots VALUES (?,?,?,?,?,?,?)", (d.isoformat(), "10:00", "booked", "DA-1234", "Tom", "", "cleaning"))
    assert calendar.find_booking("DA-1234") and calendar.cancel_booking("DA-1234")


def test_patient_is_told_about_the_holiday_and_offered_other_days():
    d = _next_holiday()
    for lang, word, text in (("en", "public holiday", "I want to book a cleaning on "), ("fr", "jour férié", "je voudrais un détartrage le ")):
        out = Receptionist().chat(text + d.strftime("%d/%m/%Y"))
        assert word in out["reply"] and out["choices"]["field"] == "date"
        assert i18n.day(d, lang) not in [o["value"] for o in out["choices"]["options"]]
