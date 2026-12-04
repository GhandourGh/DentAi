"""Clinic plan: the Critic agent's qualitative review (inconsistencies, omissions, weak points, under-treated risks).
Offline: the model is replaced by a fake that returns fixed JSON, as in test_clinic_plan.py."""
import json
import os

os.environ["DENTAI_MOCK"] = "1"

import pytest  # noqa: E402

from dentai import config  # noqa: E402
from dentai.llm import providers, router  # noqa: E402
from dentai.llm.router import LLMRouter  # noqa: E402
from dentai.plan import agents, pipeline  # noqa: E402

BAKERY = ("Boulangerie Martin is a family bakery in Lyon with 3 shops. Goals: online pre-orders, a loyalty app, "
          "cut food waste by 30%. Budget about 40,000 EUR over 3 years.")


def _cloud(monkeypatch, critique_reply):
    """Gemini on, every agent answers from the reference plan except the Critic."""
    monkeypatch.setattr(config, "MOCK", False)
    prompts = {}

    def gemini(model, prompt, system="", json_mode=False, temperature=0.2):
        if "Critic" in system:
            prompts["critic"], prompts["critic_model"] = prompt, model
            return (critique_reply if isinstance(critique_reply, str) else json.dumps(critique_reply)), 900, 300
        key = next(k for k, s in (("case", "Planner"), ("canvas", "Canvas Analysis"), ("strategy", "Strategist"),
                                  ("roadmap", "Roadmap Generator")) if s in system)
        ref = {"case": {"case": dict(agents._ref("case"), organisation="Boulangerie Martin"), "queries": []},
               "canvas": {k: agents._ref(k) for k in ("why", "what", "how", "action_fields", "canvas")},
               "strategy": {k: agents._ref(k) for k in ("vision", "projects", "kpis")},
               "roadmap": {"projects": agents._ref("projects")}}[key]
        return json.dumps(ref), 100, 100
    monkeypatch.setattr(providers, "call_gemini", gemini)
    router._UNAVAILABLE.clear()
    return prompts


def test_findings_are_cleaned_sorted_and_capped(monkeypatch):
    reply = {"overall": "Solid structure, thin on food waste.", "findings": (
        [{"type": "Weak point", "severity": "low", "section": "kpis", "finding": "KPI X has no baseline.", "suggestion": "Add one."},
         {"type": "omission", "severity": "HIGH", "section": "Projects", "finding": "Food waste is a goal but no project targets it."},
         {"type": "something else", "severity": "critical", "section": "nowhere", "finding": "Odd point."},
         {"type": "risk", "severity": "medium", "section": "canvas", "finding": ""}]       # empty: dropped
        + [{"type": "inconsistency", "severity": "medium", "section": "budget", "finding": f"Point {i}"} for i in range(8)])}
    prompts = _cloud(monkeypatch, reply)
    plan = pipeline.generate(LLMRouter(cache_enabled=False), BAKERY)
    crit = plan["critique"]
    assert crit["status"] == "done" and crit["model"] == config.STRONG_MODEL == prompts["critic_model"]
    assert len(crit["findings"]) == 8
    assert crit["findings"][0] == {"type": "omission", "severity": "high", "section": "projects",
                                   "finding": "Food waste is a goal but no project targets it.", "suggestion": ""}
    odd = next(f for f in crit["findings"] if f["finding"] == "Odd point.")
    assert (odd["type"], odd["severity"], odd["section"]) == ("weak_point", "medium", "plan")
    severities = [f["severity"] for f in crit["findings"]]
    assert severities == sorted(severities, key=agents.SEVERITY.index)
    assert "## Critique" in pipeline.to_markdown(plan) and "HIGH · Omission" in pipeline.to_markdown(plan)


def test_the_critic_reads_the_case_the_plan_the_checks_and_the_reference_parts(monkeypatch):
    prompts = _cloud(monkeypatch, {"overall": "ok", "findings": []})
    plan = pipeline.generate(LLMRouter(cache_enabled=False), BAKERY)
    p = prompts["critic"]
    assert "cut food waste by 30%" in p                      # the case itself
    assert plan["projects"][0]["name"] in p and "code_checks" in p
    assert "reference_parts" in p
    assert all(n in p for n in plan["notes"] if "reference" in n)   # parts not generated from the case are shown to it


def test_the_critic_never_changes_the_plan(monkeypatch):
    _cloud(monkeypatch, {"overall": "Rewrite everything.", "findings": [{"type": "weak_point", "severity": "high",
                                                                          "section": "vision", "finding": "Vague vision."}]})
    with_critic = pipeline.generate(LLMRouter(cache_enabled=False), BAKERY)
    monkeypatch.setattr(config, "PLAN_CRITIQUE", False)
    without = pipeline.generate(LLMRouter(cache_enabled=False), BAKERY)
    keys = ("case", "why", "what", "how", "action_fields", "canvas", "vision", "projects", "kpis", "budget", "checks")
    assert {k: with_critic[k] for k in keys} == {k: without[k] for k in keys}
    assert without["critique"]["status"] == "disabled"


@pytest.mark.parametrize("reply, status", [("Looks good to me!", "invalid"), ({"findings": []}, "invalid")])
def test_an_unusable_review_is_reported_not_invented(monkeypatch, reply, status):
    _cloud(monkeypatch, reply)
    events = list(pipeline.run(LLMRouter(cache_enabled=False), BAKERY))
    crit = events[-1]["plan"]["critique"]
    assert crit["status"] == status and crit["findings"] == [] and crit["reason"]
    checks = [e for e in events if e["type"] == "stage_end" and e["step"] == "checks"][0]
    assert checks["status"] == "done" and checks["warnings"][0]["kind"] == "critique_unavailable"
    assert "Not available" in pipeline.to_markdown(events[-1]["plan"])


def test_mock_mode_has_no_critique():
    plan = pipeline.generate(LLMRouter())
    assert plan["critique"]["status"] == "mock" and plan["critique"]["findings"] == []
    assert "mock mode" in plan["critique"]["reason"]


def test_a_bare_list_is_read_where_one_list_is_expected(monkeypatch):
    rows = [{"name": p["name"], "investment": 1000, "running": 100, "start": 1, "end": 2, "milestones": [{"label": "Done", "quarter": 2}]}
            for p in agents._ref("projects")]
    findings = [{"type": "omission", "severity": "high", "section": "projects", "finding": "No waste project."}]

    def gemini(model, prompt, system="", json_mode=False, temperature=0.2):
        if "Roadmap Generator" in system:
            return json.dumps(rows), 10, 10                  # a list, not {"projects": [...]}
        if "Critic" in system:
            return json.dumps(findings), 10, 10              # a list, not {"overall": ..., "findings": [...]}
        if "Canvas Analysis" in system:
            return json.dumps([{"area": "Processes"}]), 10, 10   # several lists expected: a bare list stays unusable
        return "{}", 10, 10
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(providers, "call_gemini", gemini)
    router._UNAVAILABLE.clear()
    plan = pipeline.generate(LLMRouter(cache_enabled=False), BAKERY)
    assert not any("Roadmap Generator: no usable answer" in n for n in plan["notes"])
    assert plan["critique"]["status"] == "done" and plan["critique"]["findings"][0]["finding"] == "No waste project."
    assert any("unusable answer, used the reference analysis" in n for n in plan["notes"])


def test_a_rejected_answer_is_not_served_again_from_the_cache(monkeypatch):
    answers = iter(["Sure! Here is the plan you asked for.", json.dumps({"case": {"organisation": "Boulangerie Martin",
                                                                                "summary": "s"}, "queries": []})])
    seen = []

    def gemini(model, prompt, system="", json_mode=False, temperature=0.2):
        seen.append(system[:20])
        return next(answers), 10, 10
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(providers, "call_gemini", gemini)
    router._UNAVAILABLE.clear()
    first, _ = agents.planner(BAKERY, LLMRouter())            # cache on: the bad answer was saved, then forgotten
    second, _ = agents.planner(BAKERY, LLMRouter())
    assert first["case"]["organisation"] != "Boulangerie Martin"     # rejected, reference used
    assert second["case"]["organisation"] == "Boulangerie Martin"    # asked the model again, not the cache
    assert len(seen) == 2


def test_plan_steps_get_a_longer_gemini_deadline_than_the_chat(monkeypatch):
    deadlines = {}

    def gemini(model, prompt, system="", json_mode=False, temperature=0.2):
        deadlines[system[:25]] = providers._gemini_deadline.get()
        return "{}", 1, 1
    monkeypatch.setattr(config, "MOCK", False)
    monkeypatch.setattr(providers, "call_gemini", gemini)
    router._UNAVAILABLE.clear()
    llm = LLMRouter(cache_enabled=False)
    llm.complete("Canvas Analysis", "canvas", "p", mock=lambda: "{}", system="Canvas step")
    llm.complete("Chat", "chat", "p", mock=lambda: "hi", system="Chat step")
    assert deadlines == {"Canvas step": config.GEMINI_TIMEOUT_TASK["canvas"], "Chat step": None}   # None = GEMINI_TIMEOUT
    assert config.GEMINI_TIMEOUT_TASK["canvas"] > config.GEMINI_TIMEOUT
