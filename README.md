# DentAi

DentAi is a multi-agent, multi-LLM RAG system for a dental clinic, in two parts:

1. **Clinic plan: digital transformation roadmap generation.** A staff page that takes a business
   case (the clinic adopting DentAi), retrieves from the framework papers (Wade 2015, Peter 2018,
   Elia et al. 2024, and Peter's 2024 Bikeshop roadmap example), reasons through **Why/What/How** and the
   digitization piano, the **7 action fields** and the **strategic purpose / operational pillars / value / pitfalls**
   canvas, and generates a **digital transformation roadmap**: objectives, projects, quarters, milestones, budget
   and KPIs. Its agents: **Planner → Canvas Analysis → Strategist → Roadmap Generator**, with an
   **Evaluator** (code checks) and a **Critic** (strong model, advisory review). See [Clinic plan](#clinic-plan-staff-view-the-transformation-frameworks-applied-to-dentai).
2. **The AI receptionist that the roadmap is about.** It answers patients from the clinic's own documents, books
   real slots, recognises dental emergencies and tells the patient who to call, and writes a summary for staff.

Both are built as small agents with explicit routing between a cheap and a strong LLM (plus a free local model), and
every claim below is measured by the tests and the evaluation in `eval/`.

| Role | DentAi agent | Model | Output |
|---|---|---|---|
| Planner | `dentai/plan/agents.py: planner` | cheap | case summary, goals, constraints, search queries |
| (retrieval) | `dentai/plan/retriever.py` | none | hybrid search over corpus.zip + our page-referenced summaries |
| Canvas Analysis | `canvas_analysis` | strong | Why/What/How, digitization piano, 7 action fields, Elia canvas |
| Strategist | `strategist` | strong | digital vision, projects (one action field each), KPIs |
| Roadmap Generator | `roadmap_generator` | cheap, strong retry | Peter (2024) roadmap: quarters, milestones, budget |
| Evaluator | `check` (code) | none | 7 fields covered, measurable KPIs, dates, budget, privacy first, citations |
| Critic | `critique` | strong | advisory review: inconsistencies, omissions, weak points, overlooked risks (never edits the plan) |

ECE MSc AI (M2), *Multi-LLM Architectures & Eco-Responsible AI*. Runs on the Gemini free tier, or fully offline with a local model.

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

## Results

Dev set = 58 messages written while building (optimistic: rules were fixed after seeing failures on it).
Cache disabled. Intervals are 95% Wilson.

**Retrieval** (`python eval/retrieval_eval.py --rewrite`, recall@4 = correct document in the top 4 of 31 chunks)

| Questions | Vector | Hybrid | Hybrid + rewrite |
|---|---|---|---|
| Standard (37, same author as documents) | 97.3% | 100% | 100% |
| Hard: typos, slang, French (30) | 76.7% | 76.7% | **96.7%** |

All 4 unanswerable questions still retrieve chunks in every mode: distance thresholds cannot separate them,
so "I don't know" comes from the answer prompt and the Evaluator, not from retrieval.
(This table predates the last corpus wording and retriever changes; re-run the script before quoting it.)

**Routing comparison** (28 Nov 2026, Gemini paid tier, `gemini-3.5-flash-lite` = cheap, `gemini-3.6-flash` = strong,
same 58 messages per strategy, one run each, 0 fallbacks; full table in `eval/results/comparison.md`)

| Metric | Routed | Always strong | Always cheap |
|---|---|---|---|
| Intent accuracy (n=58) | 100% (94–100) | 98.3% (91–100) | 100% (94–100) |
| Reply contains the labelled facts (n=31) | 100% (89–100) | 96.8% (84–99) | 100% (89–100) |
| Matches an expected "I don't know" phrase (n=4) | 4/4 (51–100) | 2/4 (15–85), see below | 4/4 (51–100) |
| Emergencies sent to triage (n=13) | 13/13 (77–100) | 13/13 (77–100) | 13/13 (77–100) |
| False emergency alarms (n=37) | 0 (0–9) | 1 (0–14) | 0 (0–9) |
| Estimated cost, 58 messages | $0.180 | $0.356 | $0.036 |
| Estimated cost per 1,000 messages of this mix | $3.10 | $6.14 | $0.63 |
| Latency, median / p90 | 3.8 s / 12.2 s | 11.3 s / 15.0 s | 1.9 s / 2.3 s |

Costs are computed from logged tokens and the official prices, not read from an invoice. Output includes the
strong model's thinking tokens: the first version of the tracker left them out and understated its cost
(one probe used 402 thinking tokens for a 30-token answer). The strong price doubles on 1 Jan 2027.
The test set over-represents emergencies, so the cost per 1,000 messages is not a forecast for a real clinic.

What this does and does not show:

- **Routing vs always strong:** about 50% cheaper and 3 times faster at the median, with no quality loss detected here.
- **Routing vs always cheap:** always cheap was 4.9 times cheaper and had no flagged errors. This test therefore does
  **not** show that the strong model improves quality. It does not show that the strategies are equal either: we wrote
  the messages and fixed failures on them, scores hit the ceiling, every interval overlaps, and each strategy ran once.
  The strong Evaluator is kept as a safety choice that still has to be justified on held-out data.
- **Before emergency replies became fixed text** (29 November 2026), **triage was 64% of the routed cost** ($0.114 of $0.180)
  and averaged 11.5 s, against 0.8 s with the cheap model. First emergency replies now need no model; only follow-up
  answers do. The paid comparison was not repeated.
- **Automatic checks are imperfect.** Two always-strong "I don't know" misses (q29, q30) were reasonable replies in
  different words. Its third flag (q12, who to call at night) was a real error, partly caused by our code: the model
  sent it to triage, as the router prompt asks when in doubt, and our fixed non-urgent reply left out the
  SOS Dentaire number. That reply now includes it. These results were measured before that fix and before the
  "I don't know" reply was reworded; the paid run was not repeated.
  Routed q43 (mild sensitivity) has no content check: it went to Info and got "I don't know", which no metric
  flagged. 8 of the 58 messages, including all 5 booking ones, have no reply-content check, and 4 were answered by
  fixed text with no model call in all three runs, so they cannot separate the models.

**Held-out score:** pending, `eval/heldout.jsonl` is written by teammates who have not read the code or documents.

## Limitations

- Emergency recall on the dev set is high by construction; the held-out set is the real test. Small samples:
  7/7 means "65–100%", not "100%".
- Clinic facts, prices, staff and the triage script are invented; a real deployment needs a dentist to validate the
  triage script and the clinic to own the documents.
- The calendar is a local SQLite demo pre-filled with fake bookings; a clinic would connect its practice software.
- Hours live in both `02_opening_hours.md` and `dentai/agents/schedule.py`.
- English-only embeddings; French works through query rewriting, which costs one extra cheap call.
- Costs shown by the app are estimates from logged tokens and the prices in `dentai/config.py` (checked on 28 Nov 2026).
  They do not include failed or retried calls; the Google bill is the reference. On the free tier the cost is $0.
- Sessions are in memory; no authentication on the API.

## Clinic plan (staff view): the transformation frameworks applied to DentAi

The digital transformation frameworks are applied to **DentAi's own business case: the clinic's digital transformation through DentAi**. The *Clinic plan* page
(sidebar, under Staff) builds it:

```
clinic case (data/dt_corpus/05_dentai_clinic_case.md)
  ├─ Planner ─────────── cheap model: case summary + what to look up
  ├─ Retrieval ───────── hybrid search (vector + BM25, RRF) over the original corpus.zip PDFs
  │                      and our page-referenced summaries of Wade 2015, Peter 2018, Elia et al. 2024, Peter 2024
  │                      (own Chroma collection in vectorstore_dt/, the receptionist's index is untouched)
  ├─ Canvas Analysis ─── strong model: Why/What/How + digitization piano, 7 action fields, Elia canvas (11 elements)
  ├─ Strategist ──────── strong model: digital vision, projects (one action field each), KPIs
  ├─ Roadmap Generator ─ cheap model: budget, quarters and milestones in Peter's 2024 template; strong retry if unusable
  └─ Checks (code) ───── all 7 fields covered, measurable KPIs, valid dates, within budget, privacy first,
                         citations point to retrieved papers
```

**Corpus.** Copy `corpus.zip` (the framework papers) into `data/` (or unzip it to `data/corpus/`). The PDFs are not in Git
because they are the authors' papers; the index is rebuilt automatically when they appear
(`python -m dentai.plan.retriever` rebuilds it by hand). Without them the page still works from the summaries in
`data/dt_corpus/`, which cite the papers' pages.

Every step returns JSON that code repairs (names, ranges, list shapes small local models get wrong). If a step is
unusable, that part comes from the team's reference plan (`dentai/plan/frameworks.py`, the same analysis as Section 9
of the report) and the page says which part. Code also keeps the plan honest: each framework section cites its own
paper, clinic numbers cite the case, money is in EUR, a missing privacy project or action field is added, and costs
over the case budget are scaled down to fit. It uses the same router, fallbacks and cache as the receptionist, so a
second run is instant. API: `POST /clinic-plan` (one JSON line per step, then the plan) and `GET /clinic-plan/case`.
In Free mode the local model needs about 6 minutes for the whole plan.

## Run it

```bash
git clone https://github.com/GhandourGh/DentAi.git && cd DentAi
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add a free key from https://aistudio.google.com/apikey
python scripts/check_key.py   # checks the key and both model names
python -m dentai.rag.ingest   # builds the local vector store
cp /path/to/corpus.zip data/  # the framework papers, for the Clinic plan page
streamlit run app/streamlit_app.py
```

**New web interface (React + Tailwind).** The same agents, in the redesigned chat with a "Behind the scenes"
inspector. Run the API and the web app in two terminals; the Streamlit app above keeps working as a backup.

```bash
uvicorn api.main:app --reload            # terminal 1
cd web && npm install && npm run dev     # terminal 2, then open http://localhost:5173
```

See [web/README.md](web/README.md).

The app starts in **Free mode** (sidebar switch): everything runs on the local Ollama model set in `LOCAL_MODEL`, or on
offline rules if Ollama is not available, and no Gemini call is made. Turn it off to use paid Gemini with routing.
See `reports/performance-optimization.md` for the latest speed work (a partial benchmark: 3 old/new pairs). Exact clinic
facts, booking clicks, clear cancellations and plain greetings need no model call. The figures below are from an earlier
version. It makes fewer model calls: rules route a new question or booking request only when every word is on a safe list, or a
capitalised full name when the booking agent has asked for one; everything else still goes to the model. Query
rewriting runs only for French or words the documents do not use. The model stays loaded for 30 minutes.
On an M1 with 16 GB, `qwen2.5:7b` went from a median of 11.9 s to 8.8 s on 15 practice chats (one run each, so
treat it as a rough figure). `llama3.2` was faster (4.6 s) but told urgent, non-life-threatening patients to call 15/112
and sent a payment question to booking, so 7b stays the default. To change the model, set `FREE_MODEL` in `.env`.
Reproduce with `python scripts/free_mode_bench.py --model MODEL` (local only, about 2-4 minutes).
The API also defaults to Free mode (send `"mode": "cloud"` to use Gemini). `scripts/demo.py`, `eval/run_eval.py` and
`scripts/check_key.py` still use Gemini when a key is set.

Without a key the app runs in mock mode (rules only, no LLM) so the pipeline can be tested offline.

```bash
pytest -q                                  # 478 offline tests
python scripts/demo.py                     # 4 demo scenarios with costs
python eval/run_eval.py                    # see eval/README.md
python eval/plan_eval.py --mode cloud      # Clinic plan: roadmap quality on 3 business cases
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
