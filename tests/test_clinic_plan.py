"""Clinic plan page: the digital transformation roadmap built from the course papers. Offline (mock mode)."""
import json
import re
import os

os.environ["DENTAI_MOCK"] = "1"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from dentai import config  # noqa: E402
from dentai.llm import providers, router  # noqa: E402
from dentai.llm.router import LLMRouter  # noqa: E402
from dentai.plan import agents, frameworks as fw, pipeline, retriever  # noqa: E402


def test_papers_have_their_own_index():
    assert config.DT_VECTORSTORE_DIR != config.VECTORSTORE_DIR
    labels = {h["label"] for h in retriever.retrieve("seven action fields customer centricity digital marketing")}
    assert "Peter 2018" in labels
    assert retriever.retrieve("strategic purpose operational pillars privacy protection")[0]["label"] == "Elia et al. 2024"
    assert any(h["label"] == "Wade 2015" for h in retriever.retrieve("why transform hyperawareness fast execution"))


def test_receptionist_search_does_not_see_the_papers():
    from dentai.rag.retriever import retrieve
    assert all(not h["source"].startswith(("01_wade", "03_elia")) for h in retrieve("digitization piano hyperawareness"))


def test_mock_plan_is_complete_and_passes_checks():
    plan = pipeline.generate(LLMRouter())
    assert [w["area"] for w in plan["what"]] == fw.PIANO
    assert [a["field"] for a in plan["action_fields"]] == fw.ACTION_FIELDS
    assert len(plan["canvas"]) == 10 and len(plan["how"]) == 3
    assert {p["field"] for p in plan["projects"]} == set(fw.ACTION_FIELDS)
    assert plan["budget"] == {"investment": 45000, "running_per_year": 10000, "three_year_total": 59200, "currency": "EUR"}
    assert all(c["ok"] for c in plan["checks"]), plan["checks"]
    assert {"Wade 2015", "Peter 2018", "Elia et al. 2024", "Peter 2024"} <= set(plan["papers"])
    md = pipeline.to_markdown(plan)
    assert "## The 7 action fields (Peter 2018)" in md and "59,200 EUR over 3 years" in md


def test_steps_are_streamed_in_order():
    steps = [e["step"] for e in pipeline.run(LLMRouter()) if e.get("status") != "running"]
    assert steps == ["planner", "retrieval", "canvas", "strategist", "roadmap", "checks", "result"]


def _fake_models(monkeypatch, answers: dict, tiers=None):
    """Pretend Gemini is on; answers[task] is the JSON text the model returns."""
    monkeypatch.setattr(config, "MOCK", False)
    seen = []

    def gemini(model, prompt, system="", json_mode=False, temperature=0.2):
        task = next(t for t, s in (("plan", "Planner"), ("canvas", "Canvas Analysis"), ("strategy", "Strategist"),
                                   ("roadmap", "Roadmap Generator")) if s in system)
        seen.append((task, model))
        reply = answers.get(task, "{}")
        return (reply(model) if callable(reply) else reply), 10, 10
    monkeypatch.setattr(providers, "call_gemini", gemini)
    router._UNAVAILABLE.clear()
    return seen


def test_routing_strong_for_analysis_cheap_for_layout(monkeypatch):
    seen = _fake_models(monkeypatch, {})
    pipeline.generate(LLMRouter(cache_enabled=False))
    models = {}
    for task, model in seen:
        models.setdefault(task, model)      # first call per step ("{}" for the roadmap is then escalated)
    assert models["plan"] == config.CHEAP_MODEL and models["roadmap"] == config.CHEAP_MODEL
    assert models["canvas"] == config.STRONG_MODEL and models["strategy"] == config.STRONG_MODEL


def test_bad_model_output_is_repaired_or_replaced(monkeypatch):
    canvas = {"why": {"summary": "Patients want 24/7 answers [Wade 2015] [Made Up 2099]", "drivers": []},
              "what": [{"area": "processes", "today": 9, "target": "4"}],
              "action_fields": [{"field": "customer-centricity", "today": "phone", "action": "chat"}]}
    seen = _fake_models(monkeypatch, {"plan": "not json", "canvas": json.dumps(canvas),
                                      "strategy": json.dumps({"projects": [{"name": "Only one"}]})})
    plan = pipeline.generate(LLMRouter(cache_enabled=False))
    assert plan["what"][3] == {"area": "Processes", "today": 5, "target": 4, "change": ""}   # name fixed, score clamped
    assert len(plan["what"]) == 7 and plan["action_fields"][0]["action"] == "chat"
    assert "[Made Up 2099]" not in plan["why"]["summary"] and "[Wade 2015]" in plan["why"]["summary"]
    assert plan["projects"][0]["name"] == fw.REFERENCE["projects"][0]["name"]   # 1 project is not a roadmap
    assert any("Planner" in n for n in plan["notes"]) and any("Strategist" in n for n in plan["notes"])
    # the cheap roadmap answer ("{}") was unusable, so it was retried once on the strong model
    assert [m for t, m in seen if t == "roadmap"] == [config.CHEAP_MODEL, config.STRONG_MODEL]


def test_checks_flag_problems():
    plan = pipeline.generate(LLMRouter())
    plan["projects"] = [dict(p) for p in plan["projects"][2:]]          # drop the privacy project and the pilot
    plan["projects"][0]["kpi"] = "happier patients"
    plan["projects"][0]["investment"] = 200000
    plan["budget"] = agents.budget(plan["projects"])
    plan["vision"] += " [Imaginary 2030]"
    checks = {c["name"]: c for c in agents.check(plan, {"Wade 2015", "Peter 2018", "Elia et al. 2024", "Peter 2024"})}
    assert not checks["Every project has a measurable KPI"]["ok"]
    assert not checks["Within the case budget"]["ok"]
    assert not checks["Privacy and safety work starts first"]["ok"]
    assert "Imaginary 2030" in checks["Citations point to retrieved papers"]["detail"]
    assert "Customer centricity" in checks["All 7 action fields have a project"]["detail"]


def test_schedule_is_repaired():
    notes = []
    rows = agents._schedule([{"name": "A", "field": "Cloud and data", "objective": "", "kpi": "1", "owner": ""}],
                            {"projects": [{"name": "a", "investment": "12,000 €", "running": -5, "start": 9, "end": 3,
                                           "milestones": [{"label": "x", "quarter": 40}]}]}, notes)
    assert rows[0]["investment"] == 12000 and rows[0]["running"] == 0
    assert (rows[0]["start"], rows[0]["end"]) == (3, 9) and rows[0]["milestones"][0]["quarter"] == 9
    assert notes


def test_free_mode_never_calls_gemini(monkeypatch):
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(config, "FREE_MODEL", "qwen2.5:7b")
    monkeypatch.setattr(providers, "call_gemini", lambda *a, **k: pytest.fail("Gemini called in Free mode"))
    monkeypatch.setattr(providers, "ollama_available", lambda *a: True)
    timeouts = []
    monkeypatch.setattr(providers, "call_ollama", lambda *a, **k: timeouts.append(k.get("total_timeout")) or ("{}", 1, 1))
    router._UNAVAILABLE.clear()
    plan = pipeline.generate(LLMRouter(local_only=True, cache_enabled=False))
    assert len(plan["projects"]) == 7 and min(timeouts) >= 150   # long steps get a longer local time limit


def test_api_streams_the_plan():
    from api.main import app
    client = TestClient(app)
    lines = [json.loads(x) for x in client.post("/clinic-plan", json={}).text.strip().splitlines()]
    # Trace protocol v1: a run header comes first; the stage lines keep their original "step"/"status" keys.
    assert lines[0]["type"] == "run_start" and lines[0]["status"] == "running"
    assert {k: lines[1][k] for k in ("step", "status", "type")} == {"step": "planner", "status": "running", "type": "stage_start"}
    plan = lines[-1]["plan"]
    assert plan["mode"] == "free" and plan["cost_usd"] == 0 and plan["markdown"].startswith("# Digital transformation plan")
    assert "Dental Clinic" in client.get("/clinic-plan/case").json()["case"]
    assert client.post("/clinic-plan", json={"case": "x" * 9000}).status_code == 422


def test_receptionist_unchanged():
    from dentai.orchestrator import Receptionist
    assert Receptionist().chat("What are your opening hours on Saturday?")["agent"] == "Info"


def test_small_local_model_answers_are_used(monkeypatch):
    """Shapes qwen2.5:7b really sent on the Mac: numbered dicts instead of lists, one object for "how",
    6 projects with no privacy or New technologies project, and the roadmap call failing."""
    canvas = {"why": {"summary": "Patients want 24/7 answers.", "drivers": []},
              "what": {str(i + 1): {"area": a, "today": 2, "target": 4, "change": "x"} for i, a in enumerate(fw.PIANO)},
              "how": {"capability": "Hyperawareness", "text": "Watch the logs."},
              "action_fields": {"1": {"field": "Customer centricity", "today": 2, "action": "24/7 chat"}}}
    fields = [f for f in fw.ACTION_FIELDS if f != "New technologies"]
    strategy = {"vision": "A digital clinic.", "kpis": [{"name": "No-shows", "baseline": "10%", "year1": "8%", "year3": "5%"}],
                "projects": [{"name": f"Project {i}", "field": f, "objective": "o", "kpi": f"{i}0% better", "owner": "x"}
                             for i, f in enumerate(fields, 1)]}
    answers = {"canvas": json.dumps(canvas), "strategy": json.dumps(strategy)}

    def ollama(model, prompt, system="", *a, **k):
        task = next(t for t, s in (("plan", "Planner"), ("canvas", "Canvas Analysis"), ("strategy", "Strategist"),
                                   ("roadmap", "Roadmap Generator")) if s in system)
        if task == "roadmap":
            raise TimeoutError("busy")
        return answers.get(task, "{}"), 1, 1
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(providers, "ollama_available", lambda *a: True)
    monkeypatch.setattr(providers, "call_ollama", ollama)
    router._UNAVAILABLE.clear()
    plan = pipeline.generate(LLMRouter(local_only=True, cache_enabled=False))
    router._UNAVAILABLE.clear()

    assert [w["change"] for w in plan["what"]] == ["x"] * 7                      # the model's piano was kept
    assert plan["how"][0]["text"] == "Watch the logs." and plan["action_fields"][0]["action"].startswith("24/7 chat")
    names = [p["name"] for p in plan["projects"]]
    assert names[0] == "Safety and privacy foundation" and "Go-live on the website" in names
    assert sum(n.startswith("Project ") for n in names) == 6
    assert any("rule" in n for n in plan["notes"])                              # roadmap fell back, and says so
    mine = [p for p in plan["projects"] if p["name"].startswith("Project ")]
    assert len({(p["investment"], p["start"]) for p in mine}) > 1               # no identical placeholder rows
    checks = {c["name"]: c for c in plan["checks"]}
    assert checks["All 7 action fields have a project"]["ok"] and checks["Privacy and safety work starts first"]["ok"]
    assert "quarter" not in checks["Citations point to retrieved papers"]["detail"]


def test_citations_budget_and_currency_are_tidied():
    """From a real Gemini plan: canvas rows citing [Peter 2018], clinic numbers cited to [Wade 2015], a $ amount,
    and 67,500 EUR against a 65,000 EUR budget passing the check."""
    plan = pipeline.generate(LLMRouter())
    plan["canvas"][0]["text"] = "Safe 24/7 help in three languages within a 65,000 EUR budget [Peter 2018]."
    plan["canvas"][6]["text"] = "Keep $0.003 cost per message [Peter 2018]."
    plan["why"]["drivers"][0]["text"] = "Patients expect 24/7 service in 3 languages [Wade 2015]."
    plan["how"][0]["text"] = "Watch trends and patient feedback [Wade 2015]."
    plan = agents.tidy_plan(plan)
    assert plan["canvas"][0]["text"] == "Safe 24/7 help in three languages within a 65,000 EUR budget. [Clinic case] [Elia et al. 2024]"
    assert plan["canvas"][6]["text"] == "Keep 0.003 EUR cost per message. [Clinic case] [Elia et al. 2024]"
    assert plan["why"]["drivers"][0]["text"].endswith("[Clinic case] [Wade 2015]")
    assert plan["how"][0]["text"] == "Watch trends and patient feedback. [Wade 2015]"
    assert "$" not in json.dumps(plan)
    assert all(re.fullmatch(r"\d", str(w["today"])) for w in plan["what"])     # scores untouched

    over = [dict(p, investment=p["investment"] * 1.3) for p in plan["projects"]]
    plan["budget"] = agents.budget(over)
    plan["projects"] = over
    checks = {c["name"]: c for c in agents.check(plan, set(plan["papers"]) | {"Clinic case"})}
    assert not checks["Within the case budget"]["ok"]                          # no 10% tolerance any more
    notes = []
    fitted = agents.fit_budget(over, 65000, notes)
    assert agents.budget(fitted)["three_year_total"] <= 65000 and "scaled down" in notes[0]


@pytest.mark.skipif(not retriever._pdf_files(),
                    reason="framework PDFs (corpus.zip) not copied into data/")
def test_original_papers_from_corpus_zip_are_indexed():
    for query, label in (("hyperawareness informed decision making fast execution", "Wade 2015"),
                         ("operational pillars process people platform partners", "Elia et al. 2024")):
        hits = retriever.retrieve(query, k=8)
        assert any(h["label"] == label and h["heading"].startswith("original paper, p.") for h in hits)


def test_a_slow_availability_check_is_retried_soon(monkeypatch):
    """On the Mac, /api/tags right after a 3-minute answer once looked like "no model" for 30 s, so the Strategist
    and Roadmap silently used the rules. A "no" is now rechecked after 5 s, with a 3 s timeout."""
    import time
    calls = []

    class Tags:
        ok = True

        def json(self):
            return {"models": [{"name": "qwen2.5:7b"}]}
    monkeypatch.setattr(providers.requests, "get", lambda url, timeout: calls.append(timeout) or Tags())
    providers._ollama_checked["qwen2.5:7b"] = (time.time() - 6, False)
    assert providers.ollama_available("qwen2.5:7b") and calls == [3]
    providers._ollama_checked.pop("qwen2.5:7b", None)


def test_privacy_work_is_moved_first():
    """Real Free run: 'Enhance Data Security' was planned for Q5-Q8 after the receptionist went live in Q1."""
    rows = [{"name": "Implement AI Receptionist", "field": "New technologies", "objective": "", "start": 1, "end": 4,
             "milestones": [{"label": "Live", "quarter": 4}]},
            {"name": "Enhance Data Security", "field": "Cloud and data", "objective": "", "start": 5, "end": 8,
             "milestones": [{"label": "Audit", "quarter": 7}]}]
    notes = []
    agents.privacy_first(rows, notes)
    assert (rows[1]["start"], rows[1]["end"], rows[1]["milestones"][0]["quarter"]) == (1, 4, 3) and notes


def test_canvas_element_under_group_is_kept():
    """qwen2.5:7b on the Mac put the canvas element in "group" and a made-up label in "element"."""
    notes = []
    items = {"1": {"group": "Purpose", "element": "Customer", "text": "Improve patient service."},
             "9": {"group": "Protection", "element": "Data", "text": "Protect patient data."}}
    elements = [e for _, e in fw.CANVAS]
    out = agents._fill_list(items, "element", elements, fw.REFERENCE["canvas"], notes, "canvas elements")
    assert out[0]["element"] == "Purpose" and out[0]["text"] == "Improve patient service."
    assert next(i for i in out if i["element"] == "Protection")["text"] == "Protect patient data."
    assert "8 of 10 missing" in notes[0]
