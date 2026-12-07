"""Hybrid search over the clinic documents: vectors (meaning) + BM25 (exact words), fused with RRF.

Why hybrid: embeddings handle paraphrases ("how much to clean my teeth" ~ "scale and polish"),
but miss exact tokens a patient types: "EHIC", "Carte Vitale", "M'T dents", "SOS Dentaire".
BM25 catches those. Reciprocal Rank Fusion combines both rankings without tuning weights.
Compare both modes offline with:  python eval/retrieval_eval.py
"""
import math
import re
from collections import Counter
from functools import lru_cache

from dentai import config
from dentai.rag.embedding import embed
from dentai.rag.index import CorpusIndex, clinic_index

SOURCE_TITLES = {
    "01_clinic_info.md": "About us", "02_opening_hours.md": "Opening hours", "03_price_list.md": "Price list",
    "04_treatments.md": "Treatments", "05_cancellation_policy.md": "Cancellation policy",
    "06_insurance_policy.md": "Insurance", "07_faq.md": "FAQ",
}
STOP = set("a an the is are do does i you we my your of to in on for and or it can how what when is be with at".split())


def _tokens(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-zà-ÿ0-9']+", text.lower()) if w not in STOP]


@lru_cache(maxsize=4)
def _bm25_index(index: CorpusIndex, revision: str):
    data = index.collection.get(include=["documents", "metadatas"])
    docs = [_tokens(d) for d in data["documents"]]
    df = Counter(w for d in docs for w in set(d))
    avgdl = sum(map(len, docs)) / max(1, len(docs))
    return data, docs, df, avgdl


def _bm25(query: str, index_data, k1: float = 1.5, b: float = 0.75) -> list[tuple[str, float]]:
    data, docs, df, avgdl = index_data
    n, q = len(docs), _tokens(query)
    scores = []
    for i, d in enumerate(docs):
        tf = Counter(d)
        s = sum(math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5)) * tf[w] * (k1 + 1)
                / (tf[w] + k1 * (1 - b + b * len(d) / avgdl)) for w in q if w in tf)
        scores.append((data["ids"][i], s))
    return sorted(scores, key=lambda x: -x[1])


COMMON = set("""have does much many want need would could should like know tell about please thanks hello there
your this that they them with from what when where which take takes make come some into also just will here more
than then been being offer offers cost costs""".split())


def needs_rewrite(message: str, lang: str = "en") -> bool:
    """Local mode: is a model call to rewrite the query worth it? Yes for French (English-only embeddings) and
    for words of 4+ letters that the documents never use (typos, slang, synonyms)."""
    index = clinic_index()
    with index.lock:
        vocabulary = _bm25_index(index, index.sync())[2]
    return lang != "en" or any(len(w) >= 4 and w not in vocabulary and w not in COMMON for w in _tokens(message))


def _rare_matches(query: str, index_data) -> set[str]:
    """Ids of chunks that contain a query word (5+ letters) appearing in at most two chunks.
    Two, not one: chunks overlap by one line, so a word on a chunk boundary is stored twice
    ("détartrage" stopped being 'rare' when the price-list rows got longer and moved a boundary)."""
    data, docs, df, _ = index_data
    words = {w for w in _tokens(query) if len(w) >= 5 and 1 <= df.get(w, 0) <= 2}
    return {data["ids"][i] for i, d in enumerate(docs) if words & set(d)}


def retrieve(query: str, k: int = config.TOP_K, mode: str | None = None) -> list[dict]:
    """Top-k chunks: [{text, source, title, heading, distance, bm25}]. Irrelevant ones are dropped."""
    index = clinic_index()
    with index.lock:
        revision = index.sync()
        return _retrieve(query, k, mode or config.RETRIEVAL_MODE, index, revision)


def _retrieve(query: str, k: int, mode: str, index: CorpusIndex, revision: str) -> list[dict]:
    col = index.collection
    count = col.count()
    if not count:
        return []
    res = col.query(query_embeddings=[list(embed(query))], n_results=min(10, count))
    vec = {i: (doc, meta, dist) for i, doc, meta, dist in
           zip(res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0])}
    vec_rank = list(vec)

    index_data = _bm25_index(index, revision)
    if mode == "vector":
        ranked = [i for i in vec_rank if vec[i][2] <= config.MAX_DISTANCE]
        bm = {}
    else:
        bm_list = [(i, s) for i, s in _bm25(query, index_data)[:10] if s > 0]
        bm = dict(bm_list)
        rrf = Counter()
        for r, i in enumerate(vec_rank):
            rrf[i] += 1 / (60 + r)
        for r, (i, _) in enumerate(bm_list):
            rrf[i] += 1 / (60 + r)
        # keep a chunk if EITHER retriever finds it clearly relevant, or it holds a word found in
        # only that one chunk (e.g. "détartrage" in a French question: low BM25 in a long table, but exact)
        rare = _rare_matches(query, index_data)
        ranked = [i for i, _ in rrf.most_common()
                  if (i in vec and vec[i][2] <= config.MAX_DISTANCE) or bm.get(i, 0) >= config.MIN_BM25
                  or i in rare]

    data = index_data[0]
    lookup = dict(zip(data["ids"], zip(data["documents"], data["metadatas"])))
    hits = []
    for i in ranked[:k]:
        doc, meta = lookup[i]
        hits.append({"text": doc, "source": meta["source"], "title": SOURCE_TITLES.get(meta["source"], meta["source"]),
                     "heading": meta["heading"], "distance": round(vec[i][2], 3) if i in vec else None,
                     "bm25": round(bm.get(i, 0.0), 2)})
    return hits


def format_context(hits: list[dict]) -> str:
    return "\n\n".join(f"[{h['title']}]\n{h['text']}" for h in hits)
