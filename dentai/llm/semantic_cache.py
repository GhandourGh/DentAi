"""Semantic cache for Info answers: "how much is a cleaning" and "price of a teeth cleaning" share one answer.

Measured pitfall (all-MiniLM-L6-v2 cosine distance):
    "Are you open on Saturday?" vs "Are you open on Sunday?"        = 0.079   <- almost identical vectors!
    "How much is a teeth cleaning?" vs "how much is a cleaning"      = 0.234
So a plain embedding cache would answer Sunday questions with Saturday hours. We add an ENTITY GUARD:
a hit needs (1) distance below the threshold AND (2) the same key words (days, numbers, treatments...).
Only Info answers that passed the Evaluator are stored, and only first questions (no conversation context).
"""
import re
from functools import lru_cache

import chromadb

from dentai import config, guardrails

MAX_DISTANCE = 0.30
GENERIC = set("""a an the is are do does did i you we my your of to in on for and or it can could how what when where
which who why be with at much many price prices cost costs pay charge there any me please hi hello would like
know tell about get have has need teeth tooth dental dentist clinic""".split())


@lru_cache(maxsize=1)
def _col():
    client = chromadb.PersistentClient(path=str(config.VECTORSTORE_DIR))
    return client.get_or_create_collection("semantic_cache", metadata={"hnsw:space": "cosine"})


def entities(question: str) -> str:
    words = re.findall(r"[a-zà-ÿ0-9']+", question.lower())
    keep = {w.rstrip("s") for w in words if w not in GENERIC and len(w) > 2 or w.isdigit()}
    return " ".join(sorted(keep))


def lookup(question: str) -> dict | None:
    col = _col()
    if col.count() == 0:
        return None
    res = col.query(query_texts=[question], n_results=1)
    if not res["ids"][0]:
        return None
    dist, meta = res["distances"][0][0], res["metadatas"][0][0]
    if dist <= MAX_DISTANCE and meta["entities"] == entities(question):
        return {"answer": meta["answer"], "distance": round(dist, 3), "original": res["documents"][0][0]}
    return None


def store(question: str, answer: str) -> None:
    q = guardrails.mask_pii(question)
    _col().upsert(ids=[str(abs(hash(q.lower())))], documents=[q],
                  metadatas=[{"answer": guardrails.mask_pii(answer), "entities": entities(q)}])


def clear() -> None:
    client = chromadb.PersistentClient(path=str(config.VECTORSTORE_DIR))
    try:
        client.delete_collection("semantic_cache")
    except Exception:  # noqa: BLE001 - nothing to clear
        pass
    _col.cache_clear()
