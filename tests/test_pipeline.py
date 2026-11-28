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
