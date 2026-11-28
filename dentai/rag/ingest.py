"""Read the clinic documents, cut them into chunks and save them in a local Chroma DB.

Run:  python -m dentai.rag.ingest
"""
import re
import shutil

import chromadb

from dentai import config


def split_markdown(text: str, source: str) -> list[dict]:
    """Split by markdown headings first (keeps topics together), then by size."""
    chunks = []
    sections = re.split(r"\n(?=#{1,3} )", text)
    title = ""
    for section in sections:
        section = section.strip()
        if not section:
            continue
        first_line = section.splitlines()[0]
        if first_line.startswith("# "):
            title = first_line.lstrip("# ").strip()
        heading = first_line.lstrip("# ").strip() if first_line.startswith("#") else title
        # Remove HTML comments (our "GUESS" notes) from what we index
        section = re.sub(r"<!--.*?-->", "", section, flags=re.S).strip()
        # Pack whole lines into chunks of ~CHUNK_SIZE chars (never cut a line or a word),
        # and repeat the last line of a chunk at the start of the next one (overlap).
        buf: list[str] = []
        for line in section.splitlines():
            if buf and len("\n".join(buf + [line])) > config.CHUNK_SIZE:
                chunks.append({"text": f"[{title}] " + "\n".join(buf), "source": source, "heading": heading})
                buf = buf[-1:] if len(buf[-1]) < config.CHUNK_OVERLAP * 2 else []
            buf.append(line)
        if buf:
            chunks.append({"text": f"[{title}] " + "\n".join(buf), "source": source, "heading": heading})
    return chunks


def build_index(verbose: bool = True) -> int:
    if config.VECTORSTORE_DIR.exists():
        shutil.rmtree(config.VECTORSTORE_DIR)
    client = chromadb.PersistentClient(path=str(config.VECTORSTORE_DIR))
    # Default embedding = all-MiniLM-L6-v2 (runs locally, free, downloaded once ~80 MB)
    col = client.create_collection(config.COLLECTION_NAME, metadata={"hnsw:space": "cosine"})

    all_chunks = []
    for path in sorted(config.CORPUS_DIR.glob("*.md")):
        all_chunks += split_markdown(path.read_text(encoding="utf-8"), path.name)

    col.add(
        ids=[f"c{i}" for i in range(len(all_chunks))],
        documents=[c["text"] for c in all_chunks],
        metadatas=[{"source": c["source"], "heading": c["heading"]} for c in all_chunks],
    )
    if verbose:
        print(f"Indexed {len(all_chunks)} chunks from {config.CORPUS_DIR} into {config.VECTORSTORE_DIR}")
    return len(all_chunks)


if __name__ == "__main__":
    build_index()
