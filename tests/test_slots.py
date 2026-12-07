"""The times in the reply, the buttons and the calendar must always agree."""
import re
import sqlite3
from datetime import date, datetime, time, timedelta

import pytest

from dentai.agents import booking_agent, schedule
from dentai.orchestrator import Receptionist
from dentai.tools import calendar

TIMES = re.compile(r"\b\d{2}:\d{2}\b")
START = {"en": ["I want to book a filling", "Marc Dubois"],
         "fr": ["Je voudrais prendre rendez-vous pour un détartrage", "Claire Martin"]}
PREFS = {"en": {"morning": "morning", "afternoon": "afternoon", "evening": "evening"},
         "fr": {"morning": "matin", "afternoon": "après-midi", "evening": "soir"}}


def open_days(n=14):
    days = (schedule.date.today() + timedelta(days=i) for i in range(1, n + 1))
    return [d for d in days if schedule.HOURS[d.weekday()]]


def set_free(d, free):
    """Make exactly these times free on day d."""
    calendar.check_availability(d)
    with sqlite3.connect(calendar.DB) as c:
        c.execute("UPDATE slots SET status='taken' WHERE day=?", (d.isoformat(),))
        for s in free:
            c.execute("UPDATE slots SET status='free' WHERE day=? AND start=?", (d.isoformat(), s))


def ask(lang, *messages):
    bot = Receptionist()
    for m in [*START[lang], *messages]:
        out = bot.chat(m)
    return bot, out, [o["value"] for o in (out["choices"] or {"options": []})["options"]]


def check(out, buttons):
    """Every time in the text has a button. A full list names every button, and a count is the number of buttons."""
    named = TIMES.findall(out["reply"])
    assert set(named) <= set(buttons), out["reply"]
    count = re.search(r"\b(\d+) (?:free times|créneaux libres)", out["reply"])
    if count:
        assert int(count.group(1)) == len(buttons) and not named, out["reply"]
    else:
        assert named == buttons, out["reply"]


@pytest.mark.parametrize("lang", ["en", "fr"])
def test_text_and_buttons_match_for_every_day_and_part_of_the_day(lang):
    for d in open_days():
        everything = calendar.check_availability(d, limit=100)
        for pref in ("", "morning", "afternoon", "evening"):
            _, out, buttons = ask(lang, d.isoformat(), *([PREFS[lang][pref]] if pref else []))
            expected = booking_agent._free_times(d, pref) or everything
            assert buttons == expected, (d, pref, out["reply"])
            check(out, buttons)


def test_the_reported_case_11_free_times():
    d = next(x for x in open_days() if x.weekday() == 0)
    free = ["10:00", "11:00", "11:30", "12:00", "12:30", "14:00", "14:30", "15:00", "16:00", "17:00", "17:30"]
    set_free(d, free)
    _, out, buttons = ask("en", d.isoformat())
    assert buttons == free and "11 free times" in out["reply"] and not TIMES.findall(out["reply"])


def test_parts_of_the_day_never_include_other_times():
    d = next(x for x in open_days() if x.weekday() == 0)
    set_free(d, ["11:30", "12:00", "14:00", "16:30", "17:00", "18:30"])
    assert ask("en", d.isoformat(), "morning")[2] == ["11:30"]
    assert ask("en", d.isoformat(), "afternoon")[2] == ["12:00", "14:00", "16:30"]
    assert ask("en", d.isoformat(), "evening")[2] == ["17:00", "18:30"]
    bot, _, _ = ask("en", d.isoformat(), "morning")
    out = bot.chat("evening")                          # they change their mind
    assert [o["value"] for o in out["choices"]["options"]] == ["17:00", "18:30"]


def test_nothing_free_in_that_part_of_the_day_is_said_clearly():
    wednesday = next(x for x in open_days() if x.weekday() == 2)
    set_free(wednesday, ["10:30", "12:00"])
    _, out, buttons = ask("en", wednesday.isoformat(), "evening")
    assert "nothing free in the evening" in out["reply"] and "In the evening on" not in out["reply"]
    assert buttons == ["10:30", "12:00"] == TIMES.findall(out["reply"])


def test_a_taken_time_offers_the_closest_and_shows_the_whole_day():
    d = next(x for x in open_days() if x.weekday() == 0)
    set_free(d, ["09:00", "10:00", "11:00", "14:00", "15:00", "16:00"])
    bot, out, buttons = ask("en", d.isoformat(), "morning")
    out = bot.chat("10:30")
    buttons = [o["value"] for o in out["choices"]["options"]]
    reply_after = out["reply"].split("already taken.")[1]
    assert buttons == ["09:00", "10:00", "11:00", "14:00", "15:00", "16:00"]
    assert TIMES.findall(reply_after) == ["09:00", "10:00", "11:00"]
    assert "closest" in reply_after


def test_a_full_day_asks_for_another_day():
    d = open_days()[0]
    set_free(d, [])
    bot, out, _ = ask("en", d.isoformat())
    assert "no free times left" in out["reply"] and out["choices"]["field"] == "date"
    assert bot.state.booking["_awaiting"] == "date" and "date" not in bot.state.booking


@pytest.mark.parametrize("lang", ["en", "fr"])
def test_every_button_books_exactly_that_time(lang):
    d = next(x for x in open_days() if x.weekday() == 0)
    for value in ask(lang, d.isoformat())[2]:
        bot, _, _ = ask(lang, d.isoformat())
        bot.chat(value)
        ref = bot.state.booking["reference"]
        assert calendar.find_booking(ref)["time"] == value
        calendar.cancel_booking(ref)


def test_a_time_that_has_passed_today_cannot_be_booked(monkeypatch):
    monday = next(x for x in open_days() if x.weekday() == 0)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.combine(monday, time(15, 10))

    class Today(schedule.date):
        @classmethod
        def today(cls):
            return cls(monday.year, monday.month, monday.day)
    set_free(monday, ["10:00", "15:00", "15:30", "17:00"])
    monkeypatch.setattr(calendar, "datetime", Clock)
    monkeypatch.setattr(calendar, "date", Today)
    monkeypatch.setattr(schedule, "date", Today)
    bot, out, buttons = ask("en", "today")
    assert buttons == ["15:30", "17:00"]
    out = bot.chat("10:00")
    assert "10:00 has already passed" in out["reply"] and not bot.state.booking_done
    assert [o["value"] for o in out["choices"]["options"]] == ["15:30", "17:00"]
    assert calendar.book_slot(monday, time(10, 0), "X Y", "filling") is None
    bot.chat("15:30")
    assert bot.state.booking_done


# ---------- The booking confirmation ----------

@pytest.mark.parametrize("lang, treatment", [("en", "filling"), ("fr", "détartrage")])
def test_the_confirmation_card_matches_the_saved_booking(lang, treatment):
    d = next(x for x in open_days() if x.weekday() == 0)
    _, _, times = ask(lang, d.isoformat())
    bot, out, _ = ask(lang, d.isoformat())
    assert out["appointment"] is None                     # nothing is shown as booked before it is
    out = bot.chat(times[0])
    a, saved = out["appointment"], calendar.find_booking(out["appointment"]["reference"])
    assert (a["date"], a["time"], a["patient"]) == (saved["date"], saved["time"], saved["patient"])
    assert (a["treatment"], a["lang"], a["replaces"]) == (treatment, lang, None) and "€" in a["price"]
    for value in (a["reference"], a["time"], a["price"], a["patient"]):
        assert value in out["reply"]                      # Streamlit and other text-only clients see the same details
    assert "SMS" not in out["reply"]                      # no phone number is asked for and no SMS can be sent
    assert bot.chat("thanks")["appointment"] is None      # later replies do not show the card again


def test_moving_a_booking_says_which_one_it_replaces():
    d = next(x for x in open_days() if x.weekday() == 0)
    first, second = ask("en", d.isoformat())[2][:2]
    bot, _, _ = ask("en", d.isoformat())
    old = bot.chat(first)["appointment"]["reference"]
    bot = Receptionist()
    bot.chat(f"I need to move my appointment {old}")
    bot.chat(d.isoformat())
    a = bot.chat(second)["appointment"]
    assert a["replaces"] == old and a["time"] == second
    assert calendar.find_booking(old) is None and calendar.find_booking(a["reference"])


def test_the_free_cancellation_deadline_is_exactly_24_hours_before(monkeypatch):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 11, 29, 20, 18)
    monkeypatch.setattr(calendar, "datetime", Clock)
    day = schedule.date
    assert calendar.free_cancel_until(day(2026, 12, 1), time(15, 30)) == "2026-11-30T15:30"
    assert calendar.free_cancel_until(day(2026, 11, 30), time(20, 18)) is None      # the deadline is right now
    assert calendar.free_cancel_until(day(2026, 11, 30), time(9, 0)) is None


def test_sample_bookings_can_be_turned_off(monkeypatch):
    from dentai import config
    from dentai.tools import calendar
    day = next(d for d in (date.today() + timedelta(days=i) for i in range(1, 15)) if calendar.is_open_day(d))
    monkeypatch.setattr(config, "SAMPLE_BOOKINGS", False)
    free = calendar.check_availability(day, limit=100)
    assert free and len(free) == len(calendar._day_slots(day))      # a real calendar starts with every slot free
