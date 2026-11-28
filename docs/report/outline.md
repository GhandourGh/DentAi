# Report outline (draft)

1. **Context and business problem**: missed calls, busy front desk, after-hours questions. Why a dental clinic.
2. **Architecture**: diagram of the pipeline and agents (see README).
3. **RAG pipeline**: corpus, chunking, embeddings, Chroma, retrieval evaluation (hit rate table).
4. **Agents**: role of each agent, handoffs, templates used.
5. **Multi-LLM routing and optimization**: routing table, caching, cost per conversation, routing vs always-strong comparison.
6. **Results**: the 4 demo scenarios, screenshots, cost log.
7. **Limits and what a real clinic would need**: list of assumptions (`grep -rn Assumption`), real calendar, medical validation, security, languages.
8. **Part 2: Responsible AI** (see `docs/part2/responsible_ai.md`).
9. **Conclusion.**
