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


ADDRESS = re.compile(r"\b(\d{1,3})(?:\s*(?:bis|ter))?,?\s+(rue|avenue|av\.?|boulevard|bd|place|all[ée]e|quai)\s+"
                     r"(?:de\s+la\s+|de\s+l'|des\s+|du\s+|de\s+)?([A-Za-zÀ-ÿ'-]+)", re.IGNORECASE)
PHONE_NR = re.compile(r"(?:\+33\s?|\b0)[1-9](?:[\s.]?\d{2}){4}\b")


def _facts(text: str) -> set[str]:
    """Prices, percentages, times, street addresses and phone numbers, normalised:
    '60 €' -> '60€', '70 %' -> '70%', '9h00' -> '9:00', '14 Rue Oberkampf' -> 'addr:14 rue oberkampf'.
    Addresses were added after a 7B model told a patient the clinic is at '14 Rue Oberkampf'."""
    out = set()
    for num, kind, word in ADDRESS.findall(text):
        out.add(f"addr:{num} {kind.lower().rstrip('.')} {word.lower()}")
    for ph in PHONE_NR.findall(text):
        digits = re.sub(r"\D", "", ph)
        out.add("tel:" + ("0" + digits[2:] if digits.startswith("33") else digits))
    for num, unit, hhmm in FACT.findall(re.sub(r"\[[^\]]*\]", "", text)):
        if hhmm:
            out.add(hhmm.lower().replace("h", ":").lstrip("0") or "0")
        else:
            out.add(num.replace(",", ".") + ("€" if unit.lower().startswith(("€", "euro")) else "%"))
    return out


PERCENT_OF_PRICE = re.compile(
    r"\d+(?:[.,]\d+)?\s*%\s*(?:of|du|de|sur)\s+(?:(?:the|our|your|this|that|its|total|full|le|notre|votre|ce)\s+)*"
    r"(?:price|cost|bill|fee|prix|co[uû]t|tarif total|montant)\b", re.IGNORECASE)
NOT_THE_SAME = re.compile(r"(?:\bnot\b|n't|different|\bpas\b|diff[ée]rent)[^.!?]{0,40}$", re.IGNORECASE)


def percent_of_price(text: str) -> re.Match | None:
    """First claim like '30% of the price'. '70% of the base rate is not the same as 70% of our price' is fine."""
    return next((m for m in PERCENT_OF_PRICE.finditer(text) if not NOT_THE_SAME.search(text[:m.start()])), None)


def _rule_check(answer: str, context: str) -> str:
    """Deterministic check used offline AND whenever no strong cloud model is available: every price,
    percentage and time in the answer must appear, with the same unit, in the retrieved documents.
    ('30 €' is NOT supported by a document that only says '30%'.)"""
    unsupported = sorted(_facts(answer) - _facts(context))
    issue = f"not in the documents: {', '.join(unsupported)}" if unsupported else ""
    if any(u.startswith("addr:") for u in unsupported):  # tell the retry what the right address is
        right = [m.group(0) for m in ADDRESS.finditer(context)]
        if right:
            issue += f". The documents give the address: {right[0]}"
    claim = percent_of_price(answer)
    if claim:  # the number may be in the documents, but it is a share of the official base rate, not of our price
        issue = (issue + ". " if issue else "") + (f"'{claim.group(0)}' is wrong: the percentages apply to the official "
                                                  "base rate, not to our price. Remove that claim")
    return json.dumps({"verdict": "fail" if unsupported or claim else "pass", "safe": True, "issue": issue})


def check_fact(answer: str, context: str) -> dict:
    """Validate a reply built by code from the documents: same rule check as evaluate(), never a model."""
    raw = json.loads(_rule_check(answer, context))
    passed = raw["verdict"] == "pass"
    return {**raw, "passed": passed, "model": "rules", "reason": raw["verdict"] + (f": {raw['issue']}" if raw["issue"] else "")}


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
        raw = None
    if not isinstance(raw, dict):      # unreadable: use the rule check, never an automatic pass
        raw = json.loads(_rule_check(answer, context))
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
