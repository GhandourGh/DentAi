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
    bot.chat("I want to book a cleaning next Monday")
    bot.chat("My name is Sam Lee")
    out = bot.chat("at 10:00")
    assert "Booking Request Received" in out["reply"] and "Sam Lee" in out["reply"]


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
