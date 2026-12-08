# DentAI prototype codebase audit (repository at /Users/macos/DentAi, HEAD 2b087cf, 7 Dec 2026)

Method: read-only review of the tracked files (107 tracked files; ~10k lines in Python, JSX, tests and templates) and of
`git log` (last 30 commits). I ran the offline test suite once: **`python -m pytest -q` gave 426 passed in 6.43 s**
(VERIFIED). I did not read `.env`, did not open `logs/*` contents, and changed no tracked file. Citations are
repo-relative `path:line`. **VERIFIED** = read in code or proven by the test run. **INFERRED** = my reading, not
executed.

Recent history (VERIFIED, `git log`): #28 "Production foundation: remove course and demo parts, add the Knowledge Base",
#29 "Remove the remaining course and demo traces", #30 gitignore clean-up. Before that, safety-driven commits: #11-#14
(triage follow-ups, "stop promising calls", "check symptoms before every fixed reply", "full audit: fix emergency
detection"), 071c92f "Use the approved fixed emergency replies (option A)". The Clinic-plan feature (#24/#26) was later
removed in #28.

---

## 1. User flows that exist today (verified vs inferred)

### Takeaway
Six flows exist: patient chat (info Q&A), booking/cancel/reschedule, emergency triage, staff summary, Knowledge Base
editing, and a developer inspector. All are exercised by offline tests through the Python pipeline and the FastAPI test
client. No test exercises the React UI itself; `npm run build` is the only web check (CONTRIBUTING.md).

### Cited Findings
- **Patient chat / clinic info (VERIFIED).** `POST /chat` (api/main.py:91-110) → `Receptionist.chat`
  (dentai/orchestrator.py:47-77). Info path, in order: exact-fact answers read from the documents by regex with 0 LLM calls
  (`info_agent.answer_fact`, orchestrator.py:192-199; dentai/rag/facts.py), then the semantic cache for an English
  first question (orchestrator.py:200-211), then query rewrite → hybrid retrieval → cheap-model answer → Evaluator. If
  the Evaluator rejects the answer, it retries once with feedback (the strong model in cloud mode). A second failure
  gives a fixed "I don't know" and sets a handoff (orchestrator.py:212-246, 261-263). Citations are chosen by code
  (orchestrator.py:266). Tested in tests/test_pipeline.py (62 test functions) and tests/test_performance.py:263-288, 333-411.
- **Fixed replies before routing (VERIFIED).** Prompt injection and medication-dose/diagnosis questions get fixed text
  with no LLM call (dentai/guardrails.py:20-37, 57-63; orchestrator.py:99-104). "Are you a robot?" always gets an
  honest AI disclosure decided by code (orchestrator.py:24-31, 110-112). Complaints and "speak to a human" get an apology
  plus who to call (orchestrator.py:114-124). A running-late message gets the late policy (orchestrator.py:146-149).
  Each of these is skipped when a symptom is present (orchestrator.py:106-108, commit #13).
- **Booking (VERIFIED).** dentai/agents/booking_agent.py:381-539. The pattern is "LLM extracts, code validates, tool
  writes": `direct_fields` / regex first, the LLM only fills JSON `{patient_name, treatment, date, time}`, then dates
  and times are parsed in code (dentai/agents/schedule.py:50-130). Opening hours, lunch break and French public holidays
  are checked in code (schedule.py:9-11, 34-47, 133-149), then `calendar.is_free` and `calendar.book_slot`. The reply is
  a filled template (data/templates/booking_confirmation*.md) plus an `appointment` object that the web app renders as
  a card (booking_agent.py ~525-539; web/src/components/BookingCard.jsx). Cancelling and moving work by `DA-####`
  reference (booking_agent.py:144-200). When moving, the old slot is released only after the new one is booked
  (booking_agent.py ~518-521). Tests: tests/test_slots.py (12), tests/test_booking_context.py (3),
  tests/test_performance.py:41-139.
- **Emergency triage (VERIFIED).** See section 4. Tested in tests/test_safety.py (19), test_symptoms_first.py (7),
  test_promises.py (8), test_audit.py (29), plus the two fingerprint tests.
- **Staff summary (VERIFIED).** `GET /summary/{session_id}` (api/main.py:113-128) → summary_agent.summarize
  (dentai/agents/summary_agent.py:22-75). The strong model writes JSON from a "VERIFIED FACTS" block. Code then corrects
  the output: it adds "call the patient back" when a handoff is set, and adds the booking reference if the model left it
  out (summary_agent.py:58-66). The result fills data/templates/call_summary.md. The staff member must open it in the
  same browser session (web sidebar "Staff" section, web/src/components/Sidebar.jsx ~44-57). There is no staff inbox,
  queue or notification. A test covers it (tests/test_performance.py:522-523).
- **Knowledge Base admin (VERIFIED).** api/knowledge.py: `GET /knowledge/{corpus}` returns an overview with chunks and a
  2-D PCA projection of the embeddings (knowledge.py:99-113). `GET`/`PUT /knowledge/{corpus}/document` reads or saves
  Markdown with an optimistic-concurrency SHA-256 revision (409 on conflict) and re-indexes on save
  (knowledge.py:116-147). `POST /compare` gives nearest-neighbour chunks (knowledge.py:155-178). The only access control
  is a loopback check (knowledge.py:24-49). UI: web/src/components/knowledge/KnowledgeBase.jsx with Document / Chunks /
  Embeddings tabs (KnowledgeBase.jsx:9) and Embeddings.jsx. Tests: tests/test_knowledge.py (5).
- **Developer inspector (VERIFIED for gating, INFERRED for UI behaviour).** It is shown only when `/health` returns
  `dev_tools: true` (web/src/api/store.js:163-164; web/src/App.jsx:39-40, 73, 80, 89). The API adds `trace, mode,
  cost_usd, calls, elapsed_ms, llm_error, mock` and retrieval `distance/bm25` only when DENTAI_DEV_TOOLS=1
  (api/main.py:84-88, 107-109, 124-127). A test checks that these keys are absent by default and present when on
  (tests/test_performance.py:537-566). The tabs are web/src/components/inspector/{TraceTab,RagTab,PerformanceTab,AgentMap}.jsx.
- **Session lifecycle (VERIFIED).** `DELETE /session/{id}` (api/main.py:131-135). The web app calls it on "new chat" and
  on "delete conversation" (store.js:305-324). The privacy dialog offers deletion (web/src/components/Dialogs.jsx:18-31).

### Inferences
- The flows are well covered at the pipeline/API level. No test runs the browser UI (no Playwright/Vitest in
  web/package.json), so UI regressions would be caught only by hand.
- The "staff summary" flow is a demo-style pull. A staff member would need the patient's browser session to see it.
  For a product it needs a staff inbox that persists summaries.

### Gaps
- I did not start the servers or click through the UI. UI behaviour is inferred from source.
- I did not run `eval/run_eval.py` (it calls paid or local models), so there are no quality numbers here.

---

## 2. Architecture map, storage, logging, PII

### Takeaway
It is a single-process, single-clinic pipeline. The request runs: browser → Vite proxy `/api` → FastAPI `/chat` →
in-memory Session → Receptionist (guardrails → symptom rules → router → agent → evaluator) → LLMRouter (exact cache →
Gemini/Ollama/mock fallback chain) → SQLite calendar tool → JSON reply. Persistent state lives in local files
(`logs/calls.jsonl`, `logs/requests.jsonl`, `logs/cache.db`, `logs/calendar.db`, `vectorstore/`). There is no
retention job except cache TTLs. The raw conversation, including PII, is sent unmasked to the LLM provider in cloud mode.

### Cited Findings
- **Web → API (VERIFIED).** Vite proxies `/api` to `DENTAI_API` (default 127.0.0.1:8000) and adds X-Forwarded-For for
  `/api/knowledge` (web/vite.config.js:7-13). CORS allow-list comes from DENTAI_CORS_ORIGINS, defaulting to localhost
  5173/4173 (api/main.py:33-35).
- **Sessions (VERIFIED).** The `SESSIONS: dict[str, Session]` lives in process memory. Each session has its own
  Receptionist, a per-conversation lock, and a 1 h idle eviction (api/main.py:36-60). The docstring says a restart
  loses everything and several processes would need a shared store (api/main.py:42-43). The session id is client-supplied
  or a new uuid4 (api/main.py:93). There is no binding to a user or tenant.
- **Conversation state (VERIFIED).** `ConversationState` holds history, patient_name, phone, booking dict, urgency,
  handoff, intents, events and lang (dentai/agents/state.py:12-23). Prompts include the last 6-30 turns
  (triage_agent.py:188; summary_agent.py:48).
- **Orchestrator order (VERIFIED).** dentai/orchestrator.py:82-269: language detection → guardrail screen (unless
  urgent) → identity/complaint/human/contact/late fixed replies → router (`router_agent.route`, or the
  "symptoms first" rule) → triage follow-up / triage / booking / info / chat → false-promise replacement
  (orchestrator.py:253-256) → handoff when unanswered.
- **LLM routing (VERIFIED).** dentai/llm/router.py: the task-to-tier table (router.py:33-41: intent, rewrite, info,
  booking → cheap; triage, summary, evaluate → strong). The fallback order is the chosen tier, then the others; cheap
  tasks go cheap → local → strong → mock (router.py:163-168). Local mode is `local → mock` only and never reaches
  Gemini (router.py:167-168). A second block is enforced at the provider (`block_gemini`,
  dentai/llm/providers.py:39-50). Circuit breaker: 1 h for quota errors, 120 s for other errors, 30 s for local
  (router.py:18-30). Gemini makes 2 short retries on 429/500/503 (providers.py:73-83). Thinking tokens are counted as
  output (providers.py:86-89).
- **Model mode (VERIFIED).** DENTAI_MODEL_MODE is `local` (default) or `cloud` (dentai/config.py:29-31). The client
  cannot override it: a test sends `mode: cloud` and it is ignored (tests/test_performance.py:508-523). Mock mode is
  automatic in cloud mode without a key (config.py:65).
- **RAG (VERIFIED).** Chroma persistent collection `dentai_corpus` in `vectorstore/` (config.py:13, 17). Embeddings use
  local ONNX all-MiniLM-L6-v2 (dentai/rag/embedding.py:13). The index syncs incrementally by file mtime/size revision
  (dentai/rag/index.py:25-60). Hybrid retrieval is vector + BM25 fused with RRF (dentai/rag/retriever.py:1-6, 28-45).
  Thresholds: MAX_DISTANCE 0.75, MIN_BM25 4.0, TOP_K 4, chunks of 600 characters with 100 overlap (config.py:72-79).
  The source titles are a hard-coded dict of the 7 corpus files (retriever.py:17-21).
- **Caches (VERIFIED).** The exact prompt cache is `logs/cache.db`, keyed by sha256(scope, model, prompt), TTL
  CACHE_TTL_HOURS default 24 h, purged hourly (dentai/llm/cache.py:13-42; config.py:56). The semantic cache is a Chroma
  collection `semantic_cache` with an entity guard, distance ≤ 0.30, keyed by corpus+prompt version, English first
  questions only, Evaluator-approved answers only (dentai/llm/semantic_cache.py:23-84; orchestrator.py:200-246).
  Nothing is cached if the reply holds a non-public phone, email or name (guardrails.py:45-48; router.py:152, 230).
- **Logs (VERIFIED).** `logs/calls.jsonl` gets one line per model call: agent, task, model, tier, tokens, cost, cached,
  latency, reason, session/request ids and timings. It holds no message text (dentai/llm/costs.py:1-53).
  `logs/requests.jsonl` gets one line per message: agents, intent, call count, timings (costs.py:51-53;
  orchestrator.py:71-76). A test asserts that nothing from the message text is logged
  (tests/test_performance.py:638). Provider errors are masked before printing (router.py:219-225). Both files are
  append-only with no rotation. In the working tree, calls.jsonl is already 1.5 MB (`ls -la logs`, file size only).
- **Calendar DB (VERIFIED).** `logs/calendar.db` has a table `slots(day, start, status, reference, patient, phone,
  treatment)` (dentai/tools/calendar.py:18, 32-35). It stores the patient name and phone in clear text, with no
  retention. They are nulled only on cancellation (calendar.py:142-150).
- **PII (VERIFIED, with a gap).** `mask_pii` (guardrails.py:51-55) is used only for error strings (router.py:219, 224)
  and semantic-cache questions (semantic_cache.py:76). A grep finds no masking on the prompt path:
  `providers.call_gemini` gets the raw prompt (providers.py:48-71), and summary prompts include the phone in clear
  (summary_agent.py:45). In cloud mode, names, phones and symptom descriptions therefore go to Google Gemini.
- **Privacy copy vs reality (VERIFIED text, INFERRED mismatch).** The UI privacy dialog says "Conversations live in the
  server's memory and are dropped when you delete them or the server restarts" (web/src/lib/i18n.js:90). Booked
  names and phones persist in calendar.db (calendar.py:123-125). The composer note warns "This version uses sample
  clinic data: please don't enter real health information" (i18n.js:42).

### Inferences
- For EU/UK hosting, the cloud mode needs a DPA-covered LLM endpoint (for example an EU region), or pre-masking, before
  real patients use it. Local mode (Ollama) avoids sending data to a provider but has throughput limits: one request
  at a time (providers.py:92-100, "Ollama runs one request at a time").
- Retention needs an explicit policy for calendar.db, the log files and the semantic cache. Only cache TTLs exist today.

### Gaps
- No data-flow or DPIA document exists in docs/. Only docs/decisions/emergency-replies.md is present.

---

## 3. Integrations: real vs simulated; where adapters are needed

### Takeaway
The only "real" external integrations are the LLM providers (Gemini over google-genai, Ollama over HTTP). The calendar
is a local SQLite file pre-filled with deterministic placeholder bookings. Telephony, SMS, email, PMS, staff alerts,
payments and identity are absent. The "call" and "text" buttons in the UI open a prototype dialog.

### Cited Findings
- The calendar uses 30-min slots over 21 days. With DENTAI_SAMPLE_BOOKINGS=1 (the default), about 40% of slots are
  marked taken by an md5 seed per date+time (calendar.py:18-21, 53-61; config.py:69; .env.example). Functions:
  `check_availability, is_free, next_free_days, book_slot, update_patient, find_booking, cancel_booking`
  (calendar.py:64-150). These are plain module functions with no interface or class.
- Booking is safe against a double-book of the same slot, because the UPDATE is conditional on `status='free'` and
  checks rowcount (calendar.py:123-126). The reference is `DA-` plus a random 4-digit number not in use
  (calendar.py:118-122), so the space is limited to 9,000 references.
- No idempotency key exists. `ChatIn` takes only `message` and `session_id` (api/main.py:63-65). A retried POST is
  re-processed. After a booking, `_after_booking` handles follow-ups (booking_agent.py:350-371), which limits but does
  not formally prevent duplicates (INFERRED).
- Telephony is simulated: "This is a prototype. In the live service, this button would call {n}"
  (web/src/lib/i18n.js:85-87; web/src/components/Dialogs.jsx:7-15).
- Staff alerting does not exist. The triage design tells patients to call instead, because "DentAi does not contact
  anyone: it only sets a flag for the staff summary" (docs/decisions/emergency-replies.md:13-18).
- The README says "a clinic would connect its practice management software" (README.md "Before production").

### Inferences (adapter interfaces to introduce)
- `CalendarProvider` (availability, hold/book with an idempotency key, cancel, reschedule, lookup by reference/patient)
  with SQLite as the dev/test implementation. PMS adapters for UK/EU systems would go behind it.
- `LLMProvider` already exists in all but name (providers.call_gemini / call_ollama + the router). Formalise it so
  that an EU-hosted or other vendor endpoint can be added.
- `Notifier` (staff alert, SMS/email confirmation, reminders: data/templates/appointment_reminder.md exists but nothing
  sends it), `Channel` (web chat now; telephony/WhatsApp later), `SessionStore` (memory → Redis/DB), `ClinicConfig`
  (see section 7), `AuditLog`.

### Gaps
- No PMS, telephony or messaging vendor code or stubs to evaluate.

---

## 4. Safety: emergency triage

### Takeaway
Urgency is decided only by deterministic regex rules (English and French). The first reply for urgent or
life-threatening cases is fixed, owner-approved text with no model involved. Urgency can only go up within a
conversation. LLM follow-ups are constrained and post-filtered so that they never promise a call. Both the wording and
the rules are hash-fingerprinted in tests. The content is France-specific (15/SAMU, 112, SOS Dentaire, French
holidays) and marked as sample data that a dentist has not yet validated.

### Cited Findings
- Level rules: LEVEL1 and LEVEL1_MORE (life-threatening), LEVEL2 and LEVEL2_MORE (urgent), with word boundaries
  (dentai/agents/triage_agent.py:13-41; README "Design decisions" 1-2 explains the "campus"/"pus" bug). `classify`
  (triage_agent.py:91-97).
- Fail-safe: if the router says emergency but the text is not in the MILD list, the level is upgraded to "urgent"
  (triage_agent.py:100-115). Urgency never goes down (triage_agent.py:116-120).
- Several safety nets run before and after the LLM router: `red_flag` and `has_symptom` regexes route to triage without
  an LLM. There is a second net (mouth word + injury/pain word) after the router (README architecture;
  dentai/agents/router_agent.py:40-47, 78-110; orchestrator.py:100, 107, 153-160).
- Approved fixed replies (option A, owner-approved 29 Nov 2026): life-threatening = "Call 15 (SAMU) or 112 now…".
  Urgent = call the clinic number, or SOS Dentaire 01 43 37 51 00 if closed, with a 15/112 reminder and an AI
  disclaimer. The knocked-out adult tooth tip is added only for an unambiguous "adult/permanent" + "knocked out"
  message (triage_agent.py:49-88; docs/decisions/emergency-replies.md:20-27, 41-42).
- Follow-ups during an emergency are answered by the strong model from the triage script only (prompt
  triage_agent.py:130-137, 183-195). `safe_follow_up` replaces any reply containing a call or staff promise, and appends
  the who-to-call numbers if they are missing (triage_agent.py:149-180). A global filter does the same for Chat/Info
  replies (orchestrator.py:253-256).
- Fingerprints: `test_triage_wording_and_prompts_are_unchanged` hashes FOLLOW_UP, WHO_TO_CALL, CALL_PROMISE,
  EMERGENCY, ADULT_TOOTH_TIP, NON_URGENT_*, LEVEL1/2, MILD, the triage_script template, router RED_FLAGS and the
  router SYSTEM prompt, and expects `5ef781c1d7f01a16` (tests/test_performance.py:320-330).
  `test_added_emergency_rules_are_unchanged` hashes LEVEL1_MORE, LEVEL2_MORE and STAFF_PROMISE and expects
  `ab492482b2c3fe1c` (tests/test_audit.py:284-292). CONTRIBUTING.md requires owner approval before a fingerprint changes.
  Both pass (VERIFIED, 426 passed).
- **Inconsistency (VERIFIED).** data/templates/triage_script.md still contains the pre-option-A "Say" lines: "I am also
  alerting our staff" (line 14), "I am passing you to our staff…", "staff calls back within 30 minutes" (lines 25-26),
  and "Always: Ask for the patient's name and phone number. Remind them … a human will follow up" (lines 35-37). This
  script is fed verbatim to the follow-up LLM (triage_agent.py:184-189). The output filters (STAFF_PROMISE,
  CALL_PROMISE) catch these phrases, but the source document contradicts the approved policy. The script header says
  "simplified script written for the demo, not medical advice" (triage_script.md:3).
- The emergency-replies decision doc says "no code reads this file" (docs/decisions/emergency-replies.md:3-4). The
  wording lives in Python constants, so the doc and the code can drift (the fingerprint guards the code only).
- Medical-advice guardrail: dose, diagnosis and prescription requests get a fixed refusal, unless they are urgent, in
  which case triage runs (guardrails.py:26-37; orchestrator.py:99-104).

### Inferences
- For the UK, the numbers and pathway must be localised: 999 for life-threatening cases, NHS 111 / urgent dental care
  for urgent ones. EU countries need their own emergency and dental out-of-hours services. Today these are hard-coded in
  triage_agent.py:51-64 and 139-148, i18n.py:140-143, guardrails.py:17 (PUBLIC_NUMBERS) and web/src/lib/i18n.js:36.
  They belong in a per-clinic, per-country, clinician-approved "safety pack" with its own fingerprint and approval
  workflow.
- The regex rules exist only in English and French. Every new language needs new rules and new regression sets.

### Gaps
- There is no clinical sign-off record. The wording was approved by the "project owner", not a dentist
  (triage_agent.py:49-50; emergency-replies.md:3-4).

---

## 5. Component recommendations (keep / adapt / move behind interface / remove)

### Takeaway
The core safety and grounding patterns are worth keeping. Clinic data, locale, storage and the provider wiring need to
move behind interfaces. The demo artefacts left in the UI should be gated or removed.

### Cited Findings and recommendations
| Component | Path | Recommendation | Reason |
|---|---|---|---|
| Orchestrator pipeline + fixed-reply rules | dentai/orchestrator.py | **Keep / adapt** | Deterministic safety ordering is well tested. Split clinic strings (GREETING line 38-39) into config. |
| Guardrails (injection, medical, PII mask) | dentai/guardrails.py | **Keep, extend** | Apply `mask_pii` (or a stronger NER) to outbound cloud prompts, and add UK phone formats. PUBLIC_NUMBERS is hard-coded (line 17). |
| Triage rules + fixed replies + fingerprints | dentai/agents/triage_agent.py, tests | **Keep the pattern; move content to a per-locale safety pack** | The rules-decide-safety design (README decision 1) is the strongest asset. France-only content. |
| Router agent | dentai/agents/router_agent.py | Keep | Rules first, LLM for the unclear cases. |
| Info agent + Evaluator + exact facts | info_agent.py, evaluator_agent.py, rag/facts.py | Keep the Info/Evaluator pattern; **adapt facts.py** | facts.py regexes depend on exact corpus sentences (for example "The clinic is closed on French public holidays", "Social security (Assurance Maladie)…", facts.py:74-75, 196, 221). They break for any other clinic's documents. |
| Booking agent | dentai/agents/booking_agent.py | Keep the extract→validate→tool pattern; adapt | Treatment list hard-coded (lines 30-41), EN/FR regexes. |
| Schedule | dentai/agents/schedule.py | **Move behind ClinicConfig** | Hours copied by hand from the corpus ("Assumption", lines 1-11). French holidays only (34-43). Day-first date parsing (91). |
| Calendar | dentai/tools/calendar.py | **Move behind CalendarProvider**; keep SQLite for dev | Sample bookings, single clinic, PII without retention, 4-digit refs. |
| LLM router + providers | dentai/llm/router.py, providers.py | Keep; formalise a provider interface | The fallback chain, circuit breaker, local-only lock and cost accounting are good. Prices are hard-coded with a date switch (config.py:86-91). |
| Exact + semantic caches | dentai/llm/cache.py, semantic_cache.py | Keep; move storage behind an interface | SQLite/Chroma files in `logs/` and `vectorstore/`. Need a tenant key in the scope. |
| RAG index/retriever | dentai/rag/* | Keep; adapt | The English-only embedding model (README "Before production") needs a multilingual model for EU languages. SOURCE_TITLES hard-coded (retriever.py:17-21). |
| Cost/latency logs | dentai/llm/costs.py | Keep as internal telemetry; move to a real log/metrics pipeline | JSONL with no rotation. |
| API | api/main.py | Adapt | Add auth, tenant, idempotency key, persistent SessionStore. |
| Knowledge Base API | api/knowledge.py | Keep; replace the loopback gate with staff auth/RBAC | `Corpus = Literal["receptionist"]` (line 19) anticipates multiple corpora. |
| KB Embeddings tab / compare endpoint | web/src/components/knowledge/Embeddings.jsx, knowledge.py:155-178 | **Gate as an internal/dev tool** | A PCA map of vectors is diagnostics, not a clinic-staff feature (INFERRED). |
| Developer inspector | web/src/components/inspector/* | Keep, internal only (already gated) | See section 6. |
| Summary agent | dentai/agents/summary_agent.py | Keep; add persistence and a staff inbox | Today it exists only on demand per session. |
| scripts/ | check_key.py, conversation_test.py, local_mode_bench.py | Keep as dev tools | Not shipped. |
| eval/ | eval/* | Keep and expand | See section 7. |
| Sample data | data/corpus/*.md, data/templates/* | Replace per tenant | Marked "Sample data: every clinic fact below is invented" (data/corpus/01_clinic_info.md:3). |

### Inferences
- Nothing large needs deleting. The main structural work is extracting clinic, locale and storage seams.

### Gaps
- I did not review every helper in booking_agent.py (539 lines) or facts.py (308 lines) line by line.

---

## 6. Demo/debug elements in the customer-facing UI and API

### Takeaway
Developer diagnostics (trace, model calls, model names, cost, retrieval distances, the inspector) are correctly gated
behind DENTAI_DEV_TOOLS at the API, and the UI follows the server flag. Several prototype elements are still visible to
patients: the prototype dial dialog, the "sample data" composer note, staff tools in the patient sidebar, the EN/FR
toggle, and the always-public `/health` fields.

### Cited Findings
- API gating (VERIFIED, test-backed): debug keys appear in `/chat` and `/summary` only with DEV_TOOLS (api/main.py:
  107-109, 124-127). `distance`/`bm25` in sources appear only with DEV_TOOLS (api/main.py:84-88). Model names in
  `/health` appear only with DEV_TOOLS (api/main.py:79-80). Test: tests/test_performance.py:553-563.
- `/health` always returns `mode`, `mock`, `dev_tools`, `local_ready` and the greeting (api/main.py:77-78). This
  reveals the deployment mode publicly (INFERRED: minor information leak).
- The non-dev `/chat` reply still includes `agent`, `agents`, `intent`, `triage_level`, `request_id` and full source
  chunk `text` (api/main.py:103-106; orchestrator.py:267-269). These are internal routing details exposed to patients'
  browsers (INFERRED).
- UI gating (VERIFIED in code): the inspector and its toggle render only if `state.devTools` (App.jsx:39-40, 73, 80, 89).
  The sidebar shows model name, provider and session cost only when devTools is on (Sidebar.jsx:76-84).
- Patient-visible prototype elements (VERIFIED text):
  - The call/SMS buttons open "This is a prototype. In the live service, this button would call {n}"
    (web/src/lib/i18n.js:85-86; Dialogs.jsx:7-15).
  - The composer note says "This version uses sample clinic data: please don't enter real health information"
    (i18n.js:42).
  - The privacy dialog mentions the needed GDPR/HDS reviews (i18n.js:91).
  - The **Staff** section (Staff summary, Knowledge Base) is in the same sidebar as patient conversations, with no role
    check (Sidebar.jsx ~44-57; Rail in Sidebar.jsx:10-18). The KB UI copy is English-only and hard-coded (for example
    KnowledgeBase.jsx:88, 93).
  - The conversation list in the sidebar looks like a multi-conversation, ChatGPT-style client. It is in-browser state
    only (store.js has no localStorage; conversations are lost on reload, INFERRED from grep).
  - Agent descriptions for the inspector live in the patient bundle (web/src/api/clinic.js:29-51). They are harmless
    but ship to every patient. `web/src/api/models.js` only serves the inspector and dev sidebar.
- The KB is lazy-loaded (App.jsx:10), but its bundle is still reachable via `#knowledge` by anyone. The API blocks
  non-loopback clients (knowledge.py:33-46), so a remote patient would see errors, not data (INFERRED).

### Inferences
- For production: split the patient widget (embeddable, chat only) from the staff console (auth, summary inbox, KB),
  and from internal ops (inspector, embeddings, costs). Keep DEV_TOOLS off in production, and strip
  `agent/agents/intent/request_id` from patient responses or move them to a header for support.

### Gaps
- No visual run-through, so I could not check how prominent each element is.

---

## 7. Production gaps

### Takeaway
It is a single-clinic, single-process, unauthenticated local app with English and French only. It has good offline
tests but no CI config, no deployment artefacts, no structured observability, and an eval harness whose only
labelled set is a development set.

### Cited Findings
- **Auth: none.** The README states "The API and the staff pages (summary, Knowledge Base) have no login"
  (README.md "Before production"). The only control is the KB loopback check (api/knowledge.py:33-46). `/summary/{id}`
  is open to anyone with a session id (api/main.py:113-116).
- **Multi-tenancy: none.** One clinic is hard-coded in:
  - web/src/api/clinic.js:6-21: name, address, phone, hours, French holiday list
  - dentai/agents/schedule.py:9-11, 34-43
  - triage_agent.py:51-64, 139-148: phone numbers
  - guardrails.py:17
  - i18n.py:140-143
  - orchestrator.py:38-39: GREETING "DentAi Dental Clinic"
  - retriever.py:17-21
  - facts.py: corpus-phrase regexes
  - data/corpus/*.md (7 files)
  - config.py:11-17: single CORPUS_DIR and COLLECTION_NAME

  The hours exist in three copies (corpus, schedule.py, clinic.js), and the README admits this.
- **Sessions in memory.** api/main.py:40-60; README "Sessions live in the API process's memory… only one process can
  run". Sessions are also process-global in-memory state (the `_UNAVAILABLE` breaker, router.py:20; the Ollama single
  slot, providers.py:92-97).
- **Idempotency: none on bookings** (section 3).
- **i18n: English and French only.** Backend detection uses `i18n.detect` with FRENCH_CUES/ENGLISH_CUES
  (dentai/i18n.py:12-34), and replies are `{en, fr}` dicts (i18n.py:36-152). Web UI strings are EN/FR
  (web/src/lib/i18n.js, 453 lines). Embeddings are English-only and French relies on query rewriting (README). The
  semantic cache is English-only (orchestrator.py:201). The triage regexes are EN/FR.
- **Config.** Environment variables through python-dotenv (dentai/config.py). There is no per-tenant config, no secret
  manager, and module-level constants such as the Ollama timeouts and MAX_TOKENS (config.py:45-61). Pricing is
  hard-coded (config.py:86-91).
- **Deployment.** There is no Dockerfile, CI workflow, IaC or process manager in the tracked files (`git ls-files`,
  VERIFIED). The run path is `uvicorn api.main:app --reload` + `npm run dev` (README). requirements.txt has unpinned
  minimums (`chromadb>=1.0` etc.). Production serving of web/dist is not described.
- **Observability.** JSONL files plus `print()` to stdout (router.py:216, 225; semantic_cache.py:95). There are no
  metrics, tracing export, alerting, or audit log of bookings and KB edits. KB save errors are logged via `logging`
  (knowledge.py:145).
- **Eval harness.** `eval/testset.jsonl` has 58 labelled messages and is explicitly a development set ("scores on it are
  optimistic"). `retrieval_hard.jsonl` has 30 queries. `heldout.jsonl` is "Not written yet" (eval/README.md:5-7).
  run_eval.py reports Wilson 95% CIs and requires 0% fallbacks (eval/README.md:28-33).
- **Test coverage counts (VERIFIED).** 426 tests pass, offline, in 6.43 s. Test functions per file
  (`grep -c "def test_"`), with parametrisation expanding the totals:
  - test_pipeline 62
  - test_performance 43
  - test_audit 29
  - test_safety 19
  - test_slots 12
  - test_promises 8
  - test_symptoms_first 7
  - test_knowledge 5
  - test_booking_context 3

  That is 188 functions in total. conftest forces mock mode and blocks the network (CONTRIBUTING.md). There are no web
  tests and no coverage-percentage tool configured. Commit #22 mentioned a README count of 448 tests, which was
  removed later. The difference is likely from the removed Clinic-plan tests (INFERRED).
- **Compliance.** The README lists GDPR and HDS (French health-data hosting) reviews as needed (README.md "Before
  production"). There is nothing on UK GDPR/DSPT or CQC (INFERRED gap for a UK launch).

### Inferences
- The minimum production foundation is: staff auth + RBAC; a tenant id threaded through config, corpus, index, cache
  scope, calendar and logs; a persistent session store; booking idempotency keys; container + CI; structured logs and
  metrics; a retention policy; a held-out eval set per locale.

### Gaps
- I did not run `npm run build` or check frontend dependency vulnerabilities.

---

## 8. Reusable across industries vs dental-specific

### Takeaway
Roughly half of the code is a generic "safe AI receptionist" engine: the orchestrator skeleton, guardrails, LLM router
with fallbacks and caches, hybrid RAG with an Evaluator, the extract→validate→tool booking pattern, the KB editor,
summaries, cost logging and the test harness. The dental-specific parts are the triage rules and wording, the treatment
vocabulary, the facts regexes, the corpus, and France-specific emergency, insurance and holiday knowledge.

### Cited Findings
- **Generic.**
  - dentai/llm/* (routing, fallback, circuit breaker, caches, costs)
  - dentai/rag/index.py, retriever.py, ingest.py, embedding.py, query_rewrite.py
  - dentai/agents/evaluator_agent.py (fact and number grounding check; its regexes for €, %, times, French addresses and
    phones at evaluator_agent.py:23-28 are locale-specific)
  - chat_agent.py, summary_agent.py (template-driven)
  - api/knowledge.py, the KB web UI
  - guardrails injection screen
  - the session/API layer
- **Dental- or France-specific.**
  - triage_agent.py (all of it)
  - router_agent.py symptom vocabulary (MOUTH, TOOTHACHE, TOOTH_CAME_OUT, SOCKET_BLEEDING, router_agent.py:25-47, 78-95)
  - booking_agent.py TREATMENTS/TREATMENT_WORDS (lines 30-41)
  - rag/facts.py price, coverage and implant patterns (facts.py:156-235)
  - schedule.py French holidays
  - i18n TREATMENT_FR (i18n.py:145)
  - data/corpus (prices, Assurance Maladie, mutuelle)
  - data/templates/triage_script.md
  - guardrails MEDICAL regex (medication names)

### Inferences
- A "vertical pack" abstraction would make the engine reusable: triage rules, wording, symptom vocabulary, service
  list, fact patterns, templates and eval sets per vertical and locale. The fingerprint-and-approve workflow is itself
  a reusable governance feature for regulated verticals.

### Gaps
- None beyond those listed above.
