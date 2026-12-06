"""Synchronize the searchable Chroma collection with its source files."""
import hashlib
import json
import os
from collections.abc import Callable
from dataclasses import dataclass
from functools import cached_property, lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock, RLock

import chromadb

from dentai import config
from dentai.rag.embedding import embed_batch
from dentai.rag.ingest import split_markdown


@dataclass(frozen=True)
class Source:
    revision: str
    chunks: Callable[[], list[dict]]


def file_revision(path: Path) -> str:
    stat = path.stat()
    return f"{stat.st_mtime_ns}:{stat.st_size}"


class CorpusIndex:
    """Source synchronization and reads share a lock in the single-process app."""

    def __init__(self, path: Path, name: str, directory: Path, extra_sources=None):
        self.path = path
        self.name = name
        self.directory = directory
        self.extra_sources = extra_sources
        self.lock = RLock()

    @cached_property
    def collection(self):
        client = chromadb.PersistentClient(path=str(self.path))
        return client.get_or_create_collection(self.name, metadata={"hnsw:space": "cosine"})

    def markdown_files(self) -> dict[str, Path]:
        return {p.name: p for p in sorted(self.directory.glob("*.md")) if not p.is_symlink() and p.is_file()}

    def _revisions(self) -> dict[str, str]:
        return json.loads((self.collection.metadata or {}).get("rag_source_revisions", "{}"))

    def _set_revisions(self, revisions: dict[str, str]) -> None:
        metadata = dict(self.collection.metadata or {})
        # Older collections recorded the metric in metadata. Chroma retains it in
        # the index configuration and rejects it in a metadata update.
        metadata.pop("hnsw:space", None)
        metadata["rag_source_revisions"] = json.dumps(revisions, sort_keys=True)
        self.collection.modify(metadata=metadata)

    def sync(self, force: bool = False) -> str:
        """Return the index revision after updating any changed sources. Caller holds the lock."""
        sources = {
            name: Source(f"{file_revision(path)}:{config.CHUNK_SIZE}:{config.CHUNK_OVERLAP}",
                         lambda p=path: split_markdown(p.read_text(encoding="utf-8"), p.name))
            for name, path in self.markdown_files().items()
        }
        if self.extra_sources:
            sources.update(self.extra_sources())
        revisions = {name: source.revision for name, source in sources.items()}
        previous = self._revisions()
        migrating = "rag_source_revisions" not in (self.collection.metadata or {})
        if force or migrating or previous != revisions:
            known = previous.keys()
            if migrating:
                data = self.collection.get(include=["metadatas"])
                known = {meta["source"] for meta in data["metadatas"]}
            for name in sorted(known - revisions.keys()):
                self.collection.delete(where={"source": name})
            for name, source in sources.items():
                if force or previous.get(name) != source.revision:
                    self._replace_source(name, source.chunks())
            self._set_revisions(revisions)
        return hashlib.sha256(json.dumps(revisions, sort_keys=True).encode()).hexdigest()

    def _replace_source(self, name: str, chunks: list[dict]) -> None:
        data = self.collection.get(where={"source": name}, include=["documents", "metadatas", "embeddings"])
        prefix = hashlib.sha256(name.encode()).hexdigest()[:20]
        ids = [f"{prefix}-{i + 1}" for i in range(len(chunks))]
        texts = [chunk["text"] for chunk in chunks]
        metas = [{"source": name, "heading": chunk["heading"], "ordinal": i + 1} for i, chunk in enumerate(chunks)]
        if (data["ids"], data["documents"], data["metadatas"]) == (ids, texts, metas):
            return

        # Reuse the saved vector for unchanged text, even when it moved to a different chunk number.
        vectors = {text: list(vector) for text, vector in zip(data["documents"], data["embeddings"])}
        missing = list(dict.fromkeys(text for text in texts if text not in vectors))
        vectors.update(zip(missing, embed_batch(missing)))
        for start in range(0, len(ids), 128):
            batch = slice(start, start + 128)
            self.collection.upsert(ids=ids[batch], documents=texts[batch], metadatas=metas[batch],
                                   embeddings=[vectors[text] for text in texts[batch]])
        obsolete = sorted(set(data["ids"]) - set(ids))
        if obsolete:
            self.collection.delete(ids=obsolete)

    def save_markdown(self, path: Path, text: str, chunks: list[dict]) -> None:
        """Publish the file once its vectors are ready. Caller holds the lock."""
        tmp = None
        try:
            with NamedTemporaryFile(dir=path.parent, encoding="utf-8", mode="w", delete=False) as handle:
                tmp = Path(handle.name)
                handle.write(text)
            tmp.chmod(path.stat().st_mode & 0o777)
            self.sync()
            # If the write is interrupted, sync uses the file on disk to repair this source.
            self._set_revisions({**self._revisions(), path.name: "pending"})
            self._replace_source(path.name, chunks)
            os.replace(tmp, path)
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)


@lru_cache(maxsize=8)
def _corpus_index(path: Path, name: str, directory: Path, extra_sources) -> CorpusIndex:
    return CorpusIndex(path, name, directory, extra_sources)


_indexes_lock = Lock()


def corpus_index(path: Path, name: str, directory: Path, extra_sources=None) -> CorpusIndex:
    with _indexes_lock:
        return _corpus_index(path, name, directory, extra_sources)


def clinic_index() -> CorpusIndex:
    return corpus_index(config.VECTORSTORE_DIR, config.COLLECTION_NAME, config.CORPUS_DIR)
