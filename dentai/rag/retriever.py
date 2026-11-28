"""Search the local vector DB."""
from functools import lru_cache

import chromadb

from dentai import config


@lru_cache(maxsize=1)
def _collection():
    if not config.VECTORSTORE_DIR.exists():
        from dentai.rag.ingest import build_index
        build_index()
    client = chromadb.PersistentClient(path=str(config.VECTORSTORE_DIR))
    return client.get_collection(config.COLLECTION_NAME)


def retrieve(query: str, k: int = config.TOP_K) -> list[dict]:
    """Return the k most similar chunks: [{text, source, heading, distance}]. Irrelevant ones are dropped."""
    res = _collection().query(query_texts=[query], n_results=k)
    hits = []
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        if dist <= config.MAX_DISTANCE:
            hits.append({"text": doc, "source": meta["source"], "heading": meta["heading"], "distance": round(dist, 3)})
    return hits


def format_context(hits: list[dict]) -> str:
    return "\n\n".join(f"(source: {h['source']})\n{h['text']}" for h in hits)
