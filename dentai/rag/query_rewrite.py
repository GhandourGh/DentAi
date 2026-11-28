"""Query rewriting: turn a patient's message (typos, slang, French) into a clean English search query.

Why: our embedding model (all-MiniLM-L6-v2) is English-only and our documents use clinic vocabulary.
On the hard retrieval set, 'combien coûte un détartrage' and 'what if i just dont show up' miss with plain
search. One cheap-model call rewrites them to 'price of scale and polish (teeth cleaning)' and
'missed appointment fee'. Measure with:  python eval/retrieval_eval.py --rewrite
"""
from dentai.llm.router import LLMRouter

SYSTEM = (
    "Rewrite the patient's message as a short English search query for a dental clinic's documents "
    "(price list, opening hours, treatments, cancellation and late policy, insurance, FAQ, clinic info). "
    "Fix typos, translate to English, and use standard clinic words "
    "(e.g. 'teeth cleaning / scale and polish', 'missed appointment fee', 'payment instalments', "
    "'extraction', 'root canal', 'opening hours'). Return ONLY the query, max 15 words."
)


def rewrite(message: str, llm: LLMRouter) -> str:
    res = llm.complete("Retriever", "rewrite", message, mock=lambda: message, system=SYSTEM)
    q = res.text.strip().strip('"').splitlines()[0] if res.text.strip() else message
    return q[:200]
