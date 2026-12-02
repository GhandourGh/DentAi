"""Clinic plan: the clinic's digital transformation roadmap through DentAi, built from the framework papers.

run() yields one event per step so the page can show progress:
  {"step": "planner" | "retrieval" | "canvas" | "strategist" | "roadmap" | "checks", "status": "running" | "done", ...}
and finally {"step": "result", "plan": {...}}.
"""
import re
import time
from dataclasses import asdict
from typing import Iterator

from dentai import config
from dentai.llm.router import LLMRouter
from dentai.plan import agents, retriever
from dentai.plan.frameworks import SOURCES

STEPS = [("planner", "Planner"), ("retrieval", "Retrieval"), ("canvas", "Canvas Analysis"),
         ("strategist", "Strategist"), ("roadmap", "Roadmap Generator"), ("checks", "Checks")]


def case_text() -> str:
    text = (config.DT_CORPUS_DIR / "05_dentai_clinic_case.md").read_text(encoding="utf-8")
    return re.sub(r"\n*<!--.*?-->\n*", "\n\n", text, flags=re.S).strip()


def run(llm: LLMRouter, case: str | None = None) -> Iterator[dict]:
    case = (case or "").strip() or case_text()
    notes: list[str] = []
    t_start = time.perf_counter()

    def step(name, fn):
        before, t0 = len(llm.session_log), time.perf_counter()
        yield {"step": name, "status": "running"}
        out, step_notes = fn()
        notes.extend(step_notes)
        calls = [asdict(r) for r in llm.session_log[before:]]
        yield {"step": name, "status": "done", "elapsed_ms": round((time.perf_counter() - t0) * 1000),
               "calls": calls, "notes": step_notes}
        return out

    planned = yield from step("planner", lambda: agents.planner(case, llm))

    def _retrieve():
        return retriever.retrieve_many(planned["queries"], k=3), []
    hits = yield from step("retrieval", _retrieve)
    known = {h["label"] for h in hits} | {"Clinic case"}   # the case itself is always in the prompt
    small = llm.local_only or config.MOCK            # a laptop model reads less
    context = retriever.format_context(hits, limit=6 if small else 12)

    analysis = yield from step("canvas", lambda: agents.canvas_analysis(case, context, llm))
    strategy = yield from step("strategist", lambda: agents.strategist(planned["case"], analysis, context, llm))
    projects = yield from step("roadmap", lambda: agents.roadmap_generator(planned["case"], strategy, llm))

    plan = {"case": planned["case"], "queries": planned["queries"], **analysis, "vision": strategy["vision"],
            "projects": projects, "kpis": strategy["kpis"], "budget": agents.budget(projects)}
    plan = agents.tidy_plan(plan)

    def _check():
        return agents.check(plan, known), []
    checks = yield from step("checks", _check)
    plan = agents.strip_unknown_citations(plan, known)
    plan["checks"] = checks
    plan["notes"] = notes
    plan["sources"] = [{"label": h["label"], "source": h["source"], "heading": h["heading"], "text": h["text"],
                        "distance": h["distance"], "bm25": h["bm25"]} for h in hits]
    plan["papers"] = sorted({SOURCES.get(h["source"], h["source"]) for h in hits})
    plan["elapsed_ms"] = round((time.perf_counter() - t_start) * 1000)
    yield {"step": "result", "plan": plan}


def generate(llm: LLMRouter, case: str | None = None) -> dict:
    """The whole plan at once (tests, scripts)."""
    for event in run(llm, case):
        if event["step"] == "result":
            return event["plan"]
    raise RuntimeError("the plan pipeline ended without a result")


def to_markdown(plan: dict) -> str:
    """A plain export of the plan, for the report or for staff."""
    L = [f"# Digital transformation plan: {plan['case']['organisation']}", "", plan["case"]["summary"], "",
         "## Why transform (Wade 2015)", plan["why"]["summary"], ""]
    L += [f"- **{d['driver']}**: {d['text']}" for d in plan["why"].get("drivers", [])]
    L += ["", "## What to transform: digitization piano (Wade 2015)", "", "| Area | Today | Target | What changes |", "|---|---|---|---|"]
    L += [f"| {w['area']} | {w['today']} | {w['target']} | {w['change']} |" for w in plan["what"]]
    L += ["", "## How to transform: digital business agility (Wade 2015)"]
    L += [f"- **{h['capability']}**: {h['text']}" for h in plan["how"]]
    L += ["", "## The 7 action fields (Peter 2018)", "", "| Field | Today | Action |", "|---|---|---|"]
    L += [f"| {a['field']} | {a['today']} | {a['action']} |" for a in plan["action_fields"]]
    L += ["", "## Canvas (Elia et al. 2024)", "", "| Group | Element | DentAi |", "|---|---|---|"]
    L += [f"| {c['group']} | {c['element']} | {c['text']} |" for c in plan["canvas"]]
    L += ["", "## Digital vision", plan["vision"], "", "## Roadmap (Peter 2024)", "",
          "| Project | Action field | Objective | KPI | Owner | Budget (EUR) | Quarters | Milestones |", "|---|---|---|---|---|---|---|---|"]
    for p in plan["projects"]:
        ms = "; ".join(f"M{i + 1} Q{m['quarter']} {m['label']}" for i, m in enumerate(p["milestones"]))
        L.append(f"| {p['name']} | {p['field']} | {p['objective']} | {p['kpi']} | {p['owner']} | "
                 f"{p['investment']:,.0f} + {p['running']:,.0f}/year | Q{p['start']}-Q{p['end']} | {ms} |")
    b = plan["budget"]
    L += ["", f"**Budget:** {b['investment']:,} EUR one-off, {b['running_per_year']:,} EUR a year when all projects run, "
          f"{b['three_year_total']:,} EUR over 3 years.", "", "## KPIs", "", "| KPI | Baseline | Year 1 | Year 3 | Source |", "|---|---|---|---|---|"]
    L += [f"| {k.get('name')} | {k.get('baseline')} | {k.get('year1')} | {k.get('year3')} | {k.get('source')} |" for k in plan["kpis"]]
    L += ["", "## Checks"] + [f"- {'OK' if c['ok'] else 'WARNING'}: {c['name']} ({c['detail']})" for c in plan["checks"]]
    L += ["", "## Sources", ""] + [f"- {p}" for p in plan["papers"]]
    return "\n".join(L) + "\n"
