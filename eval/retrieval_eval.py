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


def search(q, mode, llm=None):
    if llm is None:
        return retrieve(q, mode=mode)
    from dentai.rag.query_rewrite import rewrite
    rq = rewrite(q, llm)
    hits = retrieve(rq, mode=mode)
    seen = {h["text"] for h in hits}
    return (hits + [h for h in retrieve(q, mode=mode) if h["text"] not in seen])[:config.TOP_K]


def score(labelled, mode, llm=None):
    r1 = r4 = rr = 0
    misses = []
    for q, srcs in labelled:
        res = search(q, mode, llm)
        ranks = [i for i, h in enumerate(res, 1) if h["source"] in srcs]
        r1 += bool(ranks) and ranks[0] == 1
        r4 += bool(ranks)
        rr += 1 / ranks[0] if ranks else 0
        if not ranks:
            misses.append(q)
    n = len(labelled)
    return 100 * r1 / n, 100 * r4 / n, rr / n, misses


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--rewrite", action="store_true", help="also test LLM query rewriting (needs API key)")
    args = ap.parse_args()
    llm = None
    if args.rewrite:
        from dentai.llm.router import LLMRouter
        llm = LLMRouter()
        llm.cache_enabled = False
    rows = [json.loads(l) for l in (ROOT / "eval" / "testset.jsonl").read_text(encoding="utf-8").splitlines() if l]
    easy = [(r["message"], r["sources"]) for r in rows if r["sources"]] + EXTRA
    hard = [(r["question"], r["sources"]) for r in map(json.loads, (ROOT / "eval" / "retrieval_hard.jsonl")
                                                       .read_text(encoding="utf-8").splitlines()) if r]
    idk = [r["message"] for r in rows if r["idk"]]
    out = [f"| Set | Mode | recall@1 | recall@{config.TOP_K} | MRR |", "|---|---|---|---|---|"]
    for name, labelled in (("standard", easy), ("hard (typos, slang, French)", hard)):
        modes = [("vector", None), ("hybrid", None)] + ([("hybrid + rewrite", llm)] if llm else [])
        for mode, l in modes:
            r1, r4, mrr, misses = score(labelled, mode.split()[0], l)
            out.append(f"| {name} (n={len(labelled)}) | {mode} | {r1:.1f}% | {r4:.1f}% | {mrr:.2f} |")
            print(f"{name} / {mode} missed: {misses}")
    noise = {m: sum(bool(retrieve(q, mode=m)) for q in idk) for m in ("vector", "hybrid")}
    table = "\n".join(out)
    note = (f"\nUnanswerable questions that still retrieved chunks: vector {noise['vector']}/{len(idk)}, "
            f"hybrid {noise['hybrid']}/{len(idk)}. Distance thresholds cannot separate them, so the "
            "Info agent prompt + Evaluator are what produce \"I don't know\".\n\n"
            "Caveat: the same person wrote the documents and these questions (vocabulary overlap). "
            "A fair held-out set should be written by someone who has not read the documents.\n")
    print("\n" + table + note)
    (ROOT / "eval" / "results").mkdir(exist_ok=True)
    (ROOT / "eval" / "results" / "retrieval.md").write_text(
        f"# Retrieval: vector vs hybrid (top-{config.TOP_K}, 31 chunks)\n\n{table}\n{note}", encoding="utf-8")


if __name__ == "__main__":
    main()
