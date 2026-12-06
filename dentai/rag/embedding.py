"""One shared embedding model (all-MiniLM-L6-v2) for the whole process.

Chroma's default embedding function builds a new ONNX session for every query: measured 6 sessions for
6 searches, about 110 ms per search, against about 30 ms with one shared session. The vectors are identical
(see tests), so the saved index stays valid. Recent texts are kept, because one question can be embedded
for the cache lookup, the search and the cache store.
"""
import threading
from functools import lru_cache

from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
_lock = threading.Lock()   # background cache writes and searches share the session


@lru_cache(maxsize=1)
def _model() -> ONNXMiniLM_L6_V2:
    return ONNXMiniLM_L6_V2()


@lru_cache(maxsize=256)
def embed(text: str) -> tuple[float, ...]:
    with _lock:
        return tuple(float(x) for x in _model()([text])[0])


def embed_batch(texts: list[str]) -> list[list[float]]:
    vectors = []
    for start in range(0, len(texts), 32):
        with _lock:
            vectors.extend(vector.tolist() for vector in _model()(texts[start:start + 32]))
    return vectors
