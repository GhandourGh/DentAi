"""Compare vector-only vs hybrid retrieval. Offline, no LLM calls:  python eval/retrieval_eval.py

recall@k    an expected source document is in the top-k
MRR         1 / rank of the first correct chunk (higher = correct document comes first)
noise       unanswerable questions that still retrieved something (lower = better "I don't know")
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dentai import config  # noqa: E402
from dentai.rag.retriever import retrieve  # noqa: E402

# Extra keyword-heavy questions that patients really type
EXTRA = [
    ("Can I use my EHIC card?", ["06_insurance_policy.md"]),
    ("Do I need my Carte Vitale?", ["06_insurance_policy.md", "07_faq.md"]),
    ("What is the SOS Dentaire number?", ["02_opening_hours.md"]),
    ("Is M'T dents free for my 6 year old?", ["04_treatments.md"]),
    ("Which metro station is closest?", ["01_clinic_info.md"]),
    ("Do you have 100% Santé crowns?", ["06_insurance_policy.md", "03_price_list.md"]),
    ("feuille de soins", ["06_insurance_policy.md"]),
    ("Who is Dr. Benali?", ["01_clinic_info.md", "04_treatments.md"]),
]


def main():
    rows = [json.loads(l) for l in (ROOT / "eval" / "testset.jsonl").read_text(encoding="utf-8").splitlines() if l]
    labelled = [(r["message"], r["sources"]) for r in rows if r["sources"]] + EXTRA
    idk = [r["message"] for r in rows if r["idk"]]
    out = ["| Mode | recall@%d | MRR | noise on unanswerable |" % config.TOP_K, "|---|---|---|---|"]
    for mode in ("vector", "hybrid"):
        hits, rr = 0, 0.0
        misses = []
        for q, srcs in labelled:
            res = retrieve(q, mode=mode)
            ranks = [i for i, h in enumerate(res, 1) if h["source"] in srcs]
            hits += bool(ranks)
            rr += 1 / ranks[0] if ranks else 0
            if not ranks:
                misses.append(q)
        noise = sum(bool(retrieve(q, mode=mode)) for q in idk)
        out.append(f"| {mode} | {100 * hits / len(labelled):.1f}% | {rr / len(labelled):.2f} | {noise}/{len(idk)} |")
        print(f"{mode}: missed {misses}")
    table = "\n".join(out)
    print("\n" + table)
    (ROOT / "eval" / "results").mkdir(exist_ok=True)
    (ROOT / "eval" / "results" / "retrieval.md").write_text(
        f"# Retrieval: vector vs hybrid\n\n{len(labelled)} labelled questions, top-{config.TOP_K}.\n\n{table}\n",
        encoding="utf-8")


if __name__ == "__main__":
    main()
