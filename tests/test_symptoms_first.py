"""Symptoms are checked before the fixed replies (a person, "are you a robot?", complaints, contact details)."""
import pytest

from dentai.agents.triage_agent import EMERGENCY, WHO_TO_CALL
from dentai.llm.router import LLMRouter
from dentai.orchestrator import Receptionist


@pytest.fixture(autouse=True)
def no_model(monkeypatch):
    def refuse(*a, **k):
        raise AssertionError("a model was called")
    monkeypatch.setattr(LLMRouter, "complete", refuse)


@pytest.mark.parametrize("message,level", [
    ("My face is swollen, call me back", "urgent"),
    ("Can I talk to someone? My cheek looks like a balloon", "urgent"),
    ("can I speak to a dentist, my tooth got knocked out", "urgent"),
    ("Half my front tooth is gone after I fell, call me back", "urgent"),
    ("My tooth hurts, can I speak to a human?", "urgent"),
    ("I can't breathe, can I speak to a human?", "life-threatening"),
    ("I can’t swallow, call me back", "life-threatening"),
    ("Are you a robot? My face is swollen and I have a fever", "urgent"),
    ("I can't swallow, this is ridiculous", "life-threatening"),
])
def test_symptoms_win_over_fixed_replies_without_a_model(message, level):
    bot = Receptionist()
    out = bot.chat(message)
    assert (out["agent"], bot.state.urgency, bot.state.handoff) == ("Triage", level, True)
    assert out["reply"].startswith(EMERGENCY[level]["en"])


def test_french_symptom_wins_over_the_identity_reply():
    bot = Receptionist()
    assert bot.chat("j'ai la joue gonflée, vous êtes un robot ?")["reply"] == EMERGENCY["urgent"]["fr"]


def test_a_worse_symptom_sent_with_contact_details_raises_the_level():
    bot = Receptionist()
    bot.chat("My face is swollen and I have a fever")
    out = bot.chat("my name is Tom, 06 12 34 56 78, and I can't swallow")
    assert out["reply"] == EMERGENCY["life-threatening"]["en"] and bot.state.urgency == "life-threatening"


def test_the_level_never_goes_down_and_no_model_answers():
    bot = Receptionist()
    bot.chat("I can't breathe")
    assert bot.chat("It still hurts, can I speak to a human?")["reply"] == EMERGENCY["life-threatening"]["en"]


def test_mild_symptoms_still_get_an_answer_to_the_request():
    bot = Receptionist()
    reply = bot.chat("My tooth hurts a bit, can I speak to a human?")["reply"]
    assert "not sound like an emergency" in reply and "+33 1 23 45 67 89" in reply and bot.state.handoff
    assert "not a person" in Receptionist().chat("Are you a robot? My tooth hurts a bit")["reply"]


@pytest.mark.parametrize("message,agent", [
    ("Can I speak to a human please?", "Router"), ("call me back", "Router"), ("this is ridiculous", "Router"),
    ("can I speak to a dentist about whitening", "Router"), ("I have no pain, can I speak to a human?", "Router"),
    ("Are you a robot?", "Info"), ("Am I talking to a real person?", "Info"),
])
def test_without_symptoms_the_fixed_replies_are_unchanged(message, agent):
    bot = Receptionist()
    assert bot.chat(message)["agent"] == agent and bot.state.urgency == "none"


def test_contact_details_without_symptoms_still_repeat_who_to_call():
    bot = Receptionist()
    bot.chat("My face is swollen and I have a fever")
    assert bot.chat("my name is Tom")["reply"] == "Thank you, Tom. " + WHO_TO_CALL["urgent"]["en"]
