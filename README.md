# DentAi

DentAi is an AI receptionist for a dental clinic. It answers patients from the clinic's own documents, books real
slots in the calendar, recognises dental emergencies and tells the patient who to call, and writes a summary for staff.
Staff manage the documents it answers from in the Knowledge Base page.

It is built as small agents with explicit routing between a cheap and a strong LLM (Gemini), with a free local model
(Ollama) and offline rules behind them, so a patient always gets a reply.

> **Status: early product.** The clinic facts, prices, team and triage script in `data/` are sample data. Before real
> patients use it, a dentist must validate the triage script and the clinic must own the documents. See
> [Before production](#before-production).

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
  ├─ Triage agent ───────── urgency level by rules; first reply is approved fixed text; an LLM only answers follow-ups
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
| Evaluator, emergency follow-up answers, staff summary | `gemini-3.6-flash` | catching hallucinations and safety wording |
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

## Run it

Requirements: Python 3.11+, Node.js 22.12+, and either [Ollama](https://ollama.com) (local mode) or a Gemini API key
(cloud mode).

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # choose DENTAI_MODEL_MODE and fill in the model settings
python scripts/check_key.py   # cloud mode only: checks the key and both model names
python -m dentai.rag.ingest   # builds the search index (it also updates itself when a document changes)
```

Run the API and the web app in two terminals, then open http://localhost:5173:

```bash
uvicorn api.main:app --reload            # API on port 8000, docs at /docs
cd web && npm install && npm run dev     # web app on port 5173
```

| Setting (`.env`) | What it does |
|---|---|
| `DENTAI_MODEL_MODE` | `local` (default): only the Ollama model answers, nothing leaves the machine and nothing is paid for. `cloud`: routed Gemini, with Ollama and rules as fallbacks. Patients cannot change it. |
| `FREE_MODEL` / `LOCAL_MODEL` | The Ollama model for local mode and for the cloud fallback (`qwen2.5:7b` on 16 GB). |
| `GOOGLE_API_KEY`, `CHEAP_MODEL`, `STRONG_MODEL` | Gemini settings for cloud mode. Without a key the app runs on offline rules only. |
| `DENTAI_DEV_TOOLS` | `1` adds traces, model calls, timings and costs to API replies and shows the "Behind the scenes" inspector in the web app. Off by default. |
| `DENTAI_SAMPLE_BOOKINGS` | `1` (default) fills each new calendar day with placeholder bookings so availability looks realistic; `0` for a real calendar. |
| `DENTAI_CORS_ORIGINS` | Comma-separated origins allowed to call the API when the web app is served from another origin. |

## Develop

```bash
pytest -q                                  # all tests, offline (no Gemini or Ollama call is possible)
cd web && npm run build                    # production build of the web app
python scripts/conversation_test.py        # multi-turn conversations printed for a human to review
python eval/run_eval.py                    # quality and cost evaluation, calls the models (see eval/README.md)
python eval/retrieval_eval.py --rewrite    # search quality
```

| Path | Contents |
|---|---|
| `api/` | FastAPI app: chat, staff summary, sessions, Knowledge Base endpoints |
| `dentai/orchestrator.py` | the pipeline: guardrails, routing, agents, reply |
| `dentai/agents/` | Router, Info, Booking, Triage, Chat, Evaluator and Summary agents; opening-hours schedule |
| `dentai/rag/` | chunking, the incremental search index, hybrid retriever, exact-fact answers, query rewriting |
| `dentai/llm/` | model routing, providers (Gemini, Ollama), exact and semantic caches, cost log |
| `dentai/tools/` | calendar (SQLite) |
| `dentai/guardrails.py` | PII masking, prompt-injection and medical-advice screens |
| `data/corpus/`, `data/templates/` | clinic documents; confirmation, reminder, summary and triage templates |
| `web/` | React web app (chat, staff summary, Knowledge Base) |
| `eval/`, `scripts/` | evaluation sets and scripts, review and setup tools |

Working rules: [CONTRIBUTING.md](CONTRIBUTING.md).

## Before production

- **Authentication.** The API and the staff pages (summary, Knowledge Base) have no login. The Knowledge Base only
  accepts requests from this computer; everything else is open.
- **Sessions** live in the API process's memory: a restart ends every conversation, and only one process can run.
- **Calendar** is a local SQLite file with placeholder bookings (`DENTAI_SAMPLE_BOOKINGS`); a clinic would connect
  its practice management software.
- **Clinic data and triage script** are samples and need clinical validation. Hours also live in both
  `02_opening_hours.md` and `dentai/agents/schedule.py`.
- **Embeddings are English-only**; French works through query rewriting, which costs one extra model call.
- **Compliance**: GDPR and health-data hosting (HDS) reviews are needed before handling real patients.
