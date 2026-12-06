"""Semantic cache for Info answers: "how much is a cleaning" and "price of a teeth cleaning" share one answer.

Measured pitfall (all-MiniLM-L6-v2 cosine distance):
    "Are you open on Saturday?" vs "Are you open on Sunday?"        = 0.079   <- almost identical vectors!
    "How much is a teeth cleaning?" vs "how much is a cleaning"      = 0.234
So a plain embedding cache would answer Sunday questions with Saturday hours. We add an ENTITY GUARD:
a hit needs (1) distance below the threshold AND (2) the same key words (days, numbers, treatments...).
Only Info answers that passed the Evaluator are stored, and only first questions (no conversation context).
"""
import hashlib
import re
import threading
import time
from concurrent.futures import Future, ThreadPoolExecutor
from functools import lru_cache

import chromadb

from dentai import config, guardrails
from dentai.rag import facts
from dentai.rag.embedding import embed

MAX_DISTANCE = 0.30
DIR = config.VECTORSTORE_DIR
GENERIC = set("""a an the is are do does did i you we my your of to in on for and or it can how what when where
which who why be with at much many price prices cost costs pay charge there any me please hi hello would like
know tell about get have has need teeth tooth dental dentist clinic""".split())

_lock = threading.RLock()                       # searches and background writes never overlap
_writer = ThreadPoolExecutor(max_workers=1, thread_name_prefix="semantic-cache")
_pending: list[Future] = []


@lru_cache(maxsize=1)
def _col():
    client = chromadb.PersistentClient(path=str(DIR))
    col = client.get_or_create_collection("semantic_cache", metadata={"hnsw:space": "cosine"})
    saved = col.get(include=["metadatas"])      # entries from before mode/version/date existed can never match again
    old = [i for i, m in zip(saved["ids"], saved["metadatas"]) if "scope" not in (m or {})]
    if old:
        col.delete(ids=old)
    return col


def version() -> str:
    """Documents + answer prompt. Any change makes earlier saved answers unusable."""
    from dentai.agents import info_agent
    return f"{facts.corpus_version()}-{hashlib.sha256(info_agent.SYSTEM.encode()).hexdigest()[:8]}"


def entities(question: str) -> str:
    words = re.findall(r"[a-zà-ÿ0-9']+", question.lower())
    keep = {w.rstrip("s") for w in words if w not in GENERIC and len(w) > 2 or w.isdigit()}
    return " ".join(sorted(keep))


def lookup(question: str, scope: str = "default", *, source_version: str | None = None) -> dict | None:
    with _lock:
        col = _col()
        if col.count() == 0:
            return None
        res = col.query(query_embeddings=[list(embed(question))], n_results=1,
                        where={"$and": [{"scope": scope}, {"version": source_version or version()},
                                        {"created_at": {"$gte": time.time() - config.CACHE_TTL_S}}]})
    if not res["ids"][0]:
        return None
    dist, meta = res["distances"][0][0], res["metadatas"][0][0]
    if dist <= MAX_DISTANCE and meta["entities"] == entities(question) and guardrails.can_be_saved(meta["answer"]):
        return {"answer": meta["answer"], "distance": round(dist, 3), "original": res["documents"][0][0]}
    return None


def store(question: str, answer: str, scope: str = "default", *, source_version: str | None = None) -> None:
    if not guardrails.can_be_saved(answer):
        return
    q = guardrails.mask_pii(question)
    ver, now = source_version or version(), time.time()
    key = hashlib.sha256(f"{scope}|{ver}|{q.lower()}".encode()).hexdigest()[:32]   # stable across restarts
    with _lock:
        col = _col()
        col.upsert(ids=[key], documents=[q], embeddings=[list(embed(q))],
                   metadatas=[{"answer": answer, "entities": entities(q), "scope": scope,
                               "version": ver, "created_at": now}])
        col.delete(where={"created_at": {"$lt": now - config.CACHE_TTL_S}})


def store_later(question: str, answer: str, scope: str = "default", *, source_version: str | None = None) -> None:
    """store() in the background. A failed write is only a missed speed-up, so it is logged and ignored."""
    source_version = source_version or version()

    def work():
        try:
            store(question, answer, scope, source_version=source_version)
        except Exception as e:  # noqa: BLE001
            print(f"[DentAi] saved-answer write skipped: {type(e).__name__}")
    _pending[:] = [f for f in _pending if not f.done()] + [_writer.submit(work)]


def flush() -> None:
    """Wait for background writes (tests, benchmarks, clear())."""
    for f in list(_pending):
        f.result()
    _pending.clear()


def clear() -> None:
    flush()
    with _lock:
        col = _col()
        ids = col.get(include=[])["ids"]
        if ids:
            col.delete(ids=ids)
