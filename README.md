# DentAi

An AI receptionist for a dental clinic: it answers patients from the clinic's own documents, books real slots,
recognises dental emergencies and hands them to a human, and writes a summary for staff. It is built as a set of
small agents with explicit routing between a cheap and a strong LLM, and every claim below is measured by the
evaluation in `eval/`.

ECE MSc AI (M2), *Multi-LLM Architectures & Eco-Responsible AI*. Runs entirely on free tiers.

## Architecture

```
patient message
  │
  ├─ guardrails ─────────── prompt injection / medication-dose questions → fixed safe reply, no LLM call
  ├─ safety net 1 ───────── symptom keywords (word-bounded regex) → Triage, no LLM call
  ├─ Router agent ───────── cheap LLM, JSON {intent, confidence}; low confidence → rules
  ├─ safety net 2 ───────── LLM said "other" but message = mouth word + injury/pain word → Triage
  │
  ├─ Info agent ─────────── semantic cache? → query rewrite (cheap) → hybrid search (vector + BM25, RRF)
  │                         → answer with [citations] (cheap) → Evaluator (strong) → retry on strong if rejected
  ├─ Booking agent ──────── LLM extracts fields → code validates hours → calendar tools (check / book / cancel)
  ├─ Triage agent ───────── urgency level by rules from the triage script; strong LLM only writes the wording
  └─ Summary agent ──────── strong LLM → staff summary template
every call: exact cache (SQLite) · token + cost log (PII masked) · retry 429/503
            fallback chain: chosen Gemini model → other Gemini model → local Ollama → offline rules,
            with a circuit breaker that skips a model for 1 h after a daily-quota error
```

## Design decisions

**1. Rules decide safety, the LLM decides wording.** Whether a message is an emergency and how urgent it is are
decided by deterministic rules taken from `data/templates/triage_script.md`. The LLM never sets the urgency level.
Rules are testable and cannot be talked out of a decision. The cost is brittleness to unusual wording: a live test
missed *"I fell off my bike and half my front tooth is gone"*. Rather than adding the words, we added a second safety
net (mouth vocabulary + injury/pain vocabulary) behind the LLM router and gave the router trauma examples.
Asymmetric costs drive the design: a false alarm costs one triage question, a miss can cost a patient.

**2. Word boundaries in safety rules.** The first version matched substrings: *"Is there parking near the campus?"*
triggered triage because "campus" contains "pus", and *"I need an urgent appointment for a cleaning"* was treated
as an emergency. Both are regression tests now.

**3. Cheap model by default, strong model where errors are expensive.**

| Task | Model | Why |
|---|---|---|
| Intent, query rewrite, info answer, booking extraction | `gemini-3.5-flash-lite` | high volume, low risk, grounded in retrieved text |
| Evaluator, triage wording, staff summary | `gemini-3.6-flash` | catching hallucinations and safety wording |
| Info answer rejected by Evaluator | escalate to strong | pay for the strong model only when needed |
| Fallback | local Qwen 2.5 via Ollama | answers when Gemini fails (quota, no internet); optional intent detection with `LOCAL_ROLE=intent` |

`gemini-3.8-flash` was tried first and dropped: it timed out or returned 503 under free-tier load.

**4. Hybrid retrieval + query rewriting.** The embedding model (`all-MiniLM-L6-v2`, local, free) is English-only and
misses exact clinic tokens (EHIC, Carte Vitale, SOS Dentaire). BM25 catches those; RRF fuses both without weights.
Neither helps with French or slang, so the cheap model first rewrites the query into clinic vocabulary.

**5. The LLM never touches the calendar.** Booking uses an extract → validate → tool pattern: the model only fills
`{name, treatment, date, time}`; Python checks opening hours and calls `check_availability` / `book_slot`. A
hallucinated date cannot create a booking.

**6. Semantic cache with an entity guard.** Embeddings put *"Are you open on Saturday?"* and *"…on Sunday?"* at cosine
distance **0.079**, closer than two phrasings of the same question (0.234). A plain semantic cache would return
Saturday hours for Sunday. A hit therefore requires distance < 0.30 **and** identical key words (days, numbers,
treatments). Only Evaluator-approved first questions are cached.

**7. Privacy by default.** Phone numbers, emails and names are masked before anything reaches the cache or logs.
The call log stores metadata only (agent, model, tokens, cost). The assistant states it is an AI and a human is one
message away.

## Results

Dev set = 58 messages written while building (optimistic: rules were fixed after seeing failures on it).
Free-tier runs, cache disabled. Intervals are 95% Wilson.

**Retrieval** (`python eval/retrieval_eval.py --rewrite`, recall@4 = correct document in the top 4 of 31 chunks)

| Questions | Vector | Hybrid | Hybrid + rewrite |
|---|---|---|---|
| Standard (37, same author as documents) | 97.3% | 100% | 100% |
| Hard: typos, slang, French (30) | 76.7% | 76.7% | **96.7%** |

All 4 unanswerable questions still retrieve chunks in every mode: distance thresholds cannot separate them,
so "I don't know" comes from the answer prompt and the Evaluator, not from retrieval.

**End to end, cheap model only** (`gemini-3.5-flash-lite`, 51-message version of the dev set)

| Metric | Result |
|---|---|
| Intent accuracy | 92.2% |
| Answer contains the right facts | 96.8% |
| Says "I don't know" when it should | 4/4 |
| Triage level correct | 8/8 |
| False emergency alarms | 1/39 (2.6%) |
| Median latency | 1.8 s |
| Cost at paid-tier prices | ≈ $0.11 per 1,000 messages |

**Routing comparison** (routed vs always-strong vs always-cheap): pending. The strong model's free daily quota ran
out during the first run; rows where another model answered are flagged (`messages_with_fallback`) and the run is
being repeated. Results will be in `eval/results/comparison.md`.

**Held-out score:** pending, `eval/heldout.jsonl` is written by teammates who have not read the code or documents.

## Limitations

- Emergency recall on the dev set is high by construction; the held-out set is the real test. Small samples:
  7/7 means "65–100%", not "100%".
- Clinic facts, prices, staff and the triage script are invented; a real deployment needs a dentist to validate the
  triage script and the clinic to own the documents.
- The calendar is a local SQLite demo pre-filled with fake bookings; a clinic would connect its practice software.
- Hours live in both `02_opening_hours.md` and `dentai/agents/schedule.py`.
- English-only embeddings; French works through query rewriting, which costs one extra cheap call.
- Paid-tier prices in `dentai/config.py` are list-price estimates used for comparison; on the free tier the cost is $0.
- Sessions are in memory; no authentication on the API.

## Run it

```bash
git clone https://github.com/GhandourGh/DentAi.git && cd DentAi
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add a free key from https://aistudio.google.com/apikey
python scripts/check_key.py   # checks the key and both model names
python -m dentai.rag.ingest   # builds the local vector store
streamlit run app/streamlit_app.py
```

Without a key the app runs in mock mode (rules only, no LLM) so the pipeline can be tested offline.

```bash
pytest -q                                  # 15 offline tests
python scripts/demo.py                     # 4 demo scenarios with costs
python eval/run_eval.py                    # see eval/README.md
uvicorn api.main:app --reload              # REST API: /health, /chat, /summary/{id}
```

## Repository

| Path | Contents | Owner |
|---|---|---|
| `data/corpus/`, `data/templates/` | clinic documents; confirmation, reminder, summary, triage script | RAG lead / Agents lead |
| `dentai/rag/` | chunking, ingest, hybrid retriever, query rewriting | RAG lead |
| `dentai/agents/`, `dentai/orchestrator.py`, `dentai/tools/` | agents, pipeline, calendar tools | Agents lead |
| `dentai/llm/` | model routing, providers, caches, cost log | Routing/cost lead |
| `dentai/guardrails.py` | PII masking, injection and medical-advice screens | Agents lead |
| `app/`, `api/`, `scripts/` | Streamlit UI, FastAPI, demo and key check | UI/demo lead |
| `eval/` | test sets, evaluation scripts, results | everyone |
| `docs/`, `team/` | report outline, Part 2 notes, per-role task lists | Report lead / everyone |

Working rules: [CONTRIBUTING.md](CONTRIBUTING.md).
