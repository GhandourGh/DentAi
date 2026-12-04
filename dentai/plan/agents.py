"""The four clinic plan steps, named after their roles, plus code checks (the Evaluator role).

Planner          (cheap model)  reads the business case, lists what to look up in the papers
Canvas Analysis  (strong model) Why/What/How (Wade 2015), 7 action fields (Peter 2018), canvas (Elia et al. 2024)
Strategist       (strong model) digital vision, projects and KPIs
Roadmap Generator (cheap model) budget, quarters and milestones in Peter's (2024) template; escalated if it fails
check()          (code)         coverage, measurable KPIs, valid quarters, budget, known citations

Every step asks for JSON. Code repairs small problems (names, ranges) and, when a step is unusable, uses that
part of the team's reference plan instead and says so, so the page always shows a complete plan.
"""
import copy
import json
import re

from dentai import config
from dentai.llm.router import LLMRouter
from dentai.plan import frameworks as fw

CITE = re.compile(r"\[([^\[\]]{3,40})\]")


def _ref(key):
    return copy.deepcopy(fw.REFERENCE[key])


def _parse(text: str):
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        m = re.search(r"\{.*\}", text or "", flags=re.S)
        if not m:
            return None
        try:
            data = json.loads(m.group(0))
        except json.JSONDecodeError:
            return None
    return data if isinstance(data, (dict, list)) else None


def _match(name, options: list[str]) -> str | None:
    """Case-insensitive match, also on the first word: 'customer-centricity' -> 'Customer centricity'."""
    key = re.sub(r"[^a-z ]", " ", str(name).lower()).split()
    for opt in options:
        if key and " ".join(key) == opt.lower():
            return opt
    for opt in options:
        if key and opt.lower().split()[0] == key[0] and (len(key) == 1 or key[-1] in opt.lower()):
            return opt
    return None


def _num(value, default=0) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    digits = re.sub(r"[^\d.]", "", str(value).replace(",", ""))
    try:
        return float(digits) if digits else default
    except ValueError:
        return default


def _int(value, lo, hi, default):
    try:
        return max(lo, min(hi, int(round(_num(value, default)))))
    except (TypeError, ValueError):
        return default


def _call(llm: LLMRouter, agent: str, task: str, system: str, prompt: str, ref: dict, escalate=False):
    res = llm.complete(agent, task, prompt, mock=lambda: json.dumps(ref), system=system, json_mode=True,
                       escalate=escalate, temperature=0.2)
    if res.tier == "mock" and not config.MOCK:
        # The model was busy or failed and the router gave the offline answer: treat it as "no answer",
        # so the step says it used the reference instead of passing it off as the model's work.
        llm.trace("output_check", agent=agent, task=task, model=res.model, tier=res.tier, result="no_model_answer",
                   detail="no model answered, so there is no model output to use; the reference data is used instead")
        return None, res
    data = _parse(res.text)
    if isinstance(data, list):
        # A bare list is accepted only where the step expects exactly one list ({"projects": [...]}, {"findings": [...]}).
        lists = [k for k, v in ref.items() if isinstance(v, list)]
        data = {lists[0]: data} if len(lists) == 1 else None
    if isinstance(data, dict) and len(data) == 1 and isinstance(next(iter(data.values())), dict):
        data = next(iter(data.values()))          # {"analysis": {...}} -> {...}
    out = {str(k).lower(): v for k, v in data.items()} if isinstance(data, dict) else None
    if res.tier == "mock":
        llm.trace("output_check", agent=agent, task=task, model=res.model, tier=res.tier, result="mock",
                   detail="mock mode: the reference data stands in for a model answer")
    else:
        llm.trace("output_check", agent=agent, task=task, model=res.model, tier=res.tier,
                   result="valid_json" if out is not None else "invalid_json",
                   detail=(f"JSON object with keys: {', '.join(sorted(out))[:200]}" if out is not None
                           else f"not a JSON object ({len(res.text or '')} characters): {(res.text or '')[:160]!r}"))
        if out is None:
            llm.forget(res.model, prompt, system)       # a rejected answer must not come back from the cache
    return out, res


def _as_list(items, key: str) -> list:
    """Small local models often send {"1": {...}, "2": {...}}, {"Hyperawareness": "text"} or one object instead of a list."""
    if isinstance(items, list):
        return items
    if not isinstance(items, dict):
        return []
    if key in items:
        return [items]
    out = []
    for k, v in items.items():
        if isinstance(v, dict):
            out.append(v if key in v else {key: k, **v})
        elif isinstance(v, str):
            out.append({key: k, "text": v, "action": v, "change": v})
    return out


# ---------------------------------------------------------------- Planner
PLANNER = ("You are the Planner of a digital transformation study. Read the business case and return ONLY JSON: "
           '{"case": {"organisation": str, "summary": "one sentence", "goals": [up to 5 short goals], '
           '"constraints": [up to 4 short constraints]}, "queries": [4 to 6 short search queries for the framework papers: '
           "why/what/how to transform, digitization piano, digital business agility, 7 action fields, canvas purpose "
           "pillars value pitfalls, roadmap template]}")


def planner(case_text: str, llm: LLMRouter) -> tuple[dict, list[str]]:
    data, _ = _call(llm, "Planner", "plan", PLANNER, f"Business case:\n{case_text}", {k: _ref(k) for k in ("case", "queries")})
    notes = []
    case = (data or {}).get("case")
    if not isinstance(case, dict) or not case.get("organisation"):
        notes.append("Planner: unusable answer, used the reference case summary")
        case = _ref("case")
    case = {"organisation": str(case.get("organisation", "")), "summary": str(case.get("summary", "")),
            "goals": [str(g) for g in case.get("goals", [])][:5] if isinstance(case.get("goals"), list) else [],
            "constraints": [str(c) for c in case.get("constraints", [])][:4] if isinstance(case.get("constraints"), list) else []}
    queries = [str(q) for q in (data or {}).get("queries", []) if str(q).strip()][:6] if isinstance((data or {}).get("queries"), list) else []
    # The frameworks must always be searched, whatever the model listed.
    queries = list(dict.fromkeys(queries + _ref("queries")))
    return {"case": case, "queries": queries}, notes


# ---------------------------------------------------------------- Canvas Analysis
CANVAS = (
    "You are the Canvas Analysis agent. Apply the framework papers to the business case. Use only facts from the "
    "case and the papers. Cite in square brackets exactly as labelled: why, what and how use [Wade 2015], "
    "action_fields use [Peter 2018], canvas uses [Elia et al. 2024]; facts about the clinic itself (numbers, "
    "languages, budget, goals) cite [Clinic case]. Money in EUR only, never $. Short plain sentences. "
    "Return ONLY JSON with these keys:\n"
    '"why": {"summary": str, "drivers": [{"driver": "Customers"|"Competitors"|"Technology", "text": str}]};\n'
    '"what": 7 items, one per digitization piano area (' + ", ".join(fw.PIANO) + '): {"area", "today": 1-5, "target": 1-5, "change": str};\n'
    '"how": 3 items (' + ", ".join(fw.AGILITY) + '): {"capability", "text"};\n'
    '"action_fields": 7 items (' + ", ".join(fw.ACTION_FIELDS) + '): {"field", "today", "action"};\n'
    '"canvas": 10 items (Purpose, Process, People, Platform, Partners, Product, Performance, Planet, Protection, Privacy): {"group", "element", "text"}.'
)


def _fill_list(items, key, names, ref_items, notes, label):
    """Keep one item per known name (fixing the spelling), add the reference item for any name the model missed."""
    out, seen = [], set()
    for it in _as_list(items, key):
        if not isinstance(it, dict):
            continue
        # small models sometimes put the name under another key, e.g. the canvas element in "group"
        name = next((n for n in (_match(it.get(k, ""), names) for k in (key, "group", "name", "title", "area", "field",
                                                                          "capability", "element") if k in it) if n), None)
        if name and name not in seen:
            seen.add(name)
            out.append({**it, key: name})
    missing = [r for r in ref_items if r[key] not in seen]
    if missing:
        notes.append(f"Canvas Analysis: {label}: {len(missing)} of {len(names)} missing, filled from the reference plan")
    out += missing
    return sorted(out, key=lambda it: names.index(it[key]))


def canvas_analysis(case_text: str, context: str, llm: LLMRouter) -> tuple[dict, list[str]]:
    ref = {k: _ref(k) for k in ("why", "what", "how", "action_fields", "canvas")}
    data, _ = _call(llm, "Canvas Analysis", "canvas", CANVAS, f"Framework papers:\n{context}\n\nBusiness case:\n{case_text}", ref)
    notes = []
    if not data:
        return ref, ["Canvas Analysis: unusable answer, used the reference analysis"]
    why = data.get("why") if isinstance(data.get("why"), dict) else None
    if not why or not why.get("summary"):
        why = ref["why"]
        notes.append("Canvas Analysis: the why part was missing, used the reference")
    what = _fill_list(data.get("what"), "area", fw.PIANO, ref["what"], notes, "digitization piano")
    for it in what:
        it["today"], it["target"] = _int(it.get("today"), 1, 5, 2), _int(it.get("target"), 1, 5, 4)
        it["change"] = str(it.get("change", ""))
    how = _fill_list(data.get("how"), "capability", fw.AGILITY, ref["how"], notes, "agility")
    fields = _fill_list(data.get("action_fields"), "field", fw.ACTION_FIELDS, ref["action_fields"], notes, "action fields")
    elements = [e for _, e in fw.CANVAS]
    canvas = _fill_list(data.get("canvas"), "element", elements, ref["canvas"], notes, "canvas elements")
    groups = dict((e, g) for g, e in fw.CANVAS)
    for it in canvas:
        it["group"], it["text"] = groups[it["element"]], str(it.get("text", ""))
    return {"why": why, "what": what, "how": how, "action_fields": fields, "canvas": canvas}, notes


# ---------------------------------------------------------------- Strategist
STRATEGIST = (
    "You are the Strategist. From the analysis, write the digital vision and choose 5 to 7 projects for a 3-year "
    "roadmap. Each project uses one action field from: " + ", ".join(fw.ACTION_FIELDS) + ". Together they should "
    "cover all 7 fields if possible. Privacy and safety work must come first in a health setting. Every KPI must "
    "contain a number. Cite papers in square brackets as labelled; facts about the clinic cite [Clinic case]. "
    "Money in EUR only, never $. Return ONLY JSON: "
    '{"vision": str, "projects": [{"name", "field", "objective", "kpi", "owner"}], '
    '"kpis": [{"name", "baseline", "year1", "year3", "source"}]}'
)


def strategist(case: dict, analysis: dict, context: str, llm: LLMRouter) -> tuple[dict, list[str]]:
    ref = {k: _ref(k) for k in ("vision", "projects", "kpis")}
    ref["projects"] = [{k: p[k] for k in ("name", "field", "objective", "kpi", "owner")} for p in ref["projects"]]
    brief = {"case": case, "gaps": [{k: w[k] for k in ("area", "today", "target")} for w in analysis["what"]],
             "action_fields": analysis["action_fields"]}
    data, _ = _call(llm, "Strategist", "strategy", STRATEGIST,
                    f"Framework papers:\n{context}\n\nAnalysis:\n{json.dumps(brief, ensure_ascii=False)}", ref)
    notes = []
    projects = []
    for p in (data or {}).get("projects", []) if isinstance((data or {}).get("projects"), list) else []:
        if isinstance(p, dict) and p.get("name"):
            field = _match(p.get("field", ""), fw.ACTION_FIELDS)
            if not field:
                notes.append(f"Strategist: unknown action field for '{p['name']}', set to Process engineering")
            projects.append({"name": str(p["name"]), "field": field or "Process engineering",
                             "objective": str(p.get("objective", "")), "kpi": str(p.get("kpi", "")), "owner": str(p.get("owner", ""))})
    if not 3 <= len(projects) <= 8:
        notes.append(f"Strategist: {len(projects)} usable projects, used the reference projects")
        projects = ref["projects"]
    projects = _complete_projects(projects, ref["projects"], notes)
    kpis = [k for k in (data or {}).get("kpis", []) if isinstance(k, dict) and k.get("name")] \
        if isinstance((data or {}).get("kpis"), list) else []
    if not kpis:
        kpis = ref["kpis"]
        notes.append("Strategist: no KPI table, used the reference KPIs")
    vision = str((data or {}).get("vision") or "") or ref["vision"]
    return {"vision": vision, "projects": projects, "kpis": kpis}, notes


PRIVACY = re.compile(r"privacy|gdpr|dpia|safety|security", re.I)


def _complete_projects(projects: list[dict], ref_projects: list[dict], notes: list[str]) -> list[dict]:
    """A health-sector roadmap needs a privacy and safety project, and the plan should cover all 7 action fields."""
    out = list(projects)
    names = {p["name"].lower() for p in out}
    if not any(PRIVACY.search(p["name"] + " " + p["objective"]) for p in out):
        safety = ref_projects[0]
        out.insert(0, safety)
        notes.append(f"Strategist: no privacy or safety project, added '{safety['name']}' from the reference plan")
    for field in fw.ACTION_FIELDS:
        if field not in {p["field"] for p in out}:
            add = next((r for r in ref_projects if r["field"] == field and r["name"].lower() not in names), None)
            if add:
                out.append(add)
                notes.append(f"Strategist: no project for {field}, added '{add['name']}' from the reference plan")
    return out


# ---------------------------------------------------------------- Roadmap Generator
GENERATOR = (
    "You are the Roadmap Generator. Lay the given projects into Peter's (2024) roadmap template over 12 quarters "
    "(Q1-Q4 = year 1). Keep the same project names and order. Budgets in EUR: one-off investment and yearly running "
    "cost; running costs start the quarter after a project ends. The 3-year total (all investments plus running "
    "costs up to Q12) must stay within the case budget. Return ONLY JSON: "
    '{"projects": [{"name", "investment": number, "running": number, "start": 1-12, "end": 1-12, '
    '"milestones": [{"label", "quarter": 1-12}]}]}'
)


def _schedule(projects: list[dict], data, notes: list[str]) -> list[dict] | None:
    rows = data.get("projects") if isinstance(data, dict) else None
    if not isinstance(rows, list) or not rows:
        return None
    by_name = {str(r.get("name", "")).lower(): r for r in rows if isinstance(r, dict)}
    out = []
    for i, p in enumerate(projects):
        r = by_name.get(p["name"].lower()) or (rows[i] if i < len(rows) and isinstance(rows[i], dict) else None)
        if r is None:
            return None
        start, end = _int(r.get("start"), 1, fw.QUARTERS, 1), _int(r.get("end"), 1, fw.QUARTERS, 4)
        if end < start:
            notes.append(f"Roadmap: '{p['name']}' ended before it started, swapped")
            start, end = end, start
        ms = []
        for m in r.get("milestones", []) if isinstance(r.get("milestones"), list) else []:
            if isinstance(m, dict) and m.get("label"):
                ms.append({"label": str(m["label"]), "quarter": _int(m.get("quarter"), start, end, end)})
        out.append({**p, "investment": max(0, _num(r.get("investment"))), "running": max(0, _num(r.get("running"))),
                    "start": start, "end": end, "milestones": ms or [{"label": "Done", "quarter": end}]})
    return out


def rule_schedule(projects: list[dict]) -> list[dict]:
    """Schedule without a model: a known project keeps its reference row; a new one borrows the cost and length of
    the reference project in the same action field. Privacy and safety work starts in Q1, a second project in a field
    starts two quarters after the first."""
    ref = _ref("projects")
    by_name = {p["name"].lower(): p for p in ref}
    by_field = {p["field"]: p for p in ref}
    used: dict[str, int] = {}
    rows = []
    for p in projects:
        r = by_name.get(p["name"].lower())
        if r is None:
            base = by_field.get(p["field"], ref[0])
            length = base["end"] - base["start"]
            start = 1 if PRIVACY.search(p["name"] + " " + p.get("objective", "")) else base["start"] + 2 * used.get(p["field"], 0)
            start = min(start, fw.QUARTERS - length)
            end = start + length
            ms = [{"label": "Pilot", "quarter": start}] if length else []
            r = {"name": p["name"], "investment": base["investment"], "running": base["running"], "start": start, "end": end,
                 "milestones": ms + [{"label": "Live", "quarter": end}]}
        used[p["field"]] = used.get(p["field"], 0) + 1
        rows.append(r)
    return rows


def roadmap_generator(case: dict, strategy: dict, llm: LLMRouter) -> tuple[list[dict], list[str]]:
    ref = {"projects": rule_schedule(strategy["projects"])}
    limit = _budget_limit(case)
    prompt = (f"Case constraints: {case.get('constraints')}\n"
              + (f"Budget limit: {limit:,.0f} EUR over 3 years.\n" if limit else "") + f"Projects:\n{json.dumps(strategy['projects'], ensure_ascii=False)}")
    notes = []
    data, res = _call(llm, "Roadmap Generator", "roadmap", GENERATOR, prompt, ref)
    rows = _schedule(strategy["projects"], data, notes)
    if rows is None and res.tier not in ("strong", "local", "mock"):
        notes.append("Roadmap Generator: cheap model answer unusable, retried on the strong model")
        data, res = _call(llm, "Roadmap Generator", "roadmap", GENERATOR, prompt, ref, escalate=True)
        rows = _schedule(strategy["projects"], data, notes)
    if rows is None:
        notes.append("Roadmap Generator: no usable answer, scheduled by rule (reference costs and lengths per action field)")
        rows = _schedule(strategy["projects"], ref, notes)
    return fit_budget(privacy_first(rows, notes), limit, notes), notes


def privacy_first(rows: list[dict], notes: list[str]) -> list[dict]:
    """Health data: nothing reaches patients before the privacy and safety work. Move that work to Q1 if needed."""
    privacy = [r for r in rows if PRIVACY.search(r["name"] + " " + r.get("objective", ""))]
    live = [r["start"] for r in rows if r not in privacy and r["field"] in ("New technologies", "Customer centricity")]
    if not privacy or not live or min(r["start"] for r in privacy) <= min(live):
        return rows
    first = min(privacy, key=lambda r: r["start"])
    shift = first["start"] - 1
    first["start"], first["end"] = 1, first["end"] - shift
    for m in first["milestones"]:
        m["quarter"] = max(1, m["quarter"] - shift)
    notes.append(f"Roadmap Generator: '{first['name']}' moved to Q1-Q{first['end']}, privacy and safety work comes first")
    return rows


def fit_budget(rows: list[dict], limit: float | None, notes: list[str]) -> list[dict]:
    """Models often add up badly: if the 3-year total is over the case budget, scale every cost down to fit."""
    total = budget(rows)["three_year_total"]
    if not limit or total <= limit:
        return rows
    factor = limit / total
    for r in rows:
        r["investment"] = float(int(r["investment"] * factor / 100) * 100)    # round down to 100 EUR
        r["running"] = float(int(r["running"] * factor / 100) * 100)
    notes.append(f"Roadmap Generator: {total:,.0f} EUR over 3 years was above the {limit:,.0f} EUR budget, "
                 f"all costs scaled down by {100 - factor * 100:.0f}% to fit")
    return rows


# ---------------------------------------------------------------- Checks (Evaluator role)
def budget(projects: list[dict]) -> dict:
    """Running costs count from the quarter after a project ends (it is live) to the end of year 3."""
    inv = sum(p["investment"] for p in projects)
    run_year = sum(p["running"] for p in projects)
    run_3y = sum(p["running"] * (fw.QUARTERS - p["end"]) / 4 for p in projects)
    return {"investment": round(inv), "running_per_year": round(run_year), "three_year_total": round(inv + run_3y),
            "currency": "EUR"}


def _budget_limit(case: dict) -> float | None:
    for c in case.get("constraints", []):
        m = re.search(r"(\d[\d,. ]{2,})\s*(?:€|eur)|(?:€|eur)\s*(\d[\d,. ]{2,})", str(c), flags=re.I)
        if m:
            return _num(m.group(1) or m.group(2))
    return None


def citations_in(obj) -> list[str]:
    """[Label] citations inside the text values only (JSON lists such as milestones are not citations)."""
    if isinstance(obj, str):
        return CITE.findall(obj)
    if isinstance(obj, dict):
        obj = list(obj.values())
    if isinstance(obj, list):
        return [c for x in obj for c in citations_in(x)]
    return []


def check(plan: dict, known_labels: set[str]) -> list[dict]:
    projects = plan["projects"]
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    covered = {p["field"] for p in projects}
    missing = [f for f in fw.ACTION_FIELDS if f not in covered]
    add("All 7 action fields have a project", not missing, "covered" if not missing else "missing: " + ", ".join(missing))
    vague = [p["name"] for p in projects if not re.search(r"\d", p.get("kpi", ""))]
    add("Every project has a measurable KPI", not vague, "yes" if not vague else "no number in: " + ", ".join(vague))
    bad = [p["name"] for p in projects if not 1 <= p["start"] <= p["end"] <= fw.QUARTERS]
    add("Dates fit the 3-year plan", not bad, f"{len(projects)} projects in Q1-Q12" if not bad else ", ".join(bad))
    limit, total = _budget_limit(plan["case"]), plan["budget"]["three_year_total"]
    add("Within the case budget", limit is None or total <= limit,
        f"{total:,.0f} EUR over 3 years" + (f" against about {limit:,.0f} EUR" if limit else " (no budget in the case)"))
    privacy = [p for p in projects if PRIVACY.search(p["name"] + " " + p["objective"])]
    first_live = min((p["start"] for p in projects if p["field"] in ("New technologies", "Customer centricity")), default=1)
    add("Privacy and safety work starts first", privacy and min(p["start"] for p in privacy) <= first_live,
        privacy[0]["name"] if privacy else "no privacy or safety project")
    cites = citations_in({k: plan[k] for k in ("why", "how", "action_fields", "canvas", "vision", "projects")})
    unknown = sorted({c for c in cites if c not in known_labels})
    add("Citations point to retrieved papers", cites and not unknown,
        f"{len(cites)} citations" + (f"; unknown: {', '.join(unknown)}" if unknown else ""))
    return checks


# ---------------------------------------------------------------- Critic (qualitative review, strong model)
# The code checks above catch what rules can see (coverage, numbers, dates, budget). The Critic reads the finished
# plan against the case like a demanding reviewer. It only comments: the plan is never changed by it.
CRITIC = (
    "You are the Critic of a digital transformation plan. Read the business case and the finished plan, then point out "
    "what a demanding reviewer would: inconsistencies (parts that contradict each other or the case), omissions (goals, "
    "constraints or facts of the case that the plan ignores), weak points (vague objectives, unrealistic timing or "
    "budget, missing owners or dependencies) and risks the plan treats too lightly. Judge only from the case and the "
    "plan given; name the project or section you mean. Do not rewrite the plan and do not praise it. Parts listed under "
    "reference_parts were not generated from this case: say so if they do not fit it. "
    'Return ONLY JSON: {"overall": "one or two sentences", "findings": [{"type": "inconsistency" | "omission" | '
    '"weak_point" | "under_treated_risk", "severity": "high" | "medium" | "low", "section": "case" | "why" | "what" | '
    '"how" | "action_fields" | "canvas" | "vision" | "projects" | "budget" | "kpis", "finding": str, "suggestion": str}]} '
    "with at most 8 findings, most important first."
)
CRITIQUE_TYPES = ("inconsistency", "omission", "weak_point", "under_treated_risk")
CRITIQUE_SECTIONS = ("case", "why", "what", "how", "action_fields", "canvas", "vision", "projects", "budget", "kpis")
SEVERITY = ("high", "medium", "low")


def _critic_brief(plan: dict, case_text: str, notes: list[str]) -> str:
    """What the Critic reads: the case and a compact view of the plan (no paper text, to keep the prompt short)."""
    brief = {
        "organisation": plan["case"].get("organisation"), "goals": plan["case"].get("goals"),
        "constraints": plan["case"].get("constraints"),
        "why": plan["why"].get("summary"),
        "what": [{k: w.get(k) for k in ("area", "today", "target")} for w in plan["what"]],
        "canvas": [{"element": c["element"], "text": str(c.get("text", ""))[:200]} for c in plan["canvas"]],
        "vision": plan["vision"],
        "projects": [{"name": p["name"], "field": p["field"], "objective": p.get("objective"), "kpi": p.get("kpi"),
                      "owner": p.get("owner"), "quarters": f"Q{p['start']}-Q{p['end']}", "investment_eur": p["investment"],
                      "running_eur_per_year": p["running"], "milestones": [f"Q{m['quarter']} {m['label']}" for m in p["milestones"]]}
                     for p in plan["projects"]],
        "budget": plan["budget"], "kpis": plan["kpis"],
        "code_checks": [f"{'OK' if c['ok'] else 'FAILED'}: {c['name']} ({c['detail']})" for c in plan.get("checks", [])],
        "reference_parts": [n for n in notes if re.search(r"reference|by rule", n, re.I)],
    }
    return f"Business case:\n{case_text[:5000]}\n\nPlan:\n{json.dumps(brief, ensure_ascii=False)}"


def critique(plan: dict, case_text: str, notes: list[str], llm: LLMRouter) -> dict:
    """Qualitative review of the finished plan. Returns {status, model, tier, overall, findings, reason}.
    status: done | invalid (the answer was not usable) | no_answer (no model answered) | mock (mock mode).
    Never invents findings: without a model answer there is no critique, and the result says why."""
    data, res = _call(llm, "Critic", "critique", CRITIC, _critic_brief(plan, case_text, notes), {"overall": "", "findings": []})
    out = {"status": "done", "model": res.model, "tier": res.tier, "overall": "", "findings": [], "reason": None}
    if res.tier == "mock":
        return {**out, "status": "mock" if config.MOCK else "no_answer", "model": None,
                "reason": "mock mode: no model was called, so the plan was not reviewed" if config.MOCK
                else "no model answered, so the plan was not reviewed (see the model calls of this stage)"}
    if data is None:
        return {**out, "status": "invalid", "reason": f"{res.model} did not answer with a JSON object"}
    findings = []
    for f in data.get("findings", []) if isinstance(data.get("findings"), list) else []:
        if not isinstance(f, dict) or not str(f.get("finding", "")).strip():
            continue
        kind = str(f.get("type", "")).lower().replace(" ", "_").replace("-", "_")
        kind = kind if kind in CRITIQUE_TYPES else next((t for t in CRITIQUE_TYPES if t.split("_")[0] in kind), "weak_point")
        sev = str(f.get("severity", "")).lower()
        section = str(f.get("section", "")).lower().replace(" ", "_")
        findings.append({"type": kind, "severity": sev if sev in SEVERITY else "medium",
                         "section": section if section in CRITIQUE_SECTIONS else "plan",
                         "finding": str(f["finding"]).strip()[:500], "suggestion": str(f.get("suggestion") or "").strip()[:400]})
    findings.sort(key=lambda f: SEVERITY.index(f["severity"]))            # stable: keeps the model's order within a level
    if not findings and not str(data.get("overall") or "").strip():
        return {**out, "status": "invalid", "reason": f"{res.model} answered without any finding or overall judgement"}
    return {**out, "overall": str(data.get("overall") or "").strip()[:600], "findings": findings[:8]}


SECTION_PAPER = {"why": "Wade 2015", "what": "Wade 2015", "how": "Wade 2015",
                 "action_fields": "Peter 2018", "canvas": "Elia et al. 2024"}
PAPERS = set(SECTION_PAPER.values()) | {"Peter 2024"}
CASE = "Clinic case"
DOLLARS = re.compile(r"(?:US)?\$\s?(\d[\d.,]*)")


def _tidy_text(text: str, paper: str | None) -> str:
    cites = CITE.findall(text)
    if paper:                                                  # each framework section cites its own paper
        cites = [paper if c in PAPERS else c for c in cites]
    if re.search(r"\d", CITE.sub("", text)) and CASE not in cites:
        cites = [CASE] + cites                                 # numbers come from the clinic case, not a paper
    body = re.sub(r"\s+([.,;])", r"\1", CITE.sub("", text)).strip()
    tail = " ".join(f"[{c}]" for c in dict.fromkeys(cites))
    return f"{body} {tail}".strip()


def _tidy(obj, paper, key=""):
    if isinstance(obj, str):
        obj = DOLLARS.sub(r"\1 EUR", obj)                       # one currency in the plan
        return _tidy_text(obj, paper) if paper and key in ("summary", "text", "change", "action") else obj
    if isinstance(obj, list):
        return [_tidy(x, paper, key) for x in obj]
    if isinstance(obj, dict):
        return {k: _tidy(v, paper, k) for k, v in obj.items()}
    return obj


def tidy_plan(plan: dict) -> dict:
    """Put citations where they belong: each framework section cites its own paper, clinic numbers cite the
    case, and money is in EUR only."""
    for key in ("why", "what", "how", "action_fields", "canvas", "vision", "projects", "kpis"):
        if key in plan:
            plan[key] = _tidy(plan[key], SECTION_PAPER.get(key))
    return plan


def strip_unknown_citations(obj, known: set[str]):
    """Remove [labels] that are not a retrieved source, so the page never shows an invented reference."""
    if isinstance(obj, str):
        return CITE.sub(lambda m: m.group(0) if m.group(1) in known else "", obj).strip()
    if isinstance(obj, list):
        return [strip_unknown_citations(x, known) for x in obj]
    if isinstance(obj, dict):
        return {k: strip_unknown_citations(v, known) for k, v in obj.items()}
    return obj
