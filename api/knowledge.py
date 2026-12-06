"""Local staff access to the clinic knowledge base: the documents the receptionist answers from."""
import hashlib
import logging
from collections import Counter
from functools import lru_cache
from ipaddress import ip_address
from typing import Annotated, Literal
from urllib.parse import urlsplit

import numpy as np
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from dentai.rag.embedding import EMBEDDING_MODEL, embed
from dentai.rag.index import CorpusIndex, clinic_index
from dentai.rag.ingest import split_markdown
from dentai.rag.retriever import SOURCE_TITLES

Corpus = Literal["receptionist"]   # one collection today; the path leaves room for more
SourceName = Annotated[str, Query(min_length=1, max_length=255)]
log = logging.getLogger(__name__)


def _loopback(host: str | None) -> bool:
    if host == "localhost":
        return True
    try:
        return ip_address(host).is_loopback
    except ValueError:
        return False


def _require_local(request: Request) -> None:
    # This demo has no staff authentication. Allow the local app (including its
    # Vite proxy) and block non-local client, Host and browser Origin values.
    origin = request.headers.get("origin")
    forwarded = request.headers.get("x-forwarded-for", "")
    try:
        parsed = urlsplit(origin) if origin else None
        if (request.client and _loopback(request.client.host) and _loopback(request.url.hostname)
                and all(_loopback(host.strip()) for host in forwarded.split(",") if host.strip())
                and (parsed is None or parsed.scheme in {"http", "https"} and _loopback(parsed.hostname))):
            return
    except ValueError:
        pass
    raise HTTPException(403, "The Knowledge Base is only available from the local DentAi app.")


router = APIRouter(prefix="/knowledge", tags=["knowledge"], dependencies=[Depends(_require_local)])


def _index(corpus: Corpus) -> CorpusIndex:
    return clinic_index()


def _revision(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _markdown_path(index: CorpusIndex, name: str):
    path = index.markdown_files().get(name)
    if path is None:
        raise HTTPException(404, "Choose an existing Markdown document from this collection.")
    return path


@lru_cache(maxsize=4)
def _snapshot(index: CorpusIndex, revision: str) -> tuple[list[dict], np.ndarray]:
    data = index.collection.get(include=["documents", "metadatas", "embeddings"])
    rows = sorted(zip(data["ids"], data["metadatas"], data["documents"], data["embeddings"]),
                  key=lambda r: (r[1]["source"], r[1]["ordinal"]))
    chunks = [{"id": uid, "source": meta["source"], "heading": meta["heading"], "ordinal": meta["ordinal"],
               "text": text} for uid, meta, text, _ in rows]
    vectors = np.array([vector for _, _, _, vector in rows], dtype=np.float64)
    return chunks, vectors


def _unit_vectors(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / np.where(norms > 0, norms, 1)


def _projection(vectors: np.ndarray) -> tuple[list[list[float]], float]:
    if len(vectors) < 2:
        return [[0.5, 0.5] for _ in vectors], 0.0
    centered = _unit_vectors(vectors)
    centered -= centered.mean(axis=0)
    _, singular, axes = np.linalg.svd(centered, full_matrices=False)
    top = axes[:2]
    # Give each axis a consistent sign so the same data draws the same map.
    signs = np.sign(top[np.arange(len(top)), np.argmax(np.abs(top), axis=1)])
    coords = (centered @ top.T) * signs
    half_span = float(np.max(np.abs(coords))) or 1.0
    energy = float(np.dot(singular, singular))
    variance = float(np.dot(singular[:2], singular[:2])) / energy if energy else 0
    return (0.5 + 0.43 * coords / half_span).tolist(), variance


@router.get("/{corpus}")
def overview(corpus: Corpus):
    index = _index(corpus)
    with index.lock:
        revision = index.sync()
        chunks, vectors = _snapshot(index, revision)
        markdown = set(index.markdown_files())
    counts = Counter(chunk["source"] for chunk in chunks)
    docs = [{"name": name, "title": SOURCE_TITLES.get(name, name), "editable": True, "chunks": counts[name]}
            for name in sorted(markdown)]
    points, variance = _projection(vectors)
    return {"revision": revision, "documents": docs,
            "chunks": [{**chunk, "point": point} for chunk, point in zip(chunks, points)],
            "embedding": {"model": EMBEDDING_MODEL, "dimensions": vectors.shape[1] if len(vectors) else 0,
                          "projection_variance": variance}}


@router.get("/{corpus}/document")
def read_document(corpus: Corpus, name: SourceName):
    index = _index(corpus)
    with index.lock:
        text = _markdown_path(index, name).read_text(encoding="utf-8")
    return {"text": text, "revision": _revision(text)}


class DocumentEdit(BaseModel):
    text: str = Field(max_length=100_000)
    revision: str = Field(pattern=r"^[a-f0-9]{64}$")


@router.put("/{corpus}/document")
def save_document(corpus: Corpus, name: SourceName, body: DocumentEdit):
    index = _index(corpus)
    with index.lock:
        path = _markdown_path(index, name)
        original = path.read_text(encoding="utf-8")
        if _revision(original) != body.revision:
            raise HTTPException(409, "This document changed after you opened it. Copy your edits before reloading the saved version.")
        text = body.text.replace("\r\n", "\n").replace("\r", "\n")
        chunks = split_markdown(text, name)
        if not chunks:
            raise HTTPException(422, "Add some Markdown text that can be indexed.")
        if text != original:
            try:
                index.save_markdown(path, text, chunks)
            except Exception:
                log.exception("Could not save Knowledge Base document %s", name)
                raise HTTPException(503, "DentAi couldn't update the index. Your changes are still in the editor.") from None
    return {"text": text, "revision": _revision(text), "chunks": len(chunks)}


class CompareIn(BaseModel):
    chunk_id: str | None = Field(default=None, max_length=64)
    query: str | None = Field(default=None, max_length=1000)


@router.post("/{corpus}/compare")
def compare(corpus: Corpus, body: CompareIn):
    query = (body.query or "").strip()
    if bool(query) == bool(body.chunk_id):
        raise HTTPException(422, "Choose a chunk or enter a search query.")
    index = _index(corpus)
    with index.lock:
        revision = index.sync()
        chunks, vectors = _snapshot(index, revision)
    if not chunks:
        raise HTTPException(404, "This collection has no indexed chunks.")
    if body.chunk_id:
        anchor = next((i for i, chunk in enumerate(chunks) if chunk["id"] == body.chunk_id), None)
        if anchor is None:
            raise HTTPException(404, "This chunk changed. Refresh the collection and choose a chunk.")
        vector = vectors[anchor]
    else:
        vector = np.array(embed(query), dtype=np.float64)

    scores = np.clip(_unit_vectors(vectors) @ _unit_vectors(vector), -1.0, 1.0)
    neighbors = [{"id": chunk["id"], "similarity": float(score), "distance": float(1 - score)}
                 for chunk, score in zip(chunks, scores) if chunk["id"] != body.chunk_id]
    neighbors.sort(key=lambda hit: -hit["similarity"])
    return {"revision": revision, "vector": vector.tolist(), "neighbors": neighbors}
