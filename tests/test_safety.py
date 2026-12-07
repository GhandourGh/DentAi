"""Emergency and privacy fixes approved by the project owner on 29 November 2026."""
import re

import pytest

from dentai import config, guardrails
from dentai.llm import cache, providers, semantic_cache
from dentai.agents import router_agent, triage_agent
from dentai.llm.router import LLMRouter
from dentai.orchestrator import Receptionist

SOS, CLINIC = "01 43 37 51 00", "+33 1 23 45 67 89"


@pytest.fixture
def local_model(monkeypatch):
    """A fake local model. Returns (calls, reply): reply[0] is what it answers."""
    calls, reply = [], ["ok"]
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(config, "FREE_MODEL", "test-model")
    monkeypatch.setattr(providers, "ollama_available", lambda *a: True)
    monkeypatch.setattr(providers, "call_gemini", lambda *a, **k: pytest.fail("Gemini was called in local mode"))
    monkeypatch.setattr(providers, "call_ollama", lambda model, prompt, *a, **k: (calls.append(prompt), (reply[0], 5, 5))[1])
    return calls, reply


# ---------- 1. Phone numbers in saved replies ----------

def test_public_numbers_stay_and_patient_numbers_are_masked():
    for number in (SOS, CLINIC, "01 23 45 67 89", "+33 1 43 37 51 00", "0143375100", "01.43.37.51.00"):
        assert guardrails.mask_pii(f"call {number}.") == f"call {number}."
    for number in ("06 12 34 56 78", "+33 6 12 34 56 78", "07 43 37 51 00", "06 14 33 75 10 0", "+44 143375100"):
        assert "[PHONE]" in guardrails.mask_pii(f"call me on {number}"), number
    assert guardrails.mask_pii(f"{SOS}, 06 12 34 56 78") == f"{SOS}, [PHONE]"
    assert "[PHONE]" in guardrails.mask_pii("01 43 37 51 00 06 12 34 56 78")       # run together: never shown in full


def test_every_number_in_the_clinic_documents_is_public():
    found = set()
    for folder in (config.CORPUS_DIR, config.TEMPLATES_DIR):
        for path in folder.glob("*.md"):
            found |= {m.group(0) for m in guardrails.PHONE.finditer(path.read_text(encoding="utf-8"))
                      if re.match(r"\+33|0[1-9]", m.group(0))}
    assert found and all(guardrails.mask_pii(n) == n for n in found), found


def test_a_repeated_reply_keeps_the_emergency_number(local_model):
    calls, reply = local_model
    reply[0] = f"Call SOS Dentaire on {SOS}."
    llm = LLMRouter(local_only=True)
    for _ in range(2):
        assert llm.complete("X", "info", "same question", mock=lambda: "").text == reply[0]
    assert len(calls) == 1                          # the second reply really came from the cache


def test_old_masked_replies_are_not_reused(local_model):
    calls, reply = local_model
    reply[0] = f"Call SOS Dentaire on {SOS}."
    llm = LLMRouter(local_only=True)
    cache.put("test-model", "\n---\nq", "Call SOS Dentaire on [PHONE].", llm.scope)
    assert llm.complete("X", "info", "q", mock=lambda: "").text == reply[0] and len(calls) == 1
    assert cache.get("test-model", "\n---\nq", llm.scope) == reply[0]       # and it is replaced


def test_replies_with_patient_details_are_never_saved(local_model):
    calls, reply = local_model
    llm = LLMRouter(local_only=True)
    for i, text in enumerate(["We'll call you on 06 12 34 56 78.", "Write to tom@example.com."]):
        reply[0] = text
        assert llm.complete("X", "info", f"q{i}", mock=lambda: "").text == text
        assert cache.get("test-model", f"\n---\nq{i}", llm.scope) is None


def test_saved_answers_keep_public_numbers_and_skip_masked_ones():
    question = "Who do I call at night?"
    semantic_cache.store(question, "Call [PHONE].")
    semantic_cache.store(question, "Call 06 12 34 56 78.")
    assert semantic_cache.lookup(question) is None
    semantic_cache.store(question, f"Call SOS Dentaire on {SOS}.")
    assert semantic_cache.lookup(question)["answer"] == f"Call SOS Dentaire on {SOS}."
    col = semantic_cache._col()                                             # an answer saved by the old code
    saved = col.get(include=["metadatas"])
    col.update(ids=saved["ids"], metadatas=[{**m, "answer": "Call [PHONE]."} for m in saved["metadatas"]])
    assert semantic_cache.lookup(question) is None


# ---------- 2. Emergencies the model sent to Info ----------

MISSED = [
    "how much is it to put a tooth back in, it just came out",
    "the hole from my extraction keeps filling up again",
    "my tooth just came out", "My front tooth has come out, what do I do?", "a tooth fell out an hour ago",
    "can you put my front tooth back in?", "price to reattach a tooth", "how much is it if my kid's tooth fell out",
    "it keeps filling up where they pulled my tooth", "the socket keeps oozing", "my extraction hole fills up again",
    "I knocked my permanent tooth out", "ma dent définitive est tombée", "ma dent de devant est tombée", "ma dent vient de tomber", "combien pour remettre une dent ?",
    "le trou de mon extraction se remplit encore",
]
NOT_NEW_FLAGS = [
    "my filling fell out", "My crown came off", "my son's baby tooth fell out, is that normal?", "he knocked his baby tooth out", "a milk tooth came out",
    "sa dent de lait est tombée", "when do wisdom teeth come out?", "how much is it to take a tooth out?",
    "how much is an extraction?", "food keeps filling the gap between my teeth", "the socket keeps filling up with food",
    "your extraction appointments keep filling up", "can you put my teeth back in line?", "can I get my teeth whitened?",
    "How much is a filling?", "combien coûte une extraction ?", "I want to book a filling",
]


@pytest.mark.parametrize("message", MISSED)
def test_missed_emergencies_go_to_triage_as_urgent(message):
    bot = Receptionist()
    out = bot.chat(message)
    assert (out["agent"], bot.state.urgency, bot.state.handoff) == ("Triage", "urgent", True)
    assert "by safety rule" in " ".join(out["trace"])               # decided by code, not by a model


@pytest.mark.parametrize("message", NOT_NEW_FLAGS)
def test_mild_or_unrelated_messages_are_not_new_red_flags(message):
    assert not router_agent.RED_FLAGS.search(message)


# ---------- 3. A symptom comes before a booking answer ----------

def _waiting_for(field):
    bot = Receptionist()
    bot.chat("I want to book a filling")
    if field != "patient_name":
        bot.chat("Marc Dubois")
    if field == "time":
        bot.chat(next_open_day())
    assert bot.state.booking["_awaiting"] == field
    return bot


def next_open_day():
    from dentai.agents import schedule
    from dentai.tools import calendar
    days = (schedule.date.today() + schedule.timedelta(days=n) for n in range(1, 15))
    return next(d for d in days if schedule.HOURS[d.weekday()] and calendar.check_availability(d)).isoformat()


@pytest.mark.parametrize("field, message", [
    ("date", "my face hurts since Monday"), ("date", "it hurts since Monday"), ("date", "Monday, my tooth hurts"),
    ("date", "j'ai mal depuis lundi"), ("date", "ma dent me fait mal depuis lundi"), ("date", "lost a tooth on Friday"),
    ("date", "plus de douleur depuis lundi"), ("date", "not because pain since Monday"),
    ("date", "painkillers don't help since Monday"), ("date", "no pain relief since Monday"),
    ("time", "pain since 11"), ("time", "I can't sleep since 3"), ("patient_name", "my jaw is numb"),
])
def test_a_symptom_is_triaged_before_the_booking_answer(field, message):
    bot = _waiting_for(field)
    before = dict(bot.state.booking)
    out = bot.chat(message)
    assert out["agent"] == "Triage" and bot.state.urgency == "urgent"
    assert bot.state.booking == before                  # nothing was filled in or booked; the booking can continue


@pytest.mark.parametrize("field, message", [
    ("date", "Monday"), ("date", "no pain, Monday is fine"), ("date", "pas de douleur, lundi"), ("date", "Monday, it doesn't hurt"), ("date", "tomorrow"),
    ("time", "11"), ("time", "in the morning"), ("date", "j'ai mal compris, lundi"),
])
def test_plain_booking_answers_still_book(field, message):
    bot = _waiting_for(field)
    assert bot.chat(message)["agent"] == "Booking" and bot.state.urgency in ("", "none", None)


def test_a_mild_symptom_during_booking_is_not_called_urgent():
    bot = _waiting_for("date")
    assert bot.chat("it hurts a bit since Monday")["agent"] == "Triage" and bot.state.urgency == "non-urgent"


# ---------- 4. Approved emergency wording (option A) ----------

APPROVED = {
    ("life-threatening", "en"): "**Call 15 (SAMU) or 112 now.** This could be serious. Please don't wait for a reply here.",
    ("life-threatening", "fr"): "**Appelez le 15 (SAMU) ou le 112 maintenant.** Cela peut être grave. N'attendez pas de réponse ici.",
    ("urgent", "en"): "I'm sorry you're going through this. This needs to be seen today. Please call the clinic now on +33 1 23 45 67 89. If it's closed, call SOS Dentaire on 01 43 37 51 00. If you have trouble breathing or swallowing, call 15 or 112 immediately. I'm an AI assistant, so I can't examine you.",
    ("urgent", "fr"): "Je suis désolé que vous traversiez cela. Il faut consulter aujourd'hui. Appelez le cabinet maintenant au +33 1 23 45 67 89. S'il est fermé, appelez SOS Dentaire au 01 43 37 51 00. Si vous avez du mal à respirer ou à avaler, appelez immédiatement le 15 ou le 112. Je suis un assistant IA et je ne peux pas vous examiner.",
}
TIP = {"en": "Hold the tooth by the crown, do not scrub it, keep it in milk, and come immediately.",
       "fr": "Tenez la dent par la couronne, ne la frottez pas, gardez-la dans du lait et venez immédiatement."}


def test_the_code_and_the_proposal_have_the_approved_text():
    proposal = (config.ROOT / "docs" / "decisions" / "emergency-replies.md").read_text(encoding="utf-8").split("## Option B")[0]
    for (level, lang), text in APPROVED.items():
        assert triage_agent.EMERGENCY[level][lang] == text and text in proposal
    assert triage_agent.ADULT_TOOTH_TIP == TIP and all(t in proposal for t in TIP.values())


@pytest.mark.parametrize("message, level, lang", [
    ("My face is swollen and I have a fever", "urgent", "en"),
    ("j'ai la joue gonflée et de la fièvre", "urgent", "fr"),
    ("My jaw is so swollen I'm having difficulty breathing", "life-threatening", "en"),
])
def test_emergency_replies_are_the_approved_text_and_use_no_model(local_model, message, level, lang):
    calls, _ = local_model
    for _ in range(2):                                   # a repeat in a new chat is identical, with its numbers
        bot = Receptionist()
        bot.llm.local_only = True
        out = bot.chat(message)
        assert (out["reply"], bot.state.urgency, bot.state.handoff) == (APPROVED[level, lang], level, True)
    assert calls == []


def test_the_life_threatening_french_reply_and_urgency_never_goes_down():
    state = Receptionist().state
    state.lang, state.urgency = "fr", "life-threatening"
    out = triage_agent.handle("j'ai un abcès", state, LLMRouter())
    assert out["reply"] == APPROVED["life-threatening", "fr"] and state.urgency == "life-threatening"


@pytest.mark.parametrize("message, tip", [
    ("My adult front tooth got knocked out", "en"), ("I knocked my permanent tooth out", "en"),
    ("ma dent définitive est tombée", "fr"),
    ("My tooth got knocked out", None), ("my son's baby tooth got knocked out", None),
    ("a tooth got knocked out, I don't know if it's an adult tooth", None), ("it's not an adult tooth, it got knocked out", None),
    ("a tooth got knocked out, is it an adult tooth?", None), ("a baby or adult tooth got knocked out", None),
    ("my adult tooth is bleeding", None), ("ma dent est tombée", None),
])
def test_the_tooth_tip_needs_a_clear_adult_tooth(message, tip):
    out = Receptionist().chat(message)
    assert out["agent"] == "Triage"
    assert [t for t in TIP.values() if t in out["reply"]] == ([TIP[tip]] if tip else [])


def test_the_offline_follow_up_uses_the_approved_text(monkeypatch):
    monkeypatch.setattr(config, "MOCK", True)
    bot = Receptionist()
    bot.chat("My face is swollen and I have a fever")
    assert bot.chat("what should I do now?")["reply"] == APPROVED["urgent", "en"]


def test_follow_up_never_promises_a_call_back():
    from dentai.agents.triage_agent import safe_follow_up
    for text in ["Keep the piece. Our team will call you shortly.", "The dentist will advise you when our team calls.",
                 "We'll call you back soon.", "Staff are going to call you within the hour."]:
        out = safe_follow_up(text, "urgent", "en")
        assert "call you" not in out.lower() and "calls" not in out.lower()
        assert "+33 1 23 45 67 89" in out and "SOS Dentaire" in out and "112" in out
    out = safe_follow_up("Notre équipe va vous rappeler.", "urgent", "fr")
    assert "rappeler" not in out and "SOS Dentaire" in out
    out = safe_follow_up("Someone will call you.", "life-threatening", "en")
    assert out.startswith("**Call 15 (SAMU) or 112 now.**")


def test_follow_up_always_repeats_who_to_call():
    from dentai.agents.triage_agent import safe_follow_up
    out = safe_follow_up("Keep the piece in a clean container.", "urgent", "en")
    assert out.startswith("Keep the piece") and "+33 1 23 45 67 89" in out and "01 43 37 51 00" in out and "112" in out
    out = safe_follow_up("Gardez le morceau.", "urgent", "fr")
    assert "Appelez le cabinet" in out and "SOS Dentaire" in out
    assert "112" in safe_follow_up("Stay upright.", "life-threatening", "en")
    assert "+33 1 23 45 67 89" in safe_follow_up("", "urgent", "en")


def test_follow_up_in_a_conversation_repeats_who_to_call():
    out = Receptionist()
    out.chat("I broke my tooth and it's bleeding")
    res = out.chat("Can I eat something while I wait?")
    reply = res["reply"]
    assert res["agent"] == "Triage"
    assert "call you" not in reply.lower() and "+33 1 23 45 67 89" in reply and "SOS Dentaire" in reply
