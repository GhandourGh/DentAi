"""The four clinic plan steps, named after the roles in the course brief, plus code checks (the Evaluator role).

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
    return data if isinstance(data, dict) else None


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
    return _parse(res.text), res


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
    "case and the papers, and cite papers in square brackets exactly as labelled, e.g. [Wade 2015]. Short plain "
    "sentences. Return ONLY JSON with these keys:\n"
    '"why": {"summary": str, "drivers": [{"driver": "Customers"|"Competitors"|"Technology", "text": str}]};\n'
    '"what": 7 items, one per digitization piano area (' + ", ".join(fw.PIANO) + '): {"area", "today": 1-5, "target": 1-5, "change": str};\n'
    '"how": 3 items (' + ", ".join(fw.AGILITY) + '): {"capability", "text"};\n'
    '"action_fields": 7 items (' + ", ".join(fw.ACTION_FIELDS) + '): {"field", "today", "action"};\n'
    '"canvas": 10 items (Purpose, Process, People, Platform, Partners, Product, Performance, Planet, Protection, Privacy): {"group", "element", "text"}.'
)


def _fill_list(items, key, names, ref_items, notes, label):
    """Keep one item per known name (fixing the spelling), add the reference item for any name the model missed."""
    out, seen = [], set()
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict):
            continue
        name = _match(it.get(key, ""), names)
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
    "contain a number. Cite papers in square brackets as labelled. Return ONLY JSON: "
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
    kpis = [k for k in (data or {}).get("kpis", []) if isinstance(k, dict) and k.get("name")] \
        if isinstance((data or {}).get("kpis"), list) else []
    if not kpis:
        kpis = ref["kpis"]
        notes.append("Strategist: no KPI table, used the reference KPIs")
    vision = str((data or {}).get("vision") or "") or ref["vision"]
    return {"vision": vision, "projects": projects, "kpis": kpis}, notes


# ---------------------------------------------------------------- Roadmap Generator
GENERATOR = (
    "You are the Roadmap Generator. Lay the given projects into Peter's (2024) roadmap template over 12 quarters "
    "(Q1-Q4 = year 1). Keep the same project names and order. Budgets in EUR: one-off investment and yearly running "
    "cost. Stay within the case budget. Return ONLY JSON: "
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


def roadmap_generator(case: dict, strategy: dict, llm: LLMRouter) -> tuple[list[dict], list[str]]:
    ref_rows = {p["name"]: p for p in _ref("projects")}
    ref = {"projects": [ref_rows.get(p["name"], {"name": p["name"], "investment": 5000, "running": 1000, "start": 1 + i,
                                                 "end": 2 + i, "milestones": [{"label": "Done", "quarter": 2 + i}]})
                        for i, p in enumerate(strategy["projects"])]}
    prompt = f"Case constraints: {case.get('constraints')}\nProjects:\n{json.dumps(strategy['projects'], ensure_ascii=False)}"
    notes = []
    data, res = _call(llm, "Roadmap Generator", "roadmap", GENERATOR, prompt, ref)
    rows = _schedule(strategy["projects"], data, notes)
    if rows is None and res.tier not in ("strong", "local", "mock"):
        notes.append("Roadmap Generator: cheap model answer unusable, retried on the strong model")
        data, res = _call(llm, "Roadmap Generator", "roadmap", GENERATOR, prompt, ref, escalate=True)
        rows = _schedule(strategy["projects"], data, notes)
    if rows is None:
        notes.append("Roadmap Generator: unusable answer, used the reference schedule")
        rows = _schedule(strategy["projects"], ref, notes)
    return rows, notes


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
    text = json.dumps(obj, ensure_ascii=False)
    return CITE.findall(text)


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
    add("Within the case budget", limit is None or total <= limit * 1.1,
        f"{total:,.0f} EUR over 3 years" + (f" against about {limit:,.0f} EUR" if limit else " (no budget in the case)"))
    privacy = [p for p in projects if re.search(r"privacy|gdpr|dpia|safety|security", (p["name"] + p["objective"]).lower())]
    first_live = min((p["start"] for p in projects if p["field"] in ("New technologies", "Customer centricity")), default=1)
    add("Privacy and safety work starts first", privacy and min(p["start"] for p in privacy) <= first_live,
        privacy[0]["name"] if privacy else "no privacy or safety project")
    cites = citations_in({k: plan[k] for k in ("why", "how", "action_fields", "canvas", "vision", "projects")})
    unknown = sorted({c for c in cites if c not in known_labels})
    add("Citations point to retrieved papers", cites and not unknown,
        f"{len(cites)} citations" + (f"; unknown: {', '.join(unknown)}" if unknown else ""))
    return checks


def strip_unknown_citations(obj, known: set[str]):
    """Remove [labels] that are not a retrieved source, so the page never shows an invented reference."""
    if isinstance(obj, str):
        return CITE.sub(lambda m: m.group(0) if m.group(1) in known else "", obj).strip()
    if isinstance(obj, list):
        return [strip_unknown_citations(x, known) for x in obj]
    if isinstance(obj, dict):
        return {k: strip_unknown_citations(v, known) for k, v in obj.items()}
    return obj
