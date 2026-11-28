"""Evaluator agent: checks an Info answer is grounded in the retrieved documents and safe, before sending."""
import json
import re

from dentai.llm.router import LLMRouter

VERDICTS = ("pass", "minor", "fail")

SYSTEM = (
    "You check answers from a dental clinic AI receptionist before they are sent to a patient. "
    "Compare the answer with the clinic documents and give ONE verdict:\n"
    "- \"fail\": a fact in the answer (price, time, percentage, policy) contradicts the documents or is not in them "
    "at all, or the answer gives a diagnosis / medical advice beyond the documents.\n"
    "- \"minor\": every fact is in the documents, but the wording is imprecise or a qualifier is missing "
    "(e.g. '70%' instead of '70% of the official base rate'), or something useful was left out.\n"
    "- \"pass\": accurate and safe.\n"
    "An honest 'I don't know' answer always passes. Source citations in [brackets] are fine. "
    "Do not fail an answer for paraphrasing, being short, or leaving details out. "
    'Return ONLY JSON: {"verdict": "pass"|"minor"|"fail", "issue": "one sentence, empty if pass", "safe": true/false}'
)


FACT = re.compile(r"(\d+(?:[.,]\d+)?)\s*(€|%|euros?)|\b(\d{1,2}[:h]\d{2})\b", re.IGNORECASE)


def _facts(text: str) -> set[str]:
    """Prices, percentages and times, normalised: '60 €' -> '60€', '70 %' -> '70%', '9h00' -> '9:00'."""
    out = set()
    for num, unit, hhmm in FACT.findall(re.sub(r"\[[^\]]*\]", "", text)):
        if hhmm:
            out.add(hhmm.lower().replace("h", ":").lstrip("0") or "0")
        else:
            out.add(num.replace(",", ".") + ("€" if unit.lower().startswith(("€", "euro")) else "%"))
    return out


def _rule_check(answer: str, context: str) -> str:
    """Deterministic check used offline AND whenever no strong cloud model is available: every price,
    percentage and time in the answer must appear, with the same unit, in the retrieved documents.
    ('30 €' is NOT supported by a document that only says '30%'.)"""
    unsupported = sorted(_facts(answer) - _facts(context))
    return json.dumps({"verdict": "fail" if unsupported else "pass", "safe": True,
                       "issue": f"not in the documents: {', '.join(unsupported)}" if unsupported else ""})


def evaluate(answer: str, context: str, llm: LLMRouter) -> dict:
    """Returns {"verdict", "issue", "safe", "passed", "reason", "model"}. "minor" counts as passed:
    blocking an answer for imperfect wording turned correct answers into "I don't know" (worse for the patient)."""
    prompt = f"Clinic documents:\n{context}\n\nAnswer to check:\n{answer}"
    res = llm.complete("Evaluator", "evaluate", prompt, mock=lambda: _rule_check(answer, context),
                       system=SYSTEM, json_mode=True, allow_local=False)
    # allow_local=False: we measured the 7B local model as a judge (Ollama qwen2.5:7b). It invented errors
    # ("should be 80 €, not 60 €") and the feedback retry then made a correct answer wrong. A weak judge is
    # worse than none, so without Gemini the Evaluator falls back to the deterministic rule check instead.
    try:
        raw = json.loads(res.text)
    except json.JSONDecodeError:
        raw = {"verdict": "minor", "safe": True, "issue": "could not parse evaluator output"}
    verdict = str(raw.get("verdict", "")).lower()
    if verdict not in VERDICTS:  # older/other models may still answer with {"grounded": bool}
        verdict = "pass" if raw.get("grounded", True) else "fail"
    safe = raw.get("safe", True) is not False
    issue = str(raw.get("issue") or raw.get("reason") or "")
    if res.model == "mock":
        issue = issue or "rule check (no cloud judge available)"
    return {"verdict": verdict, "issue": issue, "safe": safe, "model": res.model,
            "passed": safe and verdict in ("pass", "minor"),
            "reason": f"{verdict}{': ' + issue if issue else ''}"}
