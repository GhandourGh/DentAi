"""Booking keeps what the patient just said: 'book me one' after asking about a cleaning (real chat, 2 Dec 2026)."""
import os

os.environ["DENTAI_MOCK"] = "1"

from dentai.orchestrator import Receptionist  # noqa: E402


def test_book_me_one_keeps_the_treatment_and_the_afternoon():
    r = Receptionist()
    r.chat("Hi, how much is a cleaning and do you take insurance?")
    out = r.chat("Ok, book me one for Thursday afternoon. My name is Sara Haddad")
    assert out["agent"] == "Booking"
    assert "What is the appointment for" not in out["reply"]
    assert "cleaning" in out["reply"].lower() and "afternoon" in out["reply"].lower()
    assert r.state.booking["treatment"] == "cleaning"


def test_no_carry_over_from_an_old_topic():
    r = Receptionist()
    for m in ("How much is a crown?", "Are you open on Saturday?", "Where are you?", "Do you speak English?"):
        r.chat(m)
    out = r.chat("I'd like to book an appointment for Friday. My name is Sara Haddad")
    assert r.state.booking.get("treatment") != "crown"


def test_french_part_of_day():
    r = Receptionist()
    r.lang = "fr"
    r.chat("Combien coûte un détartrage ?")
    r.chat("Je voudrais prendre rendez-vous jeudi après-midi, je m'appelle Sara Haddad")
    assert r.state.booking.get("treatment") == "cleaning" and r.state.booking.get("_pref") == "afternoon"
