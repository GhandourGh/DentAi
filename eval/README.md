# Evaluation

| File | What | Honest? |
|---|---|---|
| `testset.jsonl` | 58 labelled messages written while building the system. Rules were fixed after seeing failures on it (e.g. the bike-accident case), so it is a **development set**: scores on it are optimistic. | dev |
| `retrieval_hard.jsonl` | 30 search queries with typos, slang, French | partly (same author as the documents) |
| `heldout.jsonl` | **Not written yet.** It must be written by teammates who have not read the code or the documents, and nobody tunes on it. Until it exists, the receptionist's reported scores come from the dev set above and are optimistic. | yes, once written |
| `plan_cases/*.md` + DentAi's own case | Business cases for the **Clinic plan** (roadmap) evaluation: a bike shop (from Peter's 2024 SME example) and a veterinary clinic (invented, similar to DentAi but different in every fact). | see below |

## Writing held-out questions (each teammate: 10–15 lines)

Without opening `data/corpus/` or the code, imagine real patients texting the clinic. Mix prices, hours, bookings,
emergencies (described in your own words, no medical keywords on purpose), questions the clinic can't answer,
typos and French. One JSON per line in `eval/heldout.jsonl`:

```json
{"id": "h01", "category": "emergency", "message": "fell off my scooter, front tooth snapped", "intent": "emergency", "sources": [], "must_include": [], "triage": "urgent", "idk": false}
{"id": "h02", "category": "price", "message": "how much to get a cavity fixed", "intent": "info", "sources": ["03_price_list.md"], "must_include": [["80"]], "triage": null, "idk": false}
{"id": "h03", "category": "idk", "message": "do you do veneers", "intent": "info", "sources": [], "must_include": [], "triage": null, "idk": true}
```
`intent`: info / booking / emergency / other. `triage`: life-threatening / urgent / non-urgent (emergencies only).
`must_include`: facts the answer must contain (each inner list = alternatives). Fill `sources` and facts after writing the question.

## Run

```bash
python eval/run_eval.py                                     # dev set, 3 routing strategies
python eval/run_eval.py --testset eval/heldout.jsonl        # the honest score
python eval/run_eval.py --strategies routed --limit 10      # quick check
python eval/retrieval_eval.py [--rewrite]                   # search quality, offline (+ LLM query rewriting)
```

Every rate is reported with a 95% confidence interval (Wilson). `messages_with_fallback` must be 0% for a run to
count: a fallback means another model answered (e.g. the free daily quota of the strong model ran out).

## Clinic plan (roadmap) evaluation

`plan_eval.py` runs the real roadmap pipeline (Planner, Retrieval, Canvas Analysis, Strategist, Roadmap Generator, code
checks and the Critic) on DentAi's own case and on every case in `plan_cases/`, and measures what a reviewer would ask:

| Measure | Why |
|---|---|
| Organisation read | The Planner kept the company of the case (not the reference clinic) |
| Stages done by a model (of 4) | Planner, Canvas, Strategist and Roadmap ended without failing **and** a real model answered (mock answers do not count) |
| Parts from reference | Pieces filled from the DentAi reference plan or by rules: the plan is not entirely the model's reasoning |
| Leaks | DentAi words (dental, DentAi, Sourires...) found in another company's plan |
| Checks | The 6 code checks (7 action fields, measurable KPIs, dates, budget, privacy first, citations) |
| Critic findings | The Critic's inconsistencies, omissions, weak points and under-treated risks, by severity |
| Models, LLM calls, tokens, cost, time | Which model actually answered each stage, and what the plan cost |

```bash
python eval/plan_eval.py --mode cloud                   # all cases, Gemini (routed)
python eval/plan_eval.py --mode local                   # all cases, Ollama (FREE_MODEL); slow on a laptop
python eval/plan_eval.py --mode cloud --runs 3          # 3 runs per case, to see how stable it is
python eval/plan_eval.py --cases vet_clinic bikeshop    # some cases only
```

Results go to `results/plan_eval_<mode>.md` (table and per-case details), `results/plan_eval_<mode>.json`, and each
plan to `results/plans/`. The cache is off unless `--cache` is given, so every run calls the models. In mock mode (no
`GOOGLE_API_KEY`) the report says that the plans are the reference plan and the figures say nothing about the models.
Add a case by dropping a Markdown file in `plan_cases/` whose first line is
`<!-- {"expected_organisation": "...", "leak_terms": ["DentAi", "dental"]} -->`.

