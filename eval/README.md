# Evaluation

| File | What | Honest? |
|---|---|---|
| `testset.jsonl` | 58 labelled messages written while building the system. Rules were fixed after seeing failures on it (e.g. the bike-accident case), so it is a **development set**: scores on it are optimistic. | dev |
| `retrieval_hard.jsonl` | 30 search queries with typos, slang, French | partly (same author as the documents) |
| `heldout.jsonl` | **Not written yet.** It must be written by teammates who have not read the code or the documents, and nobody tunes on it. Until it exists, the receptionist's reported scores come from the dev set above and are optimistic. | yes, once written |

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
