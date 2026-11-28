# Routing / cost lead

**You own:** `dentai/llm/` (`router.py`, `cache.py`, `costs.py`, `providers.py`) and the prices in `dentai/config.py`.

**How it works now:** each task has a tier (cheap / strong) in `TASK_TIER`. Intent detection uses a local Ollama model if
one is running. Every call is cached in `logs/cache.db` and logged to `logs/calls.jsonl` with tokens and cost.
On error the router falls back strong → cheap → local → mock.

## To do
- [ ] Check real Gemini prices and model names and update `config.py` / `.env.example`.
- [ ] Run the demo questions with routing ON vs "always strong model" and compare total cost and speed. This table is a key result for the report.
- [ ] Measure the cache: ask the same FAQ twice, show the second call costs 0.
- [ ] (Optional) Set up Ollama + Llama 3.2 to show a third, local model.
- [ ] Write the "Multi-LLM routing and optimization" and "Green AI" parts of the report.
