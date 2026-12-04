"""Clinic plan "Behind the scenes": the trace events streamed by pipeline.run() and POST /clinic-plan.

Every check here looks at events produced by the real pipeline, router and retriever. Only the model providers
are replaced (as in test_clinic_plan.py), so no test needs Ollama, Gemini or a network.
"""
import json
import os
import threading

os.environ["DENTAI_MOCK"] = "1"

import pytest  # noqa: E402
import requests  # noqa: E402

from dentai import config  # noqa: E402
from dentai.llm import providers, router  # noqa: E402
from dentai.llm.router import LLMRouter  # noqa: E402
from dentai.plan import pipeline, retriever  # noqa: E402

STAGES = [s for s, _ in pipeline.STEPS]
BAKERY = ("Boulangerie Martin is a family bakery in Lyon with 3 shops and 18 staff. Orders are taken by phone. "
          "Goals: online pre-orders and a loyalty app. Budget about 40,000 EUR over 3 years.")
ANSWERS = {
    "plan": {"case": {"organisation": "Boulangerie Martin", "summary": "A bakery goes digital.", "goals": ["pre-orders"],
                      "constraints": ["About 40,000 EUR over 3 years"]}, "queries": ["online ordering for a bakery"]},
    "canvas": {"why": {"summary": "Customers want to order online [Wade 2015].", "drivers": []}},
    "strategy": {"vision": "Order bread at any hour.", "kpis": [{"name": "Online share", "baseline": "0%", "year1": "15%", "year3": "40%"}],
                 "projects": [{"name": "Data protection basics", "field": "Cloud and data", "objective": "GDPR", "kpi": "100% trained", "owner": "A"},
                              {"name": "Online pre-orders", "field": "Customer centricity", "objective": "x", "kpi": "15% of orders", "owner": "B"},
                              {"name": "Loyalty app", "field": "Digital marketing", "objective": "y", "kpi": "2,000 members", "owner": "C"}]},
    "roadmap": {"projects": []},
    "critique": {"overall": "The plan ignores food waste.", "findings": [
        {"type": "omission", "severity": "high", "section": "projects", "finding": "No project cuts food waste.",
         "suggestion": "Add a stock forecasting project."}]},
}


def _task(system: str) -> str:
    return next(t for t, s in (("plan", "Planner"), ("canvas", "Canvas Analysis"), ("strategy", "Strategist"),
                               ("roadmap", "Roadmap Generator"), ("critique", "Critic")) if s in system)


@pytest.fixture
def local(monkeypatch):
    """Local mode with a working Ollama; Gemini must never be called."""
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(config, "FREE_MODEL", "qwen2.5:7b")
    monkeypatch.setattr(providers, "call_gemini", lambda *a, **k: pytest.fail("Gemini called in Local mode"))
    monkeypatch.setattr(providers, "ollama_available", lambda *a: True)
    monkeypatch.setattr(providers, "call_ollama", lambda m, p, system="", *a, **k: (json.dumps(ANSWERS[_task(system)]), 120, 40))
    router._UNAVAILABLE.clear()
    yield
    router._UNAVAILABLE.clear()


def _run(llm, case=None):
    return list(pipeline.run(llm, case))


def _of(events, kind, step=None):
    return [e for e in events if e["type"] == kind and (step is None or e["step"] == step)]


def test_every_event_has_the_header_and_stages_are_in_order():
    events = _run(LLMRouter())
    assert events[0]["type"] == "run_start" and events[-1]["type"] == "result"
    assert all(e["v"] == pipeline.PROTOCOL and e["run_id"] == events[0]["run_id"] for e in events)
    seqs = [e["seq"] for e in events]
    assert seqs == sorted(seqs) and len(set(seqs)) == len(seqs)
    assert [e["step"] for e in _of(events, "stage_start")] == STAGES == [e["step"] for e in _of(events, "stage_end")]
    for s in STAGES:                                     # everything about a stage arrives between its start and end
        idx = [i for i, e in enumerate(events) if e["step"] == s]
        assert events[idx[0]]["type"] == "stage_start" and events[idx[-1]]["type"] == "stage_end"
    end = _of(events, "stage_end", "planner")[0]
    assert {"elapsed_ms", "calls", "notes"} <= set(end)  # the keys the page read before the trace existed


def test_mock_mode_is_reported_as_mock_never_as_a_model():
    events = _run(LLMRouter())
    start = events[0]
    assert start["mock_mode"] is True and start["mock_reason"]
    for e in _of(events, "llm_end"):
        assert e["tier"] == "mock" and e["model"] == "mock" and e["provider"].startswith("Mock") and e["outcome"] == "mock"
    t = events[-1]["totals"]
    assert (t["mock_answers"], t["local_calls"], t["cloud_calls"], t["input_tokens"]) == (5, 0, 0, 0)   # 4 agents + Critic
    assert all(e["mock"] for e in _of(events, "stage_end") if e["step"] != "retrieval")
    assert events[-1]["plan"]["critique"]["status"] == "mock" and not events[-1]["plan"]["critique"]["findings"]


def test_python_stages_report_no_model(monkeypatch, local):
    monkeypatch.setattr(config, "PLAN_CRITIQUE", False)      # without the Critic, the checks are code only
    events = _run(LLMRouter(local_only=True, cache_enabled=False))
    for s in ("retrieval", "checks"):
        end = _of(events, "stage_end", s)[0]
        assert end["engine"] == "python" and end["models"] == [] and end["calls"] == []
        assert not [e for e in events if e["step"] == s and e["type"].startswith("llm_")]
    assert events[-1]["plan"]["critique"]["status"] == "disabled"


def test_local_mode_reports_the_local_model_that_answered(local):
    events = _run(LLMRouter(local_only=True, cache_enabled=False), BAKERY)
    ends = _of(events, "llm_end")
    assert len(ends) == 5
    for e in ends:
        assert (e["tier"], e["model"], e["provider"], e["outcome"]) == ("local", "qwen2.5:7b", "Ollama", "ok")
        assert e["cost_usd"] == 0 and e["tokens_measured"] is True and (e["input_tokens"], e["output_tokens"]) == (120, 40)
    t = events[-1]["totals"]
    assert (t["local_calls"], t["cloud_calls"], t["mock_answers"], t["failed_calls"]) == (5, 0, 0, 0)
    assert t["input_tokens"] == 600 and t["cost_usd"] == 0
    planner = _of(events, "stage_end", "planner")[0]
    assert planner["status"] == "done" and planner["output"]["organisation"] == "Boulangerie Martin"
    assert planner["output"]["case_source"] == "user" and planner["models"][0]["model"] == "qwen2.5:7b"
    assert events[-1]["plan"]["case"]["organisation"] == "Boulangerie Martin"


def test_reference_data_is_flagged_with_its_cause(local):
    """The canvas answer above has no piano, agility, fields or canvas: each part filled from the reference says so."""
    events = _run(LLMRouter(local_only=True, cache_enabled=False), BAKERY)
    canvas = _of(events, "stage_end", "canvas")[0]
    kinds = {w["kind"] for w in canvas["warnings"]}
    assert canvas["status"] == "done" and canvas["degraded"] and kinds == {"reference_fallback"}
    assert all("answered with JSON" in w["cause"] for w in canvas["warnings"])
    assert any("digitization piano" in f for f in events[-1]["fallbacks"])


def test_events_arrive_while_the_model_is_still_working(monkeypatch, local):
    """The page must see llm_start before the call returns, not after the whole pipeline."""
    release, seen_start = threading.Event(), threading.Event()

    def slow(m, p, system="", *a, **k):
        if not release.wait(3):
            raise TimeoutError("llm_start did not reach the reader while the call was running")
        return json.dumps(ANSWERS[_task(system)]), 1, 1
    monkeypatch.setattr(providers, "call_ollama", slow)
    outcome = None
    for ev in pipeline.run(LLMRouter(local_only=True, cache_enabled=False)):
        if ev["type"] == "llm_start" and ev["step"] == "planner":
            seen_start.set()
            release.set()          # only now may the model "finish"
        if ev["type"] == "llm_end" and ev["step"] == "planner":
            assert seen_start.is_set()
            outcome = ev["outcome"]
    assert outcome == "ok"         # the call finished because the reader had already seen it start


def test_ollama_down_is_an_error_not_a_qwen_answer(monkeypatch):
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(config, "FREE_MODEL", "qwen2.5:7b")
    monkeypatch.setattr(providers, "ollama_available", lambda *a: False)

    def refused(*a, **k):
        raise requests.ConnectionError("connection refused")
    monkeypatch.setattr(providers.requests, "get", refused)
    monkeypatch.setattr(providers, "call_gemini", lambda *a, **k: pytest.fail("Gemini called in Local mode"))
    router._UNAVAILABLE.clear()
    events = _run(LLMRouter(local_only=True, cache_enabled=False), BAKERY)
    checks = _of(events, "stage_end", "checks")[0]          # the code checks ran: no review is a warning, not a failure
    assert checks["status"] == "done" and checks["warnings"][0]["kind"] == "critique_unavailable"
    assert events[-1]["plan"]["critique"]["status"] == "no_answer"
    for s in ("planner", "canvas", "strategist", "roadmap"):
        end = _of(events, "stage_end", s)[0]
        assert end["status"] == "failed" and end["error"]["kind"] == "model_unavailable"
        assert "not reachable" in end["error"]["message"]
        assert all(m["tier"] == "mock" for m in end["models"])
    assert all(e["tier"] != "local" for e in _of(events, "llm_end"))     # no "ok" from Qwen anywhere
    un = _of(events, "llm_unavailable")
    assert len(un) == 5 and all(e["model"] == "qwen2.5:7b" and e["provider"] == "Ollama" for e in un)
    assert all(e["fallback"] for e in _of(events, "llm_start"))            # the mock answers are labelled fallbacks
    planner = _of(events, "stage_end", "planner")[0]
    assert planner["warnings"][0]["kind"] == "reference_fallback" and "no model answered" in planner["warnings"][0]["cause"]
    assert events[-1]["totals"]["local_calls"] == 0 and events[-1]["totals"]["skipped_providers"] == 5


def test_model_not_installed_names_the_fix(monkeypatch):
    monkeypatch.setattr(config, "FREE_MODEL", "qwen2.5:7b")

    class Tags:
        ok, status_code = True, 200

        def json(self):
            return {"models": [{"name": "llama3:8b"}]}
    monkeypatch.setattr(providers.requests, "get", lambda *a, **k: Tags())
    reason = providers.ollama_problem("qwen2.5:7b")
    assert "not installed" in reason and "llama3:8b" in reason and "ollama pull qwen2.5:7b" in reason
    monkeypatch.setattr(config, "FREE_MODEL", "")
    monkeypatch.setattr(config, "LOCAL_MODEL", "")
    assert "no local model configured" in providers.ollama_problem("")


@pytest.mark.parametrize("err, kind", [(TimeoutError("the local model took longer than 150 s"), "timeout"),
                                       (RuntimeError("Ollama: model 'qwen2.5:7b' not found"), "model_not_installed")])
def test_provider_errors_are_classified(monkeypatch, local, err, kind):
    def boom(*a, **k):
        raise err
    monkeypatch.setattr(providers, "call_ollama", boom)
    events = _run(LLMRouter(local_only=True, cache_enabled=False))
    errors = [e for e in _of(events, "llm_end") if e["outcome"] == "error"]
    assert errors and errors[0]["error_kind"] == kind and errors[0]["tier"] == "local"
    assert _of(events, "stage_end", "planner")[0]["status"] == "failed"
    assert events[-1]["totals"]["failed_calls"] >= 1


def test_invalid_json_fails_the_stage(monkeypatch, local):
    monkeypatch.setattr(providers, "call_ollama", lambda *a, **k: ("Sure! The bakery should go digital.", 10, 8))
    events = _run(LLMRouter(local_only=True, cache_enabled=False))
    assert {e["result"] for e in _of(events, "output_check")} == {"invalid_json"}
    canvas = _of(events, "stage_end", "canvas")[0]
    assert canvas["status"] == "failed" and canvas["error"]["kind"] == "invalid_output"
    assert "not with a JSON object" in canvas["warnings"][0]["cause"]


def test_retrieval_reports_ranks_scores_and_what_was_left_out():
    events = _run(LLMRouter())
    start, end = _of(events, "retrieval_start")[0], _of(events, "retrieval_end")[0]
    queries = _of(events, "retrieval_query")
    assert len(queries) == len(start["queries"]) and [q["index"] for q in queries] == list(range(1, len(queries) + 1))
    hits = end["hits"]
    assert [h["rank"] for h in hits] == list(range(1, len(hits) + 1))
    limit = events[0]["context_limit"]
    assert all(h["status"] == ("in_prompt" if h["rank"] <= limit else "retrieved_not_in_prompt") for h in hits)
    assert all(h["excerpt"] and h["selected_by"] and h["rrf"] for h in hits)
    hit_ids = {h["id"] for h in hits}
    assert all(n["id"] not in hit_ids and n["status"] == "considered_not_selected" for n in end["not_selected"])
    plan = events[-1]["plan"]
    assert [s["heading"] for s in plan["sources"]] == [h["heading"] for h in hits]   # the panel shows what the plan used
    pdfs_missing = not retriever._pdf_files()
    assert any(d["source"].endswith(".pdf") for d in end["missing_documents"]) == pdfs_missing
    rag = _of(events, "stage_end", "canvas")[0]["output"]["rag"]
    assert rag["chunks_in_prompt"] == min(len(hits), limit)


def test_a_failing_stage_keeps_the_trace_and_skips_the_rest(monkeypatch):
    def broken(*a, **k):
        raise RuntimeError("vector store unreadable")
    monkeypatch.setattr(retriever, "retrieve_many", broken)
    events = []
    with pytest.raises(RuntimeError, match="vector store unreadable"):
        for ev in pipeline.run(LLMRouter()):
            events.append(ev)
    assert _of(events, "stage_end", "planner")[0]["status"] == "done"
    failed = _of(events, "stage_end", "retrieval")[0]
    assert failed["status"] == "failed" and failed["error"]["kind"] == "retrieval_failure"
    assert "vector store unreadable" in failed["error"]["message"]
    skipped = [e for e in _of(events, "stage_end") if e["status"] == "skipped"]
    assert [e["step"] for e in skipped] == ["canvas", "strategist", "roadmap", "checks"]
    assert all("Retrieval stage failed" in e["reason"] for e in skipped)


def test_api_ends_a_failed_run_with_the_failed_stage(monkeypatch):
    from fastapi.testclient import TestClient
    from api.main import app

    def broken(*a, **k):
        raise RuntimeError("vector store unreadable")
    monkeypatch.setattr(retriever, "retrieve_many", broken)
    lines = [json.loads(x) for x in TestClient(app).post("/clinic-plan", json={}).text.strip().splitlines()]
    last = lines[-1]
    assert last["type"] == "run_failed" and last["step"] == "error" and last["failed_stage"] == "retrieval"
    assert last["run_id"] == lines[0]["run_id"] and "vector store unreadable" in last["error"]
    assert [e["step"] for e in lines if e.get("type") == "stage_end"] == STAGES      # the trace before the failure is kept


def test_second_run_shows_cache_hits(local):
    first = _run(LLMRouter(local_only=True))
    second = _run(LLMRouter(local_only=True))
    assert first[-1]["totals"]["cache_misses"] == 5 and first[-1]["totals"]["cache_hits"] == 0
    hits = [e for e in _of(second, "llm_end") if e["outcome"] == "cache_hit"]
    assert len(hits) == 5 and all(e["cost_usd"] == 0 and e["model"] == "qwen2.5:7b" for e in hits)
    assert second[-1]["totals"]["cache_hits"] == 5 and second[-1]["totals"]["local_calls"] == 0


def test_cloud_mode_reports_gemini_tiers_and_estimated_cost(monkeypatch):
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(providers, "call_gemini", lambda model, p, system="", *a, **k: (json.dumps(ANSWERS[_task(system)]), 1000, 200))
    monkeypatch.setattr(providers, "call_ollama", lambda *a, **k: pytest.fail("the cloud run should not need Ollama"))
    router._UNAVAILABLE.clear()
    events = _run(LLMRouter(cache_enabled=False), BAKERY)
    tiers = {e["step"]: (e["tier"], e["model"], e["provider"]) for e in _of(events, "llm_end")}
    assert tiers["planner"] == ("cheap", config.CHEAP_MODEL, "Google Gemini")
    assert tiers["canvas"] == ("strong", config.STRONG_MODEL, "Google Gemini")
    assert tiers["checks"] == ("strong", config.STRONG_MODEL, "Google Gemini")         # the Critic
    assert all(e["cost_usd"] > 0 for e in _of(events, "llm_end"))
    t = events[-1]["totals"]
    assert t["cloud_calls"] >= 5 and t["local_calls"] == 0 and t["cost_usd"] > 0
    assert events[0]["mode"] == "cloud" and events[0]["stages"][2]["planned_route"]["tier"] == "strong"


def test_receptionist_router_is_unchanged_without_a_trace_hook(local):
    llm = LLMRouter(local_only=True, cache_enabled=False)
    assert llm.on_call is None
    res = llm.complete("Planner", "plan", "case", mock=lambda: "{}", system="Planner", json_mode=True)
    assert (res.model, res.tier) == ("qwen2.5:7b", "local") and len(llm.session_log) == 1
