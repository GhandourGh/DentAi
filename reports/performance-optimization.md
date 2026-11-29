# DentAi performance optimization: before and after

**Update, 29 November 2026:** this report describes the version it measured. Since then the owner approved, and we added,
fixed emergency replies (option A, so the first emergency reply no longer waits for a model), rules for the missed
emergencies, and a symptom check before booking answers. The times below were not measured again. See `tests/test_safety.py`.

**PARTIAL BENCHMARK.** The plan was at least 5 runs of each test. The owner stopped the final benchmark early, so this
comparison uses **3 complete old/new pairs, warm and cold**. With 3 runs, "median" is the middle run and "max" the
slowest one. These are rough figures, not reliable averages or percentiles; differences under 10% are shown as
"no clear change".

- Old: `main` at `c8184fd`. New: branch `performance-optimization` at `c0f24a5`. Later commits only add this report and
  update the README.
- 29 November 2026, MacBook with Apple M1 (16 GB), **on battery (41% to 24%)**, Ollama 0.40.19, `qwen2.5:7b`
  Q4_K_M, one request at a time. Free mode. **Gemini was blocked and never called.** Nothing here measures Gemini mode.

## Summary

| | Old | New |
|---|---|---|
| Warm checks passed | 46/54 | 54/54 |
| Cold checks passed | 9/12 | 12/12 |

- **Much faster:** greetings, bookings, clear cancellations and exact clinic facts no longer need the model. They took
  under 0.3 s instead of about 2 to 31 s. The French implant question (the reproduced 30-second delay) went from
  31.1 s to almost instant.
- **Faster:** the emergency reply, **warm only** (22.4 s to 13.0 s), with unchanged prompts and wording. The joke's first
  words came after 2.7 s instead of 12.1 s.
- **Not clearly faster:** the open question that needs a full written answer ("after an extraction", 17.6 s warm and
  32.2 s cold), the staff summary, and the **cold** emergency reply (23.3 s). **The 1-3 second goal is not met for these.**

The checks are simple rules written by the same author as the code (required facts, forbidden claims, agent, calendar
state). They do not prove that every answer is right.

## How it was measured

1. Old and new ran in separate copies without `.env`, each with its own calendar, caches, search database and logs.
2. **Alternating order:** old first in pairs 1 and 3, new first in pair 2. An earlier run of only the old version slowed
   down over time (writing fell from 10.8 to 9.4 tokens/s in 5 warm rounds), so separate runs would not be fair.
3. **Warm:** before each round the model was unloaded, then loaded by that version's own start-up step (not counted), so
   no prompt from an earlier round could be reused. Messages ran in a fixed order with empty caches. The new
   start-up step also reads the fixed prompt beginnings; it took 8.2 s in one separate check, against a plain model load before.
4. **Cold:** the model was unloaded before every message and loading time is included. Four messages were tested.
5. A round is repeated if the real app is used or a video job runs during it. No round needed repeating.
6. **Time to first text** is when reply text could first be shown. It equals the total unless the reply is streamed.
   Times are inside DentAi and do not include browser drawing.
7. The questions are the audit's (cold used a subset). Three questions that no shortcut answers were added, because
   most original ones now use a shortcut.

**Machine speed was not constant:** median writing speed per warm round was 9.0, 7.7 and 8.5 tokens/s (old) and 8.4, 5.9
and 9.2 (new). The new version's second warm round ran on a slower machine. A fourth new warm round passed all 18
checks but has no old round to compare with, so it is not used.

## Warm results (3 pairs)

| Message | Old median / max (s) | New median / max (s) | Total time | Time to first text, old → new (s) | First text |
|---|---|---|---|---|---|
| Hello | 9.34 / 10.25 | <0.01 / <0.01 | >99% less | 9.34 → <0.01 | >99% less |
| Joke (off-topic) | 12.14 / 16.83 | 9.82 / 12.76 | 19% less | 12.14 → 2.70 | 78% less |
| Opening hours | 23.65 / 32.90 | <0.01 / <0.01 | >99% less | 23.65 → <0.01 | >99% less |
| Opening hours again (new chat) | 0.11 / 0.15 | <0.01 / <0.01 | >99% less | 0.11 → <0.01 | >99% less |
| Root canal price + cover | 18.74 / 25.20 | <0.01 / <0.01 | >99% less | 18.74 → <0.01 | >99% less |
| Booking: request | 6.28 / 6.77 | <0.01 / <0.01 | >99% less | 6.28 → <0.01 | >99% less |
| Booking: name | 5.34 / 5.92 | <0.01 / <0.01 | >99% less | 5.34 → <0.01 | >99% less |
| Booking: click day | 5.45 / 5.70 | <0.01 / <0.01 | >99% less | 5.45 → <0.01 | >99% less |
| Booking: click time | 6.32 / 7.00 | 0.25 / 0.26 | 96% less | 6.32 → 0.25 | 96% less |
| Cancellation | 2.21 / 2.48 | <0.01 / <0.01 | >99% less | 2.21 → <0.01 | >99% less |
| Crown price | 17.04 / 17.53 | <0.01 / <0.01 | >99% less | 17.04 → <0.01 | >99% less |
| Follow-up: covered? | 13.97 / 14.53 | <0.01 / <0.01 | >99% less | 13.97 → <0.01 | >99% less |
| Staff summary | 11.72 / 13.92 | 11.79 / 17.42 | no clear change | 11.72 → 11.79 | no clear change |
| French (implant) | 31.14 / 31.22 | <0.01 / <0.01 | >99% less | 31.14 → <0.01 | >99% less |
| Emergency | 22.38 / 23.25 | 13.02 / 15.76 | 42% less | 22.38 → 13.02 | 42% less |
| New: languages | 6.94 / 6.96 | 5.38 / 7.70 | 22% less | 6.94 → 5.38 | 22% less |
| New: instalments (French) | 17.23 / 22.11 | 14.43 / 20.70 | 16% less | 17.23 → 14.43 | 16% less |
| New: after an extraction | 18.51 / 21.21 | 17.60 / 23.60 | no clear change | 18.51 → 17.60 | no clear change |

| Message | AI calls old → new | Tokens in, old → new | Tokens out, old → new | Agents that ran (new) | Checks passed, old → new |
|---|---|---|---|---|---|
| Hello | 1 → 0 | 322 → 0 | 21 → 0 | Router + Chat | 3/3 → 3/3 |
| Joke (off-topic) | 2 → 2 | 722 → 688 | 53 → 70 | Router + Chat | 3/3 → 3/3 |
| Opening hours | 1 → 0 | 921 → 0 | 76 → 0 | Router + Info + Evaluator | 0/3 → 3/3 |
| Opening hours again (new chat) | 0 → 0 | 0 → 0 | 0 → 0 | Router + Info + Evaluator | 0/3 → 3/3 |
| Root canal price + cover | 2 → 0 | 1247 → 0 | 78 → 0 | Router + Info + Evaluator | 3/3 → 3/3 |
| Booking: request | 1 → 0 | 128 → 0 | 37 → 0 | Router + Booking | 3/3 → 3/3 |
| Booking: name | 1 → 0 | 148 → 0 | 39 → 0 | Router + Booking | 3/3 → 3/3 |
| Booking: click day | 1 → 0 | 148 → 0 | 39 → 0 | Router + Booking | 3/3 → 3/3 |
| Booking: click time | 1 → 0 | 180 → 0 | 43 → 0 | Router + Booking | 3/3 → 3/3 |
| Cancellation | 1 → 0 | 391 → 0 | 15 → 0 | Router + Booking | 3/3 → 3/3 |
| Crown price | 1 → 0 | 1109 → 0 | 45 → 0 | Router + Info + Evaluator | 3/3 → 3/3 |
| Follow-up: covered? | 2 → 0 | 1428 → 0 | 47 → 0 | Router + Info + Evaluator | 3/3 → 3/3 |
| Staff summary | 1 → 1 | 333 → 299 | 56 → 56 | Summary | 3/3 → 3/3 |
| French (implant) | 4 → 0 | 2926 → 0 | 142 → 0 | Router + Info + Evaluator | 1/3 → 3/3 |
| Emergency | 1 → 1 | 689 → 689 | 91 → 92 | Router + Triage | 3/3 → 3/3 |
| New: languages | 2 → 2 | 803 → 992 | 40 → 35 | Router + Info + Evaluator | 3/3 → 3/3 |
| New: instalments (French) | 3 → 3 | 1318 → 1306 | 68 → 70 | Router + Info + Evaluator | 3/3 → 3/3 |
| New: after an extraction | 2 → 2 | 1393 → 1381 | 82 → 82 | Router + Info + Evaluator | 3/3 → 3/3 |

## Cold results (3 pairs, loading included)

| Message | Old median / max (s) | New median / max (s) | Total time | Time to first text, old → new (s) | First text |
|---|---|---|---|---|---|
| Hello | 8.04 / 9.02 | <0.01 / <0.01 | >99% less | 8.04 → <0.01 | >99% less |
| Opening hours | 24.26 / 25.98 | <0.01 / <0.01 | >99% less | 24.26 → <0.01 | >99% less |
| New: after an extraction | 32.64 / 34.58 | 32.22 / 34.97 | no clear change | 32.64 → 32.22 | no clear change |
| Emergency | 22.92 / 24.37 | 23.30 / 28.60 | no clear change | 22.92 → 23.30 | no clear change |

| Message | AI calls old → new | Tokens in, old → new | Tokens out, old → new | Agents that ran (new) | Checks passed, old → new |
|---|---|---|---|---|---|
| Hello | 1 → 0 | 322 → 0 | 21 → 0 | Router + Chat | 3/3 → 3/3 |
| Opening hours | 1 → 0 | 921 → 0 | 70 → 0 | Router + Info + Evaluator | 0/3 → 3/3 |
| New: after an extraction | 2 → 2 | 1393 → 1381 | 82 → 82 | Router + Info + Evaluator | 3/3 → 3/3 |
| Emergency | 1 → 1 | 689 → 689 | 90 → 89 | Router + Triage | 3/3 → 3/3 |

Evaluator in the tables: exact-fact replies go through its code check (`check_fact`), which the timing script does not record,
so it was added from DentAi's own agent list (covered by tests). New-version cold calls reported 1.1-1.8 s of load
time. No reply was cut by a token limit. Note that "New: languages" now reads **more** tokens (803 → 992), because
Free-mode prompts always start with the clinic card so that Ollama can reuse it. Raw table: `performance-optimization-data.json`.

## What caused the 30-second replies

The audit did not reproduce them; the first 5 + 5 round run of the old version did. "combien coûte un implant ?" took
25.5 s at the median warm (max 30.6 s) and 39.6 s cold (max 59.3 s). In 7 of those 10 runs the Evaluator rejected the first
answer and the model wrote it again; all 7 ended with "I'm not certain". In one rejected answer captured afterwards, the
model **invented a price ("1200 € à 1500 €") twice**. The Evaluator stopped both. The clinic's FAQ says it does not place
implants, and the new version uses that sentence for exact questions about them. Other questions can still need one retry.

## What changed

| Phase | Change |
|---|---|
| 1 | No model call for clicked or plain days and times, full names, simple booking requests, plain greetings, thanks and goodbyes, or a clear cancellation with a reference. Unclear messages still use the model. Clear-case routing also applies in Gemini mode. |
| 2 | Only small talk is streamed: never with symptoms, numbers, clinic topics or questions to the clinic. Info, Booking and Triage replies appear complete, **after** their checks. The patient's message and progress appear at once. Fixed prompt beginnings are read at start-up. Reply limits per task. The message is no longer repeated in the Info and Chat prompts. |
| 3 | Exact facts (hours, address, phone, email, listed prices, the implant statement) are read from `data/corpus`, cited and checked by code; otherwise normal RAG. One shared embedding model. Saved answers are separate per mode and model, tied to the documents and answer prompt, and expire after 24 h. |
| 4 | Connection, silence and total time limits; a failed local model is skipped for 30 s; at most one Info retry, reusing the first search; "yours is next" status; session and request IDs with timings and **no message text**; Free mode also blocks Gemini inside `call_gemini`; **the API defaults to Free mode**. |

All 7 agents remain, and only the relevant ones run. The 7B model, Ollama's one-request limit, the triage prompts,
wording and urgency rules are unchanged, and tests fail if the triage text, the main safety patterns or the Router's
full prompt change.

### Architecture

```
BEFORE  message -> fixed checks -> Router (rules or model) -> Booking: model on almost every step
                                                           -> Info: (rewrite) search + model -> code check -> full retry
                                                           -> Triage / Chat: model          [nothing shown until done]

AFTER   message shown at once + progress
          -> fixed checks -> Router: safety rules -> exact facts and clear cases (no model) -> model if unsure
               -> Info:    exact fact from the documents --------------> Evaluator (code) -> reply + source
                           or saved answer, or search + model ---------> Evaluator (code) -> reply (one retry at most)
               -> Booking: code for clear values, model if unsure -> same calendar checks
               -> Triage:  same rules, prompts and wording; fixed prompt start already read
               -> Chat:    fixed reply for plain greetings; else the model, streamed only when safe
          Local calls wait their turn in one queue, with time limits. Free mode blocks Gemini in two places.
          In Gemini mode the Evaluator still uses the strong model, except for exact facts (code check).
```

## Problems found along the way

1. **Cancellation bug, in `main`:** when a message containing a booking reference reached the booking agent, the booking was cancelled, even
   "please don't cancel DA-…" or "what time is my appointment DA-…?". Reproduced on the old code; fixed and tested here.
2. **Wrong opening hours, in `main`:** the old version failed every opening-hours check. It gave 09:00-19:00
   for every weekday (Wednesday closes at 13:00, Friday at 18:00), often denied the lunch break, then saved and repeated the
   answer. Now read from the document; a test compares the hours with the booking rules.
3. **A regression in this work, caught and fixed:** Phase 2 removed the repeated message from the Router prompt. "Do you
   speak Arabic?" then went to small talk in 3 of 3 rounds and got wrong or unhelpful replies. The benchmark was stopped, the exact
   prompt restored and protected by a test, and streaming is now blocked for questions to the clinic. With the real
   model (one try each), old and new then sent **all 86 test messages to the same place**. This benchmark uses that version.
4. **NOT FIXED, waiting for approval (in `main` and here):** of 20 extra emergency messages, both versions sent 2 to the
   question agent: *"how much is it to put a tooth back in, it just came out"* and *"the hole from my extraction
   keeps filling up again"* (possible bleeding; a dentist should judge the urgency).
5. **NOT FIXED, waiting for approval:** while the booking agent waits for a day, a short message such as "my face hurts
   since Monday" can be read as the day by an existing rule, before the Router model sees it. Found by reading the code.
6. **Emergency wording:** it says staff are being alerted, but **DentAi contacts nobody**. See `proposals/emergency_templates.md`.
   No code uses that file.
7. A cancellation needs only a 4-digit reference (no name check). That is not real authorization. Unchanged here; a real
   clinic needs an identity check.

## Accuracy and regression checks

- **154 offline tests pass:** the 63 existing ones and 91 new cases. Three existing tests now ask a different question,
  because the old one is answered as an exact fact; what they check is the same, apart from small test-helper updates.
- **Search quality is identical** in an old/new comparison of 67 questions, without rewriting: hybrid recall@4 100% (37 standard) and
  83.3% (30 hard). This was measured after Phase 3; the search code has not changed since.
- **Routing:** 86/86 identical on the real model, and all 14 labelled emergencies reach triage. Both versions got 56 of the
  58 labelled messages right. One try per message.
- **App page** (real browser and model, before the Router fix; streaming rules are stricter since): message and progress
  appeared together, small talk streamed, and no Info text was shown before the check. The new replies also use fixed wording, which is less varied.

## Remaining bottlenecks

1. **The model itself.** In this run it wrote a median of about 6-10 tokens/s per round, and long prompts take seconds to read. An open
   answer still took 14-18 s warm (the short languages question took 5.4 s) and about 32 s cold.
2. **Info text waits for the full check,** so streaming cannot help it. This is deliberate.
3. **Emergency replies still use the model** (13.0 s warm, 23.3 s cold). Only approved fixed wording removes that wait.
4. **Cold starts, sustained use, battery power and other apps.** The Mac slowed down during long runs. The cause was
   not confirmed (heat is possible; macOS recorded no warning). A video job slowed an earlier run.
5. **Staff summary** (11.8 s) and messages the Router rules cannot decide still need the model.

## Recommendations

1. Decide on the missed emergencies (problems 4 and 5) and the emergency wording (6) **before merging or any demo of
   emergencies**. Have a dentist review them before real use.
2. Review and merge this branch soon for the cancellation, opening-hours and Free-mode API fixes.
3. Demo: plug the Mac in, close video and other Ollama jobs, and start the app a minute or two early so start-up can finish.
4. Run the missing 2 pairs later, plugged in and after a break, if the report needs the planned 5 runs.
5. Before using Gemini mode in a demo, try it once: this branch has **not** been tested on Gemini.
6. Next step to study: how to show checked Info sentences early. It needs a design and approval, because a correct sentence can mislead without the rest.

## Modified files (code, tests; before the README update)

```
api/main.py                      |  52 ++-
app/streamlit_app.py             | 101 ++++--
dentai/agents/booking_agent.py   |  94 +++++-
dentai/agents/chat_agent.py      |  40 ++-
dentai/agents/evaluator_agent.py |   7 +
dentai/agents/info_agent.py      |  43 ++-
dentai/agents/router_agent.py    |  55 ++-
dentai/agents/state.py           |   8 +
dentai/config.py                 |  17 +
dentai/i18n.py                   |  37 ++
dentai/llm/cache.py              |  37 +-
dentai/llm/costs.py              |  21 +-
dentai/llm/providers.py          | 143 +++++++-
dentai/llm/router.py             |  58 +++-
dentai/llm/semantic_cache.py     |  82 ++++-
dentai/orchestrator.py           |  97 +++++-
dentai/rag/embedding.py          |  24 ++
dentai/rag/facts.py              | 284 ++++++++++++++++
dentai/rag/retriever.py          |   3 +-
dentai/tools/calendar.py         |  11 +-
tests/conftest.py                |  15 +
tests/test_performance.py        | 704 +++++++++++++++++++++++++++++++++++++++
tests/test_pipeline.py           |   6 +-
23 files changed, 1785 insertions(+), 154 deletions(-)
```

Also added: this report, its data file and `proposals/emergency_templates.md`.
