"""Search over the digital transformation papers, in their own Chroma collection.

Two kinds of input: our page-referenced summaries (data/dt_corpus/*.md, in Git) and, when present, the original
PDFs from the course corpus.zip (data/corpus.zip or data/corpus/, not in Git because they are the authors' papers).
Both are labelled with the same paper names, so a citation like [Wade 2015] works for either.

Same method as the receptionist's search (dentai/rag/retriever.py): heading-aware chunks, local MiniLM vectors and
BM25, fused with Reciprocal Rank Fusion. Kept separate so rebuilding one index never touches the other.
"""
import io
import json
import logging
import math
import re
import shutil
import zipfile
from collections import Counter
from functools import lru_cache

import chromadb

from dentai import config
from dentai.plan.frameworks import SOURCES
from dentai.rag.embedding import embed
from dentai.rag.ingest import split_markdown

STOP = set("a an the is are do does of to in on for and or it can how what when be with at by as this that".split())


def _pdf_files() -> dict[str, bytes]:
    """The course PDFs by file name, from data/corpus.zip or data/corpus/ (whichever exists)."""
    files = {}
    for src in config.DT_PAPERS:
        if src.is_file() and src.suffix == ".zip":
            with zipfile.ZipFile(src) as zf:
                for name in zf.namelist():
                    if name.lower().endswith(".pdf") and not name.startswith("__MACOSX"):
                        files.setdefault(name.rsplit("/", 1)[-1], zf.read(name))
        elif src.is_dir():
            for path in sorted(src.rglob("*.pdf")):
                files.setdefault(path.name, path.read_bytes())
    return files


def pdf_chunks(name: str, data: bytes, size: int = 900) -> list[dict]:
    """Page by page, cut into ~size-character pieces on sentence ends; stops at the reference list."""
    from pypdf import PdfReader
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    chunks = []
    for n, page in enumerate(PdfReader(io.BytesIO(data)).pages, 1):
        text = re.sub(r"\s+", " ", page.extract_text() or "").strip()
        if re.match(r"(?i)references\b", text):
            break
        text = re.split(r"(?<=[.!?]) References (?=[A-Z])", text)[0]
        piece = ""
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            if piece and len(piece) + len(sentence) > size:
                chunks.append(piece)
                piece = ""
            piece = f"{piece} {sentence}".strip()
        if len(piece) > 80:
            chunks.append(piece)
        chunks = [c if isinstance(c, dict) else {"text": c, "source": name, "heading": f"original paper, p. {n}"}
                  for c in chunks]
    return chunks


def _inputs() -> dict:
    """What the index was built from, so adding corpus.zip later rebuilds it."""
    md = {p.name: p.stat().st_mtime for p in sorted(config.DT_CORPUS_DIR.glob("*.md"))}
    return {"md": md, "pdf": sorted(_pdf_files())}


def build_index(verbose: bool = False) -> int:
    if config.DT_VECTORSTORE_DIR.exists():
        shutil.rmtree(config.DT_VECTORSTORE_DIR)
    client = chromadb.PersistentClient(path=str(config.DT_VECTORSTORE_DIR))
    col = client.create_collection(config.DT_COLLECTION_NAME, metadata={"hnsw:space": "cosine"})
    chunks = []
    for path in sorted(config.DT_CORPUS_DIR.glob("*.md")):
        chunks += split_markdown(path.read_text(encoding="utf-8"), path.name)
    pdfs = _pdf_files()
    for name, data in sorted(pdfs.items()):
        chunks += pdf_chunks(name, data)
    for i in range(0, len(chunks), 64):
        part = chunks[i:i + 64]
        col.add(ids=[f"d{i + j}" for j in range(len(part))], documents=[c["text"] for c in part],
                embeddings=[list(embed(c["text"])) for c in part],
                metadatas=[{"source": c["source"], "heading": c["heading"]} for c in part])
    (config.DT_VECTORSTORE_DIR / "inputs.json").write_text(json.dumps(_inputs()))
    if verbose:
        print(f"Indexed {len(chunks)} chunks ({len(pdfs)} original PDFs) into {config.DT_VECTORSTORE_DIR}")
    return len(chunks)


def _stale() -> bool:
    stamp = config.DT_VECTORSTORE_DIR / "inputs.json"
    try:
        return json.loads(stamp.read_text()) != json.loads(json.dumps(_inputs()))
    except (OSError, ValueError):
        return True


@lru_cache(maxsize=1)
def _collection():
    if not config.DT_VECTORSTORE_DIR.exists() or _stale():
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


if __name__ == "__main__":
    build_index(verbose=True)
