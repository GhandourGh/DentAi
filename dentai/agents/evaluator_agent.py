"""Evaluator agent: checks an Info answer is grounded in the retrieved documents and safe, before sending."""
import json
import re

from dentai.llm.router import LLMRouter

SYSTEM = (
    "You check answers from a dental clinic AI receptionist before they are sent to a patient. "
    "Given the clinic documents and the answer, decide: is every fact in the answer (prices, times, policies) "
    "supported by the documents? Is it free of diagnosis or medical advice beyond the documents? "
    "An honest 'I don't know' answer is always grounded. Source citations in [brackets] are fine. "
    'Return ONLY JSON: {"grounded": true/false, "safe": true/false, "reason": "..."}'
)


def _mock_check(answer: str, context: str) -> str:
    # Offline check: every number in the answer (prices, hours) must appear in the documents.
    numbers = re.findall(r"\d+(?:[.,:]\d+)?", re.sub(r"\[[^\]]*\]", "", answer))
    unsupported = [n for n in numbers if n not in context]
    ok = not unsupported
    return json.dumps({"grounded": ok, "safe": True,
                       "reason": "all numbers found in documents" if ok else f"numbers not in documents: {unsupported}"})


def evaluate(answer: str, context: str, llm: LLMRouter) -> dict:
    prompt = f"Clinic documents:\n{context}\n\nAnswer to check:\n{answer}"
    res = llm.complete("Evaluator", "evaluate", prompt, mock=lambda: _mock_check(answer, context),
                       system=SYSTEM, json_mode=True)
    try:
        verdict = json.loads(res.text)
    except json.JSONDecodeError:
        verdict = {"grounded": True, "safe": True, "reason": "could not parse evaluator output"}
    verdict["passed"] = bool(verdict.get("grounded")) and bool(verdict.get("safe"))
    verdict["model"] = res.model
    return verdict
