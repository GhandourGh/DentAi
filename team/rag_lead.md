# RAG lead

**You own:** `data/corpus/` (the clinic documents) and `dentai/rag/` (chunking, embeddings, vector DB, retrieval).

**How it works now:** `ingest.py` splits each markdown file by heading, packs lines into ~600-character chunks with a small
overlap, embeds them with `all-MiniLM-L6-v2` (local, free) and saves them in Chroma under `vectorstore/`.
`retriever.py` returns the top 4 chunks and drops those with cosine distance above 0.75.

## To do
- [ ] Read the corpus and make the clinic facts consistent and richer (more FAQ, post-treatment care, children, payment).
- [ ] Write 15–20 test questions with the expected source file, and measure how often retrieval finds it (hit rate @4). Put the table in the report.
- [ ] Tune `CHUNK_SIZE`, `TOP_K`, `MAX_DISTANCE` in `dentai/config.py` using those questions.
- [ ] (Optional) Try a multilingual embedding model so French questions work too.
- [ ] Explain in the report: why chunk by heading, why local embeddings, why a persisted DB.
