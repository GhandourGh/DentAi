"""Smoke tests. They run fully offline in mock mode:  pytest -q"""
import os

os.environ["DENTAI_MOCK"] = "1"

from dentai.agents import triage_agent  # noqa: E402
from dentai.orchestrator import Receptionist  # noqa: E402
from dentai.rag.retriever import retrieve  # noqa: E402


def test_retrieval_finds_price_list():
    hits = retrieve("How much is a teeth cleaning?")
    assert any(h["source"] == "03_price_list.md" for h in hits)


def test_info_route():
    out = Receptionist().chat("What are your opening hours on Saturday?")
    assert out["agent"] == "Info"


def test_emergency_always_goes_to_triage():
    out = Receptionist().chat("My face is swollen and I have a fever")
    assert out["agent"] == "Triage"


def test_triage_levels():
    assert triage_agent.classify("I can't breathe properly and my jaw is swollen") == "life-threatening"
    assert triage_agent.classify("I have an abscess") == "urgent"
    assert triage_agent.classify("my tooth is a bit sensitive to cold") == "non-urgent"


def test_booking_flow_fills_template():
    bot = Receptionist()
    from dentai.agents import schedule
    from dentai.tools import calendar
    d = schedule.parse_date("next Monday")
    free = calendar.check_availability(d)[0]
    bot.chat("I want to book a cleaning next Monday")
    bot.chat("My name is Sam Lee")
    out = bot.chat(f"at {free}")
    assert "Appointment Booked" in out["reply"] and "Sam Lee" in out["reply"]
    ref = bot.state.booking["reference"]
    assert not calendar.is_free(d, schedule.time.fromisoformat(free))       # slot really taken now
    out = Receptionist().chat(f"Please cancel my appointment {ref}")
    assert "cancelled" in out["reply"]
    assert calendar.is_free(d, schedule.time.fromisoformat(free))


def test_summary_uses_template():
    bot = Receptionist()
    bot.chat("How much is whitening?")
    assert "Conversation Summary" in bot.summary()


def test_dates_and_opening_hours():
    from datetime import date, time
    from dentai.agents import schedule
    sat = date(2026, 11, 28)  # a Saturday
    assert schedule.parse_date("next Thursday", sat) == date(2026, 12, 3)
    assert schedule.parse_date("tomorrow", sat) == date(2026, 11, 29)
    assert schedule.parse_date("03/12", sat) == date(2026, 12, 3)
    assert schedule.parse_time("3pm") == time(15, 0)
    assert schedule.parse_time("10:30") == time(10, 30)
    assert "closed" in schedule.check_slot(date(2026, 11, 29), None)          # Sunday
    assert "lunch" in schedule.check_slot(date(2026, 12, 3), time(13, 30))     # Thursday lunch
    assert schedule.check_slot(date(2026, 12, 3), time(10, 30)) is None


def test_booking_rejects_sunday():
    bot = Receptionist()
    out = bot.chat("I want to book a cleaning on Sunday")
    assert "closed" in out["reply"].lower()


def test_unknown_question_flags_callback(monkeypatch):
    from dentai.agents import info_agent
    monkeypatch.setattr(info_agent, "answer", lambda *a, **k: {"reply": info_agent.IDK, "sources": [], "context": ""})
    bot = Receptionist()
    bot.chat("Do you sell toothbrushes shaped like dinosaurs?")
    assert bot.state.handoff
    assert "Call the patient back" in bot.summary()


def test_safety_net_has_no_false_alarms():
    from dentai.agents.router_agent import keyword_intent
    from dentai.agents.state import ConversationState
    s = ConversationState()
    assert keyword_intent("I need an urgent appointment for a cleaning", s) == "booking"
    assert keyword_intent("Is there parking near the campus?", s) != "emergency"   # "campus" contains "pus"
    assert keyword_intent("Do I need a blood test?", s) != "emergency"
    assert keyword_intent("What are your emergency fees?", s) != "emergency"
    assert keyword_intent("My gum is bleeding", s) == "emergency"
    assert keyword_intent("j'ai la joue gonflée", s) == "emergency"


def test_question_about_humans_is_not_a_handoff():
    assert Receptionist().chat("Am I talking to a real person?")["agent"] == "Info"
    out = Receptionist().chat("Can I speak to a human please?")
    assert "staff" in out["reply"].lower()


def test_taken_slot_offers_alternatives():
    from dentai.agents import schedule
    from dentai.tools import calendar
    d = schedule.parse_date("next Tuesday")
    calendar.check_availability(d)
    import sqlite3
    with sqlite3.connect(calendar.DB) as c:
        taken = c.execute("SELECT start FROM slots WHERE day=? AND status!='free'", (d.isoformat(),)).fetchone()[0]
    bot = Receptionist()
    out = bot.chat(f"My name is Ana Ruiz, I want a check-up next Tuesday at {taken}")
    assert "taken" in out["reply"] and "Free times" in out["reply"]
