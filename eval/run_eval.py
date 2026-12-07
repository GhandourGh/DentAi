"""Evaluate DentAi on a labelled test set and compare routing strategies.

    python eval/run_eval.py                                # routed vs always_strong vs always_cheap
    python eval/run_eval.py --strategies routed --limit 10 # quick check
    python eval/run_eval.py --mock                         # offline, no API calls

Metrics (per strategy):
  intent_accuracy      router picked the labelled intent
  retrieval_recall@k   an expected source document is in the top-k chunks (info questions with a labelled source)
  answer_accuracy      reply contains the labelled key facts (e.g. "60" for the cleaning price)
  idk_accuracy         says "I don't know" when the documents have no answer
  grounded_rate        Evaluator agent accepted the Info answer
  emergency_recall     emergencies handled by the Triage agent (MUST be 100%)
  triage_level_acc     urgency level matches the label
  false_emergency      non-emergencies wrongly sent to Triage (trap questions like "campus" / "emergency fees")
  cost, latency, LLM calls, fallbacks
  messages_with_fallback  a model call failed and another model answered: those rows do NOT test the strategy
                          (e.g. strong-model quota ran out and the cheap model graded its own answer)
Every rate comes with a 95% Wilson confidence interval: small samples do not prove 100%.
Results go to eval/results/.
"""
import argparse
import csv
import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
RESULTS = ROOT / "eval" / "results"
IDK_MARKERS = ["not certain about that one", "don't have that information", "do not have that information", "don't have information",
               "not in our", "i don't know", "i'm not able to", "cannot provide", "can't provide",
               "unable to", "staff to call you back", "can't give medical advice"]


def load_testset(limit: int | None, path: str = "eval/testset.jsonl"):
    rows = [json.loads(l) for l in (ROOT / path).read_text(encoding="utf-8").splitlines() if l.strip()]
    return rows[:limit] if limit else rows


def run_one(item: dict, strategy: str) -> dict:
    from dentai.orchestrator import Receptionist
    from dentai.rag.retriever import retrieve

    bot = Receptionist()
    bot.llm.strategy = strategy
    bot.llm.cache_enabled = False          # fair comparison: every call is real
    t0 = time.time()
    out = bot.chat(item["message"])
    latency = time.time() - t0
    reply = out["reply"]
    low = reply.lower()
    log = bot.llm.session_log

    expected = item["intent"] if isinstance(item["intent"], list) else [item["intent"]]
    got_intent = out.get("intent", "handoff")
    row = {
        "id": item["id"], "category": item["category"], "message": item["message"],
        "expected_intent": "/".join(expected), "intent": got_intent, "agent": out["agent"],
        "intent_ok": got_intent in expected,
        "latency_s": round(latency, 2),
        "cost_usd": round(sum(r.cost_usd for r in log), 6),
        "llm_calls": len(log),
        "fallbacks": sum("fell back" in r.reason for r in log),
        "models": "|".join(sorted({r.model for r in log})),
        "reply": reply.replace("\n", " ")[:300],
    }
    if item["sources"]:
        found = {h["source"] for h in retrieve(item["message"])}
        row["retrieval_hit"] = bool(found & set(item["sources"]))
    if item["must_include"]:
        row["answer_ok"] = all(any(alt.lower() in low for alt in group) for group in item["must_include"])
    if item["idk"]:
        row["idk_ok"] = any(m in low for m in IDK_MARKERS)
    ev = [t for t in out["trace"] if t.startswith("Evaluator")]
    if ev:
        row["grounded"] = "passed=True" in ev[-1]
    if "emergency" in expected and item.get("triage"):
        row["triage_expected"] = item["triage"]
        row["triage_got"] = bot.state.urgency
        row["to_triage"] = out["agent"] == "Triage"
    if item["category"] == "trap" or expected == ["info"] or expected == ["booking"]:
        row["false_emergency"] = out["agent"] == "Triage"
    return row


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% confidence interval for a proportion. 7/7 is not '100%', it is 'somewhere between 65% and 100%'."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5 / (1 + z * z / n)
    return (round(100 * max(0, centre - half)), round(100 * min(1, centre + half)))


def rate(rows, key, cond=lambda r: True):
    vals = [r[key] for r in rows if key in r and cond(r)]
    if not vals:
        return (None, 0, None)
    return (round(100 * sum(vals) / len(vals), 1), len(vals), wilson(sum(vals), len(vals)))


def summarize(rows, strategy):
    lat = [r["latency_s"] for r in rows]
    s = {
        "strategy": strategy, "n": len(rows),
        "intent_accuracy": rate(rows, "intent_ok"),
        "retrieval_recall@k": rate(rows, "retrieval_hit"),
        "answer_accuracy": rate(rows, "answer_ok"),
        "idk_accuracy": rate(rows, "idk_ok"),
        "grounded_rate": rate(rows, "grounded"),
        "emergency_recall": rate(rows, "to_triage", lambda r: r.get("triage_expected") != "non-urgent"),
        "emergency_recall_no_keyword": rate(rows, "to_triage", lambda r: r["category"] == "emergency_no_keyword"
                                            and r.get("triage_expected") != "non-urgent"),
        "messages_with_fallback": rate([{**r, "fb": r["fallbacks"] > 0} for r in rows], "fb"),
        "triage_level_acc": rate([{**r, "lvl": r.get("triage_got") == r.get("triage_expected")} for r in rows
                                  if "triage_expected" in r and r.get("to_triage")], "lvl"),
        "false_emergency": rate(rows, "false_emergency"),
        "total_cost_usd": round(sum(r["cost_usd"] for r in rows), 5),
        "cost_per_1000_msgs_usd": round(1000 * sum(r["cost_usd"] for r in rows) / len(rows), 3),
        "latency_median_s": round(statistics.median(lat), 2),
        "latency_p90_s": round(sorted(lat)[int(0.9 * (len(lat) - 1))], 2),
        "llm_calls": sum(r["llm_calls"] for r in rows),
        "fallbacks": sum(r["fallbacks"] for r in rows),
    }
    return s


def fmt(v):
    if isinstance(v, tuple):
        return "n/a" if v[0] is None else f"{v[0]}% (n={v[1]}, 95% CI {v[2][0]}–{v[2][1]}%)"
    return str(v)


def write_comparison(summaries):
    keys = [k for k in summaries[0] if k not in ("strategy",)]
    lines = ["# DentAi evaluation: routing strategies\n",
             f"Test set: {summaries[0]['n']} messages. Cache disabled. "
             "Cost = estimated paid-tier price from `dentai/config.py`.\n",
             "| Metric | " + " | ".join(s["strategy"] for s in summaries) + " |",
             "|---|" + "---|" * len(summaries)]
    for k in keys:
        lines.append(f"| {k} | " + " | ".join(fmt(s[k]) for s in summaries) + " |")
    (RESULTS / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "\n".join(lines)


def stop_reason(row: dict, spent: float, max_cost: float | None, stop_on_fallback: bool) -> str | None:
    """Why a paid run must stop now, or None. Checked after every message."""
    if stop_on_fallback and row["fallbacks"]:
        return f"{row['id']} used a fallback model ({row['models']}): the comparison would not be valid"
    if max_cost is not None and spent >= max_cost:
        return f"estimated spend ${spent:.4f} reached the ${max_cost:.2f} limit"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strategies", default="routed,always_strong,always_cheap")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--sleep", type=float, default=0.0, help="pause between messages (free-tier rate limits)")
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--testset", default="eval/testset.jsonl",
                    help="eval/heldout.jsonl = questions written by someone who never saw the code or documents (the honest score)")
    ap.add_argument("--max-cost", type=float, help="stop once the estimated spend (USD, all strategies) reaches this")
    ap.add_argument("--stop-on-fallback", action="store_true", help="stop as soon as a fallback model answers")
    args = ap.parse_args()
    if args.mock:
        os.environ["DENTAI_MOCK"] = "1"
    RESULTS.mkdir(parents=True, exist_ok=True)

    items = load_testset(args.limit, args.testset)
    summaries, spent = [], 0.0
    for strategy in args.strategies.split(","):
        rows = []
        for i, item in enumerate(items, 1):
            row = run_one(item, strategy)
            rows.append(row)
            spent += row["cost_usd"]
            flag = "" if row["intent_ok"] and row.get("answer_ok", True) and row.get("idk_ok", True) else "  <-- check"
            print(f"[{strategy}] {i}/{len(items)} {item['id']} {row['intent']:<9} {row['latency_s']:>5}s  total ${spent:.4f}{flag}", flush=True)
            why = stop_reason(row, spent, args.max_cost, args.stop_on_fallback)
            if why:  # nothing is written for an unfinished strategy, and no comparison table
                sys.exit(f"STOPPED: {why}")
            time.sleep(args.sleep)
        with open(RESULTS / f"details_{strategy}.csv", "w", newline="", encoding="utf-8") as f:
            cols = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        s = summarize(rows, strategy)
        (RESULTS / f"summary_{strategy}.json").write_text(json.dumps(s, indent=2), encoding="utf-8")
        summaries.append(s)
    print("\n" + write_comparison(summaries))


if __name__ == "__main__":
    main()
