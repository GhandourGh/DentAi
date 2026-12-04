"""Clinic plan: the clinic's digital transformation roadmap through DentAi, built from the framework papers.

run() yields one event per step so the page can show progress. The original lines are still there:
  {"step": "planner" | "retrieval" | "canvas" | "strategist" | "roadmap" | "checks", "status": "running" | "done", ...}
and finally {"step": "result", "plan": {...}}.

For the page's "Behind the scenes" panel every event also carries a "type" and the same header (trace protocol v1):
  {"step", "status", "type", "v": 1, "run_id", "seq", "ts" (Unix seconds), "t_ms" (ms since the run started), ...}
  type            step       status                  sent when
  run_start       "run"      running                 before the first stage (mode, configured models, stages)
  stage_start     <stage>    running                 a stage starts
  llm_start       <stage>    running                 a provider attempt starts (model, provider, tier, fallback)
  llm_end         <stage>    running                 it ends: outcome ok | mock | cache_hit | error, tokens, cost
  llm_unavailable <stage>    running                 a provider was skipped without a request (e.g. Ollama down)
  output_check    <stage>    running                 the agent read the answer: valid_json | invalid_json | ...
  retrieval_start / retrieval_query / retrieval_end  <retrieval> running   the search and every query's results
  stage_end       <stage>    done | failed | skipped elapsed_ms, calls (the call log), notes, warnings, output
  result          "result"   done                    the plan and the run's totals
`step` and `status` always describe the stage the event belongs to, so older readers keep working. Everything in
the events is measured or read from the run; nothing is estimated except where a field says so.
"""
import contextvars
import os
import queue
import re
import threading
import time
import uuid
from collections import Counter
from dataclasses import asdict
from typing import Iterator

from dentai import config
from dentai.llm import providers
from dentai.llm.router import PROVIDER, LLMRouter
from dentai.plan import agents, retriever
from dentai.plan.frameworks import SOURCES

STEPS = [("planner", "Planner"), ("retrieval", "Retrieval"), ("canvas", "Canvas Analysis"),
         ("strategist", "Strategist"), ("roadmap", "Roadmap Generator"), ("checks", "Checks")]
# What each stage does, and the router task of its model call (None = Python only).
STAGE_INFO = {
    "planner": ("Reads the business case: organisation, goals, constraints and what to look up", "plan"),
    "retrieval": ("Hybrid search (Chroma vectors + BM25, fused with RRF) over the framework papers", None),
    "canvas": ("Why/What/How (Wade 2015), 7 action fields (Peter 2018), canvas (Elia et al. 2024)", "canvas"),
    "strategist": ("Digital vision, projects (one action field each) and KPIs", "strategy"),
    "roadmap": ("Budget, quarters and milestones in Peter's (2024) template", "roadmap"),
    "checks": ("Code checks (7 fields covered, measurable KPIs, dates, budget, privacy first, citations), then the "
               "Critic's review: inconsistencies, omissions, weak points, under-treated risks", "critique"),
}
MODEL_STAGES = {"planner", "canvas", "strategist", "roadmap"}   # stages whose output IS the model's answer
PROTOCOL = 1
EMBEDDER = "all-MiniLM-L6-v2 (local ONNX)"
_DONE = object()


class Trace:
    """The events of one run. Model calls report from the stage's worker thread through push()."""

    def __init__(self):
        self.run_id = uuid.uuid4().hex[:12]
        self.p0 = time.perf_counter()
        self.seq = 0
        self.lock = threading.Lock()
        self.step = "run"
        self.q: queue.Queue | None = None
        self.llm_events: list[dict] = []     # every llm_* and output_check event, for the totals
        self.ended: set[str] = set()        # stages that sent their stage_end

    def event(self, kind: str, step: str, status: str, **fields) -> dict:
        with self.lock:
            self.seq += 1
            return {"step": step, "status": status, "type": kind, "v": PROTOCOL, "run_id": self.run_id,
                    "seq": self.seq, "ts": round(time.time(), 3),
                    "t_ms": round((time.perf_counter() - self.p0) * 1000), **fields}

    def push(self, fields: dict) -> None:
        fields = dict(fields)
        ev = self.event(fields.pop("type"), self.step, "running", **fields)
        if ev["type"].startswith("llm_") or ev["type"] == "output_check":
            self.llm_events.append(ev)
        self.q.put(ev)


def _stage_info(sid: str) -> tuple[str, str | None]:
    what, task = STAGE_INFO[sid]
    if sid == "checks" and not config.PLAN_CRITIQUE:
        return "Code checks: 7 fields covered, measurable KPIs, dates, budget, privacy first, citations", None
    return what, task


def case_text() -> str:
    text = (config.DT_CORPUS_DIR / "05_dentai_clinic_case.md").read_text(encoding="utf-8")
    return re.sub(r"\n*<!--.*?-->\n*", "\n\n", text, flags=re.S).strip()


def _mock_reason() -> str | None:
    if not config.MOCK:
        return None
    if os.getenv("DENTAI_MOCK", "0") == "1":
        return "DENTAI_MOCK=1: every model call returns the offline reference answer"
    return ("GOOGLE_API_KEY is empty, so the backend runs in mock mode: no model (not even the local one) is called "
            "and every step returns the offline reference answer")


def _warning(note: str, stage: str, causes: list[str]) -> dict:
    low = note.lower()
    kind = ("rule_fallback" if "by rule" in low else "retry" if "retried" in low
            else "reference_fallback" if "reference" in low else "repair")
    out = {"kind": kind, "stage": stage, "message": note}
    if kind in ("reference_fallback", "rule_fallback") and causes:
        out["cause"] = "; ".join(dict.fromkeys(causes))
    return out


def _causes(events: list[dict]) -> list[str]:
    """Why a stage had to use reference data, from what actually happened to its model calls."""
    out = []
    for ev in events:
        if ev["type"] == "output_check":
            out.append({"no_model_answer": "no model answered (see the LLM calls)",
                        "invalid_json": f"{ev.get('model')} answered, but not with a JSON object",
                        "valid_json": f"{ev.get('model')} answered with JSON, but parts were missing or failed validation",
                        "mock": "mock mode: no model was called"}.get(ev.get("result"), ev.get("result")))
    return out


def _models(events: list[dict]) -> list[dict]:
    """The models that produced an answer in this stage (ok, mock or cache hit), from the llm_end events."""
    seen = {}
    for ev in events:
        if ev["type"] == "llm_end" and ev.get("outcome") in ("ok", "mock", "cache_hit"):
            key = (ev["model"], ev["tier"])
            seen.setdefault(key, {"model": ev["model"], "tier": ev["tier"], "provider": ev["provider"], "answers": 0})
            seen[key]["answers"] += 1
    return list(seen.values())


def _excerpt(text: str, n: int) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + " …"


def _totals(trace: Trace, llm: LLMRouter, before: int = 0) -> dict:
    ends = [e for e in trace.llm_events if e["type"] == "llm_end"]
    skipped = [e for e in trace.llm_events if e["type"] == "llm_unavailable"]
    answered = [e for e in ends if e["outcome"] in ("ok", "mock", "cache_hit")]
    real = [e for e in ends if e["outcome"] == "ok"]
    return {
        "llm_requests": len(ends), "answers": len(answered),
        "local_calls": sum(e["tier"] == "local" for e in real), "cloud_calls": sum(e["tier"] in ("cheap", "strong") for e in real),
        "mock_answers": sum(e["outcome"] == "mock" for e in ends), "cache_hits": sum(e["outcome"] == "cache_hit" for e in ends),
        "cache_misses": sum(e.get("cache") == "miss" for e in real), "failed_calls": sum(e["outcome"] == "error" for e in ends),
        "skipped_providers": len(skipped),
        "input_tokens": sum(e["input_tokens"] for e in real), "output_tokens": sum(e["output_tokens"] for e in real),
        "tokens_all_measured": all(e.get("tokens_measured") for e in real) if real else None,
        "cost_usd": round(sum(r.cost_usd for r in llm.session_log[before:]), 6),
    }


def run(llm: LLMRouter, case: str | None = None) -> Iterator[dict]:
    supplied = (case or "").strip()
    case = supplied or case_text()
    notes: list[str] = []
    t_start = time.perf_counter()
    trace = Trace()
    log_start = len(llm.session_log)
    small = llm.local_only or config.MOCK            # a laptop model reads less
    limit = 6 if small else 12

    stages = []
    for sid, name in STEPS:
        what, task = _stage_info(sid)
        route = None
        if task:
            tier, model, reason = llm.choose(task)
            route = {"tier": tier, "model": model, "provider": PROVIDER.get(tier), "reason": reason}
        stages.append({"id": sid, "name": name, "description": what, "llm_task": task, "planned_route": route})
    yield trace.event("run_start", "run", "running", mode="local" if llm.local_only else "cloud",
                      mock_mode=config.MOCK, mock_reason=_mock_reason(),
                      configured={"local_model": config.FREE_MODEL or None, "cheap_model": config.CHEAP_MODEL,
                                  "strong_model": config.STRONG_MODEL, "ollama_url": config.OLLAMA_URL,
                                  "embedder": EMBEDDER, "cache": llm.cache_enabled},
                      case={"source": "user" if supplied else "default", "chars": len(case)}, stages=stages,
                      context_limit=limit)

    def step(name, fn, describe):
        """Runs fn() in a worker thread so its model calls reach the page while they happen."""
        trace.step, trace.q = name, queue.Queue()
        first = len(trace.llm_events)
        before, t0 = len(llm.session_log), time.perf_counter()
        what, task = _stage_info(name)
        yield trace.event("stage_start", name, "running", name=dict(STEPS)[name], description=what, llm_task=task)
        box = {}

        def work():
            try:
                with providers.block_gemini(llm.local_only):   # Local mode: a Gemini call is refused at the API too
                    box["out"] = fn()
            except Exception as e:  # noqa: BLE001 - reported on the stage below, then raised again
                box["err"] = e
            finally:
                trace.q.put(_DONE)

        previous, llm.on_call = llm.on_call, trace.push
        worker = threading.Thread(target=contextvars.copy_context().run, args=(work,), daemon=True, name=f"plan-{name}")
        worker.start()
        try:
            while (item := trace.q.get()) is not _DONE:
                yield item
        finally:
            llm.on_call = previous
        worker.join()
        elapsed = round((time.perf_counter() - t0) * 1000)
        calls = [asdict(r) for r in llm.session_log[before:]]
        mine = trace.llm_events[first:]
        common = {"name": dict(STEPS)[name], "elapsed_ms": elapsed, "calls": calls, "models": _models(mine),
                  "engine": "llm" if task else "python"}
        if "err" in box:
            e = box["err"]
            e.dentai_stage = name
            trace.ended.add(name)
            yield trace.event("stage_end", name, "failed", **common, notes=[], warnings=[],
                              error={"type": type(e).__name__, "message": str(e)[:500],
                                     "kind": "retrieval_failure" if name == "retrieval" else "exception"})
            raise e
        out, step_notes = box["out"]
        notes.extend(step_notes)
        causes = _causes(mine)
        warnings = [_warning(n, name, causes) for n in step_notes]
        ends = [e for e in mine if e["type"] == "llm_end"]
        answered = [e for e in ends if e["outcome"] in ("ok", "cache_hit")]
        status, extra = "done", {}
        verdicts = [e.get("result") for e in mine if e["type"] == "output_check"]
        if name == "checks" and isinstance(out, dict) and out.get("critique", {}).get("status") not in ("done", "disabled"):
            crit = out["critique"]
            warnings.append({"kind": "critique_unavailable", "stage": name,
                             "message": f"Critic: no review of this plan ({crit.get('reason')})"})
        if name not in MODEL_STAGES:
            pass        # a missing critique is a warning above, not a failed stage: the code checks still ran
        elif task and not config.MOCK and answered and verdicts and "valid_json" not in verdicts:
            # The model answered, but no answer could be read: the agent's output was rejected as a whole.
            status = "failed"
            extra["error"] = {"type": "InvalidModelOutput", "kind": "invalid_output",
                              "message": f"{len(answered)} answer(s) from {answered[-1]['model']}, none of them a JSON object",
                              "continued_with": "reference data (see warnings)"}
        elif task and not config.MOCK and not answered:
            # No model answered (Ollama down, model missing, timeouts...): the agent failed. The pipeline goes on with
            # the reference data, and says so, but the stage is not reported as the model's work.
            problems = [e.get("reason") for e in mine if e["type"] == "llm_unavailable"] + \
                       [e.get("error") for e in ends if e["outcome"] == "error"]
            status = "failed"
            extra["error"] = {"type": "NoModelAnswer", "kind": "model_unavailable",
                              "message": "; ".join(dict.fromkeys(p for p in problems if p)) or "no model answered",
                              "continued_with": "reference data (see warnings)"}
        trace.ended.add(name)
        trace.step = "run"
        yield trace.event("stage_end", name, status, **common, notes=step_notes, warnings=warnings,
                          degraded=bool(warnings) or status == "failed", mock=bool(task) and config.MOCK,
                          output=describe(out), **extra)
        return out

    try:
        def _describe_planner(out):
            ref_q = set(agents._ref("queries"))
            return {"organisation": out["case"]["organisation"], "summary": out["case"]["summary"],
                    "goals": out["case"]["goals"], "constraints": out["case"]["constraints"],
                    "queries": out["queries"], "model_queries": [q for q in out["queries"] if q not in ref_q],
                    "framework_queries": [q for q in out["queries"] if q in ref_q], "case_source": "user" if supplied else "default"}
        planned = yield from step("planner", lambda: agents.planner(case, llm), _describe_planner)

        def _retrieve():
            reports = []
            trace.push({"type": "retrieval_start", "queries": planned["queries"], "k": 3, "method": "hybrid",
                        "engine": f"ChromaDB ({config.DT_COLLECTION_NAME}) + BM25, Reciprocal Rank Fusion",
                        "embedder": EMBEDDER, "corpus": retriever.corpus_inventory()})

            def on_query(rep):
                reports.append(rep)
                trace.push({"type": "retrieval_query", "query": rep["query"], "index": rep["index"], "of": rep["of"],
                            "elapsed_ms": rep["elapsed_ms"], "vector_candidates": rep.get("vector_candidates"),
                            "bm25_candidates": rep.get("bm25_candidates"),
                            "selected": [{k: c[k] for k in ("id", "label", "source", "heading", "rrf", "distance", "bm25",
                                                             "vector_rank", "bm25_rank")} | {"new": c["id"] in rep["new_ids"]}
                                         for c in rep.get("candidates", []) if c["selected"]],
                            "not_selected": len([c for c in rep.get("candidates", []) if not c["selected"]])})
            hits = retriever.retrieve_many(planned["queries"], k=3, on_query=on_query)
            best = {}
            for rep in reports:
                for c in rep.get("candidates", []):
                    b = best.setdefault(c["id"], {**c, "queries": [], "selected_by": []})
                    b["queries"].append(rep["index"])
                    if c["selected"]:
                        b["selected_by"].append(rep["index"])
                    if c["rrf"] > b["rrf"]:
                        b.update({k: c[k] for k in ("rrf", "distance", "bm25", "vector_rank", "bm25_rank")})
            sources = []
            for rank, h in enumerate(hits, 1):
                b = best.get(h["id"], {})
                sources.append({"rank": rank, "id": h["id"], "label": h["label"], "source": h["source"], "heading": h["heading"],
                                "excerpt": _excerpt(h["text"], 1200), "distance": h["distance"],
                                "similarity": None if h["distance"] is None else round(1 - h["distance"], 3),
                                "bm25": h["bm25"], "rrf": b.get("rrf"), "selected_by": b.get("selected_by", []),
                                "status": "in_prompt" if rank <= limit else "retrieved_not_in_prompt"})
            chosen = {h["id"] for h in hits}
            considered = sorted((b for i, b in best.items() if i not in chosen), key=lambda b: -b["rrf"])
            not_selected = [{"id": b["id"], "label": b["label"], "source": b["source"], "heading": b["heading"],
                             "excerpt": _excerpt(b["text"], 400), "distance": b["distance"],
                             "similarity": None if b["distance"] is None else round(1 - b["distance"], 3), "bm25": b["bm25"],
                             "rrf": b["rrf"], "considered_by": b["queries"], "status": "considered_not_selected"}
                            for b in considered]
            inventory = retriever.corpus_inventory()
            got = {h["label"] for h in hits}
            trace.push({"type": "retrieval_end", "hits": sources, "not_selected": not_selected, "context_limit": limit,
                        "missing_documents": [d for d in inventory if not d["available"]],
                        "papers_not_retrieved": sorted({d["label"] for d in inventory if d["available"]} - got - {"Clinic case"})})
            return hits, []
        hits = yield from step("retrieval", _retrieve, lambda h: {
            "queries": len(planned["queries"]), "unique_chunks": len(h), "in_prompt": min(len(h), limit),
            "by_paper": dict(Counter(x["label"] for x in h))})
        known = {h["label"] for h in hits} | {"Clinic case"}   # the case itself is always in the prompt
        context = retriever.format_context(hits, limit=limit)
        rag = {"chunks_in_prompt": min(len(hits), limit), "papers_in_prompt": sorted({h["label"] for h in hits[:limit]})}

        analysis = yield from step("canvas", lambda: agents.canvas_analysis(case, context, llm), lambda a: {
            "why": _excerpt(a["why"].get("summary", ""), 300), "drivers": len(a["why"].get("drivers", [])),
            "piano_areas": len(a["what"]), "agility": len(a["how"]), "action_fields": len(a["action_fields"]),
            "canvas_elements": len(a["canvas"]), "rag": rag})
        strategy = yield from step("strategist", lambda: agents.strategist(planned["case"], analysis, context, llm), lambda st: {
            "vision": _excerpt(st["vision"], 300), "projects": [{"name": p["name"], "field": p["field"]} for p in st["projects"]],
            "kpis": len(st["kpis"]), "rag": rag})
        projects = yield from step("roadmap", lambda: agents.roadmap_generator(planned["case"], strategy, llm), lambda rows: {
            "projects": [{k: r[k] for k in ("name", "start", "end", "investment", "running")} for r in rows],
            "budget": agents.budget(rows), "budget_limit": agents._budget_limit(planned["case"]), "rag": None})

        plan = {"case": planned["case"], "queries": planned["queries"], **analysis, "vision": strategy["vision"],
                "projects": projects, "kpis": strategy["kpis"], "budget": agents.budget(projects)}
        plan = agents.tidy_plan(plan)

        def _check():
            checks = agents.check(plan, known)
            plan["checks"] = checks                         # the Critic reads the check results too
            crit = (agents.critique(plan, case, notes, llm) if config.PLAN_CRITIQUE else
                    {"status": "disabled", "model": None, "tier": None, "overall": "", "findings": [],
                     "reason": "PLAN_CRITIQUE=0 in .env"})
            return {"checks": checks, "critique": crit}, []
        reviewed = yield from step("checks", _check, lambda r: {
            "passed": sum(c["ok"] for c in r["checks"]), "total": len(r["checks"]), "checks": r["checks"],
            "critique": r["critique"]})
        checks = reviewed["checks"]
    except Exception as e:
        failed = getattr(e, "dentai_stage", None)
        why = f"not run: the {dict(STEPS)[failed]} stage failed" if failed else f"not run: the pipeline stopped ({type(e).__name__})"
        for sid, sname in STEPS:
            if sid not in trace.ended:
                yield trace.event("stage_end", sid, "skipped", name=sname, elapsed_ms=None, calls=[], notes=[],
                                  warnings=[], reason=why)
        raise
    plan = agents.strip_unknown_citations(plan, known)
    plan["checks"] = checks
    plan["critique"] = reviewed["critique"]
    plan["notes"] = notes
    plan["sources"] = [{"label": h["label"], "source": h["source"], "heading": h["heading"], "text": h["text"],
                        "distance": h["distance"], "bm25": h["bm25"]} for h in hits]
    plan["papers"] = sorted({SOURCES.get(h["source"], h["source"]) for h in hits})
    plan["elapsed_ms"] = round((time.perf_counter() - t_start) * 1000)
    warnings = [_warning(n, "", []) for n in notes]
    yield {**trace.event("result", "result", "done", elapsed_ms=plan["elapsed_ms"], totals=_totals(trace, llm, log_start),
                         fallbacks=[w["message"] for w in warnings if w["kind"] in ("reference_fallback", "rule_fallback")],
                         mock_mode=config.MOCK),
           "plan": plan}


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
    L += _critique_markdown(plan.get("critique"))
    L += ["", "## Sources", ""] + [f"- {p}" for p in plan["papers"]]
    return "\n".join(L) + "\n"


CRITIQUE_LABEL = {"inconsistency": "Inconsistency", "omission": "Omission", "weak_point": "Weak point",
                  "under_treated_risk": "Under-treated risk"}


def _critique_markdown(crit: dict | None) -> list[str]:
    if not crit:
        return []
    if crit["status"] != "done":
        return ["", "## Critique", "", f"Not available: {crit.get('reason')}."]
    L = ["", f"## Critique ({crit['model']}, advisory: the plan above is unchanged)", "", crit["overall"] or ""]
    L += [f"- **{f['severity'].upper()} · {CRITIQUE_LABEL[f['type']]}** ({f['section']}): {f['finding']}"
          + (f" *Suggestion:* {f['suggestion']}" if f["suggestion"] else "") for f in crit["findings"]]
    return L
