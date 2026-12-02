"""Search over the digital transformation papers (data/dt_corpus), in their own Chroma collection.

Same method as the receptionist's search (dentai/rag/retriever.py): heading-aware chunks, local MiniLM vectors and
BM25, fused with Reciprocal Rank Fusion. Kept separate so rebuilding one index never touches the other.
"""
import math
import re
import shutil
from collections import Counter
from functools import lru_cache

import chromadb

from dentai import config
from dentai.plan.frameworks import SOURCES
from dentai.rag.embedding import embed
from dentai.rag.ingest import split_markdown

STOP = set("a an the is are do does of to in on for and or it can how what when be with at by as this that".split())


def build_index(verbose: bool = False) -> int:
    if config.DT_VECTORSTORE_DIR.exists():
        shutil.rmtree(config.DT_VECTORSTORE_DIR)
    client = chromadb.PersistentClient(path=str(config.DT_VECTORSTORE_DIR))
    col = client.create_collection(config.DT_COLLECTION_NAME, metadata={"hnsw:space": "cosine"})
    chunks = []
    for path in sorted(config.DT_CORPUS_DIR.glob("*.md")):
        chunks += split_markdown(path.read_text(encoding="utf-8"), path.name)
    col.add(ids=[f"d{i}" for i in range(len(chunks))], documents=[c["text"] for c in chunks],
            embeddings=[list(embed(c["text"])) for c in chunks],
            metadatas=[{"source": c["source"], "heading": c["heading"]} for c in chunks])
    if verbose:
        print(f"Indexed {len(chunks)} chunks from {config.DT_CORPUS_DIR} into {config.DT_VECTORSTORE_DIR}")
    return len(chunks)


@lru_cache(maxsize=1)
def _collection():
    if not config.DT_VECTORSTORE_DIR.exists():
        build_index()
    client = chromadb.PersistentClient(path=str(config.DT_VECTORSTORE_DIR))
    try:
        return client.get_collection(config.DT_COLLECTION_NAME)
    except Exception:  # noqa: BLE001 - a half-built folder: rebuild once
        build_index()
        return chromadb.PersistentClient(path=str(config.DT_VECTORSTORE_DIR)).get_collection(config.DT_COLLECTION_NAME)


def _tokens(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9']+", text.lower()) if w not in STOP]


@lru_cache(maxsize=1)
def _bm25_index():
    data = _collection().get(include=["documents", "metadatas"])
    docs = [_tokens(d) for d in data["documents"]]
    df = Counter(w for d in docs for w in set(d))
    return data, docs, df, sum(map(len, docs)) / max(1, len(docs))


def _bm25(query: str, k1: float = 1.5, b: float = 0.75) -> list[tuple[str, float]]:
    data, docs, df, avgdl = _bm25_index()
    n, q = len(docs), _tokens(query)
    scores = []
    for i, d in enumerate(docs):
        tf = Counter(d)
        s = sum(math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5)) * tf[w] * (k1 + 1)
                / (tf[w] + k1 * (1 - b + b * len(d) / avgdl)) for w in q if w in tf)
        scores.append((data["ids"][i], s))
    return sorted(scores, key=lambda x: -x[1])


def retrieve(query: str, k: int = config.DT_TOP_K) -> list[dict]:
    """Top-k chunks: [{id, text, source, label, heading, distance, bm25}]."""
    col = _collection()
    res = col.query(query_embeddings=[list(embed(query))], n_results=min(10, col.count()))
    dist = dict(zip(res["ids"][0], res["distances"][0]))
    bm = [(i, s) for i, s in _bm25(query)[:10] if s > 0]
    rrf = Counter()
    for r, i in enumerate(res["ids"][0]):
        rrf[i] += 1 / (60 + r)
    for r, (i, _) in enumerate(bm):
        rrf[i] += 1 / (60 + r)
    data = _bm25_index()[0]
    lookup = dict(zip(data["ids"], zip(data["documents"], data["metadatas"])))
    bm = dict(bm)
    hits = []
    for i, _ in rrf.most_common(k):
        doc, meta = lookup[i]
        hits.append({"id": i, "text": doc, "source": meta["source"], "label": SOURCES.get(meta["source"], meta["source"]),
                     "heading": meta["heading"], "distance": round(dist[i], 3) if i in dist else None,
                     "bm25": round(bm.get(i, 0.0), 2)})
    return hits


def retrieve_many(queries: list[str], k: int = config.DT_TOP_K) -> list[dict]:
    """Union of the hits of several queries, best first, without duplicates."""
    seen, out = set(), []
    for q in queries:
        for h in retrieve(q, k):
            if h["id"] not in seen:
                seen.add(h["id"])
                out.append(h)
    return out


def format_context(hits: list[dict], limit: int = 8) -> str:
    return "\n\n".join(f"[{h['label']}] ({h['heading']})\n{h['text']}" for h in hits[:limit])
