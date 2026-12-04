"""Clinic plan evaluation: how good, and how much the models' own work, are the generated roadmaps?

Runs the real pipeline (dentai/plan/pipeline.py) on several business cases and measures, for each run:
  - did the Planner read the right organisation (not the reference clinic)?
  - how many parts of the plan were replaced by the DentAi reference plan or by rules (fallbacks), and which stages failed;
  - leaks: words of the DentAi case (dental, DentAi, ...) found in a plan for another company;
  - the code checks passed, and what the Critic agent found (by severity);
  - which model actually answered each stage, LLM calls, tokens, cost and time.

    python eval/plan_eval.py --mode cloud                  # every case in eval/plan_cases + DentAi's own case
    python eval/plan_eval.py --mode local --cases vet_clinic
    python eval/plan_eval.py --mode cloud --runs 3         # repeat to see how stable the results are

Results: eval/results/plan_eval_<mode>.md (table), .json (every figure), and each generated plan in
eval/results/plans/<case>_<mode>_<run>.md. The cache is off by default so every run calls the models again.
A run in mock mode (no GOOGLE_API_KEY or DENTAI_MOCK=1) only shows the reference plan: the report says so.
"""
import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dentai import config  # noqa: E402
from dentai.llm.router import LLMRouter  # noqa: E402
from dentai.plan import pipeline  # noqa: E402

CASES_DIR = Path(__file__).resolve().parent / "plan_cases"
RESULTS = Path(__file__).resolve().parent / "results"
DENTAI = {"id": "dentai", "text": None, "expected_organisation": "DentAi", "leak_terms": []}   # the default case
MODEL_STAGES = ("planner", "canvas", "strategist", "roadmap")


def load_cases(names: list[str] | None) -> list[dict]:
    cases = [DENTAI]
    for path in sorted(CASES_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        meta = re.match(r"\s*<!--\s*(\{.*?\})\s*-->", text, flags=re.S)
        info = json.loads(meta.group(1)) if meta else {}
        cases.append({"id": path.stem, "text": re.sub(r"\s*<!--.*?-->\s*", "", text, count=1, flags=re.S).strip(),
                      "expected_organisation": info.get("expected_organisation", ""), "leak_terms": info.get("leak_terms", [])})
    if names:
        unknown = set(names) - {c["id"] for c in cases}
        if unknown:
            raise SystemExit(f"Unknown case(s): {', '.join(sorted(unknown))}. Known: {', '.join(c['id'] for c in cases)}")
        cases = [c for c in cases if c["id"] in names]
    return cases


def leaks(markdown: str, terms: list[str]) -> dict[str, int]:
    """Words of another company in this plan. The Critique and Sources sections are left out: they may name the
    reference plan or the papers on purpose."""
    body = re.split(r"\n## (?:Critique|Sources)\b", markdown)[0]
    found = {t: len(re.findall(rf"(?i)\b{re.escape(t)}", body)) for t in terms}
    return {t: n for t, n in found.items() if n}


def run_case(case: dict, mode: str, cache: bool) -> dict:
    llm = LLMRouter(local_only=(mode == "local"), cache_enabled=cache)
    events, error, t0 = [], None, time.perf_counter()
    try:
        for ev in pipeline.run(llm, case["text"]):
            events.append(ev)
    except Exception as e:  # noqa: BLE001 - one failing case must not stop the evaluation; it is reported
        error = f"{type(e).__name__}: {str(e)[:300]}"
    row = {"case": case["id"], "mode": mode, "mock_mode": config.MOCK, "error": error,
           "elapsed_s": round(time.perf_counter() - t0, 1)}
    ends = {e["step"]: e for e in events if e.get("type") == "stage_end"}
    row["stages"] = {s: ends[s]["status"] if s in ends else "not run" for s, _ in pipeline.STEPS}
    row["failed_stages"] = [s for s, st in row["stages"].items() if st in ("failed", "skipped", "not run")]
    row["models"] = {s: sorted({f"{m['tier']}:{m['model']}" for m in ends[s].get("models", [])}) for s in ends}
    result = next((e for e in events if e.get("type") == "result"), None)
    if not result:
        return row
    plan = result["plan"]
    markdown = pipeline.to_markdown(plan)
    org = plan["case"]["organisation"]
    crit = plan.get("critique") or {}
    row.update({
        "organisation": org,
        "organisation_ok": case["expected_organisation"].casefold() in org.casefold() if case["expected_organisation"] else None,
        "reference_parts": len(result.get("fallbacks", [])), "fallbacks": result.get("fallbacks", []),
        # done AND answered by a real model (a mock answer or a cached one counts only if a model wrote it)
        "model_stages_from_model": sum(row["stages"].get(s) == "done" and any(not m.startswith("mock:") for m in row["models"].get(s, []))
                                       for s in MODEL_STAGES),
        "leaks": leaks(markdown, case["leak_terms"]),
        "checks_passed": sum(c["ok"] for c in plan["checks"]), "checks_total": len(plan["checks"]),
        "failed_checks": [c["name"] for c in plan["checks"] if not c["ok"]],
        "projects": len(plan["projects"]), "budget_3y_eur": plan["budget"]["three_year_total"],
        "critique_status": crit.get("status"), "critique_model": crit.get("model"),
        "critique_findings": {s: sum(f["severity"] == s for f in crit.get("findings", [])) for s in ("high", "medium", "low")},
        "critique": crit,
        "totals": result.get("totals", {}), "pipeline_s": round(result.get("elapsed_ms", 0) / 1000, 1),
        "markdown": markdown,
    })
    return row


def table(rows: list[dict]) -> list[str]:
    L = ["| Case | Run | Organisation read | Stages done by a model (of 4) | Parts from reference | Leaks | Checks | "
         "Critic findings (high/med/low) | LLM calls (local/cloud/mock) | Tokens in/out | Cost (USD, est.) | Time |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "organisation" not in r:
            L.append(f"| {r['case']} | {r['run']} | run failed: {r['error']} | | | | | | | | | {r['elapsed_s']} s |")
            continue
        t, c = r["totals"], r["critique_findings"]
        ok = {True: "yes", False: "**no**", None: "n/a"}[r["organisation_ok"]]
        crit = f"{c['high']}/{c['medium']}/{c['low']}" if r["critique_status"] == "done" else r["critique_status"]
        leak = ", ".join(f"{k} ×{v}" for k, v in r["leaks"].items()) or "none"
        L.append(f"| {r['case']} | {r['run']} | {ok} ({r['organisation']}) | {r['model_stages_from_model']} | {r['reference_parts']} | "
                 f"{leak} | {r['checks_passed']}/{r['checks_total']} | {crit} | {t.get('local_calls')}/{t.get('cloud_calls')}/"
                 f"{t.get('mock_answers')} | {t.get('input_tokens')}/{t.get('output_tokens')} | {t.get('cost_usd', 0):.4f} | {r['pipeline_s']} s |")
    return L


def report(rows: list[dict], mode: str) -> str:
    L = [f"# Clinic plan evaluation ({mode} mode)", "",
         f"Run on {time.strftime('%Y-%m-%d %H:%M')}. Local model: {config.FREE_MODEL or 'none'}; cloud: "
         f"{config.CHEAP_MODEL} (cheap) / {config.STRONG_MODEL} (strong). Cache {'on' if rows and rows[0].get('cache') else 'off'}.", ""]
    if any(r.get("mock_mode") for r in rows):
        L += ["> **Mock mode:** no model was called (no GOOGLE_API_KEY, or DENTAI_MOCK=1). Every plan below is the team's "
              "reference plan, so these figures say nothing about the models.", ""]
    L += ["How to read it: *Organisation read* = the Planner kept the company of the case. *Stages done by a model* = of "
          "Planner, Canvas, Strategist and Roadmap, how many ended without failing. *Parts from reference* = pieces of "
          "the plan filled from the DentAi reference plan or by rules. *Leaks* = DentAi words found in another "
          "company's plan. Cost is estimated from tokens and list prices.", ""]
    L += table(rows)
    for r in rows:
        L += ["", f"## {r['case']}, run {r['run']}"]
        if r.get("error"):
            L.append(f"- Pipeline error: {r['error']}")
        L.append("- Models that answered: " + "; ".join(f"{s}: {', '.join(m) or 'none'}" for s, m in r.get("models", {}).items()))
        if r.get("failed_stages"):
            L.append(f"- Failed or skipped stages: {', '.join(r['failed_stages'])}")
        for f in r.get("fallbacks", []):
            L.append(f"- From reference: {f}")
        for name in r.get("failed_checks", []):
            L.append(f"- Failed check: {name}")
        crit = r.get("critique") or {}
        if crit.get("status") == "done":
            L.append(f"- Critic ({crit['model']}): {crit['overall']}")
            L += [f"  - {f['severity'].upper()} {f['type']} ({f['section']}): {f['finding']}" for f in crit["findings"]]
        elif crit:
            L.append(f"- Critic: not available ({crit.get('reason')})")
        if r.get("markdown"):
            L.append(f"- Plan: `plans/{r['case']}_{r['mode']}_{r['run']}.md`")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None, out_dir: Path = RESULTS) -> list[dict]:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=("local", "cloud"), default="cloud")
    ap.add_argument("--cases", nargs="*", help="case ids (default: all)")
    ap.add_argument("--runs", type=int, default=1, help="runs per case (default 1)")
    ap.add_argument("--cache", action="store_true", help="reuse cached model answers (off by default)")
    args = ap.parse_args(argv)
    rows = []
    (out_dir / "plans").mkdir(parents=True, exist_ok=True)
    for case in load_cases(args.cases):
        for n in range(1, args.runs + 1):
            print(f"[plan eval] {case['id']} run {n}/{args.runs} ({args.mode})...", flush=True)
            row = {**run_case(case, args.mode, args.cache), "run": n, "cache": args.cache}
            if row.get("markdown"):
                (out_dir / "plans" / f"{case['id']}_{args.mode}_{n}.md").write_text(row["markdown"], encoding="utf-8")
            rows.append(row)
            print(f"  organisation ok: {row.get('organisation_ok')}, reference parts: {row.get('reference_parts')}, "
                  f"failed stages: {row.get('failed_stages')}, {row['elapsed_s']} s", flush=True)
    (out_dir / f"plan_eval_{args.mode}.json").write_text(
        json.dumps([{k: v for k, v in r.items() if k != "markdown"} for r in rows], ensure_ascii=False, indent=1), encoding="utf-8")
    (out_dir / f"plan_eval_{args.mode}.md").write_text(report(rows, args.mode), encoding="utf-8")
    print(f"Wrote {out_dir / f'plan_eval_{args.mode}.md'}")
    return rows


if __name__ == "__main__":
    main()
