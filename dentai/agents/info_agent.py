"""Info agent: answers questions using ONLY the clinic documents (RAG)."""
from dentai.agents.state import ConversationState
from dentai.llm.router import LLMRouter
from dentai import config
from dentai.rag.query_rewrite import rewrite
from dentai.rag.retriever import format_context, retrieve

IDK = ("I'm sorry, I don't have that information in our clinic documents. "
       "Would you like a member of our staff to call you back?")

SYSTEM = (
    "You are DentAi, the AI receptionist of DentAi Dental Clinic. "
    "Answer the patient's question using ONLY the clinic documents below. "
    "If the documents answer only PART of the question, answer that part and say clearly what you don't know "
    "(e.g. 'We are closed on Sundays, and we do not place implants'). "
    "Only if the documents contain nothing useful, say exactly: \"" + IDK + "\" "
    "Never invent prices, times or medical facts. Never give a diagnosis. "
    "Copy numbers together with their exact qualifiers from the documents "
    "(write '70% of the official base rate', never just '70%'). "
    "Be short (max 4 sentences), friendly, and mention prices in euros when relevant. "
    "After each fact, cite the document it comes from in square brackets, using the titles shown, "
    "e.g. 'A cleaning costs 60 € [Price list].'"
)


def _mock_answer(question: str, hits: list[dict]) -> str:
    # Offline fallback: return the most relevant lines of the best chunk.
    if not hits:
        return IDK
    words = {w for w in question.lower().split() if len(w) > 3}
    lines = [l.strip("-* ") for h in hits[:2] for l in h["text"].splitlines() if l.strip()]
    scored = sorted(lines, key=lambda l: -sum(w.strip("?,.") in l.lower() for w in words))
    return "From our clinic documents: " + " ".join(scored[:3]) + f" [{hits[0]['title']}]"


def answer(message: str, state: ConversationState, llm: LLMRouter, escalate: bool = False,
           feedback: str = "") -> dict:
    """feedback: the Evaluator's issue with the previous draft; the retry fixes that, it is not a blind re-roll."""
    query = rewrite(message, llm) if config.QUERY_REWRITE and not config.MOCK else message
    # search with both the original and the rewritten query, keep the best unique chunks
    hits = retrieve(query)
    if query != message:
        # Interleave the rewritten and original results, so a bad rewrite cannot push out the chunk the
        # original wording found (seen live: French question whose rewrite missed the price row).
        orig = retrieve(message)
        merged, seen = [], set()
        for i in range(max(len(hits), len(orig))):
            for h in (hits[i] if i < len(hits) else None, orig[i] if i < len(orig) else None):
                if h and h["text"] not in seen:
                    seen.add(h["text"])
                    merged.append(h)
        hits = merged[:config.TOP_K + 2]
    if not hits:
        return {"reply": IDK, "sources": [], "context": "", "model": "-"}
    context = format_context(hits)
    prompt = f"Clinic documents:\n{context}\n\nConversation:\n{state.transcript(4)}\n\nPatient question: {message}"
    if feedback:
        prompt += f"\n\nA reviewer found a problem in your previous answer: {feedback}\nFix only that."
    res = llm.complete("Info", "info", prompt, mock=lambda: _mock_answer(message, hits), system=SYSTEM, escalate=escalate)
    return {"reply": res.text, "sources": hits, "context": context, "model": res.model, "query": query}
