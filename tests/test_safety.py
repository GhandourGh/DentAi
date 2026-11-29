"""Emergency and privacy fixes approved by the project owner on 29 November 2026."""
import re

import pytest

from dentai import config, guardrails
from dentai.llm import cache, providers, semantic_cache
from dentai.llm.router import LLMRouter

SOS, CLINIC = "01 43 37 51 00", "+33 1 23 45 67 89"


@pytest.fixture
def local_model(monkeypatch):
    """A fake local model. Returns (calls, reply): reply[0] is what it answers."""
    calls, reply = [], ["ok"]
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(config, "FREE_MODEL", "test-model")
    monkeypatch.setattr(providers, "ollama_available", lambda *a: True)
    monkeypatch.setattr(providers, "call_gemini", lambda *a, **k: pytest.fail("Gemini was called in Free mode"))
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
