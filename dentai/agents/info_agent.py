"""Info agent: answers questions using ONLY the clinic documents (RAG)."""
import re

from dentai.agents.booking_agent import find_treatment
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter
from dentai import config, i18n
from dentai.rag import facts
from dentai.rag.query_rewrite import rewrite
from dentai.rag.retriever import SOURCE_TITLES, format_context, needs_rewrite, retrieve

IDK = ("I'm not certain about that one, and I don't want to give you the wrong information. "
       "Please call the clinic on +33 1 23 45 67 89 and the team can help.")
IDK_FR = ("Je n'en suis pas certain et je ne veux pas vous donner une mauvaise information. "
          "Appelez le cabinet au +33 1 23 45 67 89, l'équipe pourra vous aider.")


def idk(lang: str = "en") -> str:
    return IDK_FR if lang == "fr" else IDK


def is_idk(text: str) -> bool:
    return any(k in text for k in ("not certain about that one", "n'en suis pas certain", "don't have that information",
                                   "n'ai pas cette information"))

SYSTEM = (
    "You are DentAi, the receptionist of DentAi Dental Clinic in Paris, answering a patient in a chat. "
    "Use ONLY the clinic documents below. Write like a friendly, competent human receptionist: plain, natural "
    "sentences, answering exactly what was asked first, then at most one useful extra "
    "fact. 1 to 3 sentences. No brackets, no document names, no lists.\n"
    "Facts: never invent prices, times or medical facts; never give a diagnosis. Keep the meaning of numbers "
    "exact (a percentage 'of the official base rate' is not a percentage of the price), but say it naturally. "
    "Never calculate amounts (e.g. what the patient will pay) and never add a claim the documents do not make "
    "(e.g. what a mutuelle does or does not cover). Answer about what the LATEST question asks; do not reuse "
    "sentences from your earlier answers. If a treatment has several prices (e.g. front tooth / molar), give each.\n"
    "If the documents answer only part of the question, answer that part and say what you don't know. "
    "Only if the documents contain nothing useful, say exactly: \"" + IDK + "\"\n"
    "Example. Patient: how much is a cleaning, is it covered? -> "
    "\"A cleaning (scale and polish) costs 60 €. Social security reimburses 70% of the official base rate, "
    "and your mutuelle may cover the rest.\"\n"
    "Example. Patient: are you open sundays -> \"No, we're closed on Sundays. We're open Monday to Saturday; "
    "on Saturdays from 09:00 to 13:00.\""
)


def _mock_answer(question: str, hits: list[dict]) -> str:
    # Offline fallback: return the most relevant lines of the best chunk.
    if not hits:
        return IDK
    words = {w for w in question.lower().split() if len(w) > 3}
    lines = [l.strip("-* ") for h in hits[:2] for l in h["text"].splitlines() if l.strip()]
    scored = sorted(lines, key=lambda l: -sum(w.strip("?,.") in l.lower() for w in words))
    return "From our clinic documents: " + " ".join(scored[:3]) + f" [{hits[0]['title']}]"


FOLLOW_UP = re.compile(r"^\W*(?:and|what about|how about|et)\b|\b(?:it|that|this|them|ça|cela|c'est)\b", re.IGNORECASE)


def with_topic(message: str, state: ConversationState) -> str:
    """Search text for a short follow-up: 'and is it covered?' after a crown question -> '... (crown)'.
    Alone, it did not find the crown row, and the model said crowns are not covered."""
    if len(message.split()) > 8 or not FOLLOW_UP.search(message) or find_treatment(message):
        return message
    earlier = [t.text for t in state.history if t.role == "patient"]
    if earlier and earlier[-1] == message:
        earlier = earlier[:-1]
    topic = next((x for x in map(find_treatment, reversed(earlier[-2:])) if x), None)   # only recent questions
    return f"{message} ({topic})" if topic else message


def answer_fact(message: str, state: ConversationState) -> dict | None:
    """An exact clinic fact read from the documents (no model, no search), in the same format as answer(); or None."""
    fact = facts.find(message, state)
    if not fact:
        return None
    sources = [{"text": text, "source": name, "title": SOURCE_TITLES[name], "heading": fact.kind,
                "distance": None, "bm25": None} for name, text in fact.sources]
    return {"reply": fact.reply, "sources": sources, "context": format_context(sources), "model": "rules",
            "query": message, "citations": [s["title"] for s in sources], "kind": fact.kind}


def answer(message: str, state: ConversationState, llm: LLMRouter, escalate: bool = False,
           feedback: str = "", prior: dict | None = None) -> dict:
    """feedback: the Evaluator's issue with the previous draft; the retry fixes that, it is not a blind re-roll.
    prior: that draft's result. Its documents are reused, so a retry neither rewrites the query nor searches again."""
    free = llm.local_only
    original, message = message, with_topic(message, state)
    top_k = config.FREE_TOP_K if free else config.TOP_K
    wants_rewrite = config.QUERY_REWRITE and not config.MOCK and (not free or needs_rewrite(message, state.lang))
    query = prior["search"] if prior else rewrite(message, llm) if wants_rewrite else message
    # search with both the original and the rewritten query, keep the best unique chunks
    hits = prior["sources"] if prior else retrieve(query, top_k)
    if query != message and not prior:
        # Interleave the rewritten and original results, so a bad rewrite cannot push out the chunk the
        # original wording found (seen live: French question whose rewrite missed the price row).
        orig = retrieve(message, top_k)
        merged, seen = [], set()
        for i in range(max(len(hits), len(orig))):
            for h in (hits[i] if i < len(hits) else None, orig[i] if i < len(orig) else None):
                if h and h["text"] not in seen:
                    seen.add(h["text"])
                    merged.append(h)
        hits = merged[:top_k if free else top_k + 2]
    if not hits:
        return {"reply": idk(state.lang), "sources": [], "context": "", "model": "-"}
    # Pin the basic clinic card (address, team, access, languages) to every answer's context: small models
    # invented an address ("14 Rue Oberkampf") when the retriever happened to return only the parking line.
    card = clinic_card() if not prior else None
    if free and card:
        # Always first, so the start of the prompt never changes and Ollama can reuse it. The card is the whole
        # document, so chunks of the same document would only repeat it.
        hits = [card] + [h for h in hits if h["source"] != card["source"]]
    elif card and not any(h["source"] == card["source"] for h in hits):
        hits = hits + [card]
    context = format_context(hits)
    recent = state.earlier(original, 2 if free else 3)
    prompt = (f"Clinic documents:\n{context}\n\n" + (f"Conversation:\n{recent}\n\n" if recent else "")
              + f"Patient question: {message}")
    # "message" may carry the topic, e.g. "and is it covered? (crown)"; the trace compares with the original text
    prompt += "\n\n" + LANG_RULE[state.lang]  # last line of the prompt: small models follow it best
    if feedback:
        prompt += f"\n\nA reviewer found a problem in your previous answer: {feedback}\nFix only that."
    llm.emit("status", "writing")
    res = llm.complete("Info", "info", prompt, mock=lambda: _mock_answer(message, hits), system=SYSTEM, escalate=escalate)
    reply = clean_reply(res.text)
    return {"reply": reply, "sources": hits, "context": context, "model": res.model,
            "query": original if query == original else query, "search": query,
            "citations": cite(reply, hits)}


LANG_RULE = i18n.LANG_RULE


def clinic_card() -> dict | None:
    try:
        text = facts.document_text(facts.INFO_DOC).strip()
    except FileNotFoundError:
        return None
    return {"source": facts.INFO_DOC, "title": SOURCE_TITLES[facts.INFO_DOC], "distance": 0.0, "bm25": 0.0,
            "text": text}


def local_prompt_start() -> str:
    card = clinic_card()
    return "Clinic documents:\n" + (format_context([card]) + "\n\n" if card else "")


def language(message: str) -> str:
    """Language of one message (the orchestrator keeps the conversation's language in state.lang)."""
    return i18n.detect(message)


def drop_percent_of_price(text: str) -> str:
    """Remove a conclusion such as ', so you'd pay 30% of the price' and keep the correct facts before it.
    Any other wording of that claim is left for the Evaluator to reject."""
    from dentai.agents.evaluator_agent import percent_of_price
    claim = percent_of_price(text)
    if not claim:
        return text
    sentence = max(text.rfind(p, 0, claim.start()) for p in (". ", "! ", "? ", "\n")) + 1
    joins = list(re.finditer(r",?\s+(?:so|meaning|which means|donc|ce qui signifie)\b", text[sentence:claim.start()], re.I))
    if not joins:
        return text
    end = re.search(r"[.!?](?=\s|$)|$", text[claim.end():])
    return text[:sentence + joins[-1].start()] + text[claim.end() + end.start():]


def clean_reply(text: str) -> str:
    """Remove inline [Document] tags and stray 'Sources:' lines: sources are shown separately, by code."""
    text = re.sub(r"\s*\[[^\]]{2,60}\]", "", text)
    text = re.sub(r"(?im)^\s*sources?\s*:.*$", "", text)
    text = drop_percent_of_price(text)
    return re.sub(r"[ \t]+([.,;!?])", r"\1", text).strip()


def cite(reply: str, hits: list[dict]) -> list[str]:
    """Which documents back the answer, decided by code instead of the model (a 7B model cited the FAQ for a
    price that is only in the price list). A document is cited if it contains a price / percentage / time used
    in the answer; if the answer has no such fact, the top retrieved document is cited."""
    from dentai.agents.evaluator_agent import _facts  # same normalisation as the Evaluator's rule check
    if is_idk(reply) or not hits:
        return []
    wanted = _facts(reply)
    if wanted:
        titles = [h["title"] for h in hits if wanted & _facts(h["text"])]
    else:  # no numbers: the document sharing the most content words with the answer
        words = set(re.findall(r"[a-zà-ÿ]{5,}", reply.lower()))
        best = max(hits, key=lambda h: len(words & set(re.findall(r"[a-zà-ÿ]{5,}", h["text"].lower()))))
        titles = [best["title"]]
    return list(dict.fromkeys(titles))
