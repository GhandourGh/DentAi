# 12 · Implementation tasks

Generated from the workstream task files after lead consolidation (`_work/lead-overrides.json`). Do not edit by hand: change the source task file or the overrides and regenerate.

**406 tasks.** A1 core showcase: 169 · A2 complete showcase: 165 · B commercial pilot: 72. Complexity: S ≤ 0.5 day, M ≤ 1.5 days, L ≤ 3 days. Every task also inherits the standard Definition of Done in [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md) and [18-ACCEPTANCE-CRITERIA.md](18-ACCEPTANCE-CRITERIA.md).

Tasks marked ★ are on a critical path ([13-DEPENDENCY-GRAPH.md](13-DEPENDENCY-GRAPH.md)).

## Index

- [Phase 0 — Audit and architecture decisions](#phase-0) — 9 tasks
- [Phase 1 — Core foundation](#phase-1) — 91 tasks
- [Phase 2 — Business operations](#phase-2) — 96 tasks
- [Phase 3 — AI receptionist](#phase-3) — 48 tasks
- [Phase 4 — Configuration and onboarding](#phase-4) — 52 tasks
- [Phase 5 — Voice and communication](#phase-5) — 28 tasks
- [Phase 6 — Platform operations](#phase-6) — 56 tasks
- [Phase 7 — Quality and commercial readiness](#phase-7) — 26 tasks

<a id="phase-0"></a>

## Phase 0 — Audit and architecture decisions

### AUD-001 · Commit the uncommitted Lunex baseline on a branch and tag it ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P0 | A1 | 0 | S | — | `AUD-002`, `AUD-005` |

**Objective.** Make all uncommitted Lunex work and its edits recoverable in git before any other agent writes code.

**Implementation.** Commit on a new branch (branch name not fixed by the doc). Include the untracked Lunex backend (api/lunex*.py, tests/test_lunex*.py), the Lunex frontend (web/src/components/Lunex*.jsx, Landing.jsx, landing.css, HeroEqualizer.jsx, LegacyDentAi.jsx), web/public/* assets, the status docs (PLAN.md, PROGRESS.md, PRODUCT_STATUS.md, TEST_REPORT.md, DEMO_GUIDE.md), reports/, research_notes/ and plans/. Do not commit .env, .claude/settings.local.json or gitignored runtime data (logs/, vectorstore/, caches). Run the test baseline (455 passed) before committing. Create the tag lunex-baseline-2026-12 on that commit.

**Existing files.** `api/main.py`, `web/src/App.jsx`, `web/src/index.css`, `web/index.html`, `web/vite.config.js`, `README.md`, `.env.example`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Never commit .env or logs/lunex.sqlite3. The doc flags that one bad git clean or git checkout . would lose the whole product.

**Tests.**
- Run the full pytest suite before committing; expect 455 passed, 0 failed.
- Run cd web && npm run build before committing; expect success.

**Acceptance criteria.**
- [ ] git status shows no untracked Lunex source (api/lunex*.py, tests/test_lunex*.py, web/src/components/Lunex*.jsx)
- [ ] Tag lunex-baseline-2026-12 exists and points at the commit that contains the Lunex sources
- [ ] No .env or logs/ file is in the commit

**Definition of done.** Branch committed, tag lunex-baseline-2026-12 created, Lunex sources tracked, no secrets or runtime data staged.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-002 · Baseline check script and recorded baseline numbers ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P0 | A1 | 0 | S | `AUD-001` | `AUD-003`, `AUD-023`, `QA-001`, `QA-026` |

**Objective.** Provide one repeatable command that runs the Lunex tests, the legacy tests and the web build, and prints counts.

**Implementation.** scripts/check.sh runs the Lunex tests, the legacy tests (until AUD-008 removes them) and the web build, and prints the counts per suite. Record the baseline in docs/baseline.md. Baseline values from the audit: pytest 455 passed in 9.59 s (Lunex 29 across test_lunex.py 20, test_lunex_server.py 6, test_lunex_backup.py 2, test_lunex_mail.py 1; legacy 426); vite build passed in 412 ms with 3,250 modules.

**Existing files.** `pytest.ini`, `tests/conftest.py`, `web/package.json`  
**New files.** `scripts/check.sh`, `docs/baseline.md`  
**Endpoints.** —  
**Database.** —  
**Security.** The script must not read or print .env values.

**Tests.**
- Run scripts/check.sh twice on the same tree and confirm identical counts.

**Acceptance criteria.**
- [ ] scripts/check.sh exits 0 on the baseline tree
- [ ] The script prints a count per suite and the build result
- [ ] docs/baseline.md records 455 passed and the build time from the audit

**Definition of done.** scripts/check.sh runs and passes; docs/baseline.md holds the recorded numbers.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-003 · Separate Lunex and legacy test suites with markers ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P0 | A1 | 0 | S | `AUD-002` | `AUD-004`, `AUD-014` |

**Objective.** Let the Lunex suite and the legacy suite run on their own.

**Implementation.** Add pytest markers in pytest.ini (add markers, per doc) and tag each test file. Lunex: 29 tests in 4 files. Legacy: 426 tests in 9 files. conftest.py forces DENTAI_MOCK=1 and blocks socket connects for all tests; keep that guard for both suites. Report Lunex-only counts separately from this task onwards.

**Existing files.** `pytest.ini`, `tests/conftest.py`, `tests/test_lunex.py`, `tests/test_lunex_server.py`, `tests/test_lunex_backup.py`, `tests/test_lunex_mail.py`, `tests/test_audit.py`, `tests/test_safety.py`, `tests/test_performance.py`, `tests/test_pipeline.py`, `tests/test_symptoms_first.py`, `tests/test_slots.py`, `tests/test_promises.py`, `tests/test_knowledge.py`, `tests/test_booking_context.py`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** The conftest network guard must still apply to both suites so no test reaches Ollama or the network.

**Tests.**
- pytest -m lunex: 29 passed
- pytest -m legacy: 426 passed
- pytest with no marker: 455 passed

**Acceptance criteria.**
- [ ] Each marker runs alone with the counts above
- [ ] Running both markers together gives 455 passed, 0 failed, 0 skipped
- [ ] tests/conftest.py still blocks network connections

**Definition of done.** Both marker runs pass with the stated counts and check.sh reports them separately.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-004 · Give Lunex its own settings module (drop dentai.config import) ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P0 | A1 | 0 | S | `AUD-003` | `AUD-006`, `AI-001`, `AUD-015` |

**Objective.** Remove the only import from Lunex into the legacy package.

**Implementation.** api/lunex.py:27 imports dentai.config for LOGS_DIR and OLLAMA_URL. Importing it runs load_dotenv, creates logs/ and reads legacy Gemini settings. Create a Lunex-only settings module that reads only LUNEX_* and the Ollama settings Lunex needs. The doc does not fix the file path; §5 later places settings at lunex/core/settings.py, created in AUD-015. Test seams lunex.DB and lunex.MODEL must keep working.

**Existing files.** `api/lunex.py`, `api/lunex_server.py`, `api/lunex_backup.py`, `dentai/config.py`, `.env.example`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Lunex settings must not load Gemini or other legacy keys and must not call load_dotenv as a side effect of import.

**Tests.**
- grep -rn 'dentai' api/lunex*.py returns nothing
- Full Lunex suite (29 tests) passes
- Importing the Lunex modules does not create logs/

**Acceptance criteria.**
- [ ] No Lunex module imports dentai
- [ ] Importing Lunex modules does not run load_dotenv or create logs/
- [ ] All 29 Lunex tests pass unchanged

**Definition of done.** Lunex imports nothing from dentai; Lunex suite green.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-006 · Make lunex_server the development server; retire api/main.py from the Lunex path (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P0 | A1 | 0 | M | `AUD-004` | `FE-001`, `SEC-001`, `AUD-007`, `AUD-008` |

**Objective.** Have one server entry point for Lunex in development, with no legacy routes mounted.

**Implementation.** Point .claude/launch.json and the dev workflow at api/lunex_server.py. Stop mounting the Lunex router inside api/main.py. Keep the /api/lunex/... URL surface byte-identical. Keep /healthz and /readyz. The retention job currently runs only in the lunex_server lifespan (S17), so it will run in dev after this change. Legacy routes /chat, /summary, /session and /health leave the dev path (S2). [A1 SLICE] Make lunex_server the dev server. [Deferred] None.

**Existing files.** `api/main.py`, `api/lunex_server.py`, `.claude/launch.json`, `web/vite.config.js`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Removes unauthenticated legacy routes from the dev process (S2; /health exposes model config). Origin check and security headers come from lunex_server.

**Tests.**
- AUD-014 route inventory test passes unchanged
- tests/test_lunex_server.py passes (6 tests)
- Starting the dev server and requesting /healthz and /readyz succeeds

**Acceptance criteria.**
- [ ] .claude/launch.json starts lunex_server, not api.main
- [ ] Legacy routes /chat, /summary, /session and /health are not served by the dev server
- [ ] /api/lunex/... URLs are unchanged
- [ ] For A1 the criterion is limited to: Make lunex_server the dev server.

**Definition of done.** Dev server is lunex_server; api/main.py no longer mounts Lunex; route inventory unchanged.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-005 · Tag and archive the legacy DentAi product

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A1 | 0 | S | `AUD-001` | `AUD-007`, `AUD-008` |

**Objective.** Keep the dental product recoverable under a tag before removal.

**Implementation.** Create tag dentai-final on the last dental-only state (commit 2b087cf, per §1.1: the last commit is the dental product). Default is tag-and-remove, but the user must confirm this (notes D1). Do not delete any file in this task.

**Existing files.** `README.md`, `docs/decisions/emergency-replies.md`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- git tag --list dentai-final returns the tag

**Acceptance criteria.**
- [ ] Tag dentai-final exists and points at 2b087cf
- [ ] No source file is deleted by this task

**Definition of done.** Tag dentai-final created; user has confirmed D1 before AUD-007 and AUD-008 run.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-014 · Route inventory characterisation test

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A1 | 0 | S | `AUD-003` | `AUD-015` |

**Objective.** Freeze the Lunex URL surface so the module split cannot change it silently.

**Implementation.** Write a test that lists every route handler in api/lunex.py (46 handlers per §1.1) with method and path, and fails when a route is added, removed or renamed without an update to the inventory. The file name is proposed here. The inventory is run unchanged after each split task (AUD-015 to AUD-020). Route paths are not enumerated in the doc, so the test derives them from the app.

**Existing files.** `api/lunex.py`, `api/lunex_server.py`, `tests/test_lunex.py`, `tests/test_lunex_server.py`  
**New files.** `tests/test_lunex_routes.py`  
**Endpoints.** —  
**Database.** —  
**Security.** The test must also record whether each route requires a session, so auth changes show up in the diff.

**Tests.**
- The inventory test passes on the baseline tree
- The inventory test fails when a route is deleted in a scratch copy

**Acceptance criteria.**
- [ ] The inventory lists 46 route handlers from api/lunex.py
- [ ] The test fails on any added, removed or renamed route
- [ ] The test is not edited by AUD-015 to AUD-020

**Definition of done.** Inventory test in place, passing on baseline, and documented as the split guard.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-023 · Tech-debt register in docs/ linked to owners

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P2 | A2 | 0 | S | `AUD-002` | — |

**Objective.** Give every known issue a single owner so nothing is lost between workstreams.

**Implementation.** Write the register from §1.8 items S1 to S22 and the §1.4 items (dead files, stale docs, unpinned deps). For each: file and line, severity for A and B, and owner (AUD, BE, SEC, AI, FE, UX, QA or INT) as the audit assigns it. Link each to a task ID where one exists.

**Existing files.** `api/lunex.py`, `api/lunex_server.py`, `api/lunex_mail.py`, `requirements.txt`  
**New files.** `docs/tech-debt.md`  
**Endpoints.** —  
**Database.** —  
**Security.** The register records security issues S2 to S5 and S8 for SEC; no exploit detail beyond the audit text.

**Tests.**
- Every ID S1 to S22 appears in docs/tech-debt.md with an owner

**Acceptance criteria.**
- [ ] All 22 items S1 to S22 appear with severity and owner
- [ ] Each item links to an AUD task or another workstream when one exists

**Definition of done.** docs/tech-debt.md complete for S1 to S22 with owners.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### VOX-001 · Voice decision-gate kit (20 FR scenarios, scoring, measurement)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 0 | M | — | `VOX-018` |

**Objective.** Build the kit that runs the one-week voice decision gate: 20 French call scenarios run against each candidate voice platform, with latency measurement and scoring, to choose the production vendor.

**Implementation.** Candidates: Retell (recommended), Vapi (fallback), ElevenLabs Agents (third candidate, section 9). Gate fails if p95 > 2 s for both vendors; mitigations listed in section 9. Latency budget p50 <= 1.2 s, p95 <= 2.0 s (section 5.10). Gate also tests FR-only vs FR+EN agent settings (5.9) and ElevenLabs Flash vs platform voice (5.9). Calendar time is one week (section 11). Sequencing note in section 12: run once AI compiled prompt and tools exist.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Run the 20 FR scenarios against each candidate vendor and compute p50 and p95 turn latency per vendor
- Score French pronunciation of phone numbers, addresses and prices (section 5.9 rules)

**Acceptance criteria.**
- [ ] Decision gate report exists with p50 and p95 per vendor over 20 FR calls and a signed-off choice (section 10, milestone B item 1)

**Definition of done.** Gate report with p50/p95 per vendor and a signed-off vendor choice is written.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


<a id="phase-1"></a>

## Phase 1 — Core foundation

### AI-001 · receptionist/ package skeleton, settings, no dentai imports (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 1 | S | `AUD-004` | `BE-015`, `WF-014`, `AI-002`, `AI-003`, `AI-014`, `ONB-005` |

**Objective.** Create the target package layout and settings so all AI code lands in one place and Lunex no longer reads dentai.config.

**Implementation.** Create the package per plan 06 section 5.2. Settings module (pydantic-settings or plain env reads) with LUNEX_LLM_PROVIDER, LUNEX_LLM_BASE_URL, LUNEX_LLM_CHAT_MODEL (default qwen2.5:7b), LUNEX_LLM_EXTRACT_MODEL, LUNEX_LLM_CONCURRENCY, timeouts, LUNEX_SLOT_HMAC_KEY. Move nothing yet that AUD-019 has not moved; wire imports so lunex.py chat and lead-draft call into receptionist.settings. Add an import-boundary test: receptionist must not import dentai. [A1 SLICE] Package skeleton and settings only. [Deferred] None.

**Existing files.** `api/lunex.py`, `api/lunex_server.py`  
**New files.** `receptionist/__init__.py`, `receptionist/settings.py`, `receptionist/llm/__init__.py`, `receptionist/tools/__init__.py`, `receptionist/evals/__init__.py`, `tests/receptionist/__init__.py`  
**Endpoints.** —  
**Database.** —  
**Security.** No secrets logged; HMAC key read from the SEC secrets module, with a dev fallback only when LUNEX_ENV=local.

**Tests.**
- test_no_dentai_import (AST scan of receptionist/)
- test_settings_defaults_and_overrides

**Acceptance criteria.**
- [ ] grep -rn 'dentai' receptionist/ returns nothing
- [ ] Existing 29 Lunex tests still pass
- [ ] Default chat model setting is qwen2.5:7b
- [ ] For A1 the criterion is limited to: Package skeleton and settings only.

**Definition of done.** Package exists, boundary test green, existing tests green.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AUD-015 · Create lunex package with core (settings, db, clock, ids, security, rate limit) ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P0 | A1 | 1 | M | `AUD-004`, `AUD-014` | `BE-001`, `BE-003`, `VOX-002`, `AUD-016`, `AUD-017`, `AUD-018`, `AUD-019` |

**Objective.** Create the shared core package that all later module moves depend on.

**Implementation.** Create the lunex/ package at the repo root with core/ (settings.py, db.py, clock.py, ids.py, security.py, ratelimit.py, errors.py). Move the shared helpers out of api/lunex.py: DB connection and schema migration (api/lunex.py:153-172), IDs (secrets.token_urlsafe(24)), clock, scrypt and digest helpers, rate_limit() (:216-235). Keep api/lunex.py as a compatibility shim until AUD-020. Test seams move to core: DB and now move to lunex.core.settings and lunex.core.clock. Every call site reads them by attribute (clock.now()), never via from-import, so monkeypatches keep working. Freeze api/lunex.py for feature work until this task is merged.

**Existing files.** `api/lunex.py`, `api/lunex_server.py`, `tests/test_lunex.py`  
**New files.** `lunex/__init__.py`, `lunex/core/settings.py`, `lunex/core/db.py`, `lunex/core/clock.py`, `lunex/core/ids.py`, `lunex/core/security.py`, `lunex/core/ratelimit.py`, `lunex/core/errors.py`  
**Endpoints.** —  
**Database.** No schema change. Migration code moves unchanged.  
**Security.** Session digest, scrypt parameters (n=16384, r=8, p=1), rate-limit scope hashing and the BEGIN IMMEDIATE behaviour must be identical after the move. Proxy-header trust is not changed here (SEC).

**Tests.**
- Full Lunex suite (29 tests) passes unchanged
- AUD-014 route inventory test passes unchanged
- Each core module is at most 400 lines

**Acceptance criteria.**
- [ ] lunex/core/ contains settings, db, clock, ids, security, ratelimit and errors modules
- [ ] Every core module is at most 400 lines
- [ ] All 29 Lunex tests pass and the route inventory is unchanged

**Definition of done.** lunex/core package in place; shim keeps api/lunex.py imports working; suite green.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### BE-001 · Migration framework, baseline stamp, snapshot-before-migrate (A1 slice) ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | M | `AUD-015` | `BE-002`, `BE-005`, `BE-006`, `ONB-002`, `INT-002`, `AI-004`, `VOX-004`, `WF-025` |

**Objective.** Replace PRAGMA user_version + executescript with a numbered, checksummed, transactional migration runner so every later schema change is a file.

**Implementation.** Runner: discover NNNN_name.sql|.py, table schema_migrations(version,name,checksum,applied_at,duration_ms,app_version), apply unapplied in ascending order each in one BEGIN IMMEDIATE, header 'requires' check, checksum mismatch on an applied file = startup error. 0010_baseline creates the exact v10 schema on an empty DB and is only stamped when PRAGMA user_version=10 and schema_migrations is absent. Before applying pending migrations on a non-empty DB take an online backup to backups/pre-<version>-<ts>.sqlite3 (env LUNEX_MIGRATE_NO_SNAPSHOT=1 disables, tests only). Helper rebuild_table(conn,name,new_ddl,copy_sql) implements the SQLite 12-step rebuild with defer_foreign_keys and a final foreign_key_check. CLI: python -m lunex.migrate status|up|check (check compares live schema with schema_snapshot.sql). Number ranges per owner: BE 0010-0099, ONB 0100-0199, WF 0200-0299, VOX 0300-0399, SEC 0400-0499, INT 0500-0599, cleanup 0900+. Remove the per-process _schema_lock and the SCHEMA/INTAKE_SCHEMA strings (kept inside 0010). [A1 SLICE] Migration runner, baseline stamp and snapshot-before-migrate. [Deferred] Migration lint extras.

**Existing files.** `api/lunex.py`, `api/lunex_backup.py`  
**New files.** `lunex/core/migrate.py`, `lunex/migrations/0010_baseline.py`, `lunex/migrations/__init__.py`, `lunex/migrations/schema_snapshot.sql`, `lunex/__main__migrate.py (python -m lunex.migrate)`, `tests/test_migrate.py`  
**Endpoints.** —  
**Database.** New table schema_migrations. 0010 reproduces v10 exactly.  
**Security.** Never run migrations implicitly in request handlers: app startup calls up() once under a file lock; snapshot file permissions 0600; no secrets in migration logs.

**Tests.**
- Empty DB reaches v10 schema identical to old SCHEMA (compare sqlite_master)
- Existing v10 fixture is stamped, not re-run
- Checksum change on applied file fails startup
- Failing migration rolls back and leaves version unchanged
- Two processes start at once: one applies, one waits, both succeed
- Snapshot created before pending migration and not created when nothing is pending
- rebuild_table preserves rows and passes foreign_key_check

**Acceptance criteria.**
- [ ] python -m lunex.migrate up on a copy of logs/lunex.sqlite3 prints 'stamped 0010' and creates schema_migrations
- [ ] python -m lunex.migrate check exits 0 on head and 1 on drift
- [ ] All 29 Lunex tests pass unchanged
- [ ] For A1 the criterion is limited to: Migration runner, baseline stamp and snapshot-before-migrate.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-002 · DB layer: WAL pragmas, Tx, Scoped repository base, layering lint

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | M | `BE-001` | `BE-004`, `BE-023`, `BE-025`, `SEC-003` |

**Objective.** One way to open connections and run transactions; turn on WAL; make tenant scoping structural.

**Implementation.** connect(): PRAGMA journal_mode=WAL, synchronous=NORMAL, busy_timeout=5000, foreign_keys=ON, wal_autocheckpoint=1000, row_factory=Row. Tx context manager: Tx(write=False|True); write=True issues BEGIN IMMEDIATE; supports after_commit(callback) hooks and nested savepoints; rollback on exception; rejects use after close. Scoped(tx, workspace_id) base class for repositories: helper methods that append 'workspace_id = ?' and refuse queries without it. dialect.py hosts the only SQLite-specific helpers (json get, insert-or-ignore, now). Layering lint test: routes.py may not import repo modules or sqlite3; service modules may not import fastapi or requests; any module calling requests/httpx must not be called inside a Tx(write=True) (checked by a runtime guard in tests: Tx(write=True) sets a thread-local flag and provider adapters assert it is unset). Keep db() as a deprecated shim so AUD-split modules and tests keep working until BE-035.

**Existing files.** `api/lunex.py (db(), workspace_account)`, `tests/conftest.py`  
**New files.** `lunex/core/db.py`, `lunex/core/repo.py`, `lunex/core/dialect.py`, `tests/test_db_layer.py`, `tests/test_layering.py`  
**Endpoints.** —  
**Database.** WAL enabled on first connect (persisted in file). No schema change.  
**Security.** Foreign keys always on; Scoped repos make a missing workspace_id a programming error at call time.

**Tests.**
- Journal mode is wal after first connect and survives reopen
- Write Tx blocks a second writer and the second succeeds after commit (threaded test)
- after_commit hooks run only on commit
- Scoped repo raises when called without workspace id
- Layering lint fails on a fixture that violates each rule

**Acceptance criteria.**
- [ ] PRAGMA journal_mode returns 'wal' on a fresh DB
- [ ] lunex_backup snapshot still passes its two tests under WAL

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-003 · Core primitives: prefixed ULIDs, clock, phone and email normalisation (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | S | `AUD-015` | `BE-004`, `BE-011`, `QA-002` |

**Objective.** Shared building blocks used by every domain.

**Implementation.** new_id(prefix) -> '<prefix>_<26-char ULID>' (own 30-line implementation, monotonic within a millisecond). clock.now() returns int epoch seconds and is the only time source (call as clock.now(), never from-import) with a freeze()/advance() test helper. normalize_phone(raw, default_region)->E.164|None using python-phonenumbers (pinned via AUD-009): accepts '06 12 34 56 78', '+33 6 12 34 56 78', '0033612345678', '+33 (0)6...' and FR 09 numbers; returns None for empty, 'anonymous', 'withheld', 'unknown', and invalid numbers; classify masked values with a separate is_withheld(raw). normalize_email: strip, NFKC, lower-case local and domain, reject whitespace. Keep legacy normalize_contact as a wrapper for the unchanged routes until BE-035. token_hash unchanged. [A1 SLICE] Prefixed ids, clock and phone/email normalisation. [Deferred] None.

**Existing files.** `api/lunex.py (new_id, now, normalize_contact, token_hash)`, `requirements.txt`  
**New files.** `lunex/core/ids.py`, `lunex/core/clock.py`, `lunex/core/normalize.py`, `tests/test_normalize.py`, `tests/test_ids.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Normalisation never logs raw values; no PII in exceptions.

**Tests.**
- Table-driven FR formats map to one E.164
- Withheld/invalid inputs return None without raising
- Email case and Unicode forms collapse
- ULIDs sort by creation time and are unique over 100k generated
- Frozen clock affects every module that calls clock.now()

**Acceptance criteria.**
- [ ] phonenumbers added to requirements with a pin
- [ ] Existing normalize_contact tests (lead uniqueness) still pass
- [ ] For A1 the criterion is limited to: Prefixed ids, clock and phone/email normalisation.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-004 · API conventions: error envelope FR/EN, cursor pagination, Idempotency-Key, /api/v1 skeleton

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | M | `BE-002`, `BE-003` | `BE-007`, `FE-002`, `QA-004`, `QA-023`, `BE-036` |

**Objective.** Implement the cross-cutting HTTP conventions once.

**Implementation.** AppError(code,status,details) + handler producing {error:{code,message,details,request_id}} with FR default and EN by Accept-Language; request_id middleware (header X-Request-ID echoed). Legacy routes keep the FastAPI {detail} shape: the handler is applied only under /api/v1. Pagination helper: opaque base64 cursor over (sort_value,id), validates limit 1-100, returns {data,next_cursor}. Idempotency dependency: stores (scope,key,request_hash,status,response) in idempotency_keys (table created in migration 0017, BE-023 creates it; until then helper in-memory behind interface) and replays; mismatch 422; in-flight 409. Unknown request fields rejected by a shared pydantic base model (extra='forbid'). router_v1 mounts all v1 routers under /api/v1 and /api/v1/w/{ws}.

**Existing files.** `api/lunex_server.py`, `api/lunex.py`  
**New files.** `lunex/core/errors.py`, `lunex/core/pagination.py`, `lunex/core/idempotency.py`, `lunex/router_v1.py`, `lunex/core/messages_fr.py`, `lunex/core/messages_en.py`, `tests/test_conventions.py`  
**Endpoints.** —  
**Database.** idempotency_keys table (0017).  
**Security.** Error messages never include SQL, paths or stack traces; 500 handler returns code internal + request_id only.

**Tests.**
- FR/EN message selection
- Validation error lists fields
- Cursor round-trip and tamper rejection
- Idempotent replay returns identical body with Idempotent-Replay header
- Different body with same key returns 422
- Concurrent duplicate returns 409 request_in_progress

**Acceptance criteria.**
- [ ] A /api/v1/_ping route exercises all conventions in a test
- [ ] Legacy error shape unchanged on /api/lunex

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-005 · Test harness: v10 fixture DB, factories, migration test pattern ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | M | `BE-001` | `BE-006`, `QA-001`, `QA-003`, `QA-023` |

**Objective.** Give every migration and service test a fast, realistic starting state.

**Implementation.** v10_fixture builds a schema-v10 SQLite file (two workspaces, owners with/without team_roles, sessions, invites, leads incl. email and phone contacts, customer_requests, conversations with/without public_chats, messages, appointments with and without booking_management, reply timings) so each migration test starts from it. factories: make_workspace, make_user, make_membership, make_contact, make_lead, make_appointment, make_interaction using the real services where they exist. Pattern doc in the module docstring: arrange v10 fixture, run migrate up to N-1, insert edge rows, run N, assert. Add helper to copy the real logs/lunex.sqlite3 (when present) for a smoke migration, skipped in CI.

**Existing files.** `tests/conftest.py`, `tests/test_lunex.py`  
**New files.** `lunex/testing/factories.py`, `lunex/testing/v10_fixture.py`, `tests/fixtures/v10_sample.sql`, `tests/test_migrations_fixture.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Fixtures use fictional data and fake password hashes only.

**Tests.**
- Fixture loads in under 100 ms
- Factories produce rows satisfying all constraints at head
- Smoke test skipped cleanly when no local DB

**Acceptance criteria.**
- [ ] BE-006 can write its migration test using only the harness

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-006 · Migration 0011: workspaces, users, memberships, invitations, sessions (data migration + SQL rewrite) ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | L | `BE-001`, `BE-005` | `BE-007`, `BE-011`, `PRD-001`, `SEC-006`, `ONB-003`, `SEC-008`, `WF-010`, `PRD-013`, `WF-009`, `ONB-018`, `BE-032`, `BE-204` |

**Objective.** Move to the target identity model without logging anyone out.

**Implementation.** Follow draft-17 'Migration path 0011' exactly: rename businesses->workspaces and add slug/industry/country/timezone/locale/hours_json/closures_json/status/created/updated; rebuild owners->users (email unique, grandfather email_verified_at); memberships from owners.business + team_roles (absent row => owner; >1 implicit owner => keep earliest, demote rest to admin and stash for audit); invitations from team_invites; rebuild sessions copying digests (token->token_digest, add id, workspace_id, last_seen, absolute_expires, user_agent); password_resets account->user_id + created; RENAME COLUMN business->workspace_id on leads, appointments, intake_links, customer_requests, conversations, transcript_retention and recreate indexes; add UNIQUE(workspace_id,id) parents. Same change rewrites every SQL string in the AUD-split modules (mechanical) and keeps the legacy routes' JSON shapes (role names, field names) unchanged. Profile JSON stays in workspaces.profile. Lunex_backup restore revocation now deletes from sessions by digest table name.

**Existing files.** `api/lunex.py`, `api/lunex_backup.py`, `tests/test_lunex.py`, `web/src/components/LunexTeam.jsx (labels only)`  
**New files.** `lunex/migrations/0011_identity.py`, `tests/test_migration_0011.py`  
**Endpoints.** —  
**Database.** See draft-17 (workspaces, users, memberships, invitations, sessions).  
**Security.** Session digests copied verbatim; no plaintext tokens ever stored; partial unique index guarantees one active owner; migration logs ids only.

**Tests.**
- v10 fixture upgrades; row counts equal for every migrated table
- Existing session cookie still authenticates after migration
- Implicit owner without team_roles becomes role owner
- Duplicate implicit owners handled
- Slug collision produces unique slugs
- Disabled team member stays disabled
- foreign_key_check returns no rows
- All 29 Lunex tests green after SQL rewrite

**Acceptance criteria.**
- [ ] A copy of the real local DB migrates and the workspace UI loads with the previously issued cookie
- [ ] No SQL in the package still mentions owners, team_roles or business columns (grep test)

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-007 · RBAC: capability catalogue, Ctx dependency, /w/{ws} resolution, GET /me ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | M | `BE-006`, `BE-004`, `PRD-001` | `BE-008`, `FE-004`, `PRD-002`, `PRD-004`, `QA-003`, `QA-004`, `QA-005`, `SEC-004`, `BE-009`, `BE-026`, `BE-016`, `BE-012`, `BE-024` |

**Objective.** Single enforcement point for who may do what, read from PRD's matrix.

**Implementation.** capabilities.py: dict capability_key -> set(roles) generated from PRD-001 (home.view ... ops.support_access) plus helper caps_for(role). deps.ctx(ws) resolves cookie -> sessions(token_digest,not revoked,not expired) -> users(not disabled) -> memberships(slug match, not disabled) in ONE query and returns Ctx(user_id, workspace_id, slug, role, caps, session_id, request_id); sliding idle expiry update at most once per minute. require('lead.edit') dependency factory raises 403 forbidden for members lacking the cap, 404 for non-members, 401 when unauthenticated, 423 when workspace suspended (reads allowed for owner only). PublicCtx for link-resolved routes and SystemCtx(workspace_id, actor) for workers. GET /api/v1/me returns user, memberships with per-workspace capability lists (FE never hard-codes roles). Role is read per request (preserved).

**Existing files.** `api/lunex.py (workspace_account, MANAGERS, OWNER_ONLY)`  
**New files.** `lunex/core/capabilities.py`, `lunex/deps.py`, `lunex/auth/routes.py (me)`, `tests/test_rbac.py`  
**Endpoints.** `GET /me`, `GET /w/{ws}`  
**Database.** —  
**Security.** Never trust workspace id from body/query; cross-tenant -> 404 not 403; suspended workspaces blocked server-side; timing-safe lookup by digest.

**Tests.**
- Matrix test: every capability x role x workspace membership
- Non-member of slug gets 404
- Disabled member loses access immediately
- Role change effective on next request
- Suspended workspace returns 423

**Acceptance criteria.**
- [ ] Table-driven test over the capability catalogue passes
- [ ] GET /me lists capabilities that match the PRD matrix file

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-008 · Auth v1: signup, login, logout, sessions list/revoke, profile (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | S | `BE-007` | `FE-004`, `FE-013`, `BE-010`, `FE-029`, `BE-203`, `ONB-019`, `BE-013` |

**Objective.** Expose the preserved auth mechanism through /api/v1 and add session management.

**Implementation.** Move scrypt hash/verify, dummy-hash timing defence and re-check inside BEGIN IMMEDIATE as-is into passwords.py/sessions.py. Signup creates workspace (slug, status onboarding), user, owner membership, default notification_rules and retention_policies rows (hooks, filled by BE-027/031), session; emits workspace.created, audit row. Login returns memberships and default workspace. Sessions: id, user_agent, ip_hash, last_seen, idle 7 days sliding, absolute 30 days (REC, SEC may adjust). POST /me/password revokes other sessions. Duplicate email on signup: neutral 202 when verification enabled, otherwise legacy 409 behind LUNEX_REVEAL_DUPLICATE_EMAIL (default 1 in A, 0 in B). LUNEX_PUBLIC_REGISTRATION flag preserved. [A1 SLICE] Login, logout and profile. [Deferred] Signup and session list (follow with BE-010).

**Existing files.** `api/lunex.py (register, login, logout, issue_session, profile)`, `web/src/components/LunexWorkspace.jsx`  
**New files.** `lunex/auth/passwords.py`, `lunex/auth/sessions.py`, `lunex/auth/service.py`, `lunex/auth/routes.py`, `tests/test_auth_v1.py`  
**Endpoints.** `POST /api/v1/auth/signup`, `POST /api/v1/auth/login`, `POST /api/v1/auth/logout`, `GET /api/v1/auth/capabilities`, `PATCH /api/v1/me`, `POST /api/v1/me/password`, `GET /api/v1/me/sessions`, `DELETE /api/v1/me/sessions/{id}`  
**Database.** Uses sessions columns from 0011.  
**Security.** scrypt n=16384 r=8 p=1 unchanged; constant-time compare; rate limit login/signup; cookie flags from settings; session ids are not the token.

**Tests.**
- Port the existing login/register/concurrent-reset tests to v1
- Unknown email costs the same hashing time
- Revoking another session logs it out
- Password change revokes other sessions only
- Signup creates exactly one owner membership and one workspace atomically

**Acceptance criteria.**
- [ ] Legacy and v1 login both work against the same sessions table
- [ ] All ported tests pass
- [ ] For A1 the criterion is limited to: Login, logout and profile.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-011 · Migration 0012: contacts, identifiers and resolve_or_create (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | M | `BE-006`, `BE-003` | `BE-014`, `BE-017`, `BE-022`, `BE-012`, `QA-007`, `WF-015` |

**Objective.** Create the contact table and the dedupe service all channels use.

**Implementation.** Implement draft-17 contacts and contact_identifiers (unique (workspace_id,kind,value), composite FK). Service API: resolve_or_create(tx,ctx,phone=,email=,name=,source=,name_source=) following 05 section 5.4 (phone beats email; conflicting identifiers => use phone contact and emit contact.merge_suggested; IntegrityError retry makes concurrent first contacts one row; staff-entered name never overwritten). Also get, update (with version), add_identifier, find_by_identifier, touch_last_interaction. Migration backfill from leads.contact and customer_requests.contact with workspace country for digits, unparseable text into legacy_contact_raw+name. Emits contact.created/updated. [A1 SLICE] Contacts, identifiers and resolve_or_create. [Deferred] Merge and bulk import.

**Existing files.** `api/lunex.py (leads, normalize_contact)`  
**New files.** `lunex/migrations/0012_contacts.py`, `lunex/contacts/repo.py`, `lunex/contacts/service.py`, `tests/test_contacts_service.py`, `tests/test_migration_0012.py`  
**Endpoints.** —  
**Database.** contacts, contact_identifiers.  
**Security.** Identifiers unique per workspace only; values are PII: excluded from events/logs; composite FKs prevent cross-tenant links.

**Tests.**
- Same number in 4 formats -> one contact
- Email case variants -> one contact
- Phone and email on two different contacts -> phone wins, merge_suggested emitted
- 20 threads create contact for one number -> one row
- Staff name not overwritten by AI
- Migration maps legacy leads (email and digits) correctly and keeps unparseable text

**Acceptance criteria.**
- [ ] Migration runs on the v10 fixture; contact counts equal distinct normalised identifiers
- [ ] resolve_or_create is the only creator of contacts in the package (grep test)
- [ ] For A1 the criterion is limited to: Contacts, identifiers and resolve_or_create.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-014 · Migration 0013: interactions, transcript segments and ingest service

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | L | `BE-011` | `BE-017`, `BE-029`, `BE-015`, `BE-016`, `BE-022`, `FE-018`, `AI-004`, `AI-017`, `AI-022`, `VOX-004`, `ONB-024` |

**Objective.** Create the unified interaction store and the single idempotent entry point all channels use.

**Implementation.** Tables per draft-17 (interactions, transcript_segments, demo_conversations, demo_messages). ingest(tx,ctx,IngestPayload) natural key (workspace_id,provider,provider_call_id): create or merge segments by seq, resolve contact via resolve_or_create, set state by the blueprint rule (needs_action when outcome in lead_captured-without-appointment, callback_requested, transfer_failed, unanswered_question, failed, or channel form), emit interaction.created/updated, update contacts.last_interaction_at. append_segment(tx,interaction_id,speaker,text) for streaming chat. Records metrics_json (replaces public_reply_timings) and reply_lock_until (replaces conversations.busy). This task creates tables and services; backfill and chat/intake switch are BE-015.

**Existing files.** `api/lunex.py (conversations, messages, customer_requests, public_chats)`  
**New files.** `lunex/migrations/0013_interactions.py`, `lunex/interactions/repo.py`, `lunex/interactions/service.py`, `lunex/interactions/ingest.py`, `tests/test_interactions_service.py`  
**Endpoints.** —  
**Database.** interactions, transcript_segments, demo_*.  
**Security.** Segments carry workspace_id for retention; recording_ref is a reference only; transcripts are PII: events carry ids only.

**Tests.**
- Re-ingest same provider_call_id twice -> one row, segments merged by seq
- State rule table-driven
- Test interactions flagged and hidden by default queries
- Concurrent ingest of same call -> one interaction
- Cascade delete removes segments

**Acceptance criteria.**
- [ ] VOX simulator can post a call through ingest and it appears with segments

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-017 · Migration 0014: leads and appointments evolution (A1 slice) ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | M | `BE-011`, `BE-014`, `PRD-003` | `BE-018`, `BE-019`, `SEC-014`, `SEC-015` |

**Objective.** Link leads and appointments to contacts and prepare the engine columns without touching engine behaviour.

**Implementation.** Per draft-17 0014. Leads: contact_id from 0012, stage mapping (New->new, Qualified->new+qualification_status qualified, Contacted->contacted, Booked->visit_planned, Converted->won, Lost->lost, unknown->new), WF columns (service_key, qualification_status, missing_keys_json, score, band, priority, priority_source, quote_cents, quote_valid_until, won_reason, lost_note, closed_at, version), notes -> notes rows (table created here if 0016 not applied: split DDL), drop lead_contact unique, create partial unique (workspace_id,contact_id,COALESCE(service_key,'')) WHERE stage NOT IN won,lost; collision keeps newest and appends the other's text. Appointments: contact_id, lead_id, interaction_id, type_key, blocks_from/blocks_until (=starts/ends), capacity_group 'default', max_concurrent 1, assignee_user_id, location, notes, cancel_reason, cancelled_by, cancelled_at, reschedule_count, created_by, version, updated; statuses unchanged (confirmed/cancelled) plus CHECK allowing requested, completed, no_show; booking_management gains expires, workspace_id, last_used_at, revoked_at. Replace appointment_lookup with the new index. Legacy status strings (New...) are still returned by legacy routes via mapper until BE-035. [A1 SLICE] Leads and appointments schema evolution needed by the engine. [Deferred] Backfill of legacy rows.

**Existing files.** `api/lunex.py (leads 590-790, appointments 978-1025)`  
**New files.** `lunex/migrations/0014_leads_appointments.py`, `tests/test_migration_0014.py`  
**Endpoints.** —  
**Database.** leads and appointments columns, partial unique index, composite FKs.  
**Security.** Composite FKs on contact_id/lead_id; manage-link expiry set so no old key is valid forever.

**Tests.**
- Stage map table-driven
- Colliding open leads merged without data loss
- Existing appointment overlap tests pass unchanged
- blocks_* equal starts/ends after migration
- booking_management.expires = ends + 86400
- foreign_key_check clean

**Acceptance criteria.**
- [ ] Legacy lead and appointment routes keep their JSON shapes and pass the existing tests
- [ ] For A1 the criterion is limited to: Leads and appointments schema evolution needed by the engine.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-023 · Event outbox: table, emit, dispatcher, consumer registry (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | S | `BE-002`, `BE-025` | `WF-014`, `BE-024`, `BE-027`, `INT-001`, `INT-003`, `INT-021` |

**Objective.** Atomic domain events with independent consumers.

**Implementation.** events and idempotency_keys tables (jobs/worker_heartbeats created by BE-025 in the same migration file group). emit(tx,type,entity,data,actor,workspace_id) inserts with global seq inside the caller's tx; data validated against a small allowlist (ids and field names, no PII; test rejects keys like email/phone/name). Registry: @on_event(pattern,consumer=name) at import. Dispatcher job (every 1 s, wake-on-commit in inline mode) selects undispatched events in seq order, inserts one jobs row per matching consumer with dedupe_key event:<id>:<consumer>, sets dispatched_at, in one tx. Handlers must be idempotent and order-tolerant; test shuffles delivery. Prune dispatched events after 90 days. Event catalogue from draft-16 section 12 lives in events_catalogue.py and is the source for notification_rules validation. [A1 SLICE] Event table, emit and in-process dispatcher. [Deferred] Consumer registry for integrations.

**Existing files.** —  
**New files.** `lunex/migrations/0017_events_jobs.py`, `lunex/core/events.py`, `lunex/worker/dispatcher.py`, `tests/test_outbox.py`  
**Endpoints.** —  
**Database.** events, idempotency_keys.  
**Security.** No PII in payloads; consumer names are code constants; failed handler never blocks other consumers.

**Tests.**
- Rollback after emit leaves no event
- Two consumers each get one job per event
- Re-running dispatcher does not duplicate jobs
- Shuffled order does not break sample handlers
- PII-key guard rejects a payload with email

**Acceptance criteria.**
- [ ] emit() used by contacts, leads, appointments, tasks services
- [ ] For A1 the criterion is limited to: Event table, emit and in-process dispatcher.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-025 · Job runner, scheduler, worker process, heartbeat (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | M | `BE-002` | `BE-023`, `WF-023`, `BE-027`, `BE-201`, `SEC-013`, `WF-022`, `AI-022`, `QA-009`, `VOX-006`, `ONB-013`, `BE-032`, `BE-033`, `BE-034`, `INT-018` |

**Objective.** Reliable background work for a solo developer, no Redis or Celery.

**Implementation.** jobs and worker_heartbeats tables (0017). enqueue(tx,kind,payload,workspace_id=,run_after=,dedupe_key=,pool=,priority=) transactional; cancel_by_key(tx,prefix); claim in BEGIN IMMEDIATE with locked_until=now+60; heartbeat extends lock; backoff 5 s,20 s,80 s,5 min,20 min,1 h, max 6 attempts then failed (dead letter); reaper requeues expired locks. Handler registry @job('kind', pool='default'|'llm', timeout=). Pools: default 4 threads, llm 1 thread. Handlers run with no open write transaction and open short transactions for results. Scheduler: code-declared periodic jobs enqueued with dedupe_key kind:bucket (retention.purge hourly, backup.snapshot 15 min, jobs.reap 1 min, events.prune daily, idempotency.prune hourly). Modes LUNEX_WORKER=inline|external|off; inline starts a daemon thread in the API lifespan, external is python -m lunex.worker, off for tests with run_pending(). /readyz uses heartbeat age < 30 s. Replace the hourly retention loop in lunex_server with the scheduled job. [A1 SLICE] Job queue, worker loop and retry. [Deferred] Scheduler cron table and heartbeat dashboard (BE-201).

**Existing files.** `api/lunex_server.py (lifespan retention task 68-85)`  
**New files.** `lunex/worker/__main__.py`, `lunex/worker/runner.py`, `lunex/worker/scheduler.py`, `lunex/core/jobs.py`, `lunex/worker/handlers/__init__.py`, `tests/test_jobs.py`  
**Endpoints.** —  
**Database.** jobs, worker_heartbeats (0017).  
**Security.** Job payloads contain ids not PII; handler exceptions truncated to 500 chars in last_error with no secrets; ops can retry/cancel only through audited endpoints.

**Tests.**
- Duplicate dedupe_key enqueues once
- Worker killed mid-job: another claims after lock expiry
- Six failures -> failed
- Backoff schedule honoured with frozen clock
- Two workers never run the same job
- Inline mode runs a job within 2 s of commit
- Retention loop test replaced by job test

**Acceptance criteria.**
- [ ] python -m lunex.worker runs and shows heartbeat in /readyz
- [ ] API alone with LUNEX_WORKER=inline processes jobs
- [ ] For A1 the criterion is limited to: Job queue, worker loop and retry.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-029 · Migration 0015: receptionist_versions DDL and interaction links

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 1 | S | `BE-014` | `ONB-002` |

**Objective.** Give ONB the table and constraints so config versioning is one migration timeline.

**Implementation.** Create receptionist_versions with ONB's columns (draft-17), partial unique indexes (one draft, one published per workspace), unique (workspace_id,number), trigger rejecting UPDATE of config_json/config_hash on published rows, FKs from interactions.receptionist_version_id. No repository or endpoints (ONB-002). The v1 backfill from profile is ONB-003 as migration 0100.

**Existing files.** —  
**New files.** `lunex/migrations/0015_receptionist_versions.py`, `tests/test_migration_0015.py`  
**Endpoints.** —  
**Database.** receptionist_versions + trigger.  
**Security.** Published rows immutable at DB level.

**Tests.**
- Second draft rejected
- Second published rejected
- Published row edit rejected
- Number unique per workspace

**Acceptance criteria.**
- [ ] ONB-002 can build on the table without schema edits

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### FE-001 · Router, layouts, legacy redirects, 404 and Vite proxy ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 1 | M | `AUD-006`, `PRD-002` | `FE-004`, `FE-006`, `FE-010`, `UX-005`, `FE-011`, `QA-011`, `ONB-026`, `ONB-019`, `ONB-021`, `ONB-022`, `QA-018` |

**Objective.** Replace the pathname if-chain with React Router data routes, nested layouts and a manifest-driven route table.

**Implementation.** Install react-router. Create app/router.tsx building routes from routes.manifest.ts (path, capability, nav, surface, lazy import). Layouts: RootLayout, AuthLayout, WorkspaceLayout (placeholder shell), PublicLayout. Legacy redirects (/workspace, /join-team, /forgot-password, /reset-password, /manage-booking with fragment kept, /request/:slug, /receptionist/:slug) in redirects.ts. Unknown path renders NotFound, never LegacyDentAi. Update vite.config.js: proxy /api to the Lunex server without stripping the prefix (coordinate with AUD-006), frame-ancestors none except /c/<link>. Add dev-only /__ui route placeholder for UX-027.

**Existing files.** `web/src/App.jsx`, `web/src/main.jsx`, `web/vite.config.js`, `web/package.json`  
**New files.** `web/src/app/router.tsx`, `web/src/app/routes.manifest.ts`, `web/src/app/redirects.ts`, `web/src/app/layouts/RootLayout.jsx`, `web/src/app/layouts/AuthLayout.jsx`, `web/src/app/layouts/PublicLayout.jsx`, `web/src/app/pages-state/NotFound.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Router test: each legacy path redirects to its target and keeps the URL fragment
- Unknown path renders NotFound
- Route chunks are lazy (no page in entry)

**Acceptance criteria.**
- [ ] GET /random-path renders NotFound with a link home
- [ ] /manage-booking#abc redirects to /m#abc
- [ ] Production build contains no import of LegacyDentAi from the router
- [ ] Dev proxy forwards /api/v1/healthz to the Lunex server

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-002 · Typed API client with envelope, CSRF, idempotency, If-Match and pagination

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 1 | M | `BE-004`, `SEC-002` | `FE-003`, `FE-009`, `FE-012`, `AI-019` |

**Objective.** One fetch wrapper for /api/v1 used by all pages, replacing lunexRequest.

**Implementation.** api/client.ts: wsApi(slug) prefixes /api/v1/w/{slug}; credentials include; X-CSRF-Token from the double-submit cookie on unsafe methods (single function, mechanism pending SEC); Accept-Language from i18n; Idempotency-Key option; ifMatch(version) option; AbortSignal passthrough; 15 s timeout (60 s exports); ApiError(status, code, message, details, requestId) from {error:{...}}; network and non-JSON 5xx mapped to codes network and server; postStream() for NDJSON. scripts/gen-api-types.mjs runs openapi-typescript against /api/v1/openapi.json into api/schema.d.ts; CI step fails on drift. Add tsconfig.json (allowJs, noEmit) and typescript, openapi-typescript dev deps.

**Existing files.** `web/src/components/LunexChat.jsx (lunexRequest)`  
**New files.** `web/src/api/client.ts`, `web/src/api/errors.ts`, `web/src/api/idempotency.ts`, `web/src/api/pagination.ts`, `web/src/api/schema.d.ts`, `web/scripts/gen-api-types.mjs`, `web/tsconfig.json`  
**Endpoints.** `GET /api/v1/openapi.json`  
**Database.** —  
**Security.** CSRF header on every unsafe request; never read the httpOnly session cookie; request ids shown but no tokens logged; no localStorage of tokens.

**Tests.**
- Unit: error envelope parsing, network error, 204, 409 details
- Unit: CSRF and Idempotency-Key headers present on POST only
- Unit: abort cancels request
- Contract: generated types compile

**Acceptance criteria.**
- [ ] A 422 with details.fields yields ApiError.details.fields
- [ ] POST without CSRF cookie fails fast with a clear dev error
- [ ] Same Idempotency-Key is reused on automatic retry of one user action
- [ ] tsc --noEmit passes on web/src/api

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-003 · Query layer: client, key factory, mutation helper, optimistic and undo pattern

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 1 | M | `FE-002` | `FE-004`, `FE-008`, `FE-016`, `FE-007` |

**Objective.** Server-state cache with workspace-scoped keys and one pattern for optimistic updates.

**Implementation.** Install @tanstack/react-query. QueryProvider with defaults (staleTime 30 s, retry 2 on network/5xx only, no retry on 4xx). api/keys.ts key factory starting with workspace slug. useApiMutation helper: Idempotency-Key per intent, If-Match from cached version, 409 version_conflict handling (refetch plus toast), 403 handling (invalidate /me), optimistic snapshot/rollback/invalidate on settled, Undo toast helper (5 s). useInfiniteList helper for {data,next_cursor}. Cache cleared on logout and workspace switch. Devtools only in dev.

**Existing files.** `web/package.json`  
**New files.** `web/src/app/providers/QueryProvider.tsx`, `web/src/api/keys.ts`, `web/src/api/useApiMutation.ts`, `web/src/api/useInfiniteList.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Unit: key factory always prefixes workspace slug
- Unit: optimistic rollback restores snapshot on 409
- Unit: workspace switch clears cache

**Acceptance criteria.**
- [ ] Switching workspace never renders data from the previous workspace
- [ ] Failed optimistic mutation restores the previous list state
- [ ] Query defaults documented in code comment and used by all pages

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-004 · Session, /me, capabilities, guards and workspace loader

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 1 | M | `FE-001`, `FE-003`, `BE-007`, `BE-008` | `FE-005`, `FE-013`, `FE-007` |

**Objective.** Authenticated app entry: who am I, which workspace, what may I do.

**Implementation.** SessionProvider with GET /me; useSession, useWorkspace, useCan(cap), useCanAny. RequireSession (redirect /login?next=), RequireCapability (Forbidden state for settings sub-pages, NotFound elsewhere), RequireWorkspaceStatus (onboarding redirect to /onboarding/<step>, suspended notice). Slug not in memberships renders NotFound (404 not 403). 401 anywhere triggers one /me recheck then a session-expired dialog that preserves form state and returns to the same URL. Role names never appear in code.

**Existing files.** —  
**New files.** `web/src/app/providers/SessionProvider.tsx`, `web/src/app/guards/RequireSession.tsx`, `web/src/app/guards/RequireCapability.tsx`, `web/src/app/guards/RequireWorkspaceStatus.tsx`, `web/src/app/pages-state/Forbidden.jsx`, `web/src/app/pages-state/SessionExpiredDialog.jsx`, `web/src/api/me.ts`  
**Endpoints.** `GET /api/v1/me`, `GET /api/v1/w/{ws}`  
**Database.** —  
**Security.** Client guards are convenience only; server enforces. Cross-tenant slug returns NotFound, no existence leak. next= redirect restricted to same-origin paths.

**Tests.**
- Guards: signed out redirect with next
- Guards: non-member slug is NotFound
- useCan reflects selected membership
- Open-redirect attempt in next= is ignored

**Acceptance criteria.**
- [ ] Staff capability set hides owner-only routes and shows Forbidden on direct URL
- [ ] After login the user lands on the original URL
- [ ] next=https://evil.example is ignored

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-005 · Workspace shell wiring: nav from manifest, banners, user menu, workspace switcher

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 1 | M | `FE-004`, `UX-016`, `UX-015`, `PRD-004` | `FE-015`, `FE-014`, `FE-029`, `FE-103`, `FE-028` |

**Objective.** WorkspaceLayout renders UX Sidebar/MobileTabBar from capabilities and hosts banners, SSE and drawers.

**Implementation.** useNavItems() filters the manifest by useCan and supplies {key,label,icon,href,count,visible}. Inbox count from the API (needs-action count). Receptionist status pill, DemoBanner and paused banner from workspace state. UserMenu: profile, FR/EN, theme, help, sign out (POST /auth/logout then cache clear). Workspace switcher only when memberships > 1. Mobile Plus sheet content per UX 5.2. Skip link and landmarks. Staff default Inbox view = mine.

**UI behaviour.** Desktop sidebar 232 px collapsible, tablet icons, mobile tab bar (Accueil, Inbox, Prospects, Agenda, Plus). Staff never see Réceptionniste or Paramètres items.

**Existing files.** —  
**New files.** `web/src/app/layouts/WorkspaceLayout.jsx`, `web/src/app/nav/useNavItems.ts`, `web/src/app/layouts/UserMenu.jsx`  
**Endpoints.** `POST /api/v1/auth/logout`, `PATCH /api/v1/me`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Nav items per capability set (owner, admin, staff)
- Mobile Plus content for staff
- Logout clears cache and redirects

**Acceptance criteria.**
- [ ] Staff nav shows Accueil, Inbox, Prospects, Agenda, Contacts only
- [ ] Switcher hidden for single membership
- [ ] No Tasks nav item exists anywhere

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-006 · i18n infrastructure FR/EN with lazy catalogs and parity check ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 1 | M | `FE-001`, `UX-005` | `PRD-003`, `FE-031`, `FE-032` |

**Objective.** French-first i18n provider, catalogs per feature, formatting integration, CI parity check.

**Implementation.** lib/i18n: I18nProvider, useT(), Trans helper with named slots, plural via Intl.PluralRules, interpolation. Locale resolution: /me.locale, localStorage lunex.locale, navigator, fr. Switching updates html lang and PATCH /me. Catalogs in locales/{fr,en}/*.json loaded lazily with route chunks. Vocab catalog hook for PRD-003 terms and template relabelling. scripts/i18n-check.mjs: key parity, unused keys, placeholder parity; pseudo-locale xx for +30 percent text expansion in dev. Wire UX-005 formatters to locale and workspace timezone.

**Existing files.** `web/src/lib/i18n.js (legacy, do not reuse)`  
**New files.** `web/src/lib/i18n/index.ts`, `web/src/lib/i18n/Trans.jsx`, `web/src/locales/fr/common.json`, `web/src/locales/en/common.json`, `web/src/locales/fr/nav.json`, `web/src/locales/en/nav.json`, `web/src/locales/fr/errors.json`, `web/src/locales/en/errors.json`, `web/scripts/i18n-check.mjs`  
**Endpoints.** `PATCH /api/v1/me`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Plural FR and EN
- Missing key fails i18n:check
- Locale switch updates html lang

**Acceptance criteria.**
- [ ] Switching language re-renders shell text without reload
- [ ] npm run i18n:check fails when a key exists in one locale only
- [ ] Default is fr for a new browser

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-010 · URL state hook and URL-synced drawers and panels

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 1 | S | `FE-001`, `UX-011` | `FE-016`, `FE-017`, `FE-020`, `FE-025`, `FE-023` |

**Objective.** Drawers and filters are addressable.

**Implementation.** useUrlState({item,lead,appt,panel,view,...}) typed get/set; drawers push one history entry, filters replace; Esc and Back close with focus returned to the origin row (UX-028 helper); cold-load of ?item= works. Per-page filter persistence in sessionStorage when no query string.

**Existing files.** —  
**New files.** `web/src/lib/hooks/useUrlState.ts`, `web/src/ui-glue/RouteDrawer.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Opening a drawer pushes history and Back closes it
- Cold load with ?lead= opens the drawer
- Focus returns to the row

**Acceptance criteria.**
- [ ] Pasting a drawer URL in a new tab opens it
- [ ] Filters do not add history entries

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-013 · Account pages: login, forgot, reset, join (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 1 | S | `FE-009`, `FE-004`, `BE-008` | `FE-203` |

**Objective.** Port existing auth flows to the new API and design.

**Implementation.** AuthLayout pages /login, /forgot, /reset, /join using useAppForm and UX Field. login handles 401 invalid_credentials (same copy for unknown email), 423 disabled, 429; redirects to next or default workspace; /forgot always shows the neutral confirmation; /reset reads token from query or fragment per BE; /join accepts invitations (existing account asks for password). Signup belongs to ONB-019 (link only). Paste allowed in password fields, autocomplete attributes correct. [A1 SLICE] Login page only. [Deferred] Forgot, reset and join pages.

**Existing files.** `web/src/components/LunexWorkspace.jsx`, `web/src/components/LunexJoinTeam.jsx`, `web/src/components/LunexPasswordRecovery.jsx`  
**New files.** `web/src/features/auth/LoginPage.jsx`, `web/src/features/auth/ForgotPage.jsx`, `web/src/features/auth/ResetPage.jsx`, `web/src/features/auth/JoinPage.jsx`, `web/src/locales/fr/auth.json`, `web/src/locales/en/auth.json`  
**Endpoints.** `POST /api/v1/auth/login`, `POST /api/v1/auth/password-reset/request`, `POST /api/v1/auth/password-reset/complete`, `POST /api/v1/invitations/accept`, `GET /api/v1/auth/capabilities`  
**Database.** —  
**Security.** No account enumeration in copy; password never logged; token stripped from URL after read; autocomplete=current-password/new-password.

**Tests.**
- Login error mapping
- Forgot shows same message for any email
- Reset with expired token shows gone state
- Join with invalid token

**Acceptance criteria.**
- [ ] Wrong password and unknown email show identical text
- [ ] Recovery disabled capability hides the forgot link
- [ ] Axe clean on the four pages
- [ ] For A1 the criterion is limited to: Login page only.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### ONB-001 · Receptionist config JSON Schema 1.0 and pydantic models

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 1 | M | — | `ONB-002`, `ONB-003`, `ONB-004`, `BE-019`, `ONB-005`, `ONB-007`, `ONB-008`, `ONB-011` |

**Objective.** Define the versioned receptionist config (schema_version 1.0) as a JSON Schema and matching pydantic models.

**Implementation.** Implement the schema in section 5.10: top-level required keys schema_version, primary_language, identity, greeting, business, services, faq, qualification, booking, transfers; additionalProperties false throughout; $defs for id, localized_300, localized_240, keywords, source, weekly_hours, hhmm. Versioning: schema_version MAJOR.MINOR, MINOR additive with defaults. IDs use short opaque prefixes (svc_, faq_, q_, apt_, rule_, tr_). Cross-field rules are NOT in this task (see ONB-007).

**Existing files.** —  
**New files.** `api/receptionist/ (schema models)`, `config/receptionist-config.schema.json`  
**Endpoints.** —  
**Database.** —  
**Security.** additionalProperties false so no disclosure, model or prompt field can be injected through a payload (acceptance criterion 6).

**Tests.**
- Sample 1.0 config from section 5.10 validates
- Unknown keys at top level and nested levels are rejected
- Id values not matching the id pattern are rejected
- Localized greeting with no fr or en text is rejected

**Acceptance criteria.**
- [ ] Schema file is valid JSON Schema draft 2020-12
- [ ] Payload containing any unknown property is rejected by the schema
- [ ] Greeting texts validate as localized_300 with minLength 10 and maxLength 300

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-002 · receptionist_versions table and versions repository

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 1 | M | `BE-029`, `BE-001`, `ONB-001` | `ONB-003`, `ONB-006` |

**Objective.** Persist draft and published receptionist versions with the draft/publish invariants.

**Implementation.** Create receptionist_versions per section 5.12. Status is draft, published or archived. Lazy draft creation as a copy of published. Published rows are immutable. Repository exposes create draft, update draft with revision, publish (archive previous, set number = max+1) and read by number or id. Lead narrowing: the receptionist_versions DDL and trigger are owned by BE-029; this task owns the versions repository and invariants.

**Existing files.** `api/lunex.py`  
**New files.** `api/receptionist/ (versions repository)`  
**Endpoints.** —  
**Database.** Table receptionist_versions: id, workspace_id, number (NULL while draft), status, schema_version, config_json, config_hash, revision, base_version_id, restored_from_version_id, change_summary_json, last_tested_hash, last_tested_at, created_by, created, updated, published_by, published_at. Partial unique (workspace_id) WHERE status='draft'; partial unique (workspace_id) WHERE status='published'; unique (workspace_id, number); index (workspace_id, number DESC).  
**Security.** All queries scoped by workspace_id.

**Tests.**
- Second draft for the same workspace is rejected by the database
- Second published row for the same workspace is rejected
- Duplicate (workspace_id, number) is rejected
- Published row bytes are unchanged after a later draft edit

**Acceptance criteria.**
- [ ] At most one draft and one published row exist per workspace
- [ ] Publishing a version archives the previous published row and keeps its config_json unchanged

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### PRD-001 · Capability catalogue and role-to-capability matrix as one data file ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P0 | A1 | 1 | S | `BE-006` | `BE-007`, `PRD-002`, `PRD-004`, `QA-005`, `SEC-004`, `PRD-006`, `PRD-010`, `PRD-009` |

**Objective.** Provide one source of truth for roles and capabilities that the server enforces and the UI reads, so the permission matrix cannot drift between server and UI.

**Implementation.** Encode the permission matrix in section 5.4 (28 capability keys, rows 1 to 28) as one data file mapping each capability key to the roles owner, admin, staff, platform admin and caller. Cells are allowed, restricted (with the note from the matrix) or not allowed; cells marked (B) belong to Milestone B. Roles: owner (explicit membership, one active per workspace), admin (UI label Manager / Responsable, internal key admin), staff (UI label Team member / Equipe, internal key staff), platform admin (operator, separate account table, /ops only). Caller has no account. The server enforces the matrix; the UI hides what the server forbids. FE reads capabilities from GET /api/v1/me and never hard-codes role names. Current repo: role resolution is COALESCE(team_roles.role, 'owner') in api/lunex.py around L191-210, with constants MANAGERS = (owner, admin) and OWNER_ONLY = (owner,). These constants must be replaced by the catalogue. Existing behaviour that changes: admin can invite and remove staff, admin can export leads and contacts CSV, admin can delete interactions and transcripts (blueprint wins over repo, see notes).

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** `GET /api/v1/me`  
**Database.** Depends on BE memberships: explicit memberships.role = owner rows. Migration must create an explicit owner membership for every existing owners row that has no team_roles row (document section 9 mitigation).  
**Security.** Server-side enforcement on every endpoint; missing capability returns 403; a member of another workspace gets 404. Hidden buttons are not security. Operator (platform admin) capabilities are separate from tenant capabilities and never granted through a tenant membership.

**Tests.**
- Catalogue contains every capability key from section 5.4 rows 1 to 28 and no unknown key
- Every role/capability cell in the catalogue matches the section 5.4 matrix
- GET /api/v1/me returns user, memberships, current_workspace, role and capabilities for owner, admin, staff

**Acceptance criteria.**
- [ ] The catalogue file is the only place where role-to-capability mapping is defined in code
- [ ] GET /api/v1/me returns the object shape {user, memberships[], current_workspace, role, capabilities[]}
- [ ] The capabilities list for a staff member does not include team.manage_staff, data.export_csv, receptionist.view or settings.business

**Definition of done.** Catalogue file exists with all 28 keys; GET /api/v1/me exposes capabilities; no role-name checks remain in new code; tests in PRD-005 can read the catalogue as their spec.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### PRD-002 · Route and navigation manifest per surface and role, including legacy redirects ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P0 | A1 | 1 | S | `PRD-001`, `BE-007` | `FE-001`, `PRD-009`, `PRD-011` |

**Objective.** Define the complete route table and per-role navigation so the routed app and its guards are built from one manifest.

**Implementation.** Encode the route table in section 5.6 (marketing, account entry, onboarding, /w/:ws app routes, caller pages /b /m /c, /ops console, 404). Encode navigation from section 5.7 per role. Desktop at 1024 px and wider uses a left sidebar. Mobile below 768 px uses bottom tabs Home, Inbox, Leads, Calendar, More; More holds Contacts, Receptionist (owner and admin), Settings and the user menu. Tabs appear only inside a page, never as top-level navigation. Settings uses a left sub-nav. Breadcrumbs only on nested pages. Old URLs redirect permanently on the client for one milestone and keep the fragment key: /workspace, /join-team, /forgot-password, /reset-password, /manage-booking, /request/:slug, /receptionist/:slug. /w redirects to the last-used workspace or to a picker. Unknown paths render a 404 page; the LegacyDentAi catch-all is removed. Current repo: App.jsx routes on window.location.pathname with no router library; LunexWorkspace.jsx has one tab list with role gating at L138-142.

**UI behaviour.** Desktop 1024 px and wider: left sidebar. Mobile below 768 px: bottom tabs Home, Inbox, Leads, Calendar, More. Owner sidebar: Home, Inbox (badge), Leads, Calendar, Contacts, Receptionist, Settings. Admin sidebar: same as owner without Billing and admin management. Staff sidebar: Home, Inbox, Leads, Calendar, Contacts only; Profile and Notifications from the user menu. Tabs only inside a page. Breadcrumbs only on nested pages.

**Existing files.** `web/src/App.jsx`, `web/src/components/LunexWorkspace.jsx`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Routes are only a presentation of the matrix. Guards read capabilities from GET /api/v1/me; the server still enforces every endpoint. Caller pages /b and /c are public; /m is reachable only with the key in the URL fragment.

**Tests.**
- Every route in section 5.6 resolves, renders its page or a 404, and enforces the listed roles
- Each old URL listed above redirects and keeps the fragment
- Sidebar items for owner, admin and staff match section 5.7 at 1280 px and 375 px

**Acceptance criteria.**
- [ ] Every route in section 5.6 resolves and renders its page or a 404
- [ ] Old URLs redirect with the fragment preserved
- [ ] For owner, admin and staff the sidebar shows exactly the items in section 5.7 at 1280 px and 375 px
- [ ] Unknown paths show a 404 page and never render the legacy dental prototype

**Definition of done.** Routed app shell uses the manifest; redirects and 404 in place; navigation for three roles verified at two viewport widths; LegacyDentAi no longer reachable from the Lunex app.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### PRD-003 · Product vocabulary FR and EN: roles, stages, outcomes, statuses, reasons ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P0 | A1 | 1 | S | `FE-006` | `BE-017`, `PRD-009` |

**Objective.** Fix one bilingual vocabulary so every role, lead stage, appointment status and reason has the same name in the UI, the API and the docs.

**Implementation.** Lead stages use the blueprint set: new, contacted, visit_planned, quote_sent, won, lost, with qualified as a boolean. Mapping from the repo: New becomes new; Qualified becomes new with qualified=true; Contacted stays contacted; Booked becomes visit_planned; Converted becomes won; Lost stays lost (LunexWorkspace.jsx L9 holds the repo values). Appointment statuses use the blueprint set booked, done, no_show, cancelled; repo value confirmed maps to booked. Roles: admin is shown as Manager / Responsable, staff as Team member / Equipe. Overview metric Pending follow-ups is replaced by Follow-ups due (open due tasks plus untouched leads older than 2 hours). The app shell is English only today; French is the default in A and English must be complete. The document gives no French label for owner or platform admin and no French labels for the other stages, statuses and reasons: those must be written in this task.

**UI behaviour.** Every role name, stage, outcome, status and reason shows its FR and EN label from this vocabulary. FR is the default language.

**Existing files.** `web/src/components/LunexWorkspace.jsx`, `web/src/lib/i18n.js`  
**New files.** —  
**Endpoints.** —  
**Database.** Appointment status migration: confirmed becomes booked, cancelled stays cancelled. Lead status migration: Qualified becomes new with qualified=true, Booked becomes visit_planned, Converted becomes won. Migration owned by BE; this task supplies the mapping.  
**Security.** —

**Tests.**
- Every stage, status, role and reason key has an FR and an EN label
- Migration mapping covers every repo status value

**Acceptance criteria.**
- [ ] All role names, stages, outcomes and statuses have FR and EN labels
- [ ] Lead stage and appointment status values match the blueprint enums listed in the task details
- [ ] FR is the default UI language

**Definition of done.** Vocabulary file exists with FR and EN labels for every key; mapping table for the migration is delivered to BE; no key is missing a label.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### PRD-004 · Feature-status registry (connected, simulated, not connected) exposed through GET /me

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P0 | A1 | 1 | S | `PRD-001`, `BE-007` | `FE-005`, `FE-014`, `FE-101`, `PRD-009`, `PRD-007` |

**Objective.** Make every external channel, provider and feature declare its real status so the UI never shows a fake capability.

**Implementation.** One registry lists each feature or provider with one of three statuses: connected, simulated, not connected. The registry is returned by GET /api/v1/me. In Milestone A: phone is simulated (simulated inbound call), SMS and email are simulated (shown as would-send previews only), chat widget and request/booking page are connected. Receptionist status pill values: Active, Paused, Not live, Issue, plus Simulated in A. Showcase banner on the workspace in A: Showcase mode: phone, SMS and email are simulated. Per-feature badges use this registry. Landing page keeps the honest Planned integrations section (HubSpot, Slack, WhatsApp, Zapier) labelled as planned.

**UI behaviour.** Thin persistent banner on the workspace in Milestone A: Showcase mode: phone, SMS and email are simulated. Status pill in the header (Active, Paused, Not live, Issue, Simulated). Badges Simulated or Not connected on any feature that is not real. Staff see the pill read-only; owner and admin can pause or resume from the pill popover.

**Existing files.** `web/src/components/Landing.jsx`  
**New files.** —  
**Endpoints.** `GET /api/v1/me`  
**Database.** —  
**Security.** Registry contains status only, never credentials or provider keys.

**Tests.**
- Every external channel or provider shown in the UI has a registry entry
- Registry values returned by GET /api/v1/me match the registry file

**Acceptance criteria.**
- [ ] In Milestone A every external channel or provider in the UI shows its status from the registry
- [ ] No button in Milestone A performs a fake send; email and SMS show a would-send preview
- [ ] The showcase banner appears on every workspace page in Milestone A

**Definition of done.** Registry file exists; GET /api/v1/me returns it; banner and badges read from it; no UI element claims a status the registry does not state.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### QA-001 · Pytest foundation: Lunex-first layout, markers, offline guard, coverage config (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P0 | A1 | 1 | S | `AUD-002`, `BE-005` | `QA-003`, `QA-020`, `QA-002`, `QA-011`, `QA-012`, `QA-009`, `QA-024` |

**Objective.** One pytest setup for Lunex tests with markers and the existing offline guard.

**Implementation.** Keep the socket guard from tests/conftest.py but move legacy autouse fixtures (calendar, caches) out of the Lunex path so they stop running for Lunex tests. Markers: unit, api, e2e, slow, ollama, nightly, flaky, legacy. Default run excludes ollama and nightly. Add pytest-xdist, pytest-timeout (10 s default), pytest-randomly seed printed. Coverage via coverage.py with a ratchet file (no drop allowed on lunex/). [A1 SLICE] Pytest layout, markers and offline guard. [Deferred] Coverage ratchets.

**Existing files.** `tests/conftest.py`, `pytest.ini`  
**New files.** `tests/lunex/conftest.py`, `pytest.ini (edit)`, `tests/README.md`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Run suite twice with different random seeds: same result
- A test that opens a socket fails with the offline message
- Marker selection test via pytest --collect-only

**Acceptance criteria.**
- [ ] pytest -m 'not ollama and not nightly' runs offline and passes
- [ ] Per-test timeout of 10 s enforced
- [ ] Coverage ratchet file committed and failing when lunex/ coverage drops
- [ ] For A1 the criterion is limited to: Pytest layout, markers and offline guard.

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-003 · Test world fixture: workspaces, roles, contacts, calendars

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P0 | A1 | 1 | M | `BE-005`, `BE-007`, `QA-001` | `QA-004`, `QA-005`, `QA-006`, `QA-007`, `QA-011`, `QA-019`, `QA-025`, `QA-202` |

**Objective.** A single builder for the multi-tenant world used by isolation, permission and E2E suites.

**Implementation.** world() creates workspaces A (moving, fr), B (garage, fr), C (home services, en), users owner/admin/staff per workspace, one user with memberships in A and B, one platform operator, contacts, leads, appointments, interactions, tasks, knowledge items, a published receptionist version, an API key, a webhook endpoint, a manage link, an invitation. Returns typed handles (ids per entity per workspace). Reuses BE-005 factories; same builder feeds the Playwright global setup via a CLI (python -m tests.support.world --db path).

**Existing files.** —  
**New files.** `tests/support/world.py`, `tests/support/factories.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Builder is idempotent on a fresh DB
- Every tenant table has at least one row in each of A and B (schema introspection test)

**Acceptance criteria.**
- [ ] world() builds in under 1.5 s
- [ ] Introspection test fails when a new tenant table is not populated by the builder

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-004 · Tenant-isolation suite: every endpoint x foreign workspace

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P0 | A1 | 1 | L | `QA-003`, `SEC-004`, `BE-007`, `BE-004` | `PRD-009` |

**Objective.** Prove no endpoint returns, mutates or reveals the existence of another workspace's data.

**Implementation.** Route walker enumerates every route from the SEC-004 permission registry (fails if a route is missing from it). For every route with a path or body reference to an entity id, call with: (1) a valid session of workspace B using ids of workspace A, (2) a session of A using the wrong /w/{ws} prefix, (3) the platform operator without a support grant, (4) no session. Expect 404 (never 403) for foreign ids, 401 unauthenticated, identical body and similar timing class for foreign and nonexistent ids. List endpoints: assert zero foreign rows via marker strings seeded in A. Also cover SSE stream, search, export, ICS feed token, API key, manage link, webhook replay and public chat session ids. Static SQL guard from SEC-003 remains separate; this is the behavioural check.

**Existing files.** —  
**New files.** `tests/lunex/security/test_tenant_isolation.py`, `tests/support/route_walker.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Generated parametrised test count equals routes x cases and is printed
- Remove a workspace_id filter in a scratch branch: suite fails (mutation sanity check documented)
- Foreign and nonexistent ids give byte-identical error bodies

**Acceptance criteria.**
- [ ] Zero leaks across all registered routes
- [ ] A route absent from the registry fails CI
- [ ] 404 not 403 for foreign ids on every tenant route

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-005 · Permission-matrix suite generated from the PRD capability catalogue

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P0 | A1 | 1 | L | `PRD-001`, `BE-007`, `QA-003`, `SEC-004` | `PRD-009` |

**Objective.** Role x endpoint conformance generated from the single catalogue, closing PRD-005.

**Implementation.** Load the catalogue data file (PRD-001). For each route in the registry, read its required capability; for each role (owner, admin, staff, unauthenticated, operator) compute expected outcome: 2xx/validation-error-but-not-403 when the role holds the capability, 403 with error.code=forbidden otherwise. Owner-only actions (billing, delete workspace, transfer ownership, owner role changes) denied to admin. Staff scoping (PRD-006): staff sees mine+unassigned only, 404 on others' assigned items where the rule says so. Matrix is also written as docs/permission-matrix.md artefact to detect drift. Adding a capability without test expectation fails. Lead merge: absorbs PRD-005. QA owns the permission-matrix and cross-tenant test implementation; PRD-001 owns the capability catalogue content; SEC-004 owns only the route permission registry.

**Existing files.** —  
**New files.** `tests/lunex/security/test_permission_matrix.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Add a dummy capability to the catalogue: suite demands registry entries
- Role downgrade mid-session takes effect on next request

**Acceptance criteria.**
- [ ] Every endpoint returns 403 for every role lacking the capability (PRD-005)
- [ ] Every endpoint is reachable by every role holding it
- [ ] Suite runs on every PR

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-020 · PR CI pipeline: stages, caching, sharding, required checks (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P0 | A1 | 1 | S | `QA-001`, `FE-012` | `QA-023`, `QA-026`, `QA-024`, `QA-021`, `SEC-037` |

**Objective.** The per-PR gate: fast, offline, deterministic.

**Implementation.** Stages: lint (ruff, eslint), unit+API (xdist), migration-from-v10 and OpenAPI snapshot (BE-005), SQL tenant guard (SEC-003), Vitest, web build with size check, Playwright smoke (desktop + mobile, tagged @smoke, sharded 2), AI eval PR subset on the stub (QA-022), security scans from SEC-037. Budget 10 minutes wall time. Required status checks list documented. scripts/check.sh runs the same stages locally in the same order. Path filters skip e2e for docs-only changes but never skip unit and security. [A1 SLICE] One PR workflow: lint, tests, build. [Deferred] Sharding and caching.

**Existing files.** `scripts/check.sh`  
**New files.** `.github/workflows/pr.yml`, `scripts/check.sh (edit)`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Workflow dry-run on a branch
- check.sh and CI run identical commands (diff check)

**Acceptance criteria.**
- [ ] PR pipeline under 10 min p90
- [ ] Required checks configured and documented
- [ ] Docs-only PR skips E2E but runs gitleaks
- [ ] For A1 the criterion is limited to: One PR workflow: lint, tests, build.

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### SEC-001 · Environment modes, fail-fast production config, legacy entry-point guard (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | A1 | 1 | S | `AUD-006` | `SEC-005`, `SEC-002`, `SEC-012`, `QA-011`, `SEC-021`, `SEC-034` |

**Objective.** Introduce LUNEX_ENV modes (local, staging, production). The server refuses to start in staging or production with unsafe settings, and the legacy api/main.py can never serve Lunex outside local mode.

**Implementation.** Settings are loaded by one module with typed SecretStr values so repr and logs never show secrets. Fail-fast checks: legacy app refuses non-loopback binds and non-local LUNEX_ENV; the knowledge write endpoint (PUT /knowledge/{corpus}/document, api/knowledge.py:33-46) is never mounted in staging or production; LUNEX_PUBLIC_REGISTRATION open without email verification is refused in production (finding F8); /docs and /openapi.json are off outside local mode (F5). SQLite: WAL journal mode and busy_timeout (F19); the data directory is /var/lib/lunex with mode 0700 in production and the DB file is never inside logs/. Findings addressed: F5, F6, F8, F19. [A1 SLICE] Environment modes and fail-fast config. [Deferred] Legacy entry guard.

**Existing files.** `api/main.py`, `api/lunex_server.py`, `api/knowledge.py`, `api/lunex.py`, `web/vite.config.js`, `.env.example`  
**New files.** `api/security/settings.py`  
**Endpoints.** —  
**Database.** SQLite connection setup: journal_mode=WAL and busy_timeout pragma.  
**Security.** Production starts only with safe settings. Unsafe combinations fail startup with a clear message that does not print secret values. The Vite dev proxy must not point at the legacy app outside local development.

**Tests.**
- Starting with LUNEX_ENV=production and an insecure setting exits non-zero
- Legacy app does not mount the Lunex router and refuses non-loopback binds
- Knowledge write route absent outside local mode
- SQLite runs in WAL mode with busy_timeout set

**Acceptance criteria.**
- [ ] The server refuses to start with LUNEX_ENV=production and insecure settings (workstream A acceptance)
- [ ] api/main.py cannot serve Lunex routes outside local mode
- [ ] No secret value appears in the startup error output
- [ ] For A1 the criterion is limited to: Environment modes and fail-fast config.

**Definition of done.** Fail-fast config implemented and tested; legacy guard in place; SEC-001 tests pass in pytest tests/security.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-004 · Route permission registry and lint (matrix tests are QA-004/QA-005) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | A1 | 1 | S | `BE-007`, `PRD-001` | `QA-004`, `QA-005` |

**Objective.** Every API route declares its access rule in one registry, and tests prove that no route leaks data across workspaces and that each role gets the expected permissions.

**Implementation.** Roles: owner, admin, staff. Permissions are named verbs (leads.read, leads.write, leads.export, receptionist.publish, privacy.erase, privacy.export, team.manage, billing.manage, phone.manage, recording.configure, audit.read). One dict maps role to permissions, generated from the PRD matrix. require(permission) returns Ctx(user_id, workspace_id, role); a workspace mismatch returns 404, not 403. GET /api/v1/w/:ws/me returns the permission list for the UI. Sensitive defaults owner-only: privacy.erase, privacy.export, recording.configure, billing.manage, team.manage. Lead CSV export owner plus admin is pending the PRD decision (today owner-only, lunex.py:776). Dynamic test: enumerate app.routes; every route must be declared (public, authenticated, or permission X). For each workspace route create W1 and W2, seed one object of each kind in W2, call as W1 owner with W2 ids and assert 404 with no data in the body; also assert the matrix for each role. Lead narrowing: this task keeps only the route permission registry (every route declares its capability) and its static lint; the permission-matrix and cross-tenant test implementation is owned by QA-004 and QA-005. [A1 SLICE] Route permission registry and lint. [Deferred] None.

**UI behaviour.** Frontend hides controls using the permission list from /me; the server is the enforcer.

**Existing files.** `api/lunex.py`  
**New files.** `api/security/permissions.py`, `tests/security/test_rbac_matrix.py`, `tests/security/test_cross_tenant.py`  
**Endpoints.** `GET /api/v1/w/:ws/me`  
**Database.** —  
**Security.** Handlers never read a workspace id from body or query. Existence of other tenants is not revealed (404).

**Tests.**
- Every app route is declared in the registry or the test fails
- Cross-tenant call with W2 ids returns 404 and no data for every workspace route
- Role matrix assertions for owner, admin and staff

**Acceptance criteria.**
- [ ] Every route is in the permission registry (workstream A acceptance)
- [ ] Cross-tenant matrix gives 0 leaks across all routes and roles
- [ ] Owner-only permissions are denied to admin and staff
- [ ] For A1 the criterion is limited to: Route permission registry and lint.

**Definition of done.** Registry, require() dependency, /me endpoint and both matrix tests merged; pytest tests/security green.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-005 · Rate limiter v2: trusted proxy, per-route policies, per-account throttling, no global fail-closed cap

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | A1 | 1 | M | `SEC-001` | `SEC-010`, `INT-012` |

**Objective.** Replace the current limiter with one dependency that keys on the real client IP only through a trusted proxy, applies per-route policies including per-account login throttling, and never locks every tenant out.

**Implementation.** (1) Resolve the client IP from X-Forwarded-For only when the socket peer is the trusted proxy; bucket IPv6 by /64 (F1; current code at lunex.py:216-217 keys on request.client.host). (2) Remove the global fail-closed cap at 1,024 buckets (lunex.py:229-232, F2); bound the table by pruning expired rows and a hard row ceiling that deletes the oldest rows instead of refusing service. (3) Multiple keys per policy (ip, account, workspace, slug, contact). (4) Policies: auth.login (10/min per ip; 10 failures per 15 min per email, then 15-min cool-down); auth.register (5/h ip); auth.reset (5/h ip; 1/min email); public.intake (5/min ip; 60/h slug); public.booking (5/min ip; 30/h slug; 3 future bookings per contact); public.chat.start (12/min ip; 200/day slug, configurable by plan); public.chat.msg (12/min ip; 24 turns per conversation); manage.* (as today); voice.tools (30/min per call_id); export.* (5/h per account). (5) Per-account login failure throttle (F3). (6) Model concurrency per workspace: one concurrent public reply per workspace, global cap kept (F11). Ops note: uvicorn must run with trusted proxy headers settings (README:27).

**UI behaviour.** Rate-limited responses show a generic retry message in the UI.

**Existing files.** `api/lunex.py`, `api/lunex_server.py`, `README.md`  
**New files.** `api/security/ip.py`, `api/security/ratelimit.py`  
**Endpoints.** —  
**Database.** Existing rate-limit table extended with policy and key columns; expired rows pruned by the retention job.  
**Security.** Limits are per subject, so one attacker cannot deny service to all tenants. X-Forwarded-For from untrusted peers is ignored.

**Tests.**
- XFF honoured only when the socket peer is trusted; spoofed XFF from other peers ignored
- IPv6 addresses bucketed by /64
- 2,000 distinct subjects do not block a new legitimate subject
- 10 failed logins for one account trigger the cool-down regardless of IP
- One workspace public chat flood does not 429 other workspaces

**Acceptance criteria.**
- [ ] No global fail-closed cap exists in code
- [ ] Per-account login throttle active: 10 failures per 15 min per email
- [ ] Limiter tables stay bounded under load in test

**Definition of done.** Limiter v2 replaces the old one for all policies; tests pass; README proxy note updated if needed.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### UX-001 · Colour tokens: primitives, semantic, light and dark

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 1 | M | — | `UX-002`, `UX-003`, `UX-029`, `UX-023`, `UX-024`, `UX-030` |

**Objective.** Implement 15 section 2 as Tailwind v4 @theme tokens with a [data-theme=dark] override layer.

**Implementation.** Create tokens.css with primitives (ember, warm, char, cream), semantic tokens (canvas, surface 1-3, line, line-strong, line-input, ink 1-3, brand, brand-hover, on-brand, brand-ink, brand-tint, success/warning/danger/info + tints, scrim, chart-1..3). Spike first: confirm Tailwind 4.3 utilities (bg-canvas, text-ink-2, border-line) re-theme at runtime when --color-* is overridden under [data-theme=dark]. Import from index.css; legacy DentAi tokens removed from the app layer; landing.css untouched. Re-tint shadows to warm ink.

**UI behaviour.** App background, text and borders switch between warm porcelain (light) and warm charcoal (dark).

**Existing files.** `web/src/index.css`, `web/vite.config.js`  
**New files.** `web/src/styles/tokens.css`, `web/src/styles/index.css`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: parse tokens.css and assert every token in 15 section 2.2 exists in both themes
- Build passes

**Acceptance criteria.**
- [ ] All tokens of 15 section 2.2 defined in light and dark with the exact hex values
- [ ] Utilities bg-canvas, text-ink, border-line resolve in both themes
- [ ] No legacy navy or teal values remain in the app token layer
- [ ] landing.css renders unchanged

**Definition of done.** Tokens merged, build green, spike result recorded in the PR description.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-002 · Type, spacing, radius, elevation, motion tokens and base styles (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 1 | S | `UX-001` | `UX-006`, `UX-007`, `UX-014`, `UX-028`, `UX-025` |

**Objective.** Implement 15 sections 3-5 and the global base layer.

**Implementation.** Type scale utilities (display, h1, h2, h3, body, body-strong, small, caption, stat, public-body) with tracking; num utility (tabular-nums, drop mono indirection); radius tokens (6/10/12/full) and a max-12 guard; shadow-pop/drawer/dialog per theme; z-index scale; motion tokens (durations, easings) and the global prefers-reduced-motion kill switch; focus-visible ring (2px brand, 2px offset); coarse-pointer 44px rule; scroll-padding for sticky bars; skeleton breathe keyframes. [A1 SLICE] Type, spacing and radius tokens; base styles. [Deferred] Motion and elevation tokens.

**UI behaviour.** Consistent focus ring and sizes everywhere.

**Existing files.** `web/src/index.css`  
**New files.** `web/src/styles/base.css`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Visual check in gallery
- Unit: reduced-motion media rule present

**Acceptance criteria.**
- [ ] Every typography token exists with the sizes of 15 section 3
- [ ] Focus ring visible on every focusable element
- [ ] With reduced motion on, no transition or animation runs
- [ ] No radius above 12 px is defined
- [ ] For A1 the criterion is limited to: Type, spacing and radius tokens; base styles.

**Definition of done.** Base layer shipped and used by all later components.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-005 · Locale-aware format helpers (A1 slice) ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 1 | S | `FE-001` | `FE-006`, `UX-021`, `UX-019`, `UX-009` |

**Objective.** One module for phone, money, date, time, relative time, duration, counts, percent, timezone labels (15 section 7.2).

**Implementation.** Wrap Intl (NumberFormat, DateTimeFormat, RelativeTimeFormat, PluralRules). FR rules: narrow no-break space before : ; ? ! and inside guillemets, euro after amount with NBSP, phone grouping 06 12 34 42 18, masked 06 •• •• 42 18, relative up to 6 h then absolute, duration '3 min 12'. Inputs: E.164 phone, UTC ISO timestamps, workspace IANA tz. Label '(heure de Lyon)' when workspace tz differs from browser tz. No moment/dayjs dependency. [A1 SLICE] fr/en date, time and number helpers. [Deferred] None.

**Existing files.** `web/src/lib/i18n.js`  
**New files.** `web/src/ui/format.js`, `web/src/ui/format.test.js`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: table-driven FR and EN cases from 15 section 7.2
- DST edge cases

**Acceptance criteria.**
- [ ] Every row of the 15 section 7.2 table is covered by a passing test
- [ ] Timestamps render in workspace tz not browser tz
- [ ] Plurals use ICU rules
- [ ] For A1 the criterion is limited to: fr/en date, time and number helpers.

**Definition of done.** Module and tests merged; FE can import without further changes.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-006 · Button family, DropdownMenu, CopyButton

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 1 | M | `UX-002`, `UX-004` | `UX-010`, `UX-012`, `UX-013`, `UX-015`, `UX-027` |

**Objective.** Implement 15 section 6.1.

**Implementation.** Variants primary, secondary, ghost, danger, link; sizes 28/36/44; loading state keeps width and sets aria-busy; IconButton requires label and Tooltip; SplitButton; DropdownMenu on Radix (or Base UI per D-UX-3) with typeahead, destructive item last; CopyButton toasts 'Copie'. Disabled style per 15 (surface-3 fill, no opacity) with optional reason tooltip. Coarse pointer forces 44.

**Existing files.** —  
**New files.** `web/src/ui/primitives/Button.jsx`, `web/src/ui/primitives/IconButton.jsx`, `web/src/ui/primitives/DropdownMenu.jsx`, `web/src/ui/primitives/CopyButton.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: variants render, loading disables click
- axe in gallery

**Acceptance criteria.**
- [ ] On-brand text contrast 5.58:1 verified
- [ ] One primary variant documented; loading keeps width
- [ ] Menu is fully keyboard operable

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-007 · Field, Input, Textarea, Select, Combobox

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 1 | M | `UX-002` | `FE-009`, `UX-008`, `UX-018`, `UX-009`, `UX-027`, `VOX-008`, `ONB-021`, `ONB-022` |

**Objective.** Implement 15 section 6.2 core text and choice inputs.

**Implementation.** Field wires label, helper, error (icon + text) with aria-describedby and aria-invalid; '(facultatif)' suffix; Input/Textarea 36px (44 coarse) with line-input border and brand focus; Textarea autogrow to 8 rows with counter at 80%; Select typeahead; Combobox searchable with async option source and empty text. autocomplete attributes supported.

**Existing files.** —  
**New files.** `web/src/ui/primitives/Field.jsx`, `web/src/ui/primitives/Input.jsx`, `web/src/ui/primitives/Textarea.jsx`, `web/src/ui/primitives/Select.jsx`, `web/src/ui/primitives/Combobox.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: aria wiring
- axe

**Acceptance criteria.**
- [ ] Label always visible, never placeholder-only
- [ ] Error linked via aria-describedby
- [ ] Border contrast >= 3:1 in both themes

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-010 · Dialog, ConfirmDialog, Popover, Tooltip

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 1 | M | `UX-006` | `UX-011`, `UX-027` |

**Objective.** Implement 15 section 6.4 overlays (non-drawer).

**Implementation.** Radix Dialog with focus trap and return, Esc, scrim; sizes 480 / 560 (DiffDialog); ConfirmDialog title as question, consequence sentence, danger fill confirm right, optional type-to-confirm; Popover <= 320; Tooltip 400 ms delay, shown on keyboard focus, never essential content. Replace legacy Dialogs.jsx usage later (FE).

**Existing files.** `web/src/components/Dialogs.jsx`  
**New files.** `web/src/ui/primitives/Dialog.jsx`, `web/src/ui/primitives/ConfirmDialog.jsx`, `web/src/ui/primitives/Popover.jsx`, `web/src/ui/primitives/Tooltip.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: focus return
- axe

**Acceptance criteria.**
- [ ] Focus returns to the opener on close
- [ ] Destructive confirm button is never the default focus
- [ ] Tooltip appears on keyboard focus

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-011 · Drawer and Sheet (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 1 | S | `UX-010` | `FE-010`, `FE-016`, `FE-018`, `FE-022`, `UX-018`, `UX-027` |

**Objective.** Implement 15 section 6.4 Drawer (640) and mobile Sheet.

**Implementation.** Right drawer min(640, 100vw-48), slide 180 ms, focus trap, Esc, scrim click closes unless dirty (then ConfirmDialog); header with title/actions/close and optional sticky footer; role=dialog aria-labelledby; below 768 renders as full-screen Sheet with back arrow; bottom sheet variant with visible close button and handle. Exposes onRequestClose and dirty prop; URL sync is FE's. [A1 SLICE] Drawer and Sheet with URL sync hooks. [Deferred] None.

**UI behaviour.** Drawer opens over lists keeping scroll position.

**Existing files.** —  
**New files.** `web/src/ui/primitives/Drawer.jsx`, `web/src/ui/primitives/Sheet.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: dirty-close flow, focus return
- axe

**Acceptance criteria.**
- [ ] Esc closes and returns focus to opener row
- [ ] Dirty drawer asks before closing
- [ ] <768 px renders as full-screen sheet
- [ ] For A1 the criterion is limited to: Drawer and Sheet with URL sync hooks.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-014 · Badge, OutcomeChip, StageBadge, Avatar, Kbd

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 1 | S | `UX-004`, `UX-002` | `UX-016`, `UX-013`, `FE-020`, `UX-020`, `UX-021`, `UX-019`, `UX-022`, `UX-027` |

**Objective.** Implement 15 section 6.6 identity and status atoms.

**Implementation.** Badge 20px tint; OutcomeChip fixed map (prospect, booked, to-call, transfer-failed, unanswered, info-given, spam, test, simulated) with icon + word; StageBadge neutral ramp (Won success, Lost neutral); Avatar initials with 6 warm-neutral hashed tints and AI avatar (audio-lines, 'Receptionniste'); AvatarStack. Stage and outcome labels come from props (template-driven labels from WF).

**Existing files.** —  
**New files.** `web/src/ui/primitives/Badge.jsx`, `web/src/ui/composites/OutcomeChip.jsx`, `web/src/ui/composites/StageBadge.jsx`, `web/src/ui/primitives/Avatar.jsx`, `web/src/ui/primitives/Kbd.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: outcome map completeness
- axe

**Acceptance criteria.**
- [ ] No colour-only status
- [ ] Lost renders neutral not danger
- [ ] AI avatar has accessible name

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-016 · Sidebar, NavItem, MobileTabBar and shell pieces (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 1 | M | `UX-015`, `UX-014` | `FE-005`, `UX-027`, `UX-201`, `QA-017`, `UX-026` |

**Objective.** Implement 15 sections 6.3 and 6.8 shell components, presentational only.

**Implementation.** Sidebar 232/56 collapsible (state in localStorage), sections and slots; NavItem 32/40px with count and needs-action pill, active tint + 2px ember bar, aria-current; MobileTabBar 5 items with safe-area inset; StatusPill 4 states (Active, En pause, Pas en ligne, Probleme) with popover (pause/resume, test hint) and read-only mode for staff; UserMenu (profile, language, theme, help, sign out); WorkspaceSwitcher hidden for one workspace; LiveCallPill with orbiting conic border (registered @property, static under reduced motion). Items come from props so FE drives role-based visibility from capabilities. [A1 SLICE] Sidebar, NavItem and MobileTabBar. [Deferred] Ops chrome and collapsible variants.

**UI behaviour.** Per role navigation of 03-UX-UI-PLAN 5.2.

**Existing files.** `web/src/components/Sidebar.jsx`  
**New files.** `web/src/ui/composites/Sidebar.jsx`, `web/src/ui/composites/NavItem.jsx`, `web/src/ui/composites/MobileTabBar.jsx`, `web/src/ui/composites/ReceptionistStatusPill.jsx`, `web/src/ui/composites/UserMenu.jsx`, `web/src/ui/composites/WorkspaceSwitcher.jsx`, `web/src/ui/composites/LiveCallPill.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: collapse persistence, aria-current
- Visual: both themes

**Acceptance criteria.**
- [ ] Nav items are data-driven, no role names inside the component
- [ ] Orbit border only on LiveCallPill and static with reduced motion
- [ ] Collapsed sidebar shows tooltips with labels
- [ ] For A1 the criterion is limited to: Sidebar, NavItem and MobileTabBar.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### WF-001 · Template schema (pydantic + JSON Schema) and registry

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 1 | M | — | `WF-002`, `WF-003`, `WF-004`, `WF-008`, `WF-010`, `WF-013`, `WF-020`, `WF-005`, `WF-006`, `WF-007`, `WF-024`, `WF-009` |

**Objective.** Define the single industry-template schema and a registry that loads, validates and caches the six template files.

**Implementation.** Pydantic models for the template shape in section 5.10 (schema_version 1, key, version, label, defaults, receptionist, services, questions, contact_fields, reasons, lead, appointment_types, escalation, workflow, faqs, test_scenarios, demo). JSON Schema is exported from the models and checked in as template.schema.json for tests and editors. Registry loads api/lunex/templates/data/<key>.json, validates on load, caches, and fails loudly with file name and JSON path. Keys are snake_case and stable. Every user-facing string is a {fr,en} object; prices in cents; durations in minutes. Templates are code-owned files, not user input.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/templates/schema.py`, `api/lunex/templates/registry.py`, `api/lunex/templates/template.schema.json`  
**Endpoints.** `GET /api/v1/templates`, `GET /api/v1/templates/{key}`  
**Database.** —  
**Security.** Registry is read-only at runtime; no endpoint accepts template JSON from a client. Preview endpoint returns only labels, keys, versions and template content, no workspace data.

**Tests.**
- Pydantic model rejects a missing schema_version, a non-string where {fr,en} is required, and an unknown question type
- Exported JSON Schema equals the checked-in template.schema.json (drift test)
- Registry raises an error naming the file and JSON path for a malformed template
- Registry returns the same object instance on repeated loads (cache)

**Acceptance criteria.**
- [ ] Pydantic models and template.schema.json are generated from one definition and the drift test passes
- [ ] GET /api/v1/templates lists the six keys with label and version only
- [ ] An invalid template file makes registry load fail with file name and JSON path in the error

**Definition of done.** Schema, registry and endpoints merged; drift and invalid-file tests green; no workspace data exposed by template endpoints.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### FE-008 · Error boundaries, QueryBoundary and shared page states

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A1 | 1 | S | `FE-003`, `UX-013` | `FE-015` |

**Objective.** Three-level error handling and one pattern for the five list states.

**Implementation.** Root, route (errorElement incl. lazy-chunk retry then reload) and BlockBoundary components; QueryBoundary rendering Skeleton, ErrorState with refetch, first-use empty versus filtered empty. Offline banner. Error toasts show localised API message and request id. Sentry hook point left for SEC-039.

**Existing files.** —  
**New files.** `web/src/app/pages-state/RouteError.jsx`, `web/src/ui-glue/BlockBoundary.jsx`, `web/src/ui-glue/QueryBoundary.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Block crash does not blank siblings
- Chunk load failure offers retry
- QueryBoundary shows each of the five states

**Acceptance criteria.**
- [ ] Throwing inside one Home block leaves other blocks rendered
- [ ] Every error state shows a reference id when the API supplied one

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-009 · Form infrastructure: React Hook Form, zod, server error mapping, dirty blocker (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A1 | 1 | S | `FE-002`, `UX-007` | `FE-013`, `FE-022`, `FE-029`, `FE-102` |

**Objective.** One way to build, validate and submit forms.

**Implementation.** Install react-hook-form, zod, @hookform/resolvers. useAppForm(schema, opts): onBlur validation, focus first error, error summary when 2 or more, server 422 details.fields mapped to fields, other errors to form InlineAlert. FormField binds RHF to UX Field. useDirtyBlocker(isDirty) with router blocker and beforeunload for StickySaveBar and Drawer dirty. Date helpers send UTC RFC 3339 via UX-005. [A1 SLICE] Form hook with zod and server-error mapping. [Deferred] Dirty-state guards beyond basics.

**Existing files.** —  
**New files.** `web/src/lib/hooks/useAppForm.ts`, `web/src/ui-glue/FormField.jsx`, `web/src/lib/hooks/useDirtyBlocker.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Server 422 field error appears on the field
- Dirty blocker prompts on navigation
- Summary shown for 2+ errors

**Acceptance criteria.**
- [ ] Leaving a dirty form shows ConfirmDialog; confirming leaves
- [ ] Validation messages are French and English from catalogs
- [ ] For A1 the criterion is limited to: Form hook with zod and server-error mapping.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-012 · Frontend test harness: Vitest, Testing Library, MSW, fixtures (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A1 | 1 | S | `FE-002` | `QA-020` |

**Objective.** Make page tasks testable without a backend.

**Implementation.** Add vitest, jsdom, @testing-library/react and user-event, msw. test/setup.ts (providers wrapper renderWithApp with session and capabilities options), MSW handlers for the draft contract (me, home, inbox, leads, contacts, appointments, tasks) with factories matching the API objects; npm run test and test:ci. Hand QA the harness for Playwright reuse of fixtures. Lead merge: absorbs QA-010 (Vitest + Testing Library + MSW). Single frontend unit-test harness owned by FE; QA adds coverage gates in CI (QA-020). [A1 SLICE] Vitest, Testing Library and MSW harness. [Deferred] Lint baseline coupling.

**Existing files.** `web/package.json`  
**New files.** `web/src/test/setup.ts`, `web/src/test/renderWithApp.tsx`, `web/src/test/msw/handlers.ts`, `web/src/test/fixtures/*.ts`, `web/vitest.config.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Smoke: render Home route with MSW
- Handlers return objects that satisfy generated types

**Acceptance criteria.**
- [ ] npm run test runs in under 60 s locally and in CI
- [ ] renderWithApp({capabilities:[...]}) works in a sample test
- [ ] For A1 the criterion is limited to: Vitest, Testing Library and MSW harness.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### QA-002 · Deterministic time, ids and randomness helpers

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A1 | 1 | S | `BE-003`, `QA-001` | `QA-006`, `QA-008`, `WF-035` |

**Objective.** Shared frozen-clock and seeded-id fixtures so time-dependent suites are deterministic.

**Implementation.** Wrap BE's clock.freeze() as a fixture (freeze, advance, tz). Seeded ULID generator. Fixture for workspace IANA timezones including Europe/Paris DST change days (last Sundays of March and October). No sleep() in tests.

**Existing files.** —  
**New files.** `tests/support/clock.py`, `tests/support/ids.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Reminder due at 24 h before an appointment across the Paris DST switch
- Advance clock 31 days: retention job picks exactly the expected rows

**Acceptance criteria.**
- [ ] No test uses time.sleep over 50 ms (lint grep in CI)
- [ ] DST-day fixtures exist for both switch dates

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-023 · Migration, OpenAPI snapshot and schema-drift gates (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A1 | 1 | S | `BE-005`, `BE-004`, `QA-020` | — |

**Objective.** Make the upgrade path and the API contract tamper-evident in CI.

**Implementation.** Run every migration from the v10 fixture to head and from an empty DB; compare resulting schemas; integrity_check and foreign_key_check clean; migration is rerun-safe where promised; OpenAPI snapshot diff must be acknowledged by updating the snapshot file; every route has an error-envelope and capability in the registry; frontend MSW handlers regenerate from the snapshot (QA-010). Lead narrowing: the OpenAPI export and snapshot test file are owned by BE-036; this task only wires the migration, OpenAPI and schema-drift checks as required CI gates. [A1 SLICE] Migration and schema-drift gates. [Deferred] OpenAPI snapshot (BE-036).

**Existing files.** —  
**New files.** `tests/lunex/test_migrations_ci.py`, `tests/lunex/test_openapi_snapshot.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Schema from v10-upgrade equals schema from empty DB (modulo allowed legacy tables)
- Snapshot diff fails the build until updated

**Acceptance criteria.**
- [ ] Both migration paths pass in CI
- [ ] Breaking API change without snapshot update fails
- [ ] For A1 the criterion is limited to: Migration and schema-drift gates.

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### SEC-002 · Security headers, always-on CSRF check, body size cap (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A1 | 1 | S | `SEC-001` | `FE-002` |

**Objective.** Apply security headers to every response, enforce the CSRF check on every unsafe request that carries a session cookie, and cap request body size in all modes.

**Implementation.** Headers: add HSTS (B, via Caddy and app), Permissions-Policy with microphone=(self) once browser test calls exist, COOP and CORP. Keep the existing CSP without unsafe-eval, object-src none, base-uri none, frame-ancestors none except /receptionist/{slug}, and Referrer-Policy no-referrer. CSRF: for unsafe methods with a session cookie, require Sec-Fetch-Site in {same-origin, none} or Origin equal to the configured origin; the check runs even when LUNEX_ORIGIN is unset (F13). Body cap: 256 KiB default, larger only on import routes, enforced before pydantic parsing (F12). Optional per-workspace frame-ancestors allow-list is a B item (F22). [A1 SLICE] Security headers and CSRF always on. [Deferred] Body-size tuning.

**Existing files.** `api/lunex_server.py`  
**New files.** `api/security/headers.py`, `api/security/csrf.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Defence in depth on top of SameSite=Strict and JSON-only bodies. Cross-site unsafe requests are rejected even without an Origin header when Sec-Fetch-Site says cross-site.

**Tests.**
- Every response carries the required headers
- Cross-site POST with a session cookie is rejected
- Same-origin POST is accepted
- Body over 256 KiB is rejected before parsing; import route allows the larger cap

**Acceptance criteria.**
- [ ] Security headers present on all routes in all modes
- [ ] Cross-site unsafe request with session cookie is rejected in tests
- [ ] Oversize body rejected before pydantic validation
- [ ] For A1 the criterion is limited to: Security headers and CSRF always on.

**Definition of done.** Middleware in place for all modes; tests in tests/security/ for headers, CSRF and body cap pass.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-003 · Tenant-scoping static SQL guard

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A1 | 1 | S | `BE-002` | — |

**Objective.** Fail the test suite when any SQL statement touching a tenant table lacks a workspace filter or an allowlisted marker.

**Implementation.** A pytest walks the api/ sources and extracts SQL string literals that touch tenant tables. The list of tenant tables lives in one constant. A statement fails unless it contains workspace_id or an allowlisted marker comment '-- tenant-safe: <reason>'. Raw conn.execute on tenant tables is allowed only in migrations, in the worker (with an explicit workspace_id) and in the operator module. This is a merge blocker from Phase 1.

**Existing files.** `api/lunex.py`  
**New files.** `tests/security/test_tenant_sql_guard.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Prevents cross-tenant leaks introduced by refactoring lunex.py into packages.

**Tests.**
- Lint finds 0 unscoped tenant queries on the current tree
- A seeded unscoped query fails the test
- A query with the tenant-safe marker passes

**Acceptance criteria.**
- [ ] SQL lint finds 0 unscoped tenant queries (workstream A acceptance)
- [ ] Lint runs in the pytest suite and blocks merge on failure

**Definition of done.** Guard test added, tenant table list defined, current tree passes.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-006 · argon2id hashing, rehash on login, common-password blocklist

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A1 | 1 | S | `BE-006` | `SEC-007` |

**Objective.** Move password hashing to argon2id, transparently upgrade existing scrypt hashes on successful login, and reject common passwords.

**Implementation.** Current scrypt parameters N=2^14, r=8, p=1 (lunex.py:187-188) are below OWASP guidance (F7). Use argon2-cffi with argon2id m=19 MiB, t=2, p=1. Verify old scrypt hashes and rehash to argon2id on successful login. Password policy: 12 to 128 characters (kept); blocklist of the 10k most common passwords plus workspace and email substrings; no composition rules (NIST SP 800-63B). The optional HIBP k-anonymity check is a B item and is out of this task.

**UI behaviour.** Password-rule error messages in FR and EN for blocklist rejection.

**Existing files.** `api/lunex.py`, `requirements.txt`  
**New files.** `api/security/passwords.py`  
**Endpoints.** —  
**Database.** Password hash column stores the algorithm identifier so rehash can be detected.  
**Security.** Constant-time comparison and a dummy hash on unknown email are preserved (lunex.py:358-359).

**Tests.**
- New passwords stored as argon2id
- Existing scrypt hash verifies and is replaced by argon2id after login
- Blocklisted password rejected; 12-character minimum and 128-character maximum enforced

**Acceptance criteria.**
- [ ] argon2id parameters match m=19 MiB, t=2, p=1
- [ ] Login with a legacy scrypt hash rehashes it
- [ ] Blocklist rejects the listed common passwords

**Definition of done.** Hashing module and rehash path merged and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-007 · Remove account enumeration responses

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A1 | 1 | S | `SEC-006` | — |

**Objective.** Registration, invitation and join responses must not reveal whether an email already has an account, in this or any other workspace.

**Implementation.** Register currently returns 409 'already registered' (lunex.py:345-346). Invite returns 409 'cannot be invited' when the email has an account in any workspace, which leaks across tenants (lunex.py:463-464). Join returns 409 (lunex.py:502-503). Replace with generic responses. Once email verification exists (B), register answers 'check your email' every time.

**UI behaviour.** Generic message shown to the user for register and invite outcomes.

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Prevents account enumeration across tenants.

**Tests.**
- Register with an existing email and with a new email return the same status and body shape
- Invite for an email that exists in another workspace returns the same response as for a fresh email

**Acceptance criteria.**
- [ ] No 409 response reveals whether an email has an account
- [ ] Responses for existing and new emails are indistinguishable in status and body shape

**Definition of done.** Generic responses implemented and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### UX-004 · Icon map module and lucide verification

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A1 | 1 | S | — | `UX-006`, `UX-014` |

**Objective.** Single source of truth for icon-per-concept (15 section 6.10).

**Implementation.** Export a named map (home, inbox, leads, calendar, contacts, receptionist, knowledge, settings, integrations, ops, snooze, spam, test, phone-in, transfer-failed, missed, chat, form, sms, email, unanswered, booked, ai, note, assignee, done...). Verify every lucide-react 1.84 name exists (kanban-square vs square-kanban, phone-callback vs phone-outgoing, chart-no-axes-column); fall back with a comment where renamed. Defaults size 16, strokeWidth 1.75, aria-hidden. Unit test imports every mapped icon.

**Existing files.** `web/package.json`  
**New files.** `web/src/ui/icons.js`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: every map entry resolves to a component

**Acceptance criteria.**
- [ ] No undefined icon in the map
- [ ] Test fails if lucide upgrade removes a name
- [ ] Defaults match 15 section 6.10

**Definition of done.** Map merged; list of renamed icons recorded in the PR.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-008 · Checkbox, Radio, Switch, SegmentedControl, SearchInput (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A1 | 1 | S | `UX-007` | `UX-017` |

**Objective.** Implement choice controls and search (15 section 6.2).

**Implementation.** Checked state brand fill with on-brand mark; unchecked border line-input; Switch label left; SegmentedControl max 4 options with aria-pressed group; SearchInput with leading icon, clear, 250 ms debounce, '/' shortcut focus (Kbd hint), Esc clears. RadioGroup supports card variant (for industry tiles and voice cards). [A1 SLICE] Checkbox, Radio, Switch, SearchInput. [Deferred] SegmentedControl variants.

**Existing files.** —  
**New files.** `web/src/ui/primitives/Checkbox.jsx`, `web/src/ui/primitives/RadioGroup.jsx`, `web/src/ui/primitives/Switch.jsx`, `web/src/ui/primitives/SegmentedControl.jsx`, `web/src/ui/primitives/SearchInput.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: debounce, keyboard
- axe

**Acceptance criteria.**
- [ ] Controls reach 3:1 boundary contrast
- [ ] '/' focuses search only when no input is focused
- [ ] Radio card variant supports arrow keys
- [ ] For A1 the criterion is limited to: Checkbox, Radio, Switch, SearchInput.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-012 · Toast, Banner, InlineAlert, Spinner

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A1 | 1 | S | `UX-006` | `UX-027` |

**Objective.** Implement 15 section 6.5 feedback and 6.4 toast.

**Implementation.** Toast via sonner: bottom-right (top mobile), 5 s, Undo action, errors persistent, polite/assertive live regions, max 3. Banner variants info/warning/danger/demo with icon + sentence + one action, dismissible only when not ongoing. InlineAlert for cards. Spinner 16px.

**Existing files.** —  
**New files.** `web/src/ui/primitives/Toaster.jsx`, `web/src/ui/primitives/Banner.jsx`, `web/src/ui/primitives/InlineAlert.jsx`, `web/src/ui/primitives/Spinner.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: Undo callback
- axe

**Acceptance criteria.**
- [ ] Undo toast lasts 5 s and restores state via callback
- [ ] Errors persist until dismissed
- [ ] Status never colour-only

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-013 · EmptyState, Skeleton, ErrorState, UsageMeter and the honesty kit (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A1 | 1 | S | `UX-006`, `UX-014` | `FE-008`, `FE-015`, `UX-017`, `FE-014`, `UX-027` |

**Objective.** Implement states (15 section 6.5) and the Milestone A honesty pattern (15 section 9).

**Implementation.** EmptyState variants first-use, filtered, done (the only emoji); Skeleton with breathe (static under reduced motion) and presets for rows, tiles, chart; ErrorState per block with retry; ProgressBar/UsageMeter thresholds neutral <80, warning 80-99, danger >=100 with numbers; ConnectionBadge (Connecte, Non connecte, Simule, Erreur, En attente); DemoBanner non-dismissible with 'Ce qui est simule' link; NotConnectedPanel with no buttons. Dependency on UX-014 for Badge. [A1 SLICE] EmptyState, Skeleton, ErrorState and the honesty badges. [Deferred] UsageMeter.

**Existing files.** —  
**New files.** `web/src/ui/composites/EmptyState.jsx`, `web/src/ui/composites/Skeleton.jsx`, `web/src/ui/composites/ErrorState.jsx`, `web/src/ui/composites/UsageMeter.jsx`, `web/src/ui/composites/ConnectionBadge.jsx`, `web/src/ui/composites/DemoBanner.jsx`, `web/src/ui/composites/NotConnectedPanel.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: usage thresholds
- axe

**Acceptance criteria.**
- [ ] Every state has icon + text
- [ ] UsageMeter always shows numbers
- [ ] NotConnectedPanel renders no interactive control
- [ ] For A1 the criterion is limited to: EmptyState, Skeleton, ErrorState and the honesty badges.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-015 · Navigation parts: Tabs, Breadcrumbs, Pagination, Stepper, SectionNav, PageHeader (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A1 | 1 | S | `UX-006` | `FE-005`, `UX-016`, `FE-029`, `UX-027`, `ONB-026` |

**Objective.** Implement 15 section 6.3 non-shell navigation.

**Implementation.** Tabs with underline ember indicator and counts; Stepper (completed check, current ring, backward-click only, collapses to 'Etape 3 sur 6' on mobile); SectionNav items with status dot plus hidden text; PageHeader with single primary action slot, sticky option; Pagination cursor 'Charger plus' + count text. Components are router-agnostic (accept href/onClick). [A1 SLICE] Tabs, SectionNav, Pagination, Stepper. [Deferred] Breadcrumbs.

**Existing files.** —  
**New files.** `web/src/ui/composites/Tabs.jsx`, `web/src/ui/composites/Breadcrumbs.jsx`, `web/src/ui/composites/Pagination.jsx`, `web/src/ui/composites/Stepper.jsx`, `web/src/ui/composites/SectionNav.jsx`, `web/src/ui/composites/PageHeader.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: aria-current, aria-selected
- axe

**Acceptance criteria.**
- [ ] Stepper marks aria-current=step
- [ ] SectionNav dots have text equivalents
- [ ] PageHeader renders exactly one h1
- [ ] For A1 the criterion is limited to: Tabs, SectionNav, Pagination, Stepper.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-028 · Accessibility utilities (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A1 | 1 | S | `UX-002` | `FE-017`, `UX-020`, `FE-007`, `QA-018` |

**Objective.** Shared a11y building blocks used by the shell and lists.

**Implementation.** SkipLink 'Aller au contenu'; LiveRegion polite/assertive with announce(); useRovingTabindex for lists and tables (arrows, Home/End, Enter); useReducedMotion hook (for framer-motion and canvas); useFocusReturn restoring focus to the opener; documented usage rules from 15 section 10. [A1 SLICE] Focus management, live-region and skip-link helpers. [Deferred] Reduced-motion helpers.

**Existing files.** `web/src/index.css`  
**New files.** `web/src/ui/a11y/SkipLink.jsx`, `web/src/ui/a11y/LiveRegion.jsx`, `web/src/ui/a11y/useRovingTabindex.js`, `web/src/ui/a11y/useReducedMotion.js`, `web/src/ui/a11y/useFocusReturn.js`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: roving index behaviour
- Hook tests

**Acceptance criteria.**
- [ ] Roving tabindex gives one tab stop per list
- [ ] announce() produces a single live message
- [ ] Focus returns to opener after overlay closes
- [ ] For A1 the criterion is limited to: Focus management, live-region and skip-link helpers.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### VOX-002 · Comms mode config and capabilities endpoint

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A1 | 1 | S | `AUD-015` | `FE-101`, `VOX-011`, `VOX-003` |

**Objective.** Read the voice and messaging mode configuration and expose GET /api/v1/capabilities/comms so the UI shows which comms channels are live, simulated or not connected.

**Implementation.** Principle 5 (section 5.1): nothing un-connected looks connected. Mode variable LUNEX_VOICE_MODE (local or retell). Section 6 item 4: /readyz reports voice and messaging provider readiness and requires Ollama only in local mode; the document does not assign this to a specific task, so it is placed here as the closest fit. Section 6 item 5: .env.example gains VOX variable names only.

**UI behaviour.** Every comms surface that is not connected shows 'Non connecté' or 'Simulé' from this endpoint. Local voice mode is labelled 'Mode local'.

**Existing files.** `.env.example`, `api/lunex_server.py`  
**New files.** —  
**Endpoints.** `GET /api/v1/capabilities/comms`  
**Database.** —  
**Security.** Endpoint returns status only, never secrets or provider keys.

**Tests.**
- With no paid credentials and LUNEX_VOICE_MODE=local, the endpoint reports each channel as simulated or not connected
- /readyz does not require Ollama when not in local mode (section 6 item 4)

**Acceptance criteria.**
- [ ] Every comms surface not connected shows 'Non connecté' or 'Simulé' from GET /api/v1/capabilities/comms (section 10, milestone A item 6)
- [ ] No enabled button calls a provider that is missing (section 10, milestone A item 6)

**Definition of done.** Endpoint returns the live, simulated or not-connected state for every comms channel and the UI reads it.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### AUD-007 · Remove the legacy DentAi frontend

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | M | `AUD-006`, `AUD-005` | `AUD-010`, `AUD-011`, `AUD-022` |

**Objective.** Delete the dental UI so the frontend contains only Lunex code.

**Implementation.** Remove the legacy list (about 2,700 lines, including the recharts PerformanceTab inspector) and the App.jsx fallback that sends unknown paths to LegacyDentAi. Checked by grep in the audit: nothing in Lunex imports these files. Remove the global framer-motion MotionConfig from main.jsx only if no Lunex component needs it (the audit found none). Legacy light tokens in index.css are replaced by UX token work, not by this task.

**UI behaviour.** No route renders the legacy dental chat, sidebar, inspector or knowledge editor. The unknown-path fallback to LegacyDentAi is removed; the replacement fallback is decided by FE (react-router).

**Existing files.** `web/src/App.jsx`, `web/src/main.jsx`, `web/src/components/LegacyDentAi.jsx`, `web/src/components/Conversation.jsx`, `web/src/components/Message.jsx`, `web/src/components/Sidebar.jsx`, `web/src/components/Dialogs.jsx`, `web/src/components/BookingCard.jsx`, `web/src/components/TriageBlocks.jsx`, `web/src/components/Brand.jsx`, `web/src/components/ui.jsx`, `web/src/components/inspector/`, `web/src/components/knowledge/`, `web/src/api/store.js`, `web/src/api/clinic.js`, `web/src/api/models.js`, `web/src/lib/i18n.js`, `web/src/lib/useDentAi.jsx`, `web/src/lib/context.js`, `web/src/lib/knowledge.js`, `web/src/lib/useWidth.js`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Removes the legacy knowledge editor UI that goes with the unauthenticated api/knowledge.py (S2).

**Tests.**
- cd web && npm run build succeeds
- Built JS contains no LegacyDentAi or PerformanceTab chunk
- grep for LegacyDentAi, PerformanceTab and legacy lib imports in web/src returns nothing

**Acceptance criteria.**
- [ ] Build passes
- [ ] Built JS output contains no LegacyDentAi or PerformanceTab chunk
- [ ] App.jsx has no fallback to LegacyDentAi

**Definition of done.** Legacy frontend files removed; build green; no legacy chunk in output.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-008 · Remove the legacy DentAi backend, data, eval, scripts and tests

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | M | `AUD-006`, `AUD-005` | `AUD-009`, `AUD-012`, `AUD-013`, `AUD-024` |

**Objective.** Delete the dental backend and its data so the repository contains only the Lunex product.

**Implementation.** Remove dentai/ (orchestrator, agents, llm, rag, tools/calendar.py, config.py, i18n.py, guardrails.py, templates.py, empty plan/), api/knowledge.py, api/main.py, eval/, scripts/ (three legacy scripts), data/corpus, data/templates and the 9 legacy test files (426 tests). Archive docs/decisions/emergency-replies.md (archive location per §1.4 is docs/archive/). Report the Lunex count (29) separately; the legacy removal lowers the total count by 426. Requires AUD-004 to have removed the only Lunex import first.

**Existing files.** `api/main.py`, `api/knowledge.py`, `dentai/`, `eval/`, `scripts/check_key.py`, `scripts/conversation_test.py`, `scripts/local_mode_bench.py`, `data/corpus`, `data/templates`, `docs/decisions/emergency-replies.md`, `tests/test_audit.py`, `tests/test_safety.py`, `tests/test_performance.py`, `tests/test_pipeline.py`, `tests/test_symptoms_first.py`, `tests/test_slots.py`, `tests/test_promises.py`, `tests/test_knowledge.py`, `tests/test_booking_context.py`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Removes unauthenticated legacy routes and the knowledge editor (S2). Removing dentai also removes the Gemini key code path.

**Tests.**
- grep -rn 'dentai' api web/src returns nothing
- Lunex suite still passes 29 of 29
- scripts/check.sh runs with the legacy suite removed

**Acceptance criteria.**
- [ ] grep -rn 'dentai' api web/src returns nothing
- [ ] Lunex test count after removal is at least the count before (29)
- [ ] api/main.py, api/knowledge.py and dentai/ no longer exist

**Definition of done.** Legacy backend removed; grep gate clean; Lunex suite green.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-009 · Python dependency hygiene: runtime/dev split, pins, lock

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | M | `AUD-008` | — |

**Objective.** Make the Python install reproducible and free of legacy-only packages.

**Implementation.** requirements.txt has 8 unpinned lines, including legacy-only chromadb, numpy and google-genai. It misses httpx (needed by TestClient) and pydantic is only transitive. Split runtime and dev requirements (dev file name proposed here, not fixed by the doc). Pin versions and add a lock. Remove chromadb, numpy and google-genai.

**Existing files.** `requirements.txt`  
**New files.** `requirements-dev.txt`  
**Endpoints.** —  
**Database.** —  
**Security.** Pinned versions reduce supply-chain drift. Record the lock file in git.

**Tests.**
- Fresh venv: pip install -r requirements.txt succeeds
- Fresh venv with dev requirements: pytest passes

**Acceptance criteria.**
- [ ] pip install -r requirements.txt in a fresh venv installs no chromadb, numpy or google-genai
- [ ] httpx is declared in the dev requirements
- [ ] All requirements lines are pinned

**Definition of done.** Runtime and dev requirement files pinned; fresh-venv install and test run pass.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-010 · Frontend dependency hygiene: package name, engines, audit, unused deps

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | S | `AUD-007` | `FE-011` |

**Objective.** Clean the web package metadata and drop dependencies that only the legacy UI used.

**Implementation.** Rename package name dentai-web. Add an engines field. Run npm audit and record the result (do not fix unrelated advisories in this task). Remove recharts, which the audit found is used only by the legacy inspector. Keep the existing caret ranges unless they block the lock. Test/lint scripts are added by AUD-022.

**Existing files.** `web/package.json`, `web/package-lock.json`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** npm audit results are recorded in docs/baseline.md; no advisory is hidden.

**Tests.**
- npm ci succeeds on a clean checkout
- npm run build succeeds

**Acceptance criteria.**
- [ ] package.json name is no longer dentai-web
- [ ] package.json has an engines field
- [ ] recharts is no longer a dependency
- [ ] npm audit output is recorded

**Definition of done.** Package metadata clean; npm ci and build succeed; audit result recorded.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-012 · Rename DENTAI_* and VITE_DENTAI_* env vars to LUNEX_*; clean .env.example

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | S | `AUD-008` | — |

**Objective.** Remove legacy env var names so configuration matches the Lunex product.

**Implementation.** Rename every DENTAI_* and VITE_DENTAI_* variable to LUNEX_* or VITE_LUNEX_* as used. Remove the legacy DENTAI_* block from .env.example. Developers must update their own local .env values by hand; this task does not read or copy .env.

**Existing files.** `.env.example`, `api/lunex.py`, `api/lunex_server.py`, `api/lunex_mail.py`, `api/lunex_backup.py`, `web/src/components/Landing.jsx`, `web/src/components/LunexChat.jsx`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Never print or copy secret values during the rename. Only variable names change.

**Tests.**
- grep -rn 'DENTAI_' over the repo outside docs/archive returns nothing
- Lunex suite passes with the renamed variables set in the test environment

**Acceptance criteria.**
- [ ] No DENTAI_ or VITE_DENTAI_ name remains outside docs/archive
- [ ] .env.example contains only LUNEX_* and VITE_LUNEX_* variables
- [ ] Lunex suite passes

**Definition of done.** Env var names renamed everywhere; .env.example clean; suite green.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-016 · Move auth, team and recovery routes into modules

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | M | `AUD-015` | `AUD-020` |

**Objective.** Move account, team and password-reset code into their own modules without behaviour change.

**Implementation.** Move register, login, workspace_account role guard (api/lunex.py:191-202), invite and accept, and recovery (:394-437) into the modules named in §5. The route paths are not listed in the doc; the AUD-014 inventory is the reference. Keep these behaviours: scrypt, timing-safe login with a dummy hash, session token digest, role read on every request, session revocation on role removal and password reset, single-use digests with 24 h invite expiry and 30 min reset expiry.

**Existing files.** `api/lunex.py`, `tests/test_lunex.py`  
**New files.** `lunex/auth.py`, `lunex/team.py`, `lunex/recovery.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Preserve scrypt, timing-safe login, digest-only session storage and immediate role change. Enumeration (S7) and email verification (S8) are not changed here; they are SEC and BE work.

**Tests.**
- test_team_invites_roles_and_session_revocation passes
- Password reset and recovery tests in tests/test_lunex.py pass
- AUD-014 route inventory test passes unchanged

**Acceptance criteria.**
- [ ] Auth, team and recovery code lives in lunex/auth.py, lunex/team.py and lunex/recovery.py
- [ ] Role and session revocation tests pass unchanged
- [ ] Route inventory unchanged

**Definition of done.** Auth, team and recovery moved; their tests pass; no behaviour change.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-017 · Move leads, intake inbox and public intake into modules

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | M | `AUD-015` | `AUD-020` |

**Objective.** Move the lead and intake code into its own modules without behaviour change.

**Implementation.** Move leads CRUD, search and CSV export (about api/lunex.py:590-805), the intake inbox (customer_requests) and the public intake form into lunex/leads.py and lunex/intake.py. Keep the CSV formula-injection guard at api/lunex.py:782-784.

**Existing files.** `api/lunex.py`, `tests/test_lunex.py`  
**New files.** `lunex/leads.py`, `lunex/intake.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Preserve the CSV formula-injection guard exactly.

**Tests.**
- Leads CRUD, search and CSV export tests in tests/test_lunex.py pass
- AUD-014 route inventory test passes unchanged

**Acceptance criteria.**
- [ ] Leads and intake code lives in lunex/leads.py and lunex/intake.py
- [ ] CSV export guard is unchanged and its test passes
- [ ] Route inventory unchanged

**Definition of done.** Leads and intake moved; tests pass; guard preserved.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-018 · Move the booking engine into booking/ with a pure availability module

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | L | `AUD-015` | `AUD-020` |

**Objective.** Separate pure slot and overlap logic from the transactional booking engine.

**Implementation.** availability.py holds pure functions with no DB access: public_slots generation (api/lunex.py:827-843; 30-minute grid, 14 days, IANA timezone, DST-ambiguous times skipped, lead time 1 h), the overlap predicate (:809-813, half-open intervals) and contact normalisation. engine.py holds the transactional writers: confirm_public_booking (:863-891), save_appointment (:978-1014), change_managed_booking (:945-975), cancel (:1017-1025). manage.py holds the manage-link digest and key checks (:894-919). Every overlap-checking writer must keep BEGIN IMMEDIATE before the check.

**Existing files.** `api/lunex.py`, `tests/test_lunex.py`  
**New files.** `lunex/booking/availability.py`, `lunex/booking/engine.py`, `lunex/booking/routes.py`, `lunex/booking/manage.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Keep BEGIN IMMEDIATE in each writer that checks overlap. Keep manage-link digest storage and the optimistic expected_starts check. The manage-link key still never expires (S9); that is BE work.

**Tests.**
- test_transactional_conflict_reschedule_and_cancel passes unchanged
- test_public_booking_is_opt_in_atomic_and_tenant_scoped passes unchanged
- test_private_booking_management_rejects_stale_and_conflicting_changes passes unchanged
- DST and closed-day slot tests pass
- availability.py has no sqlite3 import

**Acceptance criteria.**
- [ ] Pure availability module has no database or network import
- [ ] The three concurrency tests pass unchanged
- [ ] Back-to-back slots remain allowed

**Definition of done.** Booking split into availability, engine, routes and manage; concurrency tests green.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-019 · Move chat, provider and lead draft into receptionist/

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | M | `AUD-015` | `AUD-020` |

**Objective.** Isolate the receptionist chat, the model provider and lead-draft extraction.

**Implementation.** Move the streaming provider call (api/lunex.py:1270-1297, sync requests stream), the public chat (:1334-1446, including the regex intent detection at :1334-1344), and lead-draft extraction (:1303-1327) into the modules above. The provider seam lunex.provider and the model seam lunex.MODEL move to the receptionist package and are read by attribute. Behaviour does not change: the assistant still cannot take actions in this task.

**Existing files.** `api/lunex.py`, `tests/test_lunex.py`  
**New files.** `lunex/receptionist/chat.py`, `lunex/receptionist/providers/ollama.py`, `lunex/receptionist/drafts.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Keep the lead-draft guard that the contact must appear in the customer's words (api/lunex.py:1321-1323). Public chat must use only public facts.

**Tests.**
- test_embedded_chat_uses_only_public_facts passes unchanged
- Lead-draft and public chat tests in tests/test_lunex.py pass
- AUD-014 route inventory test passes unchanged

**Acceptance criteria.**
- [ ] Chat, provider and drafts code lives in lunex/receptionist/
- [ ] Provider is stubbed in tests through the same seam name
- [ ] Lead-draft contact guard is unchanged and its test passes

**Definition of done.** Receptionist code moved; tests green; no behaviour change.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-020 · Move workspace, analytics, privacy; delete the api/lunex.py shim

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 1 | M | `AUD-016`, `AUD-017`, `AUD-018`, `AUD-019` | `AUD-021`, `AUD-024` |

**Objective.** Finish the module split and remove the compatibility shim so api/lunex.py no longer exists.

**Implementation.** Move the workspace summary (api/lunex.py:1088-1093 area), analytics, workspace JSON export (:1134-1164) and privacy and transcript deletion with opt-in retention (:1118-1207) into the modules above. Create lunex/router.py that includes all sub-routers. Delete api/lunex.py. Do not change the 100-row truncation in the workspace endpoint (S14); that is BE/FE work.

**Existing files.** `api/lunex.py`, `tests/test_lunex.py`  
**New files.** `lunex/workspace.py`, `lunex/analytics.py`, `lunex/privacy.py`, `lunex/router.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Keep the privacy export allowlist (no secrets in the export) and the transcript delete behaviour that preserves linked bookings.

**Tests.**
- Full Lunex suite passes
- AUD-014 route inventory test passes unchanged
- Workspace export and transcript deletion tests pass

**Acceptance criteria.**
- [ ] api/lunex.py no longer exists
- [ ] No Lunex module exceeds 400 lines
- [ ] Route inventory unchanged; all Lunex tests pass

**Definition of done.** Split complete; shim removed; suite green; no Lunex module over 400 lines.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### BE-009 · Team and invitations v1 (admin manages staff, explicit owner)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 1 | M | `BE-007`, `BE-026` | `FE-030`, `WF-029`, `QA-015` |

**Objective.** Adopt the PRD matrix: admins invite and remove staff, only the owner manages admins.

**Implementation.** Port invite digest (24 h, single use, email must match), remove/restore member with session revocation, last-owner guard. New: admin may invite/remove/restore staff; owner only for admins and role changes; invitation response omits key when email delivery is configured (key emailed via notifications, BE-028); neutral 409 message that never reveals whether the address has an account elsewhere (audit S7). accept: existing user in another workspace joins with password confirmation. Emit member.* events; audit rows for invite, role change, disable, remove.

**Existing files.** `api/lunex.py (team routes 440-556)`, `web/src/components/LunexTeam.jsx`  
**New files.** `lunex/team/service.py`, `lunex/team/invitations.py`, `lunex/team/routes.py`, `tests/test_team_v1.py`  
**Endpoints.** `GET /api/v1/w/{ws}/team`, `POST /api/v1/w/{ws}/team/invitations`, `DELETE /api/v1/w/{ws}/team/invitations/{id}`, `PATCH /api/v1/w/{ws}/team/members/{user_id}`, `DELETE /api/v1/w/{ws}/team/members/{user_id}`, `POST /api/v1/w/{ws}/team/members/{user_id}/restore`, `POST /api/v1/invitations/accept`  
**Database.** invitations/memberships from 0011.  
**Security.** Capability checks per PRD rows 21-22; an admin cannot demote or remove the owner or another admin; revocation of sessions on disable/remove preserved.

**Tests.**
- Admin invites staff 201, admin invites admin 403
- Staff cannot see member emails
- Neutral error for existing account in other tenant
- Removed member's sessions die immediately
- Owner cannot be removed or demoted
- Concurrent accept of one invitation yields one success

**Acceptance criteria.**
- [ ] Ported legacy team test passes against v1
- [ ] Audit rows exist for each mutation

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-010 · Password recovery v1

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 1 | S | `BE-008` | — |

**Objective.** Move reset flow onto v1 and the notification pipeline without weakening it.

**Implementation.** Keep: digest single-use token, 30 min expiry, 60 s per-account cool-down, always 202 on request, revoke all sessions on complete, 'password changed' notice, disabled unless LUNEX_ORIGIN https and a mail provider are configured. Mail goes through notifications.request(template='password_reset') once BE-028 exists; until then call the existing ResetMailer behind the same interface.

**Existing files.** `api/lunex.py (394-438)`, `api/lunex_mail.py`, `tests/test_lunex_mail.py`  
**New files.** `lunex/auth/recovery.py`, `tests/test_recovery_v1.py`  
**Endpoints.** `POST /api/v1/auth/password-reset/request`, `POST /api/v1/auth/password-reset/complete`  
**Database.** password_resets.created for cool-down.  
**Security.** Token never logged; same response for unknown email; link built only from LUNEX_ORIGIN.

**Tests.**
- Ported concurrent-reset test
- Cool-down respected
- Expired/used token returns 410
- All sessions revoked

**Acceptance criteria.**
- [ ] Legacy test_lunex_mail still passes

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-015 · Backfill legacy requests and chats into interactions; switch intake and public chat storage

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 1 | L | `BE-014`, `AI-001` | — |

**Objective.** Make the unified store the only store for customer conversations.

**Implementation.** Backfill per draft-17 migration 0013: customer_requests -> form interactions, public chats -> chat interactions with public_link, playground chats -> is_test=1, messages -> segments (user=>caller, assistant=>receptionist), reply timings -> metrics_json, request_chats -> lead/interaction links, landing demo conversations -> demo_*; legacy tables renamed legacy_*. Same PR switches intake submit, handled toggle, conversation create/messages/lead-draft/delete, privacy export, retention purge, analytics and the legacy routes' queries to interactions (legacy JSON shapes preserved via mappers). Workspace 100-row truncation (audit S14) replaced by paginated queries. Coordinate with AI so the streaming runtime appends segments through interactions.service.

**Existing files.** `api/lunex.py (intake 639-750, conversations 1107-1445)`, `api/lunex_server.py`  
**New files.** `lunex/migrations/0013b_backfill_interactions.py`, `tests/test_migration_0013.py`  
**Endpoints.** `(legacy routes behaviour unchanged)`  
**Database.** Backfill and rename only.  
**Security.** Transcript delete still preserves linked bookings; export allowlist still excludes secrets; retention behaviour identical.

**Tests.**
- v10 fixture counts: requests, chats, messages, timings all accounted for
- Handled flag maps to state done
- Playground chats hidden from Inbox
- Existing public chat, intake and privacy tests pass
- Landing demo chat still works with TTL

**Acceptance criteria.**
- [ ] No code path reads legacy_* tables (grep test)
- [ ] Manual smoke: public chat creates an interaction visible in the new inbox endpoint

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-026 · Audit log: immutable table, writer, endpoint, wiring

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 1 | M | `BE-007` | `BE-009`, `SEC-009`, `FE-105`, `BE-033` |

**Objective.** Every sensitive change is recorded in the same transaction.

**Implementation.** audit.record(tx,actor,action,target,diff,reason) with per-target allowlisted diff builders (never passwords, tokens, secrets, transcripts); actor types user/receptionist/system/operator; ip_hash and request_id from context. Triggers: UPDATE aborts, DELETE aborts for rows newer than 12 months. GET /w/{ws}/audit (owner, admin) with filters and cursor; platform rows (workspace_id NULL) only via /ops. Wiring for existing mutations: signup, login failures optional (SEC), invite/role change/remove, business settings, appointment cancel/reschedule by staff, interaction/lead delete, exports, retention change, session revoke, password change. SEC-009 owns the action catalogue; BE implements the writer and the wiring that exists when this lands, later services call record() themselves.

**Existing files.** —  
**New files.** `lunex/migrations/0018_audit_log.py`, `lunex/core/audit.py`, `lunex/workspaces/audit_routes.py`, `tests/test_audit_log.py`  
**Endpoints.** `GET /api/v1/w/{ws}/audit`  
**Database.** audit_log (0018).  
**Security.** Append-only enforced by triggers; no PII beyond ids; staff cannot read.

**Tests.**
- UPDATE and recent DELETE raise
- Old row delete allowed by retention job
- Diff allowlist drops secret fields
- Rollback of the business change also removes its audit row
- Staff gets 403

**Acceptance criteria.**
- [ ] Audit page data available; each listed mutation has a test asserting its audit row

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### FE-011 · Build config: chunk groups, bundle budgets, framer-motion removal

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 1 | M | `FE-001`, `AUD-010` | `QA-019`, `FE-034` |

**Objective.** Enforce the performance budgets in plan 5.10.

**Implementation.** Vite 8 chunk grouping for vendor-react, vendor-query, vendor-ui-overlay. Remove global MotionConfig from main.jsx; drop framer-motion if unused after the Landing check. scripts/check-bundle.mjs reads dist gz sizes against budgets.json (fail above budget +5 percent). Prefetch of next likely route chunk on idle and link hover/focus. Bundle report as CI artifact. sideEffects false for ui barrels.

**Existing files.** `web/vite.config.js`, `web/src/main.jsx`, `web/package.json`  
**New files.** `web/scripts/check-bundle.mjs`, `web/budgets.json`  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- check-bundle fails on an oversized fixture
- Build output has no framer-motion in entry

**Acceptance criteria.**
- [ ] Entry chunk <= 130 kB gz and every route chunk within budget
- [ ] npm run check:bundle exits 1 when a budget is exceeded
- [ ] No recharts in entry

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### ONB-003 · Profile to config v1 migration mapping

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 1 | S | `ONB-001`, `ONB-002`, `BE-006` | — |

**Objective.** Migrate every existing workspace profile into a published receptionist v1 with no behaviour loss.

**Implementation.** Map each legacy Profile field to config v1: name, industry (free text, no effect, map to closest template key or other), timezone and hours stay on workspace (not in config), greeting to greeting.text, assistant to identity.name, knowledge and public_faq to faq and knowledge text, escalation to transfers fallback text, public_welcome to web_chat_welcome, reply_tone to identity.tone, booking_service and booking_minutes to appointment_types, public_booking to booking mode. Migrated items carry source kind migration.

**Existing files.** `api/lunex.py (Profile model L289-309)`  
**New files.** `api/receptionist/ (profile migration mapping)`  
**Endpoints.** —  
**Database.** Writes receptionist_versions rows (ONB-002) as published v1 per workspace.  
**Security.** Migration is idempotent and does not expose profile contents to staff.

**Tests.**
- Fixture per legacy Profile field maps to the expected config field
- Workspace with empty profile still gets a valid published v1
- Running the migration twice does not create a second published version

**Acceptance criteria.**
- [ ] Every migrated workspace has a published v1
- [ ] Compiled facts of v1 contain every non-empty legacy profile field (acceptance criterion 12)

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-004 · Industry template format, loader and apply/merge

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 1 | M | `ONB-001` | — |

**Objective.** Load industry templates and apply them to the draft, replacing only untouched template-sourced items.

**Implementation.** Industry keys: moving, garage, home_services, venue, real_estate, other. Template content (services, FAQ, questions, appointment type, urgent keywords, greeting, test scenarios) is provided by WF; ONB defines the format and loader. Applying a template is idempotent and returns replaced counts. Changing industry asks the owner to replace suggested settings and replaces only items still marked template-sourced and untouched.

**UI behaviour.** Changing industry later shows 'Remplacer les réglages proposés ?'. Onboarding step 4 labels questions 'Proposées pour ...' by industry.

**Existing files.** `api/lunex.py (DEMO tuples L39-46, reference only)`  
**New files.** `config/industries/<key>.json`, `api/receptionist/ (templates loader)`  
**Endpoints.** `GET /api/v1/industries`, `POST /api/v1/w/:ws/onboarding/industry`  
**Database.** —  
**Security.** Industry endpoint for owner and admin only; catalog read is public.

**Tests.**
- Applying the same template twice gives the same draft
- Changing industry keeps manually edited items
- Each of the six industry keys loads and validates against the schema

**Acceptance criteria.**
- [ ] Template apply is idempotent and returns replaced counts
- [ ] Changing industry replaces only untouched template-sourced items

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### QA-026 · Definition-of-Done enforcement: PR template, DoD checker, CODEOWNERS

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 1 | M | `QA-020`, `AUD-002` | — |

**Objective.** Make the standard DoD mechanical.

**Implementation.** PR template reproduces the 14-point DoD from 11-TESTING-STRATEGY section 19 as checkboxes; dod_check.py (CI) verifies automatable points: new route in registry with capability, new table in tenant-guard list, new user-facing string in both FR and EN catalogues, new event has JSON Schema, migration test present, no new axe violations, coverage ratchet, no console errors in E2E. Task JSON field definition_of_done for all workstreams points to the same list.

**Existing files.** —  
**New files.** `.github/pull_request_template.md`, `scripts/dod_check.py`, `CODEOWNERS`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Missing FR key fails the checker
- Route not in registry fails (also by QA-004)

**Acceptance criteria.**
- [ ] Checker runs in PR pipeline
- [ ] A PR template renders the 14 checkboxes

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### SEC-008 · Session hardening: metadata, idle timeout, list and revoke, change password

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A2 | 1 | M | `BE-006` | `SEC-025` |

**Objective.** Give users control of their sessions: see them, revoke them, change password while signed in, and expire idle sessions.

**Implementation.** Current sessions have a fixed 7-day expiry with no idle timeout, no metadata and no user-visible list (lunex.py:311-316, F10). New rules: idle timeout 7 days, absolute expiry 30 days; rotate the session on login and on password change. Change password (signed in) revokes all other sessions. The Profile → Sessions page lists sessions and allows revoke. Lead narrowing: sessions list/revoke endpoints and profile are BE-008; this task adds metadata columns, idle/absolute timeout, change-password-while-signed-in and revoke-others.

**UI behaviour.** Profile → Sessions page: list of sessions with revoke action; Change password form.

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** —  
**Database.** sessions table gains metadata columns (created, last seen, user agent summary or equivalent) and idle and absolute expiry fields (owned by BE).  
**Security.** Session tokens remain digest-only. Cookie stays HttpOnly and SameSite=Strict.

**Tests.**
- Session unused for 7 days is rejected
- Session older than 30 days is rejected even if active
- Password change revokes other sessions and keeps the current one
- Revoke from the list invalidates that session

**Acceptance criteria.**
- [ ] Idle timeout 7 days and absolute expiry 30 days enforced
- [ ] User can list and revoke sessions
- [ ] Change password revokes other sessions (workstream A acceptance)

**Definition of done.** Session rules, endpoints and Sessions page merged and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-009 · Security audit event catalogue and emission

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A2 | 1 | S | `BE-026` | `SEC-014`, `SEC-027` |

**Objective.** Define the catalogue of security-relevant events and emit them to the audit log from the code paths that perform those actions.

**Implementation.** Helpers in api/security/audit.py write events via the BE audit_log table. Events include the security actions named in this document, for example: login success and failure, password change, session revoke, role change, invite sent, erase-contact requested, recording enabled, export started, webhook.signature_failed, compliance.disclosure_missing. Events carry no PII beyond ids. The Settings → Journal page reads them (UI owned by FE). Audit logs are kept 12 months (SEC-013).

**UI behaviour.** Settings → Journal shows security events (FE/UX page).

**Existing files.** `api/lunex.py`  
**New files.** `api/security/audit.py`  
**Endpoints.** —  
**Database.** Uses BE audit_log table; no new table in this task.  
**Security.** Audit rows never contain recipient addresses, SMTP payloads, or reset secrets (principle at lunex.py:390).

**Tests.**
- Each catalogue event is emitted by its trigger action
- Emitted audit rows contain no email address or token

**Acceptance criteria.**
- [ ] Every catalogue event is emitted on its trigger in tests
- [ ] Audit rows have no PII beyond ids

**Definition of done.** Catalogue defined in code, emitters wired, tests pass.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-012 · Structured logging with PII redaction

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A2 | 1 | M | `SEC-001` | `QA-025`, `SEC-039` |

**Objective.** Every log line is structured JSON with request context, and no raw email, phone, token or secret reaches the logs.

**Implementation.** JSON lines to stdout with ts, level, request_id, trace_id, workspace_id, route, status, duration_ms. Redaction filter masks emails (for example c***@d***.fr), phones (reuse dentai/guardrails.py mask_pii), bearer tokens, fields named key, password or token, and slugs or keys in paths. Request and response bodies are never logged. Uvicorn access logs are replaced by this middleware. Cost logs contain no message text (dentai/llm/costs.py principle).

**Existing files.** `api/lunex_server.py`, `dentai/guardrails.py`, `dentai/llm/costs.py`  
**New files.** `api/security/redact.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Demo logs get shared in screenshots and bug reports, so redaction is applied before output.

**Tests.**
- E2E run logs contain 0 raw emails, phones or tokens (grep test)
- Request id present on every line
- Request bodies never appear in logs

**Acceptance criteria.**
- [ ] Logs captured during the E2E run contain 0 raw emails, phones or tokens (workstream A acceptance)

**Definition of done.** Logging middleware and redaction filter merged; grep test in pytest passes.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### UX-003 · Theme mechanism

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A2 | 1 | S | `UX-001` | — |

**Objective.** Light/dark/system theme with no flash and a persisted user setting.

**Implementation.** Inline or external blocking script sets html[data-theme] before first paint from localStorage['lunex.theme'] (light|dark|system), default system with light fallback; ThemeProvider exposes theme and setTheme and listens to prefers-color-scheme changes; meta color-scheme updated. Exposes control for UserMenu (Light/Dark/System). Marketing landing is unaffected (own variables).

**UI behaviour.** Switching theme repaints instantly, persists across reloads.

**Existing files.** `web/index.html`, `web/src/main.jsx`  
**New files.** `web/src/ui/theme/ThemeProvider.jsx`, `web/src/ui/theme/useTheme.js`, `web/public/theme-init.js`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: resolution matrix (stored x system)
- E2E hint for QA: no flash on reload

**Acceptance criteria.**
- [ ] No wrong-theme flash on first paint
- [ ] system follows OS changes live
- [ ] Setting persists and survives reload

**Definition of done.** Hook and provider exported from ui index; documented in gallery.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-029 · Brand assets: wordmark, favicon, remove DentAi mark

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A2 | 1 | S | `UX-001` | `AUD-011` |

**Objective.** Remove DentAi tooth mark from Lunex and align brand assets (15 section 0.3).

**Implementation.** Brand.jsx: Wordmark renders 'lunex.ai' in DM Sans 500, -0.035em, ember in app and marketing; remove tooth Mark from every Lunex surface (Sidebar legacy stays only under LegacyDentAi). New favicon (ember mark on charcoal and a light variant via prefers-color-scheme media in SVG). Unreferenced script fonts are removed from public/ with their licence files unless AUD/PRD keep them; page titles use 'Lunex'.

**Existing files.** `web/src/components/Brand.jsx`, `web/public/favicon.svg`, `web/index.html`, `web/public/lunex-script.ttf`, `web/public/lunex-vibes.ttf`  
**New files.** `web/public/favicon-dark.svg`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Grep test: no tooth Mark import in Lunex routes

**Acceptance criteria.**
- [ ] No DentAi mark visible in any Lunex route
- [ ] Favicon works in light and dark browser UI
- [ ] No unreferenced font assets remain

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### AUD-011 · Remove unused public assets and dead landing CSS

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P2 | A2 | 1 | S | `AUD-007`, `UX-029` | — |

**Objective.** Delete assets and CSS rules that nothing references.

**Implementation.** Remove the unused files: capability-{booking,chat,leads,phone}.webp, story-{garage,home,moving}.jpg, lunex-script.ttf with its licence, lunex-vibes.ttf with its licence (about 1.2 MB total, no reference in src or CSS). Remove dead .service-story-* rules in landing.css lines 545-583. Default is removal of the two script fonts; UX decides whether marketing keeps them (blueprint 02 §11.1 asks for them).

**UI behaviour.** Landing page renders the same as before for every visible section.

**Existing files.** `web/public/capability-booking.webp`, `web/public/capability-chat.webp`, `web/public/capability-leads.webp`, `web/public/capability-phone.webp`, `web/public/story-garage.jpg`, `web/public/story-home.jpg`, `web/public/story-moving.jpg`, `web/public/lunex-script.ttf`, `web/public/lunex-script-license.txt`, `web/public/lunex-vibes.ttf`, `web/public/lunex-vibes-license.txt`, `web/src/components/landing.css`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- grep for each removed file name in web/src and web/public CSS returns nothing
- npm run build succeeds
- Landing page loads with no 404 for any asset

**Acceptance criteria.**
- [ ] None of the removed files is referenced in web/src
- [ ] Build passes
- [ ] About 1.2 MB of public assets is removed

**Definition of done.** Unused assets and dead CSS removed; build green; landing renders unchanged.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-013 · Consolidate status docs and rewrite READMEs

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P2 | A2 | 1 | M | `AUD-008` | — |

**Objective.** Leave one accurate set of docs for the Lunex product.

**Implementation.** Move the five root status docs into docs/. Fix stale counts (TEST_REPORT says 449 and 442; the real count at audit was 455). Rewrite README.md to describe Lunex only and web/README.md (it describes the dental app). Move DentAi-only research from reports/ and research_notes/ into docs/archive/. Keep the Lunex blueprint in reports/lunex-blueprint/.

**Existing files.** `README.md`, `web/README.md`, `PLAN.md`, `PROGRESS.md`, `PRODUCT_STATUS.md`, `TEST_REPORT.md`, `DEMO_GUIDE.md`, `reports/`, `research_notes/`  
**New files.** `docs/archive/`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- grep for '449 passed' and '442 passed' in docs returns nothing
- Every link in README.md resolves to an existing file

**Acceptance criteria.**
- [ ] No stale test count remains in any doc
- [ ] README.md and web/README.md describe Lunex only
- [ ] DentAi-only research is under docs/archive/

**Definition of done.** Docs consolidated under docs/; READMEs accurate; links valid.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-021 · Python lint/format baseline (ruff)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P2 | A2 | 1 | S | `AUD-020` | — |

**Objective.** Add a Python lint and format baseline to the check script.

**Implementation.** Add ruff for lint and format check. The config file location is not fixed by the doc. Run it from scripts/check.sh. Record the baseline counts in docs/baseline.md. Do not reformat files in a way that changes behaviour; this task only applies the baseline.

**Existing files.** `scripts/check.sh`, `requirements-dev.txt`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- ruff check and ruff format --check run from scripts/check.sh

**Acceptance criteria.**
- [ ] scripts/check.sh runs ruff and reports the result
- [ ] Baseline ruff counts are recorded in docs/baseline.md

**Definition of done.** Ruff baseline in check script; counts recorded.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### AUD-022 · Frontend lint baseline (ESLint flat config, react-hooks)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P2 | A2 | 1 | S | `AUD-007` | — |

**Objective.** Add a frontend lint baseline.

**Implementation.** Add ESLint with a flat config and the react-hooks rules. Add a lint script to web/package.json. Run it from scripts/check.sh. Record the baseline count of findings in docs/baseline.md. There are no frontend tests or lint today (S19).

**Existing files.** `web/package.json`, `web/src/`  
**New files.** `web/eslint.config.js`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- npm run lint runs and reports counts
- scripts/check.sh includes the lint step

**Acceptance criteria.**
- [ ] npm run lint exists and runs
- [ ] Baseline finding count is recorded in docs/baseline.md

**Definition of done.** ESLint flat config and lint script in place; baseline recorded.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


<a id="phase-2"></a>

## Phase 2 — Business operations

### BE-016 · Inbox API: views, state, assign, snooze, spam, bulk, delete

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 2 | M | `BE-014`, `BE-007` | `FE-017`, `FE-019`, `QA-013`, `QA-019` |

**Objective.** Serve the Inbox page and make it the product's work queue.

**Implementation.** Endpoints per draft-16 section 6. todo view = state needs_action OR (snoozed AND snoozed_until<=now); mine; all; spam; tests always excluded; counts endpoint; segments endpoint paged; PATCH with If-Match, snooze must be future, 'take' semantics with force flag notifying previous assignee through notification.requested; bulk in one transaction max 100; delete interaction (owner, admin) leaves linked lead/appointment. Staff scope setting 'inbox.staff_scope' (B). Emits interaction.state_changed/assigned/deleted and audit rows for delete.

**Existing files.** —  
**New files.** `lunex/interactions/routes.py`, `lunex/interactions/inbox.py`, `tests/test_inbox_api.py`  
**Endpoints.** `GET /api/v1/w/{ws}/inbox`, `GET /api/v1/w/{ws}/inbox/counts`, `GET /api/v1/w/{ws}/interactions/{id}`, `GET /api/v1/w/{ws}/interactions/{id}/segments`, `PATCH /api/v1/w/{ws}/interactions/{id}`, `POST /api/v1/w/{ws}/interactions/bulk`, `POST /api/v1/w/{ws}/interactions`, `DELETE /api/v1/w/{ws}/interactions/{id}`  
**Database.** Indexes from 0013.  
**Security.** inbox.view/act/interaction.delete caps; staff cannot delete.

**Tests.**
- View semantics table-driven incl. snooze expiry via frozen clock
- Bulk all-or-nothing
- Staff delete 403
- Pagination stable
- Segments paged

**Acceptance criteria.**
- [ ] FE Inbox can be built using only these endpoints

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-018 · Leads service and API

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 2 | M | `BE-017` | `BE-030`, `FE-020`, `WF-012`, `BE-035`, `WF-033`, `QA-013`, `INT-013` |

**Objective.** Contact-linked leads with the open-lead rule, WF stage hook and permission fixes.

**Implementation.** Service: create (409 duplicate with lead_id), open_or_update (used by AI/automation, returns existing open lead for same contact+service_key), update (If-Match; staff edits set priority_source staff), set_stage(tx,ctx,lead_id,to,**args) calling a pluggable guard registered by WF (default permissive map until WF-0xx lands) and emitting lead.stage_changed, delete (owner, admin). List: table and board views, cursor, filters. CSV export keeps formula-injection guard, now owner+admin, audited. Replace silent 100-row truncation. Emits lead.created/updated/assigned/deleted.

**Existing files.** `api/lunex.py (lead routes, export 770-790)`  
**New files.** `lunex/leads/repo.py`, `lunex/leads/service.py`, `lunex/leads/routes.py`, `lunex/leads/export.py`, `tests/test_leads_v1.py`  
**Endpoints.** `GET /api/v1/w/{ws}/leads`, `POST /api/v1/w/{ws}/leads`, `GET /api/v1/w/{ws}/leads/{id}`, `PATCH /api/v1/w/{ws}/leads/{id}`, `DELETE /api/v1/w/{ws}/leads/{id}`, `GET /api/v1/w/{ws}/leads/export.csv`  
**Database.** —  
**Security.** lead.edit / lead.delete / data.export_csv; staff cannot hard-delete or export.

**Tests.**
- Second open lead same contact+service -> 409; different service -> 201
- open_or_update idempotent
- Won lead frees the slot for a new open lead
- CSV formula guard test ported
- Board view returns per-stage pages

**Acceptance criteria.**
- [ ] Existing lead search/export tests ported and green

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-019 · Booking engine v2: capacity groups, buffers, policy provider, requested status ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 2 | L | `BE-017`, `ONB-001` | `BE-020`, `BE-021`, `FE-026`, `QA-006`, `WF-018`, `WF-020`, `AI-006`, `AI-008`, `AI-009`, `ONB-031`, `INT-019` |

**Objective.** Generalise the overlap rule while preserving the atomic check.

**Implementation.** Move the three overlap writers behind engine.reserve(tx,ctx,spec) (BEGIN IMMEDIATE held by Tx(write=True); count overlapping confirmed rows in same capacity_group using blocks_from/blocks_until; allow when count < max_concurrent) and engine.reschedule/cancel/confirm/set_status. availability.py is pure (slots from policy, hours, closures, lead time, horizon, per-day max, DST skip). policy.policy_for(tx,workspace_id,type_key) resolves BookingPolicy from the published receptionist_versions config rules.booking (WF template shapes: duration, buffers, lead_time, horizon, max_per_day, eligible assignees, capacity mode per_assignee|pooled|workspace, max_concurrent) with fallback to a default derived from workspaces.profile (today's single service, capacity 1 business-wide). requested status does not hold capacity; confirm re-checks. Errors: slot_taken with up to 3 nearest suggestions, outside_hours, closed_day, too_soon, beyond_horizon, max_per_day. Admin-only override_rules flag audited. Keep the three concurrency tests green unchanged and add per-assignee and pooled concurrency tests. Postgres plan documented in docstring (exclusion constraint / advisory lock) but not built.

**Existing files.** `api/lunex.py (overlaps 809, save_appointment 978, confirm_public_booking 863, change_managed_booking 945, public_slots 827)`, `tests/test_lunex.py`  
**New files.** `lunex/booking/rules.py`, `lunex/booking/availability.py`, `lunex/booking/engine.py`, `lunex/booking/policy.py`, `tests/test_booking_engine.py`  
**Endpoints.** —  
**Database.** Uses 0014 columns.  
**Security.** Engine is the only writer of appointments (grep test); override_rules needs admin; every status change audited and emitted.

**Tests.**
- Existing three double-booking tests pass
- Two estimators book same time -> both succeed; same estimator -> one 409
- Garage pool max_concurrent 2: third booking 409
- Buffers block neighbours
- requested does not block, confirm after taken -> 409 with suggestions
- DST ambiguity still skipped
- 20-thread race for last slot yields exactly one winner

**Acceptance criteria.**
- [ ] Staff, public and manage-link paths all call engine.reserve
- [ ] No SQL touching appointments outside lunex/booking (lint)

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-020 · Availability, public booking v1 and manage links (expiry, regenerate) (A1 slice) ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 2 | M | `BE-019` | `FE-027`, `FE-031`, `QA-006`, `BE-035`, `AI-005`, `AI-019`, `BE-202`, `QA-016`, `QA-013`, `QA-019`, `INT-014`, `QA-202` |

**Objective.** Caller-facing booking over the new engine with the audit's link fixes.

**Implementation.** Port: public config, slots, booking confirm (creates contact via resolve_or_create, interaction, appointment, WF/lead hooks later), manage view/slots/change/cancel with expected_starts and expected_version. New: manage key expires at ends+24h (410 gone), revocable, regenerate endpoint that sends via notifications (email/SMS) or shows once; customer change cutoff (workspace setting, default 12 h) -> 422 too_late; Idempotency-Key on bookings and requests; every customer change emits appointment.rescheduled/cancelled events and a task for staff instead of only a customer_requests row; response never includes internal ids beyond the appointment shape. Per-link and per-IP rate limits retained. [A1 SLICE] Availability API and manage links with expiry. [Deferred] Public request booking /b and link regeneration (BE-202).

**Existing files.** `api/lunex.py (intake public 689-750, slots 846, bookings 863, booking-management 904-975)`, `web/src/components/LunexIntake.jsx`, `web/src/components/LunexBooking.jsx`  
**New files.** `lunex/booking/manage.py`, `lunex/booking/public_routes.py`, `lunex/booking/routes.py`, `tests/test_public_booking_v1.py`  
**Endpoints.** `GET /api/v1/public/b/{link}`, `POST /api/v1/public/b/{link}/requests`, `GET /api/v1/public/b/{link}/slots`, `POST /api/v1/public/b/{link}/bookings`, `POST /api/v1/public/m/view`, `POST /api/v1/public/m/slots`, `POST /api/v1/public/m/change`, `POST /api/v1/public/m/cancel`, `GET /api/v1/w/{ws}/availability`, `POST /api/v1/w/{ws}/appointments/{id}/manage-link`  
**Database.** booking_management expires/revoked_at.  
**Security.** Key only as digest; key from POST body; 410 on expiry; disabled links 404; rate limits; consent flag required on public booking.

**Tests.**
- Ported stale-reschedule and key tests
- Expired key -> 410
- Same Idempotency-Key twice -> one appointment
- Cutoff enforced
- Regenerate revokes old key
- Slot race on public path yields one 201 one 409

**Acceptance criteria.**
- [ ] Legacy public routes call the same services and keep passing their tests
- [ ] For A1 the criterion is limited to: Availability API and manage links with expiry.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-021 · Staff appointments API, calendar range, ICS builder

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 2 | M | `BE-019` | `BE-030`, `FE-025`, `BE-035`, `SEC-011`, `AI-007`, `INT-016` |

**Objective.** Calendar page backend with filters and no truncation.

**Implementation.** Endpoints per draft-16 section 8: list by range (max 62 days, cursor), create (confirmed or requested), PATCH reschedule/edit, cancel with reason (idempotent), confirm, get with manage-link state, .ics. Staff default assignee filter = mine. ICS builder pure function reused by notifications (VTIMEZONE or UTC, UID stable, SEQUENCE=reschedule_count, METHOD REQUEST/CANCEL). DELETE kept as cancel for legacy only.

**Existing files.** `api/lunex.py (appointments 978-1025)`, `web/src/components/LunexCalendarDownload.jsx`  
**New files.** `lunex/booking/staff_routes.py`, `lunex/booking/ics.py`, `tests/test_appointments_api.py`  
**Endpoints.** `GET /api/v1/w/{ws}/appointments`, `POST /api/v1/w/{ws}/appointments`, `GET /api/v1/w/{ws}/appointments/{id}`, `PATCH /api/v1/w/{ws}/appointments/{id}`, `POST /api/v1/w/{ws}/appointments/{id}/cancel`, `POST /api/v1/w/{ws}/appointments/{id}/confirm`, `GET /api/v1/w/{ws}/appointments/{id}.ics`  
**Database.** —  
**Security.** appointment.edit; staff may cancel/reschedule (preserved) but every change audited with actor.

**Tests.**
- Range query includes far-future rows (fixes audit S14)
- ICS valid and stable across reschedules
- Cancel twice idempotent
- Version conflict returns fresh resource

**Acceptance criteria.**
- [ ] Calendar week view data loads from one request

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-022 · Tasks and notes (migration 0016, service, API)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 2 | M | `BE-011`, `BE-014` | `BE-030`, `FE-016`, `FE-019`, `WF-021`, `WF-029`, `AI-011` |

**Objective.** Follow-up work items and internal notes tied to the record model.

**Implementation.** Tables per draft-17. tasks.create supports dedupe_key (unique among open) so WF effects are idempotent; due_state computed (due_soon 30 min, overdue). complete with result; reopen; list views mine/all/unassigned ordered due_at NULLS LAST. Notes belong to the contact, optional interaction/lead/appointment; mentions create in-app notifications through notifications.request. Emits task.created/updated/completed/reopened, note.created.

**Existing files.** —  
**New files.** `lunex/migrations/0016_tasks_notes.py`, `lunex/tasks/repo.py`, `lunex/tasks/service.py`, `lunex/tasks/routes.py`, `lunex/notes/service.py`, `lunex/notes/routes.py`, `tests/test_tasks_notes.py`  
**Endpoints.** `GET /api/v1/w/{ws}/tasks`, `POST /api/v1/w/{ws}/tasks`, `PATCH /api/v1/w/{ws}/tasks/{id}`, `POST /api/v1/w/{ws}/tasks/{id}/complete`, `POST /api/v1/w/{ws}/tasks/{id}/reopen`, `GET /api/v1/w/{ws}/contacts/{id}/notes`, `POST /api/v1/w/{ws}/notes`, `PATCH /api/v1/w/{ws}/notes/{id}`, `DELETE /api/v1/w/{ws}/notes/{id}`  
**Database.** tasks, notes.  
**Security.** task.edit; only author or owner/admin edit notes; mentions validated against memberships.

**Tests.**
- Dedupe key blocks a second open task, allows after completion
- Overdue computed with frozen clock
- Mention creates one notification
- Cross-tenant link attempt rejected by composite FK

**Acceptance criteria.**
- [ ] Home 'tasks' block can be served from the list endpoint

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-030 · Workspace settings, Home aggregate, global search, analytics port (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P0 | A1 | 2 | S | `BE-018`, `BE-021`, `BE-022` | `FE-015`, `BE-201`, `FE-030`, `FE-028`, `QA-015`, `QA-019` |

**Objective.** Backend for Home and Settings pages.

**Implementation.** GET /w/{ws}/home returns fixed, small, role-aware blocks per draft-16 (needs_action, tasks mine+unassigned for staff, upcoming 7 d, KPIs, setup checklist from onboarding_progress when present). PATCH settings/business with validation (IANA tz, non-overlapping hours, closures), If-Match, audit before/after, emits workspace.updated (resolved at compile time by ONB). Search over contacts and leads (prefix/normalised phone). Analytics ported from legacy with days param and without 100-row truncation. [A1 SLICE] Home aggregate and workspace settings. [Deferred] Global search and analytics port.

**Existing files.** `api/lunex.py (workspace 1082, analytics 1028, profile 558)`  
**New files.** `lunex/workspaces/routes.py`, `lunex/workspaces/home.py`, `lunex/workspaces/search.py`, `lunex/workspaces/settings.py`, `tests/test_home_settings.py`  
**Endpoints.** `GET /api/v1/w/{ws}`, `GET /api/v1/w/{ws}/home`, `GET /api/v1/w/{ws}/settings/business`, `PATCH /api/v1/w/{ws}/settings/business`, `GET /api/v1/w/{ws}/search`, `GET /api/v1/w/{ws}/analytics`  
**Database.** —  
**Security.** settings.business owner/admin; staff Home scoped to mine+unassigned; KPIs workspace-wide per PRD row 1.

**Tests.**
- Staff Home excludes others' tasks
- Hours overlap rejected
- Business change audited and emitted
- Home answers within one request under 100 ms on 5k rows

**Acceptance criteria.**
- [ ] FE Home renders from one call
- [ ] For A1 the criterion is limited to: Home aggregate and workspace settings.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### FE-015 · Home page (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | M | `FE-005`, `FE-008`, `FE-016`, `BE-030`, `UX-019`, `UX-013` | `FE-033`, `FE-201` |

**Objective.** "What needs me now" in five seconds.

**Implementation.** features/home: one GET /home?period= call; blocks rendered independently (BlockBoundary): banner area, À traiter (NeedsActionRow with inline actions reusing inbox/task mutations, 150 ms collapse, polite count announcement), KPI tiles (links reconcile with list query params), Conversations par jour chart (lazy chunk, click filters Inbox by day), Prochains rendez-vous, reasons list (hidden below 5), Mes tâches via TasksList, ChecklistCard pre-live. Period select as ?period=. Staff scoping is server side; usage card hidden without billing capability. Channel-neutral KPI names. Simulated excluded by default. [A1 SLICE] Home with attention list, Mes taches and KPI tiles; no charts. [Deferred] Charts (UX-023).

**UI behaviour.** Single column max 1080; mobile order banner, needs action, KPIs 2x2, upcoming, tasks, chart, reasons. Skeleton per block; per-block ErrorState.

**Existing files.** `web/src/components/LunexAnalytics.jsx`, `web/src/components/LunexWorkspace.jsx`  
**New files.** `web/src/features/home/HomePage.jsx`, `web/src/features/home/blocks/*.jsx`, `web/src/api/home.ts`, `web/src/locales/fr/home.json`, `web/src/locales/en/home.json`  
**Endpoints.** `GET /api/v1/w/{ws}/home`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- One block erroring leaves others
- Inline mark-done decrements count without reload
- Pre-live shows only checklist
- KPI href carries the same filters as the target list

**Acceptance criteria.**
- [ ] Zero-data live workspace shows the specified empty copy
- [ ] SSE interaction.created updates the À traiter count within 2 s
- [ ] Chart chunk loads after first paint and entry stays within budget
- [ ] For A1 the criterion is limited to: Home with attention list, Mes taches and KPI tiles; no charts.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-016 · TasksList component and Tasks panel (no Tasks page)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | M | `FE-003`, `FE-010`, `BE-022`, `UX-019`, `UX-011` | `FE-015`, `FE-018`, `FE-022`, `FE-024` |

**Objective.** One tasks component mounted in four places plus the ?panel=tasks drawer, per decision L3.

**Implementation.** features/tasks: TasksList({scope:{assignee,leadId,contactId,interactionId},limit,density,showAssigneeFilter}), useTasks, useCompleteTask (optimistic, Undo calls reopen), useCreateTask (Dialog: titre, échéance, assigné, context-linked, Idempotency-Key), TasksPanel as 640 px Drawer at ?panel=tasks over Home with filters Moi/Tous and En retard/Aujourd'hui/À venir/Terminées, grouped by due day, bulk complete. Overdue conveyed by icon plus word. No /tasks route and no nav item; a one-line manifest entry could mount the same component later.

**UI behaviour.** Row: checkbox, title, contact/lead chip, due (danger plus icon plus word when overdue), assignee avatar. Mobile panel is a full-screen Sheet.

**Existing files.** —  
**New files.** `web/src/features/tasks/TasksList.jsx`, `web/src/features/tasks/TasksPanel.jsx`, `web/src/features/tasks/TaskCreateDialog.jsx`, `web/src/api/tasks.ts`, `web/src/locales/fr/tasks.json`, `web/src/locales/en/tasks.json`  
**Endpoints.** `GET /api/v1/w/{ws}/tasks`, `POST /api/v1/w/{ws}/tasks`, `PATCH /api/v1/w/{ws}/tasks/{id}`, `POST /api/v1/w/{ws}/tasks/{id}/complete`, `POST /api/v1/w/{ws}/tasks/{id}/reopen`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Complete is optimistic and Undo reopens
- Scope props build the right query
- Panel opens from ?panel=tasks cold
- No route /tasks exists

**Acceptance criteria.**
- [ ] Task can be completed from Home, inbox rail, lead drawer and contact page
- [ ] Completing announces via live region
- [ ] Staff Moi/Tous toggle absent

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-017 · Inbox list: views, filters, search, bulk, keyboard, realtime (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | M | `FE-010`, `BE-016`, `UX-020`, `UX-017`, `UX-028` | `FE-018`, `PRD-006`, `FE-033`, `FE-201`, `SEC-016`, `QA-201` |

**Objective.** The Inbox list that all triage starts from.

**Implementation.** features/inbox: ViewTabs (todo, mine, all, spam; staff default mine), channel filter, SearchInput (300 ms, min 2 chars), useInfiniteList(GET /inbox), virtualised above ~100 rows, InboxRow roving tabindex (arrows, Enter, Esc), bulk selection bar (POST /interactions/bulk, all-or-nothing, shows failed list), "1 nouveau" pill when scrolled, count badge sync. Five states with specified copy. Test-console interactions never shown. Simulé badge and channel icon map. [A1 SLICE] Inbox list with views, filters and search; polling refresh. [Deferred] Bulk actions, keyboard shortcuts, realtime (FE-007).

**UI behaviour.** >=1280 list 400 px plus detail; 1024-1279 list plus Drawer; <768 list then full-screen Sheet.

**Existing files.** `web/src/components/LunexWorkspace.jsx`  
**New files.** `web/src/features/inbox/InboxPage.jsx`, `web/src/features/inbox/InboxList.jsx`, `web/src/features/inbox/InboxFilters.jsx`, `web/src/features/inbox/BulkBar.jsx`, `web/src/api/inbox.ts`, `web/src/locales/fr/inbox.json`, `web/src/locales/en/inbox.json`  
**Endpoints.** `GET /api/v1/w/{ws}/inbox`, `POST /api/v1/w/{ws}/interactions/bulk`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- View tabs map to the query
- Keyboard navigation and Enter opens ?item=
- New row pill appears when scrolled
- Bulk partial failure display

**Acceptance criteria.**
- [ ] Staff lands on mine
- [ ] Empty todo shows "Tout est traité"
- [ ] 200-row list scrolls without layout shift (virtualised)
- [ ] For A1 the criterion is limited to: Inbox list with views, filters and search; polling refresh.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-018 · Conversation detail: summary, fields, transcript, rail, mobile sheet (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | M | `FE-017`, `FE-016`, `BE-014`, `UX-019`, `UX-011` | `FE-019` |

**Objective.** Readable, actionable interaction detail.

**Implementation.** InboxDetail loads GET /interactions/{id}; transcript segments paged via /segments?after_seq; SummaryCard, FieldGrid with InlineEdit for extracted fields, TranscriptView with keyboard Aller à, AudioPlayer only if recording.available (simulated: "Appel simulé — pas d'enregistrement"), right rail (contact, lead, appointment, TasksList by interaction, notes, "Pourquoi cette réponse ?" placeholder gated by AI task). 404 copy. Mobile accordions and sticky action bar (tel: Rappeler, Traité). [A1 SLICE] Conversation detail with summary, fields, transcript and rail. [Deferred] Mobile sheet and audio.

**Existing files.** —  
**New files.** `web/src/features/inbox/InboxDetail.jsx`, `web/src/features/inbox/DetailRail.jsx`, `web/src/features/inbox/TranscriptPane.jsx`  
**Endpoints.** `GET /api/v1/w/{ws}/interactions/{id}`, `GET /api/v1/w/{ws}/interactions/{id}/segments`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Long transcript pages in
- Item 404 state
- Simulated call shows no player
- Rail shows linked lead and appointment

**Acceptance criteria.**
- [ ] Pasting ?item= opens detail directly
- [ ] Transcript is a labelled list; audio keyboard works
- [ ] Detail layout switches per breakpoint
- [ ] For A1 the criterion is limited to: Conversation detail with summary, fields, transcript and rail.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-019 · Inbox actions: done, assign, snooze, spam, delete, notes with undo (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | S | `FE-018`, `BE-022`, `BE-016` | `FE-201` |

**Objective.** All write actions of the Inbox.

**Implementation.** useInboxActions: PATCH /interactions/{id} with If-Match (state, assignee, snooze_until, spam, summary, next_step); optimistic Marquer traité with Undo toast 5 s and auto-advance; taking an item assigned to another asks to confirm then retries with ?force=true; snooze picker; delete (capability interaction.delete) ConfirmDialog stating permanence; POST /notes composer with mentions; feedback up/down. 409 handling per plan. [A1 SLICE] Inbox actions: done, assign, notes with undo. [Deferred] Snooze, spam and delete.

**Existing files.** —  
**New files.** `web/src/features/inbox/useInboxActions.ts`, `web/src/features/inbox/SnoozeMenu.jsx`, `web/src/features/inbox/NoteComposer.jsx`  
**Endpoints.** `PATCH /api/v1/w/{ws}/interactions/{id}`, `DELETE /api/v1/w/{ws}/interactions/{id}`, `POST /api/v1/w/{ws}/notes`, `POST /api/v1/w/{ws}/interactions/{id}/feedback`  
**Database.** —  
**Security.** Delete control hidden without capability and still server-enforced; note body rendered as text only.

**Tests.**
- Mark done optimistic then Undo
- Version conflict refetches
- Delete hidden for staff
- Force-assign confirmation

**Acceptance criteria.**
- [ ] Marking done advances focus to next row
- [ ] Undo within 5 s restores state
- [ ] Staff cannot see Supprimer
- [ ] For A1 the criterion is limited to: Inbox actions: done, assign, notes with undo.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-020 · Leads table and filters (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | S | `FE-010`, `BE-018`, `UX-017`, `UX-014` | `FE-021`, `FE-022`, `FE-033` |

**Objective.** Leads list view with filters and export.

**Implementation.** features/leads LeadsPage with SegmentedControl view=table|board in the URL, DataTable server-ordered with cursor load-more, filters stage/owner/service/q, StageBadge with template labels from workspace config, qualification badge, stale suggestion from API flag, CSV export (data.export_csv) via blob download. Empty, filtered-empty, error states. Mobile card list. [A1 SLICE] Leads table with filters. [Deferred] Saved views.

**Existing files.** `web/src/components/LunexWorkspace.jsx`  
**New files.** `web/src/features/leads/LeadsPage.jsx`, `web/src/features/leads/LeadsTable.jsx`, `web/src/features/leads/LeadFilters.jsx`, `web/src/api/leads.ts`, `web/src/locales/fr/leads.json`, `web/src/locales/en/leads.json`  
**Endpoints.** `GET /api/v1/w/{ws}/leads`, `GET /api/v1/w/{ws}/leads/export.csv`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Filters round-trip through URL
- Export hidden for staff
- Stale suggestion renders from flag

**Acceptance criteria.**
- [ ] Table and board share filters
- [ ] Mobile renders cards not a table
- [ ] Export downloads a CSV for owner
- [ ] For A1 the criterion is limited to: Leads table with filters.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-021 · Kanban board and Won/Lost dialogs (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | M | `FE-020`, `UX-020`, `WF-012` | — |

**Objective.** Board view with accessible drag and rule-aware stage moves.

**Implementation.** LeadsBoard using UX KanbanBoard: GET /leads?view=board per-stage pages (25, load more per column). onDropToColumn and "Déplacer vers…" menu call POST /leads/{id}/stage; Won dialog (optional value, keep appointments), Lost dialog (reason from template, note for Autre, cancel appointments checkbox default on); optimistic move, snap back on 409 with the server message in words; Won/Lost leave the board after 24 h. Keyboard drag with announcements. Mobile one column per screen. [A1 SLICE] Kanban with stage move and Won/Lost dialog. [Deferred] Bulk move and swimlanes.

**Existing files.** —  
**New files.** `web/src/features/leads/LeadsBoard.jsx`, `web/src/features/leads/WonLostDialogs.jsx`, `web/src/features/leads/useLeadStage.ts`  
**Endpoints.** `GET /api/v1/w/{ws}/leads?view=board`, `POST /api/v1/w/{ws}/leads/{id}/stage`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Invalid transition snaps back and shows message
- Lost requires reason
- Keyboard move announced
- Board value sums labelled estimation

**Acceptance criteria.**
- [ ] A rejected drop returns the card to its column
- [ ] Lost with cancel-appointments calls the stage endpoint once with the flag
- [ ] Board has no Won/Lost columns
- [ ] For A1 the criterion is limited to: Kanban with stage move and Won/Lost dialog.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-022 · Lead drawer and create dialog

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | M | `FE-020`, `FE-016`, `FE-009`, `UX-011` | `QA-013` |

**Objective.** Lead detail and creation.

**Implementation.** ?lead= Drawer with tabs Aperçu and Activité; InlineEdit fields PATCH with If-Match; contact block, appointments, TasksList by lead_id, notes, timeline; assignee select. + Prospect dialog (contact search or new, service, note) with Idempotency-Key; 409 duplicate shows "Ouvrir l'existant" using details.lead_id. Delete only with lead.delete.

**Existing files.** —  
**New files.** `web/src/features/leads/LeadDrawer.jsx`, `web/src/features/leads/LeadCreateDialog.jsx`, `web/src/features/leads/schemas.ts`  
**Endpoints.** `GET /api/v1/w/{ws}/leads/{id}`, `PATCH /api/v1/w/{ws}/leads/{id}`, `POST /api/v1/w/{ws}/leads`, `DELETE /api/v1/w/{ws}/leads/{id}`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Duplicate create offers open existing
- Stale version shows conflict toast
- Deep link opens drawer

**Acceptance criteria.**
- [ ] Double-click Create makes one lead
- [ ] Staff cannot see Supprimer
- [ ] Drawer closes with Esc and focus returns

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-025 · Calendar views: week, day, list (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | M | `FE-010`, `BE-021`, `UX-021` | `FE-026`, `FE-033`, `FE-202`, `QA-017` |

**Objective.** Staff agenda.

**Implementation.** features/calendar CalendarPage with ?view=week|day|list&date=&assignee=; range queries GET /appointments?from&to (prefetch adjacent weeks), workspace timezone label, member filter, closed-hours hatching from workspace hours, EventBlock status styling for requested/confirmed/cancelled/completed/no_show (labels from vocab per L2), receptionist-booked marker, mobile default list grouped by day. Empty week state and error retry. [A1 SLICE] Week and list calendar. [Deferred] Day view and drag-reschedule.

**Existing files.** `web/src/components/LunexCalendarDownload.jsx`, `web/src/components/LunexWorkspace.jsx`  
**New files.** `web/src/features/calendar/CalendarPage.jsx`, `web/src/features/calendar/CalendarViews.jsx`, `web/src/api/appointments.ts`, `web/src/locales/fr/calendar.json`, `web/src/locales/en/calendar.json`  
**Endpoints.** `GET /api/v1/w/{ws}/appointments`, `GET /api/v1/w/{ws}/appointments/{id}.ics`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Week range boundaries in workspace timezone across DST
- Mobile defaults to list
- Cancelled event struck through

**Acceptance criteria.**
- [ ] Appointments near midnight render on the workspace-local day
- [ ] Grid has role grid and full text labels per event
- [ ] Staff default assignee=me
- [ ] For A1 the criterion is limited to: Week and list calendar.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-026 · Appointment drawer and actions (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | M | `FE-025`, `BE-019`, `WF-018` | `FE-027`, `FE-202` |

**Objective.** Reschedule, cancel, confirm and mark outcomes.

**Implementation.** ?appt= Drawer: details, contact, lead, manage-link status, notes. Reschedule by drag and by keyboard (Reprogrammer, arrows move 30 min with live announcements) via PATCH If-Match; 409 slot_taken snaps back with suggestions; override_rules only when the error says it is overridable, behind ConfirmDialog. Cancel Dialog (reason, notify customer shown as simulated message with exact preview) via POST /cancel. Confirm requested via POST /confirm. Mark completed or no_show via the WF endpoint. Undo toast for reschedule. Regenerate manage link (once-shown key). [A1 SLICE] Appointment drawer with confirm, reschedule, cancel, complete, no-show. [Deferred] History and reminder controls.

**Existing files.** —  
**New files.** `web/src/features/calendar/AppointmentDrawer.jsx`, `web/src/features/calendar/CancelDialog.jsx`, `web/src/features/calendar/useAppointmentActions.ts`  
**Endpoints.** `PATCH /api/v1/w/{ws}/appointments/{id}`, `POST /api/v1/w/{ws}/appointments/{id}/cancel`, `POST /api/v1/w/{ws}/appointments/{id}/confirm`, `POST /api/v1/w/{ws}/appointments/{id}/status`, `POST /api/v1/w/{ws}/appointments/{id}/manage-link`  
**Database.** —  
**Security.** Manage-link key displayed once, never stored in client state beyond the dialog.

**Tests.**
- Slot taken snaps back
- Keyboard reschedule announces
- Cancel preview text equals API preview
- Requested shows Confirmer

**Acceptance criteria.**
- [ ] Concurrent change by another user shows conflict and refreshed time
- [ ] Undo restores the previous start
- [ ] Completed and no_show actions only offered on past appointments
- [ ] For A1 the criterion is limited to: Appointment drawer with confirm, reschedule, cancel, complete, no-show.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-027 · New appointment dialog with availability picker

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | M | `FE-026`, `BE-020` | — |

**Objective.** Create appointments by hand.

**Implementation.** + Rendez-vous Dialog: contact (search or inline new), service/type_key, assignee, date, slot buttons from GET /availability (workspace tz), location, notes; submit with Idempotency-Key; 409 slot_taken refreshes slots; status confirmed or requested; link to Disponibilités (Réceptionniste → Rendez-vous, hidden without capability).

**Existing files.** —  
**New files.** `web/src/features/calendar/AppointmentDialog.jsx`, `web/src/api/availability.ts`  
**Endpoints.** `GET /api/v1/w/{ws}/availability`, `POST /api/v1/w/{ws}/appointments`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Slots shown in workspace tz
- Double submit creates once
- Slot taken refreshes list

**Acceptance criteria.**
- [ ] No slots shows the specified message and a callback task shortcut
- [ ] Created appointment appears in the open calendar without reload

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-031 · Manage-booking page /m (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 2 | S | `FE-006`, `BE-020`, `UX-025` | `FE-032` |

**Objective.** Caller self-service page on the public API.

**Implementation.** features/public/ManageBookingPage: key read from URL fragment (never sent to analytics, removed from history after load), summary in business timezone with label, reschedule (days then slot chips then confirm), cancel dialog, ics download (reuse LunexCalendarDownload), invalid/expired/cancelled/too-late/no-slots states with specified copy, callback request fallback. noindex and generic title; lang from link, FR/EN switch. Own small bundle without the workspace shell. [A1 SLICE] Manage-booking page with reschedule and cancel. [Deferred] Link regeneration messaging.

**Existing files.** `web/src/components/LunexBooking.jsx`, `web/src/components/LunexCalendarDownload.jsx`  
**New files.** `web/src/features/public/ManageBookingPage.jsx`, `web/src/api/public.ts`, `web/src/locales/fr/public.json`, `web/src/locales/en/public.json`  
**Endpoints.** `GET /api/v1/public/bookings (by key)`, `POST /api/v1/public/bookings/reschedule`, `POST /api/v1/public/bookings/cancel`  
**Database.** —  
**Security.** Key only in fragment and Authorization-style header; referrer none; no analytics; same message for invalid and expired links.

**Tests.**
- Invalid key shows the generic message
- Too-late state shows phone
- Key not present in any request URL

**Acceptance criteria.**
- [ ] Works at 375 px with 44 px targets
- [ ] Page chunk within the public budget
- [ ] Invalid and revoked links are indistinguishable
- [ ] For A1 the criterion is limited to: Manage-booking page with reschedule and cancel.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### QA-006 · Booking concurrency and double-booking tests (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P0 | A1 | 2 | M | `BE-019`, `BE-020`, `QA-003`, `QA-002` | — |

**Objective.** Show the engine never oversells a slot under parallel callers over SQLite WAL.

**Implementation.** Scenarios using a real file DB (not :memory:) and threads plus a multiprocessing variant: N=20 parallel public bookings for one slot (capacity 1) gives exactly 1 success and 19 slot_taken; capacity group of 2; buffer overlap between different appointment types; staff booking racing public booking; reschedule into a slot being booked; cancel and rebook race; the same Idempotency-Key replayed 10 times concurrently creates one appointment; offered-slot token expiry (AI-005) and slot_not_offered for forged tokens (AI-006); DB busy path returns a retryable error, not a 500. After each test run an invariant checker: no two overlapping confirmed appointments beyond capacity, every appointment has an event row. [A1 SLICE] Concurrent booking and double-booking tests. [Deferred] Property-based stress.

**Existing files.** —  
**New files.** `tests/lunex/booking/test_concurrency.py`, `tests/lunex/booking/test_capacity.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Repeat each race 25 times per CI run
- Invariant checker runs after every test in the module

**Acceptance criteria.**
- [ ] 0 double bookings in 25 repetitions of every race
- [ ] Replayed idempotency key returns the identical confirmation_code
- [ ] SQLITE_BUSY never surfaces as HTTP 500
- [ ] For A1 the criterion is limited to: Concurrent booking and double-booking tests.

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### UX-017 · DataTable (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 2 | M | `UX-008`, `UX-013` | `FE-017`, `FE-020`, `FE-023`, `UX-027`, `UX-201` |

**Objective.** Implement 15 section 7.1 on TanStack Table.

**Implementation.** Sticky header with aria-sort, 44px rows, no zebra, hover/selected, row click opens drawer while first cell is the real link, hover/focus checkboxes and bulk bar, right-aligned tabular numeric columns, truncation with tooltip, em-dash for empty, sticky first column, inner horizontal scroll, card-list rendering below 768 (primary + 2 secondary fields via column meta), virtualisation above 200 rows (tanstack-virtual), built-in empty/loading/error slots. Add @tanstack/react-table dependency (D-UX-3). [A1 SLICE] Table with sort, selection and empty/loading states. [Deferred] Column chooser, virtualisation and bulk bar.

**UI behaviour.** Tables become card lists on phones.

**Existing files.** —  
**New files.** `web/src/ui/composites/DataTable.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: selection, sorting, aria
- axe
- Perf: 1000 rows scroll

**Acceptance criteria.**
- [ ] Row opens via keyboard Enter on first cell
- [ ] Card list at <768 shows same data
- [ ] 1000 rows scroll without jank
- [ ] For A1 the criterion is limited to: Table with sort, selection and empty/loading states.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-020 · InboxRow, LeadCard, KanbanBoard (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 2 | M | `UX-014`, `UX-028` | `FE-017`, `FE-021`, `UX-027` |

**Objective.** Implement list rows and Kanban (15 sections 6.6, 7.4).

**Implementation.** InboxRow 72px with unread weight + aria-label, needs-action dot with text, outcome chips, assignee avatar, selected state; LeadCard with next-step state; KanbanBoard 280px columns, header count + estimated sum, dnd-kit pointer and keyboard drag with announcements, 'Deplacer vers...' menu on each card, drop-rejected snap-back callback, mobile single-column snap with column selector, onDropToColumn returns a promise so FE can open reason dialogs and cancel. [A1 SLICE] InboxRow, LeadCard and KanbanBoard with drag and keyboard move. [Deferred] Density variants and animations.

**Existing files.** —  
**New files.** `web/src/ui/composites/InboxRow.jsx`, `web/src/ui/composites/LeadCard.jsx`, `web/src/ui/composites/KanbanBoard.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: keyboard drag path
- axe

**Acceptance criteria.**
- [ ] Card can be moved with keyboard only and via menu
- [ ] Cancelled drop returns card to origin
- [ ] Mobile shows one column per screen
- [ ] For A1 the criterion is limited to: InboxRow, LeadCard and KanbanBoard with drag and keyboard move.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-021 · Calendar components (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 2 | M | `UX-014`, `UX-005` | `FE-025`, `UX-027`, `UX-201` |

**Objective.** Implement 15 section 7.5: WeekGrid, DayView, ListView, EventBlock.

**Implementation.** CSS-grid week with workspace hours padded to whole hours, 24px per 30 min, hatched closed hours, now-line, overlap splitting with +n overflow, role=grid with full-text event labels, AI marker with tooltip, cancelled style, keyboard move by 30 min with live announcement, onMove callback returning a promise (snap back on conflict), team-member columns in day view, list view grouped by day. Pure presentational; data and tz supplied by props. [A1 SLICE] Week/day/list calendar primitives. [Deferred] Month view and drag-resize.

**Existing files.** —  
**New files.** `web/src/ui/composites/calendar/WeekGrid.jsx`, `web/src/ui/composites/calendar/DayView.jsx`, `web/src/ui/composites/calendar/AgendaList.jsx`, `web/src/ui/composites/EventBlock.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: overlap layout algorithm
- axe

**Acceptance criteria.**
- [ ] Overlapping events never hide each other
- [ ] Event keyboard reschedule announced
- [ ] Closed hours hatched with legend
- [ ] For A1 the criterion is limited to: Week/day/list calendar primitives.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-025 · PublicShell and accent validator (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P0 | A1 | 2 | S | `UX-002` | `FE-031`, `UX-027`, `FE-032` |

**Objective.** Implement 15 section 11 customer-facing shell.

**Implementation.** PublicShell: business name header, optional FR/EN switch, single column <=480, public-body 16px, 44px controls, footer 'Propulse par Lunex - Confidentialite', light default following prefers-color-scheme, noindex helper. ChatThread (role=log, polite, assistant bubbles surface-2, customer brand-tint, static typing text, inline retry, AI disclosure header, tool-result KeyValue card). accent.js validates a business accent (on-accent 4.5:1, accent 3:1 on white) else falls back to ember (P1 usage). Used by FE for /b, /m, /c. [A1 SLICE] PublicShell and accent validator. [Deferred] Theme variants.

**UI behaviour.** Widget and booking pages look like the business, not like the app.

**Existing files.** `web/src/components/LunexIntake.jsx`, `web/src/components/LunexBooking.jsx`, `web/src/components/LunexChat.jsx`  
**New files.** `web/src/ui/composites/PublicShell.jsx`, `web/src/ui/composites/ChatThread.jsx`, `web/src/ui/lib/accent.js`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: accent validator
- axe
- 320px reflow

**Acceptance criteria.**
- [ ] Shell renders at 320 px without horizontal scroll
- [ ] ChatThread announces new assistant messages once
- [ ] Accent validator rejects low-contrast colours
- [ ] For A1 the criterion is limited to: PublicShell and accent validator.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### WF-002 · Moving template (reference, FR/EN)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 2 | M | `WF-001` | `WF-034` |

**Objective.** Author the moving industry template, the reference template with the deepest coverage, in French and English.

**Implementation.** Content from section 5.11.1: 8 services (estimate_visit, video_estimate, local_move, long_distance_move, small_move, furniture_lift, packing, storage with storage disabled by default); 12 questions with required flags and service filters; required fields for qualification (name, phone, move_date, origin_postcode, origin_address, destination_address, housing_size); lead stages Nouveau, Contacté, Visite planifiée, Devis envoyé, Gagné, Perdu; 3 appointment types (estimate_visit 45 min + 30 min buffer, lead 24 h, horizon 14 d, 4 per day per estimator, per_assignee, track outcome, reminder 24 h; video_estimate remote 30 min; move_day staff_only 480 min, not AI-bookable); 6 reasons; extra lost reason date_taken; scoring signals and disqualifiers; FR and EN urgent keywords and rules; follow-ups (prepare quote 2 bd after visit, quote follow-ups 3 and 7 days, stale 30 days); greeting FR and EN; suggested FAQs; 5 test scenarios. Demo price: Rhone Moving visit credited €35 (3500 cents).

**UI behaviour.** Selecting Moving in the onboarding industry picker shows these questions, stage labels and appointment types.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/templates/data/moving.json`  
**Endpoints.** —  
**Database.** —  
**Security.** All FAQs ship with status suggested and are excluded from the live prompt until the owner confirms. No price is stated for quote services.

**Tests.**
- Template passes schema validation (WF-001) and linter (WF-008) with zero errors
- Every referenced key resolves: service to appointment type, signal field to question, key_detail to question
- Every FAQ has status suggested
- Each of the 5 test scenarios has fr and en opening lines

**Acceptance criteria.**
- [ ] moving.json validates against the schema and passes the linter
- [ ] The template defines 8 services, 12 questions, 3 appointment types and 6 reasons
- [ ] Required qualification fields are exactly name, phone, move_date, origin_postcode, origin_address, destination_address, housing_size
- [ ] Every user-facing string has fr and en

**Definition of done.** moving.json committed, linter green, reviewed for FR/EN parity and marked as the reference in its test file.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-003 · Garage template (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 2 | S | `WF-001` | `WF-034`, `WF-202` |

**Objective.** Author the automotive garage template with the workshop booking, pooled bay capacity and safety scripts.

**Implementation.** Content from section 5.11.2: 8 services (brake_inspection fixed €39 30 min demo price; oil_service from €85 60 min; diagnostic; tyres; timing_belt and repair_other as callback_first quotes; bodywork disabled; pre_ct_check needs_review). 9 questions, with problem and drivable required for repair and diagnostic. Stages Nouveau, Contacté, RDV atelier, Devis envoyé, Gagné, Perdu. Appointment types: workshop_dropoff at_premises, pooled capacity max_concurrent = bays (default 2), lead 2 h, horizon 14 d, reminders 24 h and 2 h; diagnostic_slot pooled 60 min; tow_in staff_only. Reasons, scoring signals, FR/EN urgent keywords, safety scripts unsafe_vehicle and motorway, rules, follow-ups (quote follow-ups 2 and 5 days, stale 21 days), greeting, suggested FAQs, test scenarios. [A1 SLICE] Garage template, light content. [Deferred] Full content.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/templates/data/garage.json`  
**Endpoints.** —  
**Database.** —  
**Security.** Safety scripts are fixed text. The motorway script is marked to verify and must not ship as final before legal or owner confirmation.

**Tests.**
- Linter passes for garage.json
- Pooled capacity bays default to 2 and max_concurrent is at least 1
- Escalation rules reference only defined targets

**Acceptance criteria.**
- [ ] garage.json validates and passes the linter
- [ ] Workshop appointment type uses pooled capacity with max_concurrent = bays
- [ ] The motorway safety script carries needs_review or to-verify flag
- [ ] For A1 the criterion is limited to: Garage template, light content.

**Definition of done.** garage.json committed with needs_review flags on unverified scripts, linter green.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-004 · Home services template with safety scripts (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 2 | S | `WF-001` | `WF-034`, `WF-202` |

**Objective.** Author the home services template (plumbing, heating, electrical) with emergency routing and gas and electrical safety scripts.

**Implementation.** Content from section 5.11.3: services emergency_callout (fixed €75 callout, demo), repair, boiler_service (needs_review), water_heater, heat_pump, bathroom (quote, estimate_visit), electrical. 9 questions including urgency and problem_type. Stages include Intervention planifiée. Appointment types: intervention (60 min, buffer 30, lead 2 h, horizon 7 d, per technician, reminders 24 h and 2 h, track outcome), maintenance_visit, estimate_visit. Emergency rule: urgency maintenant or urgent keyword means no slot offer and transfer to on-call if set, else urgent callback within 15 min. Safety scripts gas, electric_danger and water, each run before any transfer. price_disclosure_note set to to-verify. Follow-ups, stale 30 days, no automated maintenance reminders, FAQs suggested, test scenarios. [A1 SLICE] Home services template, light content with safety scripts. [Deferred] Full content.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/templates/data/home_services.json`  
**Endpoints.** —  
**Database.** —  
**Security.** Safety scripts run before any other action. Emergency phone numbers in scripts must be verified before launch and flagged. No marketing or maintenance outreach messages.

**Tests.**
- Gas keyword returns the gas safety script before any other action (unit test on the template's safety table)
- urgency maintenant produces no slot offer in the rule data
- Linter passes; price_disclosure_note is non-empty and flagged to verify

**Acceptance criteria.**
- [ ] home_services.json validates and passes the linter
- [ ] Gas, electric_danger and water safety scripts exist with fr and en text and a verify flag
- [ ] The template contains no automated maintenance-reminder rule
- [ ] For A1 the criterion is limited to: Home services template, light content with safety scripts.

**Definition of done.** home_services.json committed; unverified numbers and legal wording flagged in the file; linter green.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-011 · Business-time and callback-promise helper (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 2 | S | — | `WF-023`, `WF-021`, `AI-011`, `WF-024` |

**Objective.** Pure helper that computes due times in business time, wall-clock time and the callback promise text.

**Implementation.** Minutes counted only inside workspace opening hours, skipping closed weekdays and closed_dates, in the workspace IANA timezone, DST-safe, reusing is_open_date. Wall-clock mode for urgent priority, F3 urgent callbacks and reminders. callback_promise(now) returns {due_at, phrase_fr, phrase_en} using end_of_business_day with a 60-minute minimum rule; the AI uses the same function so the promise matches the task due time. Overdue helper: due_soon within 30 min, overdue after due_at. Midnight close (closes=24) supported. Pure, no DB access, no clock reads (clock is passed in). [A1 SLICE] Business-time and callback-promise helper. [Deferred] None.

**UI behaviour.** Due-date chip shows the same due time the caller was promised.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/business_time.py`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Friday 17:30 with 120 min business SLA and 09:00-18:00 Mon-Fri is due Monday 10:30 local
- Due time is correct across a DST change weekend (property-based)
- closes=24 is handled
- callback_promise returns the same due_at as the task calculation for the same now

**Acceptance criteria.**
- [ ] Friday 17:30 lead with 120 min first-contact SLA is due Monday 10:30 local, including across a DST change
- [ ] Same inputs give the same output with a frozen clock
- [ ] callback_promise returns fr and en phrases and a due_at
- [ ] For A1 the criterion is limited to: Business-time and callback-promise helper.

**Definition of done.** Module with property-based tests merged; no imports of DB or clock modules.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-012 · Lead stage machine and stage endpoint (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 2 | S | `BE-018` | `FE-021`, `WF-014`, `QA-007`, `WF-028` |

**Objective.** Enforce the lead stage transition table with guards, side effects and timeline entries, exposed through one stage endpoint.

**Implementation.** Pure transition table from section 5.3 (new, contacted, visit_planned, quote_sent, won, lost, with reopen from won or lost). Anything not listed is rejected with 409 invalid_transition. lost requires lost_reason; lost_note required when reason is other; future appointments prompt cancel with default checked. won takes optional value and reason; sets customer_since if empty. Reopen (owner or admin) rejects with 409 open_lead_exists when another open lead exists for the same contact and service_key. Stage changes write stage_changed_at and timeline entries. Replaces save_lead free status writes. Body: {to, lost_reason?, lost_note?, value_cents?, won_reason?, quote_cents?, cancel_appointments?}. [A1 SLICE] Stage machine and endpoint. [Deferred] None.

**UI behaviour.** Stage drag on the Leads board opens the reason dialog for lost; the won dialog asks about future appointments.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/rules/lead_stages.py`  
**Endpoints.** `POST /api/v1/leads/{id}/stage`  
**Database.** leads: stage_changed_at, closed_at, first_contacted_at, visit_planned_at, quote_sent_at, qualified_at, won_reason, lost_note, quote_cents, quote_valid_until. value_cents needs a column (not in the blueprint list, see notes). Replace UNIQUE(business, contact) with one open lead per (contact, service_key) (BE migration 14).  
**Security.** Staff can move stages; reopen is owner or admin only. Stage changes are audited.

**Tests.**
- Every listed transition succeeds; every unlisted transition returns 409 invalid_transition
- lost without reason is refused
- reopen with another open lead returns 409 open_lead_exists with that lead id
- Automatic revert and manual stage set produce different timeline sources

**Acceptance criteria.**
- [ ] A lead cannot reach lost without a reason
- [ ] Reopening a lead when another open lead exists for the same contact and service returns 409 open_lead_exists
- [ ] Transitions outside the table return 409 invalid_transition
- [ ] For A1 the criterion is limited to: Stage machine and endpoint.

**Definition of done.** Pure table tested exhaustively; endpoint merged; Lead save path uses the stage machine.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-014 · Post-interaction outcome processor

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 2 | L | `WF-012`, `WF-013`, `WF-016`, `BE-023`, `AI-001` | `QA-007`, `AI-006`, `AI-010`, `AI-022`, `WF-035` |

**Objective.** Turn each finished interaction (call, chat, form, booking, manual) into contact, lead, qualification, assignment, state and task changes in one idempotent pass.

**Implementation.** Trigger interaction.processed (after AI extraction for phone and chat; immediate for form, public booking and manual). Steps: spam or test check (stored, no records); contact match by E.164 phone then email; create contact (flag phone_masked if withheld) or existing-customer path (WF-015); intent by service_key: info only, unanswered question (W13 gap plus callback task), or service, quote or booking; lead upsert keyed by (contact, service_key); answers merged with source=ai never replacing source=staff, conflicting AI values set needs_review; qualification; assignment; interaction outcome and state; first_contact task when no appointment was booked; notifications. process_outcome(extraction) is owned by WF; AI returns the Extraction and BE owns repositories. Effects vocabulary is closed: create_task, complete_tasks, set_lead_stage, set_lead_fields, assign, set_interaction_state, schedule_job, cancel_jobs, request_notification, add_timeline_entry, record_gap_occurrence. Every handler is idempotent via dedupe keys. Lead note: the Extraction contract is defined here; AI-021 implements against it.

**UI behaviour.** Inbox row shows the outcome and state produced by the processor.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/outcome.py`, `api/lunex/workflows/handlers.py`, `api/lunex/workflows/effects.py`  
**Endpoints.** —  
**Database.** Interactions: outcome, state, is_test, is_spam (columns requested from BE). Timeline entries table (requested from BE).  
**Security.** Extraction data is never used to change staff-owned values. Contact matching never merges contacts by fuzzy name.

**Tests.**
- Replaying the same interaction.processed event creates no second task, reminder or notification
- AI answer never overwrites a staff answer
- Two conflicting AI values set needs_review and keep the last confirmed value
- Staff Créer un prospect path runs with source=staff and pre-filled answers

**Acceptance criteria.**
- [ ] Replaying an event never creates a second task, reminder or notification
- [ ] Every automatic change has a timeline entry naming the rule that fired
- [ ] An interaction always leaves a staff-visible record (interaction row updated)

**Definition of done.** Processor and effects merged with idempotency tests; integration with BE outbox verified.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-018 · Appointment status machine and endpoint (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 2 | M | `BE-019` | `FE-026`, `WF-023`, `WF-019`, `WF-035`, `WF-201` |

**Objective.** Enforce the appointment status transitions for post-booking changes and expose them through one endpoint.

**Implementation.** Section 5.4. Statuses requested, confirmed, completed, no_show, cancelled (repo keeps confirmed, see notes). requested to confirmed re-checks overlap or capacity; on conflict 409 and UI proposes 3 nearest free slots. requested to cancelled by staff decline with reason, customer link or expiry (start time reached while still requested). confirmed to cancelled before start only (cancel_reason, cancelled_by in user, customer_link, receptionist, system); reminders cancelled. confirmed to completed or no_show only when now is at or after starts. Side effects: appointment.completed creates prepare_quote task for onsite_estimate; appointment.marked_no_show creates follow-up task; lead auto-revert rule (section 5.3). Reschedule stays in BE and emits appointment.rescheduled. [A1 SLICE] Status machine and endpoint for the five L2 statuses. [Deferred] Requested-confirmation flow (WF-019).

**UI behaviour.** Calendar status actions: Confirmer, Décliner, Effectuée, Absent, Annuler with Prévenir le client checked by default.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/rules/appointments.py`  
**Endpoints.** `POST /api/v1/appointments/{id}/status`  
**Database.** appointments: status values requested, completed, no_show; cancel_reason, cancelled_by, reschedule_count, assignee_user_id, type_key, location (requested from BE).  
**Security.** Customer-link cancellations go through the verified path only. Status changes are audited.

**Tests.**
- Each transition in the section 5.4 table is allowed; others are rejected
- completed before starts is refused
- Confirm on a requested booking with a taken slot returns 409 with 3 suggestions

**Acceptance criteria.**
- [ ] Marking an estimate visit completed creates exactly one prepare_quote task
- [ ] Cancelling a confirmed appointment cancels its pending reminders
- [ ] requested to confirmed returns 409 with suggestions when the slot is taken
- [ ] For A1 the criterion is limited to: Status machine and endpoint for the five L2 statuses.

**Definition of done.** Machine, endpoint and side effects merged with tests.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### BE-012 · Contacts API: CRUD, search, timeline, export, lookup (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A1 | 2 | S | `BE-011`, `BE-007` | `FE-023`, `FE-024`, `BE-203`, `BE-038` |

**Objective.** Expose contacts to the Contacts page, Lead drawer and AI.

**Implementation.** Endpoints per draft-16 section 5. List ordered last_interaction_at DESC with cursor; q matches name, normalised phone, email prefix. POST returns existing contact with X-Dedupe: matched when identifiers match (never an error). PATCH with If-Match; identifier conflict returns 409 duplicate with the other contact id. Timeline is a read model unioning interactions, leads, appointments, tasks, notes. Export JSON allowlist (no secrets) audited. Erase endpoint delegates to SEC's privacy.erase_contact and returns 202. [A1 SLICE] Contacts CRUD, search and timeline. [Deferred] Export and erase hooks (SEC-014).

**Existing files.** —  
**New files.** `lunex/contacts/routes.py`, `tests/test_contacts_api.py`  
**Endpoints.** `GET /api/v1/w/{ws}/contacts`, `POST /api/v1/w/{ws}/contacts`, `GET /api/v1/w/{ws}/contacts/{id}`, `PATCH /api/v1/w/{ws}/contacts/{id}`, `GET /api/v1/w/{ws}/contacts/{id}/timeline`, `GET /api/v1/w/{ws}/contacts/{id}/export`, `DELETE /api/v1/w/{ws}/contacts/{id}`, `GET /api/v1/w/{ws}/contacts/lookup`  
**Database.** —  
**Security.** contact.edit / contact.export / contact.erase capabilities; cross-tenant 404; export audited.

**Tests.**
- Search by phone typed with spaces finds contact
- Staff cannot export or erase
- Cross-tenant id 404
- Timeline pagination stable under inserts
- If-Match conflict returns fresh resource

**Acceptance criteria.**
- [ ] FE can render Contacts list and Contact page from these endpoints only
- [ ] For A1 the criterion is limited to: Contacts CRUD, search and timeline.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### FE-014 · Feature-status and honesty wiring

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A1 | 2 | S | `FE-005`, `UX-013`, `PRD-004` | — |

**Objective.** Every simulated or unconnected capability is labelled and no dead buttons exist.

**Implementation.** useFeature(key) from the registry in /w/{ws} (phone, sms, email, billing, calendar sync): state connected, simulated, not_connected. DemoBanner when workspace.is_demo; Simulé badge helper for interactions and outbound previews; NotConnectedPanel usage. Lint rule or test that fails when a rendered button has no handler in page tests.

**Existing files.** —  
**New files.** `web/src/lib/hooks/useFeature.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- useFeature states render the right component
- Demo workspace shows banner

**Acceptance criteria.**
- [ ] Phone controls render as NotConnectedPanel with no buttons in A
- [ ] Simulated rows show the Simulé badge

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-023 · Contacts list and create (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A1 | 2 | S | `FE-010`, `BE-012`, `UX-017` | `FE-024`, `FE-203` |

**Objective.** Search-first contacts list.

**Implementation.** features/contacts ContactsPage: SearchInput focused by "/", URL ?q=&has=, cursor list, Numéro masqué flag, create dialog where 200 plus X-Dedupe matched navigates to the existing contact with a toast, 422 mapping. Empty states per UX 6.4. [A1 SLICE] Contacts list and create. [Deferred] Merge UI.

**Existing files.** —  
**New files.** `web/src/features/contacts/ContactsPage.jsx`, `web/src/features/contacts/ContactCreateDialog.jsx`, `web/src/api/contacts.ts`, `web/src/locales/fr/contacts.json`, `web/src/locales/en/contacts.json`  
**Endpoints.** `GET /api/v1/w/{ws}/contacts`, `POST /api/v1/w/{ws}/contacts`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Dedupe response handled as success
- Search debounce
- Masked caller flag

**Acceptance criteria.**
- [ ] Creating a contact with an existing phone opens that contact
- [ ] Search by partial phone finds the contact
- [ ] For A1 the criterion is limited to: Contacts list and create.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-024 · Contact page: timeline, edit, erase, export (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A1 | 2 | S | `FE-023`, `FE-016`, `BE-012`, `UX-019` | `FE-203` |

**Objective.** Everything about one person.

**Implementation.** /contacts/:id: identity FieldGrid with InlineEdit (PATCH If-Match; 409 duplicate offers merge in B), À venir pinned (appointments and TasksList), Timeline (GET /timeline infinite, day headings, type chips, expandable transcript summaries, Simulé), Appeler as tel: link, no SMS button in A, notes, export (contact.export), GDPR erase ConfirmDialog (contact.erase) then pending state until contact.erased arrives. 404 copy. [A1 SLICE] Contact page with timeline, edit and notes. [Deferred] Erase and export actions (SEC-014).

**Existing files.** —  
**New files.** `web/src/features/contacts/ContactPage.jsx`, `web/src/features/contacts/ContactTimeline.jsx`, `web/src/features/contacts/EraseDialog.jsx`  
**Endpoints.** `GET /api/v1/w/{ws}/contacts/{id}`, `GET /api/v1/w/{ws}/contacts/{id}/timeline`, `PATCH /api/v1/w/{ws}/contacts/{id}`, `GET /api/v1/w/{ws}/contacts/{id}/export`, `DELETE /api/v1/w/{ws}/contacts/{id}`, `POST /api/v1/w/{ws}/contacts/{id}/merge`  
**Database.** —  
**Security.** Erase and export hidden without capability; erase confirmation explains what is kept; export streamed as blob never cached.

**Tests.**
- Timeline paging
- Erase flow reaches pending then redirect on SSE
- Staff has no erase or export controls

**Acceptance criteria.**
- [ ] No SMS button in A
- [ ] After erase the contact URL shows the 404 state
- [ ] Timeline is a list with day h3 headings
- [ ] For A1 the criterion is limited to: Contact page with timeline, edit and notes.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-029 · Settings layout and Mon profil (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A1 | 2 | S | `FE-005`, `FE-009`, `BE-008`, `UX-015` | `FE-030`, `FE-101`, `FE-102`, `FE-104`, `FE-105`, `WF-032`, `INT-009` |

**Objective.** Settings shell plus the sub-page every user needs.

**Implementation.** SettingsLayout with SectionNav (capability-filtered) at /w/:ws/settings/*, Select on mobile, forbidden sub-page copy, leave-unsaved confirm. Mon profil page: name, language, theme (localStorage lunex.theme and PATCH /me), password change, sessions list with revoke. Staff reach Profil and Notifications from the user menu. Other sub-pages mount into this shell (owners per notes). [A1 SLICE] Settings layout and Mon profil without session management. [Deferred] Session list and password change (SEC-008).

**Existing files.** —  
**New files.** `web/src/app/layouts/SettingsLayout.jsx`, `web/src/features/settings/SettingsNav.jsx`, `web/src/features/settings/ProfilePage.jsx`, `web/src/locales/fr/settings.json`, `web/src/locales/en/settings.json`  
**Endpoints.** `PATCH /api/v1/me`, `POST /api/v1/me/password`, `GET /api/v1/me/sessions`, `DELETE /api/v1/me/sessions/{id}`  
**Database.** —  
**Security.** Password change requires current password; session revoke excludes current; no secrets in state after submit.

**Tests.**
- Forbidden sub-page copy
- Theme persists
- Revoke session removes row

**Acceptance criteria.**
- [ ] Staff never see owner-only sub-pages in nav or by URL
- [ ] Language change persists across reload
- [ ] For A1 the criterion is limited to: Settings layout and Mon profil without session management.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### PRD-006 · Staff scoping rules for Home and Inbox (mine plus unassigned): specification and acceptance tests

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P1 | A1 | 2 | S | `PRD-001`, `FE-017` | `PRD-009` |

**Objective.** Specify exactly which Home and Inbox items a staff member sees and prove it with tests.

**Implementation.** Staff Home: needs-action, my tasks and upcoming lists are scoped to items assigned to the staff member or unassigned. KPIs stay workspace-wide. No usage card for staff. Staff Inbox: lands on Assigned to me (view=mine). Staff can assign, snooze, mark done, mark spam and add a note on items they see. Staff cannot delete an interaction or transcript. Owner and admin see all items. A setting to limit Inbox to mine plus unassigned is Milestone B. Staff mine-only restriction is in the defer list.

**UI behaviour.** Staff Home: needs-action list shows only items assigned to them or unassigned; KPI tiles show workspace totals. Staff Inbox opens on Assigned to me. Delete action on interactions hidden for staff.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Scoping is enforced by the server on list endpoints, not only in the UI.

**Tests.**
- Staff needs-action list contains only items assigned to the staff member or unassigned
- Staff cannot read or act on an item assigned to another staff member through the Inbox API
- KPI values are equal for owner and staff

**Acceptance criteria.**
- [ ] A staff member's Home needs-action list contains only items assigned to them or unassigned
- [ ] KPI tiles show the same workspace-wide values for owner, admin and staff
- [ ] Staff Inbox opens on the Assigned to me view

**Definition of done.** Specification written into the task notes; acceptance tests pass for owner, admin and staff; server-side scoping confirmed on list endpoints.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### SEC-010 · Public endpoint abuse protection (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A1 | 2 | S | `SEC-005` | `FE-032` |

**Objective.** Stop bots and scripts from filling a business's booking horizon with fake bookings and from exhausting shared model capacity through public endpoints.

**Implementation.** Public booking has no bot protection beyond 5 per minute per IP (lunex.py:863-892, F4). Add: honeypot field and minimum fill time; per-workspace public booking quota; max 3 future bookings per contact; owner alert on booking burst. Optional Friendly Captcha is a B item. Public intake and public chat quotas use SEC-005 policies. Per-workspace model concurrency (F11) is shared with SEC-005. [A1 SLICE] Rate and honeypot guard on public chat and manage endpoints. [Deferred] CAPTCHA options.

**UI behaviour.** Public booking form: honeypot hidden from users; generic error when quota reached.

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** No CAPTCHA bypass logic. Owner alerts are rate-limited so alerts cannot be used to flood the owner.

**Tests.**
- Honeypot filled rejects the booking
- Submission faster than the minimum fill time is rejected
- Fourth future booking for one contact is rejected
- Burst of public bookings triggers one owner alert

**Acceptance criteria.**
- [ ] A script cannot create more than 5 public bookings per minute per IP
- [ ] Per-contact future booking limit of 3 enforced
- [ ] For A1 the criterion is limited to: Rate and honeypot guard on public chat and manage endpoints.

**Definition of done.** Protections in place on public booking and intake; tests pass.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### UX-018 · Form composites: FormSection, StickySaveBar, InlineEdit/FieldGrid, SortableList, RuleRow (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A1 | 2 | S | `UX-007`, `UX-011` | `FE-030`, `UX-027`, `UX-201`, `WF-032` |

**Objective.** Implement 15 section 6.2 composite form patterns.

**Implementation.** StickySaveBar shows only when dirty and exposes a blocker contract for FE router; InlineEdit Enter saves, Esc cancels, saving spinner then check, 'non demande' placeholder, 'modifie par' meta; SortableList with dnd-kit pointer + keyboard sensors and live-region announcements; RuleRow fixed sentence template with selects only. Add @dnd-kit dependency (D-UX-3). [A1 SLICE] FormSection and StickySaveBar. [Deferred] InlineEdit/FieldGrid and sorters.

**Existing files.** —  
**New files.** `web/src/ui/composites/FormSection.jsx`, `web/src/ui/composites/StickySaveBar.jsx`, `web/src/ui/composites/InlineEdit.jsx`, `web/src/ui/composites/FieldGrid.jsx`, `web/src/ui/composites/SortableList.jsx`, `web/src/ui/composites/RuleRow.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: keyboard reorder announcements
- axe

**Acceptance criteria.**
- [ ] Reorder works with keyboard and screen-reader announcements
- [ ] Save bar absent when not dirty
- [ ] InlineEdit rolls back on error
- [ ] For A1 the criterion is limited to: FormSection and StickySaveBar.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-019 · Data-display composites (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A1 | 2 | S | `UX-014`, `UX-005` | `FE-015`, `FE-016`, `FE-018`, `FE-024`, `UX-027`, `WF-027` |

**Objective.** Implement StatTile, KeyValue, Timeline, SummaryCard, NeedsActionRow, ChecklistCard, DiffList and task row (15 section 6.6).

**Implementation.** StatTile: label with tooltip definition, stat value, delta arrow + text, whole tile a link, no sparkline. Timeline grouped by day headings. SummaryCard with next-step line, 'Genere par IA' and report link. NeedsActionRow type icon, context, relative time, inline action, done button. ChecklistCard n/m progress. DiffList before/after. TaskRow: checkbox, title, linked chip, due text with icon (overdue = danger icon + 'en retard'). [A1 SLICE] Stat tile, definition list and timeline item. [Deferred] Remaining data-display composites.

**Existing files.** —  
**New files.** `web/src/ui/composites/StatTile.jsx`, `web/src/ui/composites/KeyValue.jsx`, `web/src/ui/composites/Timeline.jsx`, `web/src/ui/composites/SummaryCard.jsx`, `web/src/ui/composites/NeedsActionRow.jsx`, `web/src/ui/composites/ChecklistCard.jsx`, `web/src/ui/composites/DiffList.jsx`, `web/src/ui/composites/TaskRow.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: delta rendering, overdue text
- axe

**Acceptance criteria.**
- [ ] Delta always has arrow and words
- [ ] Overdue never conveyed by colour only
- [ ] Tile is one focusable link
- [ ] For A1 the criterion is limited to: Stat tile, definition list and timeline item.

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### WF-008 · Template linter test suite (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A1 | 2 | S | `WF-001` | — |

**Objective.** Automated linter that enforces the cross-reference, language and safety rules for every template.

**Implementation.** Validation rules from section 5.10: keys unique within each list; every referenced key exists (service to appointment type, signal field to question, key_detail to question, rule target syntax); every string has fr and en; greeting contains {assistant} and the word virtuel or virtual; at least one required question; quote services have quote_mode; faqs all suggested; no required question of free text marked sensitive; durations fit inside default hours; max_concurrent at least 1; SMS reminder template variables exist; fairness constraint for real_estate (no extra sensitive questions). [A1 SLICE] Linter for the A1 templates. [Deferred] None.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** The AI disclosure check (greeting says virtual assistant) is enforced in code. Disclosure sentence wording is locked by ONB and AI.

**Tests.**
- One test per linter rule with a failing fixture
- All six shipped templates pass with zero errors
- Greeting without virtuel or virtual fails

**Acceptance criteria.**
- [ ] Linter runs over all six templates in CI and reports zero errors on shipped content
- [ ] Each rule listed in section 5.10 has at least one failing-fixture test
- [ ] A template with a FAQ not marked suggested fails the linter
- [ ] For A1 the criterion is limited to: Linter for the A1 templates.

**Definition of done.** Linter and suite green in CI; rule list matches section 5.10 one-to-one.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-010 · Workflow settings storage, validation, API (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A1 | 2 | S | `WF-001`, `BE-006` | `WF-016`, `WF-032` |

**Objective.** Store, validate and expose the workflow settings form (assignment, SLA, follow-ups, reminders, reasons, stage labels, digest).

**Implementation.** Tables workflow_settings and workflow_settings_state (round-robin cursors, section 5.7). Settings hold reasons, stage labels, extra lost reasons, scoring thresholds, SLA minutes per priority, callback promise rule, quote follow-up days, stale days, assignment rules (ordered rows, first match wins, closed condition vocabulary), default assignee, digest time. Values only: closed vocabularies, no workflow builder. Changes apply immediately and are recorded in the audit log. [A1 SLICE] Workflow settings store and API for assignment and hours. [Deferred] Attribution settings.

**UI behaviour.** Settings form reads and writes these values (WF-032).

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/settings.py`  
**Endpoints.** `GET /api/v1/workflow-settings`, `PUT /api/v1/workflow-settings`  
**Database.** New tables workflow_settings and workflow_settings_state (BE migration).  
**Security.** Owner and admin write; staff read-only or no access. Validation rejects unknown condition or action keys and unknown user ids. Disabled members are rejected as assignees.

**Tests.**
- PUT rejects an assignment condition outside the closed vocabulary
- PUT rejects a target user id that is not an active member
- GET returns defaults from the template when no settings exist
- Each PUT writes an audit entry with the changed keys

**Acceptance criteria.**
- [ ] GET and PUT round-trip the full settings document
- [ ] Invalid assignment rule returns a validation error naming the field
- [ ] A changed setting is effective on the next evaluation without restart
- [ ] For A1 the criterion is limited to: Workflow settings store and API for assignment and hours.

**Definition of done.** Tables, validation and endpoints merged with tests; audit verified.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-013 · Qualification, score, band, priority (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A1 | 2 | M | `WF-001` | `WF-014` |

**Objective.** Pure evaluator for qualification status, explainable score, band and priority, plus the function the AI uses to pick the next question.

**Implementation.** Section 5.5. Qualification status: disqualified if any disqualifier matches; qualified if all required questions answered and contact reachable (valid phone or email); else incomplete with missing keys. Answered means non-empty and valid for its type. Disqualifier operators: outside_service_area, date_in_past, gt and lt against settings, service_not_offered. Disqualified leads are still created, with priority low and a suggested lost reason. Score 0 to 100: completeness up to 50 plus signed signal points, clamped; disqualified shows dash. Band hot, warm or cold from hot_at and warm_at. Signal operators: present, eq, in, gte, lte, within_days, beyond_days, has_appointment, returning_customer, channel_in, each with an explain label. Priority: urgent, high, low, normal, first match wins; staff override is sticky (priority_source = staff). Recalculated on create, answer edit, appointment booked or cancelled, and daily at 03:00 local for within_days signals. qualification_gaps(lead_draft) returns missing required keys for the AI. [A1 SLICE] Qualification answers, score and band. [Deferred] Priority matrices and tuning.

**UI behaviour.** Score popover Pourquoi ce score lists each signal with its explain label.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/rules/qualification.py`  
**Endpoints.** `POST /api/v1/leads/{id}/requalify`, `GET /api/v1/leads/{id}/explain`  
**Database.** leads: qualification_status, missing_keys_json, score, band, priority, priority_source, qualified_at.  
**Security.** Requalify is admin or debug only. Explain returns only fields the caller can already read on the lead.

**Tests.**
- Same inputs and frozen clock give identical status, score, band and priority across runs
- Contact with no phone and no email is incomplete even if answers are full
- Disqualifier with suggested lost reason is returned in the explanation
- Staff priority override survives recalculation

**Acceptance criteria.**
- [ ] Given fixed inputs and a frozen clock, qualification, score, priority are identical across runs
- [ ] Every automatic priority or score change has a timeline entry naming the rule
- [ ] A lead with no reachable contact is never qualified
- [ ] For A1 the criterion is limited to: Qualification answers, score and band.

**Definition of done.** Pure module and endpoints merged; determinism tests green.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-016 · Assignment rule engine (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A1 | 2 | S | `WF-010` | `WF-014`, `WF-017`, `WF-035`, `WF-201` |

**Objective.** Pure evaluator that assigns leads by ordered rules, with sticky owners and a fallback.

**Implementation.** Section 5.7. Evaluation order: keep_existing_owner (open lead owner or contact owner_user_id who is an active member); appointment assignee if booked in same interaction and lead_owner_follows_estimator; ordered rules, first match wins, AND within a rule over closed conditions (service_in, appointment_type_in, postcode_prefix_in, language_in, priority_in, channel_in, reason_in, qualification_in); targets user or pool with round_robin or least_open; disabled or removed members skipped; default owner. Output includes rule_id for the timeline. Runs at creation and when the lead is unassigned; never overrides a manual assignment. [A1 SLICE] Manual and fixed-owner assignment rule. [Deferred] Pool strategies (WF-017).

**UI behaviour.** Timeline entry reads Attribué à Sam · règle « Visites zone 69 ».

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/rules/assignment.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Assignment never grants access beyond the member's role.

**Tests.**
- First matching rule wins
- Disabled member is skipped and the next pool member is used
- Manual assignment is never overwritten
- least_open ties break alphabetically by name

**Acceptance criteria.**
- [ ] Same inputs give the same assignee and rule_id
- [ ] A manual assignment is kept on re-evaluation
- [ ] When all pool members are disabled, evaluation falls through to the next rule
- [ ] For A1 the criterion is limited to: Manual and fixed-owner assignment rule.

**Definition of done.** Pure engine merged with tests; rule_id reaches the timeline.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-020 · Appointment-type booking policy adapter (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A1 | 2 | S | `WF-001`, `BE-019` | `WF-035` |

**Objective.** Provide booking_policy_for(type) so the booking engine and the AI apply the template's rules for each appointment type.

**Implementation.** booking_policy_for(type) returns duration, buffers, lead time, horizon, max per day, eligible assignees and capacity (per_assignee or pooled with max_concurrent). The current business-wide overlap check must change to per-assignee or pooled capacity; that change is owned by BE and is a declared dependency here. Eligible assignees follow the type's members. AI protocol: check_availability, then at most 2 slots offered, confirm address and phone, book_visit, offer new slots on conflict, callback task when no slot in horizon. [A1 SLICE] Booking policy adapter for A1 types. [Deferred] None.

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Two estimators can both hold 10:00 with per_assignee capacity
- Pooled capacity of 2 bays blocks the third booking at the same time
- policy returns the template lead time and horizon

**Acceptance criteria.**
- [ ] Two estimators can hold the same start time when each is a different assignee
- [ ] Pooled type refuses booking beyond max_concurrent
- [ ] No slot inside horizon produces a callback task
- [ ] For A1 the criterion is limited to: Booking policy adapter for A1 types.

**Definition of done.** Adapter merged; BE capacity change verified with demo seed conflicts.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-023 · Appointment reminder scheduler (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A1 | 2 | S | `WF-011`, `WF-018`, `BE-025` | `WF-037`, `WF-035` |

**Objective.** Plan, send and cancel appointment reminders with quiet hours, late-booking skip and reschedule invalidation.

**Implementation.** Offsets from appointment type reminders: default 24 h before; garages, home services and general add 2 h for same-day jobs ([1440, 120]); venues add 7 days ([10080, 1440]). Late-booking skip: skip an offset if booked less than offset plus 60 min before start. Quiet hours: no customer messages 20:30 to 08:00 local; a reminder inside is moved to 19:00 previous evening, or to 08:00 if that is still at least 60 min before start. Dedupe key reminder:{appointment_id}:{offset}:{starts}, so reschedules invalidate old reminders. At send time: reload appointment; send only if status confirmed and starts unchanged. Requested appointments get no reminders. In Milestone A delivery is shown as Non connecté timeline entries. Assignee gets confirmation at booking (not a reminder). [A1 SLICE] One appointment reminder job. [Deferred] Reminder variants.

**UI behaviour.** Timeline shows Non connecté on reminders in Milestone A.

**Existing files.** —  
**New files.** `api/lunex/workflows/rules/reminders.py`  
**Endpoints.** —  
**Database.** —  
**Security.** No customer message between 20:30 and 08:00 local on any WF path.

**Tests.**
- Rescheduled appointment never sends the old-time reminder (dedupe on starts)
- Reminder falling at 21:00 is moved to 19:00 previous evening
- Cancelled appointment makes pending job a no-op at send time
- Late booking skips the 24 h reminder

**Acceptance criteria.**
- [ ] Rescheduling never sends the old-time reminder
- [ ] No WF path sends a customer message between 20:30 and 08:00 local
- [ ] Requested appointments have no reminders until confirmed
- [ ] For A1 the criterion is limited to: One appointment reminder job.

**Definition of done.** Scheduler and send-time guard merged; quiet-hour tests over DST green.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### BE-024 · SSE stream per workspace

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 2 | M | `BE-023`, `BE-007` | `FE-007` |

**Objective.** Real-time invalidation for Inbox, Home, Calendar.

**Implementation.** GET /w/{ws}/events: async generator; shared in-process poller reads MAX(seq) every 500 ms (and wakes on after_commit in the same process) and fans out to subscribers; each message is {seq,type,entity:{type,id},at} only, filtered by workspace_id; honours since/Last-Event-ID (replay up to 500 events, else sends a 'resync' event); heartbeat comment every 20 s; max 5 connections per user; closes on logout/role revocation check every 60 s. Uses run_in_threadpool for DB reads. Reverse-proxy note: no buffering.

**Existing files.** —  
**New files.** `lunex/workspaces/sse.py`, `tests/test_sse.py`  
**Endpoints.** `GET /api/v1/w/{ws}/events`  
**Database.** —  
**Security.** Cookie auth; workspace filter; no data in stream so a leak reveals only ids and types; connection caps.

**Tests.**
- Event appears within 1 s of commit
- Reconnect with Last-Event-ID replays
- Other workspace's events never delivered
- Cap enforced
- Heartbeat sent

**Acceptance criteria.**
- [ ] FE can invalidate caches from the stream

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-027 · Notifications core: rules, prefs, in-app, planner, notifications_sent

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 2 | L | `BE-023`, `BE-025` | `BE-028`, `FE-102`, `FE-103`, `WF-030`, `ONB-033`, `INT-011` |

**Objective.** Decide who gets told what, once.

**Implementation.** Tables notification_rules, notifications, notifications_sent (+email_verifications DDL). notifications.request(tx,template,to,data,dedupe_key,workspace_id) emits notification.requested (callable by any service and WF). Planner consumer resolves recipients: owner, admins, assignee, user:<id>, everyone, or a contact (email/phone) for caller messages; merges WF default routing table (08 section 5.8) seeded per workspace at creation; applies membership prefs and quiet hours; writes one notifications row per in-app recipient and one notifications_sent row per (event,channel,recipient,template) (unique => idempotent) in one tx and enqueues notification.send. Channel availability check: sms/push 'not connected' => skipped with status skipped and reason, never silently dropped. Endpoints for in-app list/read, rules get/put (validated against event catalogue), prefs get/put. Emits SSE-relevant event notification.created.

**Existing files.** —  
**New files.** `lunex/migrations/0019_notifications.py`, `lunex/notifications/rules.py`, `lunex/notifications/planner.py`, `lunex/notifications/routes.py`, `lunex/notifications/service.py`, `tests/test_notifications_core.py`  
**Endpoints.** `GET /api/v1/w/{ws}/notifications`, `POST /api/v1/w/{ws}/notifications/read`, `GET /api/v1/w/{ws}/notification-rules`, `PUT /api/v1/w/{ws}/notification-rules`, `GET /api/v1/me/notification-prefs`, `PUT /api/v1/me/notification-prefs`  
**Database.** notification_rules, notifications, notifications_sent, email_verifications.  
**Security.** Recipient fields are PII: retention job nulls them after 90 days; rules edit needs notifications.workspace; users read only their own in-app rows.

**Tests.**
- Same event delivered twice -> one row per recipient/channel
- Assignee missing -> falls back to owner
- Quiet hours defer non-urgent
- Disconnected channel recorded as skipped
- Cross-user read blocked

**Acceptance criteria.**
- [ ] lead.qualified style event produces an in-app notification for the right person in a test

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-028 · Notification delivery: sender job, provider interface, FR/EN templates, SMTP adapter

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 2 | M | `BE-027` | `VOX-011`, `VOX-014`, `VOX-027`, `BE-013`, `VOX-032` |

**Objective.** Actually send the messages, with one place for templates and providers.

**Implementation.** notification.send job: loads row, renders template (FR/EN, plain text + simple HTML, GSM-7 aware SMS variants), calls provider.send(channel adapter) outside any write tx, records provider_message_id/status/attempts; retries via job backoff; permanent failure sets failed and emits notification.failed. Provider interface EmailProvider.send / SmsProvider.send implemented by VOX for real providers; BE ships smtp (existing TLS-only rules preserved, loopback plain allowed for Mailpit when mode=local) and mock (writes to notifications_sent only). Core templates: password_reset, password_changed, invitation, booking_confirmation (with manage link and ICS), booking_changed, booking_cancelled, staff_new_booking, task_due, mention. Link host from LUNEX_ORIGIN only. Lead merge: absorbs VOX-013. The single sender job delivers email and SMS (SMS via the VOX-011 provider interface), recording one notifications_sent row per message.

**Existing files.** `api/lunex_mail.py`, `tests/test_lunex_mail.py`  
**New files.** `lunex/notifications/sender.py`, `lunex/notifications/providers/base.py`, `lunex/notifications/providers/smtp.py`, `lunex/notifications/providers/mock.py`, `lunex/notifications/templates/*.py`, `tests/test_notification_send.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Production SMTP requires TLS and https origin (as today); templates escape user content; no secrets or full tokens logged; unsubscribe/consent flag respected for SMS (contacts.sms_ok).

**Tests.**
- Template render FR and EN snapshot tests
- Failure then retry then success
- Permanent failure emits notification.failed
- TLS-only enforced in production mode
- Booking confirmation contains working manage link and ICS

**Acceptance criteria.**
- [ ] Existing mail test passes through the new interface
- [ ] Mailpit shows a booking confirmation in the local showcase

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-035 · Legacy /api/lunex adapters, route parity test, drop legacy tables

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 2 | M | `BE-018`, `BE-021`, `BE-020`, `FE-030` | `FE-033`, `BE-037` |

**Objective.** Retire the old surface safely once the frontend has moved.

**Implementation.** While FE migrates: every legacy route is a thin adapter over the same service as its v1 twin (mapping table in this task's notes: register->/auth/signup, intake/public/*->public/b/*, booking-management/*->public/m/*, workspace->home+lists, etc.), preserving legacy JSON/errors. Route-parity test lists legacy routes and asserts each either exists or is on an explicit removal list approved after FE no longer calls it (check via FE grep in the test fixture). Final step: migration 0900 drops legacy_* tables, workspaces.profile, leads.notes_legacy, contacts.legacy_contact_raw after a verified backup, and legacy routes plus the db() shim are deleted.

**Existing files.** `api/lunex.py`, `api/lunex_server.py`, `tests/test_lunex.py`  
**New files.** `lunex/router_legacy.py`, `tests/test_route_parity.py`, `lunex/migrations/0900_drop_legacy.py`  
**Endpoints.** —  
**Database.** 0900 drop legacy.  
**Security.** Do not remove before backup verified; keep old cookie name.

**Tests.**
- Parity test
- Legacy-shape tests pass until removal
- 0900 runs on a migrated copy and schema check passes

**Acceptance criteria.**
- [ ] No import of lunex.legacy remains; API docs list only /api/v1

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-036 · OpenAPI export and contract snapshot test

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 2 | S | `BE-004` | — |

**Objective.** Let FE generate a typed client and catch accidental contract drift.

**Implementation.** Tag routes by domain, stable operationIds, error schema registered, Idempotency-Key/If-Match documented via shared dependencies. Snapshot committed; test fails on diff with instruction to run scripts/export_openapi.py. Removes legacy routes from the v1 document.

**Existing files.** —  
**New files.** `tests/test_openapi_snapshot.py`, `tests/snapshots/openapi.json`, `scripts/export_openapi.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Docs endpoint disabled in B or ops-only.

**Tests.**
- Snapshot matches
- Every v1 route has a tag and operationId
- Every non-public route declares auth

**Acceptance criteria.**
- [ ] FE client generation runs from the snapshot

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-201 · Job scheduler, heartbeat and global search

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 2 | M | `BE-025`, `BE-030` | — |

**Objective.** Add cron scheduler table, worker heartbeat, global search and analytics port.

**Implementation.** Add cron scheduler table, worker heartbeat, global search and analytics port. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-203 · Signup, session list and contacts export/erase hooks

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 2 | M | `BE-008`, `BE-012` | — |

**Objective.** Add signup, session list/revoke and export/erase hooks on contacts.

**Implementation.** Add signup, session list/revoke and export/erase hooks on contacts. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### FE-007 · SSE client, invalidation map, live status and polling fallback

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | M | `FE-003`, `FE-004`, `BE-024`, `UX-028` | `FE-103` |

**Objective.** Keep every open page fresh from the workspace event stream by invalidation only.

**Implementation.** api/sse.ts and SseProvider in WorkspaceLayout: one EventSource to /w/{ws}/events with ?since=lastSeq on manual reopen; batch events 250 ms; map event types to query keys (table in plan 5.7); unknown types invalidate home; backoff 1-30 s with jitter; close when hidden >5 min and reopen with since; 3 failures switch to 30 s polling with a quiet banner; useLiveStatus(). Polite live-region announcements for new items. Stretch (P2): BroadcastChannel and Web Locks leader election to respect the 5-connection cap.

**Existing files.** —  
**New files.** `web/src/api/sse.ts`, `web/src/app/providers/SseProvider.tsx`, `web/src/lib/hooks/useLiveStatus.ts`  
**Endpoints.** `GET /api/v1/w/{ws}/events`  
**Database.** —  
**Security.** Same-origin cookie auth; stream carries no data; closed on logout and workspace switch.

**Tests.**
- Fake EventSource: lead.created invalidates leads and home only
- Burst of 20 events yields one refetch per key
- Three errors switch to polling
- Reconnect passes since

**Acceptance criteria.**
- [ ] New interaction from another session appears in an open Inbox within 2 s without reload
- [ ] Closing the tab or logging out closes the stream
- [ ] Polling banner appears after repeated failures and clears on recovery

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-030 · Settings: Entreprise and Équipe

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | L | `FE-029`, `BE-009`, `BE-030`, `UX-018` | `BE-035`, `FE-033` |

**Objective.** Business profile and team management on the new API.

**Implementation.** Entreprise: name, address, timezone, hours, closures, industry (PATCH settings/business If-Match, StickySaveBar). Équipe: list, invite dialog (email, role Équipe/Responsable; copyable link when email not connected), role change (owner only), disable/remove/restore; admin sees staff only. Ports behaviour from LunexTeam. Hours editor validates overlaps client side and shows server 422.

**Existing files.** `web/src/components/LunexTeam.jsx`  
**New files.** `web/src/features/settings/BusinessPage.jsx`, `web/src/features/settings/TeamPage.jsx`, `web/src/features/settings/HoursEditor.jsx`  
**Endpoints.** `GET /api/v1/w/{ws}/settings/business`, `PATCH /api/v1/w/{ws}/settings/business`, `GET /api/v1/w/{ws}/team`, `POST /api/v1/w/{ws}/team/invitations`  
**Database.** —  
**Security.** Invite link shown once; admin cannot promote or remove admins (controls hidden and server enforced).

**Tests.**
- Admin cannot see role controls
- Invite link copy flow
- Overlapping hours rejected

**Acceptance criteria.**
- [ ] Timezone change warns about existing appointments display
- [ ] Invite shows copyable link in A

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-033 · Retire legacy workspace and legacy API calls after parity

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | M | `FE-015`, `FE-017`, `FE-020`, `FE-025`, `FE-030`, `BE-035` | `FE-034`, `PRD-008`, `PRD-011` |

**Objective.** Delete the old UI once every capability exists in a routed page.

**Implementation.** Parity checklist (derived from LunexWorkspace tabs: setup, playground, leads, appointments, conversations, analytics, team, retention, privacy export) signed off; delete LunexWorkspace, LunexAnalytics, lunexRequest, redirects of dead paths when PRD-011 says; remove /api/lunex usage so BE-035 can drop the adapters; remove landing.css imports from app routes. Retention and privacy export move to the owner Settings pages (requested from lead if unowned).

**Existing files.** `web/src/components/LunexWorkspace.jsx`, `web/src/components/LunexAnalytics.jsx`, `web/src/components/LunexRetention.jsx`, `web/src/components/LunexChat.jsx`, `web/src/app/redirects.ts`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- grep finds no /api/lunex in web/src
- Parity checklist test list passes

**Acceptance criteria.**
- [ ] No import of the deleted files
- [ ] No request to /api/lunex in a full manual run
- [ ] Build size decreases

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-101 · Settings: Canaux (channels) page

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | S | `FE-029`, `PRD-004`, `VOX-002` | — |

**Objective.** Show which channels (web chat, booking link, form, phone) are connected, simulated or not connected, with copyable links and widget snippet.

**Implementation.** Reads feature-status registry and comms-mode capabilities; lists chat widget /c/:link, booking /b/:link, form link; phone shown as 'not connected' in Milestone A with honest label.

**UI behaviour.** Cards per channel with status badge, copy buttons, enable/disable toggle for chat and booking link.

**Existing files.** —  
**New files.** `web/src/features/settings/ChannelsPage.jsx`  
**Endpoints.** `G`, `E`, `T`, ` `, `/`, `a`, `p`, `i`, `/`, `v`, `1`, `/`, `m`, `e`, ` `, `(`, `f`, `e`, `a`, `t`, `u`, `r`, `e`, `s`, `)`, `,`, ` `, `G`, `E`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `s`, `e`, `t`, `t`, `i`, `n`, `g`, `s`, `/`, `c`, `h`, `a`, `n`, `n`, `e`, `l`, `s`  
**Database.** None.  
**Security.** Admin/owner capability only; links never show secrets.

**Tests.**
- C
- o
- m
- p
- o
- n
- e
- n
- t
-  
- t
- e
- s
- t
-  
- p
- e
- r
-  
- s
- t
- a
- t
- u
- s
- ;
-  
- g
- u
- a
- r
- d
-  
- t
- e
- s
- t
-  
- f
- o
- r
-  
- s
- t
- a
- f
- f
-  
- r
- o
- l
- e
- .

**Acceptance criteria.**
- [ ] E
- [ ] v
- [ ] e
- [ ] r
- [ ] y
- [ ]  
- [ ] c
- [ ] h
- [ ] a
- [ ] n
- [ ] n
- [ ] e
- [ ] l
- [ ]  
- [ ] s
- [ ] h
- [ ] o
- [ ] w
- [ ] s
- [ ]  
- [ ] i
- [ ] t
- [ ] s
- [ ]  
- [ ] t
- [ ] r
- [ ] u
- [ ] e
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] t
- [ ] u
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] h
- [ ] o
- [ ] n
- [ ] e
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] n
- [ ] o
- [ ] t
- [ ]  
- [ ] p
- [ ] r
- [ ] e
- [ ] s
- [ ] e
- [ ] n
- [ ] t
- [ ] e
- [ ] d
- [ ]  
- [ ] a
- [ ] s
- [ ]  
- [ ] l
- [ ] i
- [ ] v
- [ ] e
- [ ] .

**Definition of done.** Done when the page passes component tests with MSW, FR/EN catalogs have parity, capability guards are enforced, and no control is a dead button (FE-014 honesty rules).
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-102 · Settings: Notifications page

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | M | `FE-029`, `BE-027`, `FE-009` | — |

**Objective.** Let each user and the workspace configure notification rules and channels.

**Implementation.** Per-user preferences (in-app, email), workspace rules view/edit within BE-027 rule set, digest toggle (WF-031); quiet hours as defined by WF-030.

**UI behaviour.** Form with sections, StickySaveBar, optimistic save with undo toast.

**Existing files.** —  
**New files.** `web/src/features/settings/NotificationsPage.jsx`  
**Endpoints.** `G`, `E`, `T`, `/`, `P`, `A`, `T`, `C`, `H`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `n`, `o`, `t`, `i`, `f`, `i`, `c`, `a`, `t`, `i`, `o`, `n`, `-`, `r`, `u`, `l`, `e`, `s`, `,`, ` `, `G`, `E`, `T`, `/`, `P`, `A`, `T`, `C`, `H`, ` `, `/`, `m`, `e`, `/`, `n`, `o`, `t`, `i`, `f`, `i`, `c`, `a`, `t`, `i`, `o`, `n`, `-`, `p`, `r`, `e`, `f`, `s`  
**Database.** None.  
**Security.** Capability notifications.manage for workspace rules; users edit only own prefs.

**Tests.**
- C
- o
- m
- p
- o
- n
- e
- n
- t
-  
- t
- e
- s
- t
- s
- ,
-  
- s
- e
- r
- v
- e
- r
-  
- e
- r
- r
- o
- r
-  
- m
- a
- p
- p
- i
- n
- g
-  
- t
- e
- s
- t
- .

**Acceptance criteria.**
- [ ] P
- [ ] r
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] e
- [ ] n
- [ ] c
- [ ] e
- [ ] s
- [ ]  
- [ ] p
- [ ] e
- [ ] r
- [ ] s
- [ ] i
- [ ] s
- [ ] t
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] a
- [ ] r
- [ ] e
- [ ]  
- [ ] h
- [ ] o
- [ ] n
- [ ] o
- [ ] u
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] p
- [ ] l
- [ ] a
- [ ] n
- [ ] n
- [ ] e
- [ ] r
- [ ] .

**Definition of done.** Done when the page passes component tests with MSW, FR/EN catalogs have parity, capability guards are enforced, and no control is a dead button (FE-014 honesty rules).
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-103 · Notification bell and in-app notification list

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | M | `FE-005`, `BE-027`, `FE-007` | — |

**Objective.** Show unread in-app notifications in the shell with realtime updates.

**Implementation.** Bell in the shell header with unread count, popover list, mark read/all read, deep links to inbox items, tasks panel and leads; SSE invalidation with polling fallback.

**UI behaviour.** Popover with keyboard navigation, empty state, count badge capped at 9+.

**Existing files.** —  
**New files.** `web/src/app/layouts/NotificationBell.jsx`  
**Endpoints.** `G`, `E`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `n`, `o`, `t`, `i`, `f`, `i`, `c`, `a`, `t`, `i`, `o`, `n`, `s`, `,`, ` `, `P`, `O`, `S`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `n`, `o`, `t`, `i`, `f`, `i`, `c`, `a`, `t`, `i`, `o`, `n`, `s`, `/`, `{`, `i`, `d`, `}`, `/`, `r`, `e`, `a`, `d`, `,`, ` `, `P`, `O`, `S`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `n`, `o`, `t`, `i`, `f`, `i`, `c`, `a`, `t`, `i`, `o`, `n`, `s`, `/`, `r`, `e`, `a`, `d`, `-`, `a`, `l`, `l`  
**Database.** None.  
**Security.** Only own notifications are returned; scoped to workspace.

**Tests.**
- C
- o
- m
- p
- o
- n
- e
- n
- t
-  
- t
- e
- s
- t
- ,
-  
- S
- S
- E
-  
- i
- n
- v
- a
- l
- i
- d
- a
- t
- i
- o
- n
-  
- t
- e
- s
- t
- .

**Acceptance criteria.**
- [ ] N
- [ ] e
- [ ] w
- [ ]  
- [ ] e
- [ ] v
- [ ] e
- [ ] n
- [ ] t
- [ ] s
- [ ]  
- [ ] a
- [ ] p
- [ ] p
- [ ] e
- [ ] a
- [ ] r
- [ ]  
- [ ] w
- [ ] i
- [ ] t
- [ ] h
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] S
- [ ] S
- [ ] E
- [ ]  
- [ ] i
- [ ] n
- [ ] t
- [ ] e
- [ ] r
- [ ] v
- [ ] a
- [ ] l
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] d
- [ ] e
- [ ] e
- [ ] p
- [ ]  
- [ ] l
- [ ] i
- [ ] n
- [ ] k
- [ ] s
- [ ]  
- [ ] o
- [ ] p
- [ ] e
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] r
- [ ] i
- [ ] g
- [ ] h
- [ ] t
- [ ]  
- [ ] p
- [ ] a
- [ ] n
- [ ] e
- [ ] l
- [ ] .

**Definition of done.** Done when the page passes component tests with MSW, FR/EN catalogs have parity, capability guards are enforced, and no control is a dead button (FE-014 honesty rules).
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-104 · Settings: Confidentialite (privacy) page

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | M | `FE-029`, `SEC-013`, `SEC-014`, `SEC-015`, `SEC-016` | — |

**Objective.** Expose retention, export and caller privacy requests to the owner.

**Implementation.** Shows retention periods per data type (read-only in A), workspace export request/download, list of caller privacy requests with 30-day deadlines linking to the Inbox item, and the AI disclosure/recording statement.

**UI behaviour.** Sections with status chips, destructive actions behind ConfirmDialog.

**Existing files.** —  
**New files.** `web/src/features/settings/PrivacyPage.jsx`  
**Endpoints.** `G`, `E`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `p`, `r`, `i`, `v`, `a`, `c`, `y`, `/`, `r`, `e`, `t`, `e`, `n`, `t`, `i`, `o`, `n`, `,`, ` `, `P`, `O`, `S`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `p`, `r`, `i`, `v`, `a`, `c`, `y`, `/`, `e`, `x`, `p`, `o`, `r`, `t`, `,`, ` `, `G`, `E`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `p`, `r`, `i`, `v`, `a`, `c`, `y`, `/`, `r`, `e`, `q`, `u`, `e`, `s`, `t`, `s`  
**Database.** None.  
**Security.** Owner/admin only; exports audited.

**Tests.**
- C
- o
- m
- p
- o
- n
- e
- n
- t
-  
- t
- e
- s
- t
- s
- ,
-  
- g
- u
- a
- r
- d
-  
- t
- e
- s
- t
- .

**Acceptance criteria.**
- [ ] O
- [ ] w
- [ ] n
- [ ] e
- [ ] r
- [ ]  
- [ ] c
- [ ] a
- [ ] n
- [ ]  
- [ ] e
- [ ] x
- [ ] p
- [ ] o
- [ ] r
- [ ] t
- [ ]  
- [ ] d
- [ ] a
- [ ] t
- [ ] a
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] s
- [ ] e
- [ ] e
- [ ]  
- [ ] e
- [ ] v
- [ ] e
- [ ] r
- [ ] y
- [ ]  
- [ ] o
- [ ] p
- [ ] e
- [ ] n
- [ ]  
- [ ] p
- [ ] r
- [ ] i
- [ ] v
- [ ] a
- [ ] c
- [ ] y
- [ ]  
- [ ] r
- [ ] e
- [ ] q
- [ ] u
- [ ] e
- [ ] s
- [ ] t
- [ ]  
- [ ] w
- [ ] i
- [ ] t
- [ ] h
- [ ]  
- [ ] i
- [ ] t
- [ ] s
- [ ]  
- [ ] d
- [ ] u
- [ ] e
- [ ]  
- [ ] d
- [ ] a
- [ ] t
- [ ] e
- [ ] .

**Definition of done.** Done when the page passes component tests with MSW, FR/EN catalogs have parity, capability guards are enforced, and no control is a dead button (FE-014 honesty rules).
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-105 · Settings: Journal (audit log) page

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | S | `FE-029`, `BE-026` | — |

**Objective.** Let owners and admins review the immutable audit log.

**Implementation.** Filterable table of audit events (actor, action, entity, time) with cursor pagination and FR/EN event labels from the SEC-009 catalogue.

**UI behaviour.** DataTable with filters by actor, action and date range; read-only.

**Existing files.** —  
**New files.** `web/src/features/settings/AuditLogPage.jsx`  
**Endpoints.** `G`, `E`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `a`, `u`, `d`, `i`, `t`, `-`, `l`, `o`, `g`  
**Database.** None.  
**Security.** Capability audit.read for owner/admin only; no PII beyond actor names.

**Tests.**
- C
- o
- m
- p
- o
- n
- e
- n
- t
-  
- t
- e
- s
- t
-  
- w
- i
- t
- h
-  
- p
- a
- g
- i
- n
- a
- t
- i
- o
- n
- ,
-  
- g
- u
- a
- r
- d
-  
- t
- e
- s
- t
- .

**Acceptance criteria.**
- [ ] E
- [ ] v
- [ ] e
- [ ] n
- [ ] t
- [ ] s
- [ ]  
- [ ] a
- [ ] p
- [ ] p
- [ ] e
- [ ] a
- [ ] r
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] r
- [ ] e
- [ ] v
- [ ] e
- [ ] r
- [ ] s
- [ ] e
- [ ]  
- [ ] c
- [ ] h
- [ ] r
- [ ] o
- [ ] n
- [ ] o
- [ ] l
- [ ] o
- [ ] g
- [ ] i
- [ ] c
- [ ] a
- [ ] l
- [ ]  
- [ ] o
- [ ] r
- [ ] d
- [ ] e
- [ ] r
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] n
- [ ] n
- [ ] o
- [ ] t
- [ ]  
- [ ] b
- [ ] e
- [ ]  
- [ ] e
- [ ] d
- [ ] i
- [ ] t
- [ ] e
- [ ] d
- [ ]  
- [ ] o
- [ ] r
- [ ]  
- [ ] d
- [ ] e
- [ ] l
- [ ] e
- [ ] t
- [ ] e
- [ ] d
- [ ] .

**Definition of done.** Done when the page passes component tests with MSW, FR/EN catalogs have parity, capability guards are enforced, and no control is a dead button (FE-014 honesty rules).
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-201 · Inbox bulk, shortcuts, realtime and Home charts

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | M | `FE-015`, `FE-017`, `FE-019` | — |

**Objective.** Add inbox bulk actions, snooze/spam/delete, keyboard shortcuts, SSE refresh and Home charts.

**Implementation.** Add inbox bulk actions, snooze/spam/delete, keyboard shortcuts, SSE refresh and Home charts. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-202 · Calendar day view, drag-reschedule and appointment history

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | M | `FE-025`, `FE-026` | — |

**Objective.** Add day view, drag-reschedule, appointment history and reminder controls.

**Implementation.** Add day view, drag-reschedule, appointment history and reminder controls. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### FE-203 · Account recovery pages and contact erase/export UI

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 2 | M | `FE-013`, `FE-024`, `FE-023` | — |

**Objective.** Add forgot, reset and join pages, contact erase and export actions and merge UI.

**Implementation.** Add forgot, reset and join pages, contact erase and export actions and merge UI. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### INT-001 · Integration event contract and JSON Schemas

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 2 | M | `BE-023` | `INT-002`, `INT-004` |

**Objective.** Define envelope and 13 event payload models with minimal/standard levels, JSON Schema export and fixtures.

**Implementation.** Pydantic models per event (doc 21 5.4), version field, additive-change rule, schema export script, fixture per event and level. Maps internal outbox event types to external types; derives lead.won/lost/qualified from stage changes if BE emits only lead.updated.

**Existing files.** —  
**New files.** `lunex/integrations/events.py`, `lunex/integrations/schemas/*.json`, `tests/test_int_contract.py`  
**Endpoints.** —  
**Database.** —  
**Security.** No PII in schemas at minimal level.

**Tests.**
- every fixture validates against its schema
- minimal fixtures contain no name/phone/email

**Acceptance criteria.**
- [ ] 13 events plus ping have schemas and fixtures
- [ ] schemas exported to docs

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-002 · Integration tables migration

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 2 | M | `BE-001`, `INT-001` | `INT-003`, `INT-012`, `INT-017`, `INT-019` |

**Objective.** Create INT tables through BE migration framework.

**Implementation.** Tables listed in notes-INT (a). All carry workspace_id, indexes on (endpoint_id,status,next_attempt_at) and unique (endpoint_id,event_id,replay_of).

**Existing files.** —  
**New files.** `lunex/integrations/migrations/0xxx_integrations.sql`  
**Endpoints.** —  
**Database.** webhook_endpoints, webhook_deliveries, webhook_attempts, api_keys, integration_connections, integration_credentials, external_busy_blocks, calendar_links, ics_feed_tokens  
**Security.** Secret columns store ciphertext or digests only.

**Tests.**
- migration up/down on empty and seeded DB
- FK and unique constraints enforced

**Acceptance criteria.**
- [ ] migration applies cleanly twice (idempotent runner)
- [ ] tenant column on every table

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-003 · Webhook consumer and fan-out

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 2 | M | `INT-002`, `BE-023` | `INT-005` |

**Objective.** Register the webhooks consumer and create one delivery row per subscribed endpoint.

**Implementation.** @on_event for subscribed types; skip paused/disabled endpoints; insert delivery with unique (endpoint,event); enqueue delivery job with dedupe key; handler idempotent, reads current state.

**Existing files.** —  
**New files.** `lunex/integrations/webhooks/consumer.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Consumer filters by event.workspace_id; never cross-tenant.

**Tests.**
- duplicate dispatch creates one delivery
- unsubscribed event creates none
- disabled endpoint creates none

**Acceptance criteria.**
- [ ] exactly one delivery per event per endpoint under redispatch

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-004 · Payload hydrator with data levels

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 2 | M | `INT-001` | `INT-005`, `INT-023` |

**Objective.** Build the outbound body at send time from current state, honouring data level and erasure.

**Implementation.** Per-type loaders; minimal vs standard; erased contacts return contact null and erased true; deep links built from public origin; summary/transcript never included except link.

**Existing files.** —  
**New files.** `lunex/integrations/webhooks/hydrate.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Standard level only if endpoint opted in; transcript never sent.

**Tests.**
- erased contact yields no PII
- minimal body has no PII fields
- standard body matches schema

**Acceptance criteria.**
- [ ] hydrated body validates schema for all events

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### QA-007 · Contact and lead dedupe test suite

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 2 | M | `BE-011`, `WF-012`, `WF-014`, `QA-003` | — |

**Objective.** Verify one person becomes one contact and one open lead per contact and service regardless of channel.

**Implementation.** Table-driven phone variants (+33 6 12 34 56 78, 06 12 34 56 78, 0033..., spaces, dots, Unicode digits), email case and plus-tags, same phone from chat then call then form, two contacts sharing a landline (household) not merged unsafely, hidden caller id creates a contact without identifiers, merge and unmerge, resolve_or_create called concurrently 20 times gives 1 contact, repeated call within 24 h updates the open lead rather than creating a second (409 open_lead_exists on manual reopen), returning customer recognition policy (WF-015). Hypothesis property test: normalise is idempotent and stable.

**Existing files.** —  
**New files.** `tests/lunex/contacts/test_dedupe.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Property: normalise(normalise(x)) == normalise(x)
- 20 concurrent resolve_or_create calls: 1 row
- Grep test: only resolve_or_create inserts contacts (complements BE-011)

**Acceptance criteria.**
- [ ] All phone/email variants resolve to one contact
- [ ] One open lead per contact and service after repeated calls from any channel
- [ ] Concurrent creation yields one contact

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-011 · Playwright infrastructure: servers, auth states, projects, traces

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 2 | L | `QA-003`, `QA-001`, `SEC-001`, `FE-001` | `QA-016`, `QA-013`, `QA-201`, `QA-017`, `QA-018`, `FE-034`, `ONB-039` |

**Objective.** One reliable E2E rig that every journey test uses (also the infra ONB-039 and WF-035 asked for).

**Implementation.** Global setup: create temp DB, run migrations, build world (QA-003), start FastAPI with LUNEX_WORKER=inline, LLM stub (QA-012), Mailpit or mock SMTP (VOX-011), serve built web. Saved storageState per role (owner, admin, staff, A and B workspaces). Fixtures: frozen server clock endpoint available only in test env, clean-db-per-file, helper to read outbox events and sent emails. Projects: desktop-chromium 1440, tablet 768, mobile 390 (Pixel/iPhone emulation), firefox and webkit nightly only. Trace, video and screenshot retained on failure; retries 1 on CI, never on local. Default timeout 15 s, no waitForTimeout (lint).

**Existing files.** —  
**New files.** `e2e/playwright.config.ts`, `e2e/global-setup.ts`, `e2e/fixtures/*.ts`, `scripts/e2e-up.sh`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Healthcheck spec logs in as each role
- Rig boots from clean checkout with two commands

**Acceptance criteria.**
- [ ] npx playwright test --project=desktop-chromium runs headless offline
- [ ] No test uses a fixed sleep (lint)
- [ ] Failure uploads trace artefact

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### SEC-013 · Retention engine per data type

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A2 | 2 | M | `BE-025` | `FE-104`, `SEC-030`, `VOX-026`, `QA-025` |

**Objective.** Each data type has a retention rule, enforced by a scheduled job, with blueprint defaults and the additional rules this plan adds.

**Implementation.** Current retention covers public chat transcripts only (lunex.py:1190-1204, F14). Defaults: transcripts (calls and public chats) 180 days, configurable 7 to 365, job deletes segments and keeps the interaction summary; owner playground and test interactions 7 days; landing-page demo chats (business IS NULL) 1 hour, run by the job and not only on start_chat; contacts, leads, appointments, notes and tasks until deleted or 24 months after last interaction, with a 30-day notice in the Inbox before deletion (notice flow is FE); audit log 12 months; notifications_sent recipient fields 90 days then nulled; sessions, invites, resets and rate-limit rows at expiry; deletion_requests kept 5 years (no PII). Recordings and backups retention are B items (SEC-029, SEC-038). Lead merge: absorbs BE-031. Also owns retention_policies and deletion_requests DDL (migration 0020); export v2 stays in SEC-015; usage_events DDL stays in BE-034.

**UI behaviour.** Settings → Privacy shows the retention values (FE/UX).

**Existing files.** `api/lunex.py`  
**New files.** `api/privacy/retention.py`  
**Endpoints.** —  
**Database.** retention_policies table (owned by BE) holds per-type rules; deletion flags on contacts and leads.  
**Security.** Retention jobs run in one transaction per batch and log counts only.

**Tests.**
- Transcript older than 180 days has segments deleted and summary kept
- Playground interaction deleted after 7 days
- Demo chat with no business deleted after 1 hour by the job
- notifications_sent recipient fields nulled after 90 days

**Acceptance criteria.**
- [ ] Each data type in the table has an enforced rule with a test
- [ ] Job logs counts only

**Definition of done.** Retention job, per-type rules and tests merged.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-014 · Contact erasure cascade

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A2 | 2 | M | `BE-017`, `SEC-009` | `FE-104`, `SEC-016`, `SEC-030`, `QA-015`, `QA-025`, `INT-025`, `SEC-033` |

**Objective.** An owner can erase one contact and all linked data, with counts-only proof kept.

**Implementation.** Endpoint: POST /api/v1/w/:ws/privacy/erase-contact/:id, owner only (step-up re-auth is a B control per section 5.5). Flow: deletion_requests row with status pending; job runs in one transaction per batch: cancel future appointments and notify staff; delete interactions, transcript segments, notes, tasks, leads and the contact; delete manage links and null notification recipients; anonymise kept rows (past appointment slots show 'Erased contact'); provider deletion jobs (voice recordings and transcripts, SMS logs) are B (SEC-030). Mark deletion_requests completed with counts only, and write audit_log.

**UI behaviour.** Contact page: 'Erase contact' action with confirmation that states the action cannot be undone.

**Existing files.** `api/lunex.py`  
**New files.** `api/privacy/erasure.py`  
**Endpoints.** `POST /api/v1/w/:ws/privacy/erase-contact/:id`  
**Database.** deletion_requests table (no PII) with status and counts.  
**Security.** Owner-only via privacy.erase. No PII in deletion_requests or audit_log.

**Tests.**
- Erasure removes 100% of seeded rows linked to the contact
- Counts-only proof written; no PII in it
- Future appointments cancelled and staff notified
- Past slots anonymised to 'Erased contact'

**Acceptance criteria.**
- [ ] Erasure removes 100% of seeded rows linked to a contact and writes counts-only proof (workstream A acceptance)

**Definition of done.** Endpoint, job and tests merged.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-015 · Per-contact export and streamed workspace export v2

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A2 | 2 | M | `BE-017` | `FE-104` |

**Objective.** Provide per-contact data export for access and portability requests, and make the workspace export streamed and paginated.

**Implementation.** Per-contact JSON export for SEC-016 access and portability requests. Workspace export currently builds the whole payload in memory (lunex.py:1134-1160, F17): stream as NDJSON or ZIP, with cap and pagination. Preserve the export allowlist that excludes credentials and bearer links, and CSV formula escaping (lunex.py:770-787). Rate limit export.* at 5 per hour per account (SEC-005).

**UI behaviour.** Contact page: 'Export data' action; Settings → Privacy: workspace export.

**Existing files.** `api/lunex.py`  
**New files.** `api/privacy/export.py`  
**Endpoints.** —  
**Database.** —  
**Security.** privacy.export owner-only. Step-up re-auth for workspace export is a B control. Encrypted secret columns never exported.

**Tests.**
- Per-contact export contains only that contact's rows
- Workspace export streams and does not hold the full payload in memory (size test)
- Credential and bearer-link columns absent from every export
- CSV cells starting with formula characters are escaped

**Acceptance criteria.**
- [ ] Per-contact export works end to end
- [ ] Workspace export streams and respects the allowlist

**Definition of done.** Both exports implemented and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-016 · Caller privacy-request intake and deadline tracking

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A2 | 2 | M | `SEC-014`, `FE-017` | `FE-104` |

**Objective.** Callers who have no account can send GDPR requests to the business, and the business sees a tracked Inbox item with a 30-day deadline.

**Implementation.** Public page for each business (existing /request/{slug}) gets a Privacy request option: type (access, erasure, rectification, objection), name, and the phone or email used. Creates an Inbox item of type privacy_request with a 30-day due date (Art. 12(3) GDPR). On a call the AI never deletes data; it says the request will be passed on and creates the same task (AI owns the wording). Identity check: in B the owner sends a 6-digit code to the contact on file; in A it is shown as not connected and the owner confirms manually. Fulfilment uses SEC-015 export or SEC-014 erasure, logged without PII. When Lunex itself receives a request, it forwards to the controller within 5 working days and does not act alone (DPA clause).

**UI behaviour.** Public request page: privacy request form (FR and EN). Inbox item shows due date and type.

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** —  
**Database.** Inbox item type privacy_request; due date field.  
**Security.** public.intake rate limit applies. The form never reveals whether a contact exists.

**Tests.**
- Submitting the form creates privacy_request with due date 30 days out
- Identity verification shown as not connected in A
- Public form rate limited per IP and slug

**Acceptance criteria.**
- [ ] Privacy request creates an Inbox item with a 30-day due date
- [ ] Public form is rate limited

**Definition of done.** Intake, Inbox item and tests merged.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### UX-009 · PhoneInput, Money/Number inputs, Date and Time inputs, DateRangePicker

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A2 | 2 | M | `UX-007`, `UX-005` | — |

**Objective.** Implement 15 section 6.2 specialised inputs.

**Implementation.** PhoneInput normalises to E.164 on blur (libphonenumber-js, licence check by AUD) and displays French grouping; invalid -> 'Numero invalide'. Money/Number right-aligned tabular with unit suffix. Date/Time in locale format and workspace tz, calendar popover, typing allowed. DateRangePicker with presets (Today, 7, 30 days).

**Existing files.** —  
**New files.** `web/src/ui/primitives/PhoneInput.jsx`, `web/src/ui/primitives/NumberInput.jsx`, `web/src/ui/primitives/DateInput.jsx`, `web/src/ui/primitives/TimeInput.jsx`, `web/src/ui/primitives/DateRangePicker.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: E.164 normalisation FR cases
- Keyboard date entry

**Acceptance criteria.**
- [ ] 06 12 34 42 18 stores +33612344218
- [ ] Keyboard-only date selection works
- [ ] Workspace timezone used for 'today'

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-022 · TranscriptView and AudioPlayer

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A2 | 2 | M | `UX-014` | `UX-027` |

**Objective.** Implement 15 section 6.6 transcript and audio.

**Implementation.** Turns labelled Receptionniste/caller, tool events as system rows, in-transcript search with count, per-turn 'Aller a 0:47' button, click to seek (+-1 s). AudioPlayer play/pause, 1x/1.5x/2x, scrubber with outcome markers, Space and arrows, 'Enregistrement desactive' and 'Appel simule - pas d'enregistrement' states. Audio source is a prop (signed URL from VOX).

**Existing files.** —  
**New files.** `web/src/ui/composites/TranscriptView.jsx`, `web/src/ui/composites/AudioPlayer.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: seek mapping
- axe

**Acceptance criteria.**
- [ ] Seek lands within 1 s of turn start
- [ ] Player keyboard-operable
- [ ] Absent audio shows explanatory text, not a dead player

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-023 · Charts: ChartFrame, StackedBarChart, HBarList

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A2 | 2 | M | `UX-001` | `UX-027` |

**Objective.** Implement 15 sections 6.7 and 8.

**Implementation.** ChartFrame (title, definition tooltip, footnote, visually-hidden data table, empty/loading/error). StackedBarChart on Recharts: max 3 series, ember / warm neutral / ink palette from tokens, 1px surface gap, zero baseline, integer ticks, text legend that toggles series, keyboard-focusable bars with full-sentence tooltip, onBarClick. HBarList in HTML/CSS (accessible, clickable). No pies, gauges or sparklines.

**Existing files.** `web/src/components/LunexAnalytics.jsx`  
**New files.** `web/src/ui/charts/ChartFrame.jsx`, `web/src/ui/charts/StackedBarChart.jsx`, `web/src/ui/charts/HBarList.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: hidden table equals data
- axe
- Contrast of series pairs

**Acceptance criteria.**
- [ ] Hidden table matches visible data
- [ ] Bars focusable and clickable by keyboard
- [ ] Colours come from chart tokens, not hex

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-027 · Component gallery /__ui

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A2 | 2 | L | `UX-006`, `UX-007`, `UX-010`, `UX-011`, `UX-012`, `UX-013`, `UX-014`, `UX-015`, `UX-016`, `UX-017`, `UX-018`, `UX-019`, `UX-020`, `UX-021`, `UX-022`, `UX-023`, `UX-025` | `QA-017` |

**Objective.** Dev-only route showing every component in every state.

**Implementation.** Route /__ui excluded from production builds (import.meta.env.DEV or Vite define), controls for theme, locale (FR/EN), width (375/768/1280), reduced motion, text growth +30%; fixture data from the fictional Demenagements Martin set; every component rendered default/hover/focus/disabled/loading/error where applicable; stable ids so QA can run axe and visual snapshots. No new toolchain (not Storybook).

**Existing files.** `web/src/App.jsx`, `web/vite.config.js`  
**New files.** `web/src/ui/gallery/Gallery.jsx`, `web/src/ui/gallery/fixtures.js`  
**Endpoints.** —  
**Database.** —  
**Security.** Dev-only; must not ship in production build.

**Tests.**
- Playwright axe scan hook (QA)
- Build test: route absent in production bundle

**Acceptance criteria.**
- [ ] Production bundle does not include the gallery
- [ ] Every component of 15 section 6 appears
- [ ] FR and EN and +30% text toggles work

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-201 · Component extras: bulk table, composites, month calendar

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A2 | 2 | M | `UX-017`, `UX-018`, `UX-021`, `UX-016` | — |

**Objective.** Add DataTable column chooser and bulk bar, remaining form and data composites, month calendar and sidebar variants.

**Implementation.** Add DataTable column chooser and bulk bar, remaining form and data composites, month calendar and sidebar variants. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### VOX-011 · Messaging provider interfaces, Mailpit email, mock SMS

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 2 | M | `BE-028`, `VOX-002` | `VOX-012`, `VOX-029` |

**Objective.** Create the SMS and email provider interfaces, make the existing SMTP sender one EmailProvider, add a loopback-only plain SMTP variant for Mailpit, and add a mock SMS provider.

**Implementation.** Existing transport in api/lunex_mail.py becomes the smtp_tls provider. A smtp_plain_local variant is added for Mailpit (plain SMTP on 1025), allowed only on loopback. Password-reset rules must keep working: TLS-only in production, exact HTTPS origin, no logging of recipients, payloads or secrets (api/lunex.py:386-391). Mock SMS renders to Mailpit as email To sms+33612345678@sms.lunex.local, subject '[SMS simulé]', with a notifications_sent row provider='mock' (section 5.4). Lead narrowing: email provider interface and SMTP adapter are owned by BE-028; this task adds the SMS provider interface, loopback Mailpit SMTP variant and mock SMS provider, extending BE-028.

**Existing files.** `api/lunex_mail.py`, `api/lunex.py`  
**New files.** `api/messaging/`  
**Endpoints.** —  
**Database.** notifications_sent rows (BE table) with provider values 'mock' or 'mailpit'.  
**Security.** Plain SMTP only on loopback. Production keeps TLS-only transport. No logging of recipients, payloads or secrets.

**Tests.**
- tests/test_lunex_mail.py keeps passing (section 3.1)
- Plain SMTP is refused for any non-loopback host

**Acceptance criteria.**
- [ ] Password-reset mail rules are unchanged: TLS-only in production and exact HTTPS origin (section 3.1)

**Definition of done.** Provider interfaces exist, Mailpit and mock SMS work locally, and the existing mail tests pass.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-012 · Caller-facing templates FR/EN + GSM-7 segment linter

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 2 | S | `VOX-011` | `QA-016` |

**Objective.** Create the caller-facing SMS and email templates in French and English, and a linter that counts GSM-7 segments and blocks templates above two segments.

**Implementation.** Templates reserve a {stop_footer} slot, switched on per provider config (section 5.13). Linter counts segments. Characters ç (lowercase), œ, ê, â, î, ô force UCS-2 at 70 characters per segment. Uppercase Ç is in GSM-7 (section 5.13). Blocks templates above 2 segments.

**Existing files.** —  
**New files.** `api/messaging/`  
**Endpoints.** —  
**Database.** —  
**Security.** Templates must not include unnecessary personal data; manage link is the only personalised element (section 3.4).

**Tests.**
- Template containing ô or ç is flagged as UCS-2 and segment count is correct
- Template above 2 segments fails the linter

**Acceptance criteria.**
- [ ] Templates exist in French and English and every template passes the segment linter (section 5.13)

**Definition of done.** Templates and linter exist and pass tests.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-014 · SMS opt-out list and send guards

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 2 | S | `BE-028` | — |

**Objective.** Keep a per-workspace opt-out list of SMS recipients and block any send to an opted-out or non-consenting contact.

**Implementation.** Table sms_optouts keyed by workspace and E.164 digest (section 5.13). Synchronised from provider opt-out webhooks or lists; Twilio mechanism for FR alphanumeric is [VERIFY]. Every send checks contacts.sms_ok and the opt-out list.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** New table sms_optouts (workspace + E.164 digest). Reads contacts.sms_ok (BE).  
**Security.** Store E.164 as a digest. Opt-out must be checked before every send.

**Tests.**
- Send to an opted-out number is blocked and logged without the number
- Send to a contact with sms_ok false is blocked

**Acceptance criteria.**
- [ ] No SMS is sent to a number on the opt-out list or to a contact with sms_ok false (section 5.13)

**Definition of done.** Opt-out list and guards exist and tests pass.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### WF-005 · Wedding venue template

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | S | `WF-001` | — |

**Objective.** Author the wedding and reception venue template with tour booking and the date-availability rule.

**Implementation.** Content from section 5.11.4: services venue_tour (free, 45 min, demo), wedding (from €2,400 demo, quote_mode estimate_visit), private_event, corporate_event, tasting (disabled). Questions event_type, event_date, guest_count required; contact needs phone or email. Stages Nouveau, Contacté, Visite du lieu, Proposition envoyée, Contrat signé, Perdu. Appointment types venue_tour (45 min, buffer 15, lead 24 h, horizon 30 d, Saturday mornings allowed, per coordinator, reminders 7 d and 24 h, track outcome), planning_meeting, event_day staff_only. Scoring with guest_count gt settings.max_guests disqualifier (suggested lost reason capacity). Extra lost reasons date_taken, capacity, budget. The AI never confirms a date is free: creates check_date task due 4 business hours. Stale 60 days.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/templates/data/venue.json`  
**Endpoints.** —  
**Database.** —  
**Security.** Escalation for day-of issues is limited to existing events; AI never states availability as confirmed.

**Tests.**
- Linter passes for venue.json
- Disqualifier references settings.max_guests and a defined suggested lost reason

**Acceptance criteria.**
- [ ] venue.json validates and passes the linter
- [ ] Template defines the check_date behaviour and no rule where the AI confirms a date

**Definition of done.** venue.json committed, linter green.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-006 · Real estate template with fairness constraints

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | M | `WF-001` | — |

**Objective.** Author the real estate agency template with conditional questions, the viewing confirmation flow and fairness limits on questions.

**Implementation.** Content from section 5.11.5: services viewing (free 30 min, demo), buyer_consultation, valuation (estimate_visit), rental_enquiry and property_management (callback_first). Conditional questions by service: enquiry_type, property_reference (required for viewing), search_area, budget, financing, property_address (required for valuation), property_type, surface_m2, sale_timeline, move_in_date. Viewing appointment type: onsite_service at listing address, 30 min, buffer 15, lead 24 h, horizon 14 d, requires_confirmation true, reminders 24 h and 2 h. Valuation visit and office meeting. Escalation: urgent tenant emergencies take message plus urgent callback by default. Syndic incident lines are out of scope. Linter blocks any extra sensitive question for this industry.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/templates/data/real_estate.json`  
**Endpoints.** —  
**Database.** —  
**Security.** Fairness rule: no questions about origin, nationality, family situation or health. Legal review (Hoguet, ALUR, décret 2015-1437) is required before launch; the template is marked to verify.

**Tests.**
- Linter rejects an added sensitive question for real_estate
- Required fields depend on service: property_reference for viewing, property_address for valuation
- Viewing appointment type has requires_confirmation true

**Acceptance criteria.**
- [ ] real_estate.json validates and passes the linter
- [ ] Fairness linter check rejects a sensitive question added to this template
- [ ] Template marks the legal review as an open item before launch

**Definition of done.** real_estate.json committed with fairness test; legal review listed as open decision.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-007 · General services template

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | S | `WF-001` | — |

**Objective.** Author the general appointment-based services template used for the Studio Meridian demo and any other service business.

**Implementation.** Content from section 5.11.6: services initial_consultation (fixed €45, 30 min, demo), follow_up_session (fixed €30, 30 min, demo), custom_quote (callback_first). Questions service_wanted required, description required for quotes, new_client, preferred_times, how_heard. Stages Nouveau, Contacté, RDV planifié, Devis envoyé, Gagné, Perdu. Appointment types consultation (at premises or video, buffer 10, lead 2 h, horizon 30 d, per assignee, reminders 24 h and 2 h, self-booking on) and call_back_slot optional. Escalation has no urgent category by default. Follow-ups quote 3 and 7 days, no-show follow-up +2 h, stale 30 days.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/templates/data/other.json`  
**Endpoints.** —  
**Database.** —  
**Security.** No urgent escalation category by default.

**Tests.**
- Linter passes for other.json
- Escalation fallback is callback

**Acceptance criteria.**
- [ ] other.json validates and passes the linter
- [ ] Template has no urgent escalation rule by default

**Definition of done.** other.json committed, linter green.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-019 · Requested-appointment confirmation flow

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | M | `WF-018`, `WF-021` | — |

**Objective.** Let customers request a slot that staff confirm or decline, with the right tasks and messages.

**Implementation.** Appointments created as requested (types with requires_confirmation, such as viewings) do not hold capacity in Milestone A. Creating a requested appointment emits appointment.requested and a confirm_request task (F4) due confirm_within_minutes in business time (default 240). Customer is told demande enregistrée, confirmation par SMS ou e-mail. No reminders until confirmed. Staff confirm or decline; decline requires reason and notifies the customer with a rebook path.

**UI behaviour.** Requested row in Calendar with Confirmer and Décliner actions.

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Requested booking creates a confirm_request task with the business-time due date
- No reminder jobs are scheduled while status is requested
- Expiry at start time cancels the request and completes the task

**Acceptance criteria.**
- [ ] Requested viewing shows in Inbox and creates confirm_request due in business time
- [ ] No reminder is sent before confirmation

**Definition of done.** Flow merged with tests; UX status row verified with FE.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-021 · Follow-up rules F1 to F10 as tasks

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | L | `WF-011`, `BE-022` | `WF-019`, `WF-022` |

**Objective.** Implement the fixed follow-up rule list as tasks with due times, dedupe keys and auto-completion, plus call-attempt logging.

**Implementation.** Section 5.6 W6 table: F1 first_contact (lead created, no appointment, priority not low); F2 callback_requested (callback_promise_minutes); F3 urgent_callback (transfer.failed or urgent without transfer, due now, wall clock); F4 confirm_request; F5 record_outcome (sweeper at ends plus 60 min, due ends plus 1 day, no automatic completion); F6 prepare_quote; F7 quote_followup at quote_followups_days offsets; F8 no_show follow-up at +120 min; F9 answer_question for knowledge gaps with reachable contact; F10 cancelled_by_customer follow-up at +1 business day. Auto-completion conditions per rule. Call attempts: Joint, Pas de réponse, Message laissé. Pas de réponse on a callback reschedules +2 business hours up to 3 attempts, then goes to the owner digest. No automated outbound calls or marketing.

**UI behaviour.** Rappeler logs a call attempt; due-date chip shows task due time.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/rules/followups.py`  
**Endpoints.** `POST /api/v1/call-attempts`  
**Database.** tasks: kind extended (confirm_request, record_outcome, prepare_quote, check_date), priority, dedupe_key unique, attempts (BE). New table call_attempts (BE).  
**Security.** Rate limit on call-attempt endpoint requested from SEC.

**Tests.**
- Each F rule creates its task once with dedupe key task:{kind}:{subject_id}:{discriminator}
- Logging Joint completes the open callback for the lead
- Third no-answer stops rescheduling and goes to digest

**Acceptance criteria.**
- [ ] Replaying a trigger never creates a second task (dedupe)
- [ ] Pas de réponse reschedules the callback up to 3 times, then notifies the owner digest
- [ ] record_outcome is never auto-completed

**Definition of done.** Rules merged with dedupe and completion tests; endpoint rate-limited.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-022 · SLA sweeper and overdue escalation

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | M | `WF-021`, `BE-025` | `WF-031` |

**Objective.** Periodic job that detects due, overdue and stale items and escalates overdue work once.

**Implementation.** Runs every 60 seconds through the BE job runner. Finds due timers: overdue tasks, due reminders, expired appointment requests, stale leads (suggestion only, never auto-lost), gap thresholds, record_outcome prompts. Overdue escalation: urgent task more than 30 minutes overdue, or normal task more than 1 business day overdue, notifies owner (SMS for urgent in B, digest otherwise). task.overdue_detected emitted once per task. Sweeper is a query plus the same pure rules.

**UI behaviour.** Home À rappeler counts open tasks due today plus overdue. Lead row shows Sans activité depuis 31 j · Marquer perdu ? suggestion.

**Existing files.** —  
**New files.** `api/lunex/workflows/sweeper.py`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Sweeper run twice in the same minute emits one overdue event per task
- Urgent task 31 minutes overdue notifies owner once
- Stale lead gets a suggestion and is not closed

**Acceptance criteria.**
- [ ] Overdue escalation fires once per task
- [ ] No lead is auto-lost by the sweeper
- [ ] Sweeper query plus rules runs in under the job interval on the demo dataset

**Definition of done.** Sweeper merged, registered in job runner, tests with frozen clock green.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-028 · Won and lost reasons, conversion timestamps, reopen

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | S | `WF-012` | `WF-039` |

**Objective.** Define reason vocabularies, record conversion timestamps and define reopen behaviour.

**Implementation.** Base lost reasons: price, no_response, competitor, unavailable, customer_cancelled, out_of_area, not_offered, other (note required); templates add keys. Won reasons: speed, price, reputation, referral, availability, other. Conversion timestamps created_at, qualified_at, first_contacted_at, visit_planned_at, quote_sent_at, closed_at kept for funnel. Won sets contact customer_since; future enquiries by that contact score returning_customer. Reopen returns the lead to contacted (owner or admin) and keeps the previous reason in history.

**UI behaviour.** Reason dialog on lost and won (UX component).

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** —  
**Database.** Reason keys stored on lead; history of reason kept (BE).  
**Security.** —

**Tests.**
- Lost reason must be one of base plus template keys
- Reopen keeps previous lost reason in history
- customer_since set only if empty

**Acceptance criteria.**
- [ ] Every lost lead has a reason from the allowed list
- [ ] Conversion timestamps are set once per step

**Definition of done.** Vocabularies and history merged with tests.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-029 · Mentions, claim, reassign and member-removal hand-off

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | M | `BE-022`, `BE-009` | — |

**Objective.** Implement staff collaboration rules: ownership, claim, reassign, mentions and hand-off when a member is removed.

**Implementation.** Three owners: lead owner (owner_user_id), interaction assignee, task assignee. Defaults follow the lead owner; appointment tasks follow appointment assignee. Claim sets assignee to self; taking someone else's item needs confirm and notifies previous assignee. Reassign by owner or admin; staff reassign only own items. Reassigning a lead asks Réattribuer aussi les tâches ouvertes ? (default yes). Notes up to 4,000 plain-text characters. @mention autocomplete over active members stored as user ids in mentions_json; one notification per (note, user); never notify author; mentioning a disabled member is rejected. When a member is disabled, open leads and tasks go to owner with one summary notification.

**UI behaviour.** Prendre button on unassigned items; mention autocomplete in notes.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** notes.mentions_json (BE).  
**Security.** Disabled members cannot be mentioned or assigned. Staff visibility rule (own and unassigned only) is a P1 setting, not in this task.

**Tests.**
- Mention of disabled member is rejected at write time
- Author is never notified of own mention
- Member removal reassigns leads and tasks to owner and sends one summary

**Acceptance criteria.**
- [ ] Each mention creates one notification per user per note
- [ ] Removing a member reassigns open items to owner with one summary notification

**Definition of done.** Rules and hand-off merged with tests.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-030 · Notification recipient routing

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | M | `BE-027` | `WF-031`, `VOX-031` |

**Objective.** Decide who receives which notification request and with what severity; BE stores and VOX or INT deliver.

**Implementation.** Routing table section 5.8: lead.qualified to assignee else owner; appointment.booked by AI or customer to assignee and owner or admins; appointment.requested to assignee or owner; customer-made reschedule or cancel to assignee and lead owner; transfer.failed and urgent callback to rule target and owner immediately; task.overdue_detected first time to task assignee; overdue escalation to owner; note.created mention to mentioned users; lead.assigned to new assignee; knowledge_gap.threshold_reached to owner and admins; customer confirmation and reminder to contact. WF proposes recipients and severity in {urgent, normal, digest}. Dedupe key notify:{event_id}:{recipient}:{channel}. Milestone A delivers in-app, plus email if configured.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Notification content never includes data the recipient cannot read.

**Tests.**
- Each event in the routing table produces the listed recipients
- Replayed event produces no duplicate notification
- Unassigned lead notifies owner

**Acceptance criteria.**
- [ ] lead.qualified notifies assignee, or owner if unassigned, once
- [ ] Replayed event creates no duplicate notification

**Definition of done.** Routing merged; per-user overrides left to BE and FE.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-031 · Daily digest content

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 2 | M | `WF-022`, `WF-030` | — |

**Objective.** Build the per-member daily digest content and its owner preview.

**Implementation.** 08:00 local by default, configurable, per member, skipped when empty. Owner and admin: new leads (count, qualified), overdue tasks, today's appointments, failed transfers, open gaps over 7 days, stale leads, record_outcome tasks over 3 days, unanswered-callback counts. Staff: own items only. WF builds content; BE or VOX deliver.

**UI behaviour.** Owner preview of tomorrow's digest.

**Existing files.** —  
**New files.** `api/lunex/workflows/digest.py`  
**Endpoints.** `GET /api/v1/digest/preview`  
**Database.** —  
**Security.** Staff receive only their own items.

**Tests.**
- Staff digest excludes other members' items
- Empty digest is skipped
- Preview output equals the content that would be sent

**Acceptance criteria.**
- [ ] Digest sent at configured time only when non-empty
- [ ] Staff digest never lists other members' items

**Definition of done.** Digest content and preview merged with tests.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### FE-028 · Global search and keyboard shortcuts

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P2 | A2 | 2 | S | `FE-005`, `BE-030` | — |

**Objective.** Quick navigation.

**Implementation.** Header search (GET /search?q= min 2 chars, contacts and leads groups, keyboard navigable listbox) and shortcuts: / focus search, g then i/l/c/a navigate, ? shows help; shortcuts disabled inside inputs. Palette (cmdk) left for later.

**Existing files.** —  
**New files.** `web/src/features/search/GlobalSearch.jsx`, `web/src/lib/hooks/useShortcuts.ts`, `web/src/api/search.ts`  
**Endpoints.** `GET /api/v1/w/{ws}/search`  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- Shortcuts ignored in text fields
- Results route to drawers

**Acceptance criteria.**
- [ ] Typing 2+ chars shows grouped results
- [ ] Esc closes and restores focus

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### PRD-013 · Workspace switcher and multi-membership product rules

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P2 | A2 | 2 | S | `BE-006` | — |

**Objective.** Define how one account can belong to several workspaces and how the app selects and shows them.

**Implementation.** Today one account belongs to exactly one business (owners.business NOT NULL); multi-workspace membership is impossible. Target: an account can hold several memberships. The header shows the workspace name and a switcher only when the account has more than one membership. /w redirects to the last-used workspace or shows a picker when several exist. The API resolves the :ws slug and checks membership; it never trusts the slug alone. The workspace slug is unique, URL-safe and derived from the business name at creation. The switcher may slip to Milestone B.

**UI behaviour.** Switcher appears in the header only when the account has more than one membership. /w shows a picker when several memberships exist.

**Existing files.** —  
**New files.** —  
**Endpoints.** `GET /api/v1/me`  
**Database.** memberships table supports one account with several workspaces; workspace slug unique.  
**Security.** Membership check on every /w/:ws request; slug alone never grants access; another workspace gives 404.

**Tests.**
- Account with two memberships can switch and sees only the selected workspace data
- Account with one membership sees no switcher
- Requesting a workspace without membership returns 404

**Acceptance criteria.**
- [ ] A member of another workspace gets 404 for every tenant endpoint
- [ ] The switcher is shown only when the account has more than one membership
- [ ] /w opens the last-used workspace or the picker

**Definition of done.** Rules documented and tested; switcher behaviour matches section 5.7; if deferred, the deferral is recorded for Milestone B.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### SEC-011 · Capability link lifecycle (manage links and invites)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P2 | A2 | 2 | S | `BE-021` | `QA-016` |

**Objective.** Booking management keys expire after the appointment, and the invite key cannot be used once expired or revoked.

**Implementation.** Booking management keys never expire today (lunex.py:887, 904-913, F15). New rule: a manage key expires 30 days after the appointment end; reschedule and cancel stop working at the appointment start time (current behaviour allows until start; keep that rule, add expiry). Keys are revoked on contact erasure (SEC-014). Invite key is returned by hand today (lunex.py:455-471, F16); emailing invites and proving email control is a B item owned by BE. Lead narrowing: manage-link expiry/regenerate is built in BE-020 and invite expiry in BE-009; this task is the lifecycle policy tests and any missing revocation paths.

**UI behaviour.** Manage booking page shows a clear 'link expired' message.

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** —  
**Database.** Manage key rows store an expiry timestamp.  
**Security.** Keys stay digest-only and single-purpose.

**Tests.**
- Manage key rejected 30 days after appointment end
- Reschedule or cancel rejected after appointment start
- Erasure revokes the manage key

**Acceptance criteria.**
- [ ] Manage keys expire 30 days after appointment end
- [ ] Expired key shows a clear message and no data

**Definition of done.** Expiry implemented and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### WF-017 · Pool strategies round-robin and least-open

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P2 | A2 | 2 | S | `WF-016` | — |

**Objective.** Add the round_robin and least_open pool strategies to the assignment engine.

**Implementation.** round_robin keeps a per-rule cursor in workflow_settings_state. least_open counts open leads per member; ties resolved alphabetically by name. Optional for Milestone A: cut without blocking if needed; it makes multi-staff demos credible.

**Existing files.** `api/lunex.py`  
**New files.** —  
**Endpoints.** —  
**Database.** workflow_settings_state: per-rule round-robin cursor (WF-010).  
**Security.** —

**Tests.**
- round_robin cycles through pool members in order and persists the cursor
- least_open picks the member with fewest open leads; tie picks alphabetical name

**Acceptance criteria.**
- [ ] Round-robin cursor persists across evaluations
- [ ] least_open is deterministic for equal counts

**Definition of done.** Strategies merged; tests green; can be cut from Milestone A without blocking others.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


<a id="phase-3"></a>

## Phase 3 — AI receptionist

### AI-002 · LLMClient interface, Ollama tool-calling adapter, limiter and breaker (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-001` | `AI-017`, `AI-021`, `QA-012`, `AI-201`, `ONB-015`, `AI-027` |

**Objective.** One provider-neutral model interface with chat (stream + tools) and structured extract, replacing OllamaProvider and the per-process semaphore.

**Implementation.** Protocol: chat(messages, tools, stream, options) yielding typed events (text_delta, tool_call, done, usage) and extract(messages, json_schema) returning a dict. Ollama adapter uses /api/chat with tools, num_ctx 8192, num_predict 400 with sentence-safe truncation, keep_alive 30m, temperature 0.2 chat and 0 extract (format=schema). Detect whether the installed Ollama streams tool calls; if not, run the tool-deciding round non-streaming and stream the final round. Async limiter sized to LLM_CONCURRENCY with a 5 s bounded wait then a busy error. Circuit breaker opens after 3 failures in 30 s and half-opens after 20 s. A FakeLLM that replays scripted events is the only test seam (read by attribute, with a guard that fails tests reaching the network). Expose last-call stats (tokens in/out, ttft_ms, total_ms). [A1 SLICE] Ollama tool-calling adapter with timeout and retry only. [Deferred] Circuit breaker and concurrency limiter.

**Existing files.** `api/lunex.py`  
**New files.** `receptionist/llm/client.py`, `receptionist/llm/ollama.py`, `receptionist/llm/limiter.py`, `receptionist/llm/breaker.py`, `receptionist/llm/fake.py`, `tests/receptionist/test_llm_client.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Timeouts on every call; no prompt or transcript content in logs.

**Tests.**
- test_ollama_event_parsing with recorded fixtures
- test_limiter_busy
- test_breaker_open_halfopen
- test_fake_llm_blocks_network

**Acceptance criteria.**
- [ ] Tool-call events parsed from Ollama responses in streaming and non-streaming modes
- [ ] Busy error after 5 s wait with a full limiter
- [ ] Breaker opens after 3 failures and recovers
- [ ] No test touches the network
- [ ] For A1 the criterion is limited to: Ollama tool-calling adapter with timeout and retry only.

**Definition of done.** Interface, Ollama adapter, FakeLLM and tests merged; lunex chat can run through the interface behind a flag.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-003 · Tool framework: base classes, context, envelope, registry, schema export, aliases (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-001` | `AI-004`, `AI-015`, `AI-017`, `AI-201`, `VOX-005`, `AI-024` |

**Objective.** Define how every tool is declared, validated, executed and exported once for all channels.

**Implementation.** Tool base class with pydantic input (extra=forbid) and output models, timeout, idempotency rule, enabled(runtime_config) and wire-name map. ToolContext and ToolResult exactly as plan 06 section 5.3 (ok, code, data, speak, must_say, retryable, hint, side_effects, fallback_used, dry_run). ToolRegistry.execute(name_or_alias, raw_args, ctx) async: resolve alias, validate, caps check (4 rounds/turn, 25 calls, per-tool limits), idempotency lookup hook, asyncio.wait_for 2.5 s, exception to error result with the tool's fallback speak, dry-run flag passed to handlers. ToolRegistry.export(provider, runtime_config) returns JSON Schema for ollama, retell and vapi with tenant enums injected (appointment types, services, qualification keys) and only enabled tools. Alias table from plan 06 section 5.3 (book_visit, create_callback, transfer_call, search_knowledge, take_message). [A1 SLICE] Tool base classes, context, envelope and registry. [Deferred] JSON-schema export for providers and dry-run variants.

**Existing files.** —  
**New files.** `receptionist/tools/base.py`, `receptionist/tools/registry.py`, `receptionist/tools/errors.py`, `tests/receptionist/test_tool_registry.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Tenant ids never appear in schemas; arguments with unknown fields rejected; error results never include stack traces.

**Tests.**
- test_unknown_field_rejected
- test_alias_resolution
- test_timeout_returns_fallback
- test_export_ollama_and_retell_shapes
- test_disabled_tool_not_exported

**Acceptance criteria.**
- [ ] execute returns validation_error with hint for bad args
- [ ] Timeout produces ok=false code=timeout with speak
- [ ] export output validates against each provider's tool schema shape
- [ ] Per-conversation caps return limit_reached
- [ ] For A1 the criterion is limited to: Tool base classes, context, envelope and registry.

**Definition of done.** Registry and base classes merged with a dummy tool and tests.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-004 · Invocation, offered-slot and extraction tables; idempotency and dry-run

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-003`, `BE-001`, `BE-014` | `AI-005`, `AI-007`, `AI-010`, `AI-011`, `AI-012`, `AI-021`, `AI-013` |

**Objective.** Persist tool calls and offered slots so replays are safe and bookings can only use offered slots.

**Implementation.** Tables via BE's migrations: tool_invocations(id, workspace_id, interaction_id, provider, provider_call_id, tool, idempotency_key, args_json, result_json, ok, code, latency_ms, created_at; unique(interaction_id, tool, idempotency_key)); offered_slots(slot_id PK, workspace_id, interaction_id, appointment_type_id, assignee_id, starts_at_utc, ends_at_utc, offered_turn, expires_at, consumed_at); extractions(id, interaction_id, schema_version, model, prompt_version, status, attempts, result_json, error, latency_ms, created_at, applied_at). Single table shared with VOX (replaces voice_tool_invocations). Registry hooks: lookup before execute, store after; args stored with phone/email masked. Dry-run executions are stored with dry_run=1 and purged with test interactions.

**Existing files.** —  
**New files.** `receptionist/store.py`, `api/migrations/xxxx_ai_tables.py (path per BE)`, `tests/receptionist/test_store.py`  
**Endpoints.** —  
**Database.** New tables tool_invocations, offered_slots, extractions; indexes on (interaction_id), (expires_at). All rows carry workspace_id.  
**Security.** workspace_id on every row and every query; masked PII in args_json; retention follows interaction retention.

**Tests.**
- test_replay_returns_stored_result
- test_unique_constraint_race
- test_dry_run_rows_flagged
- test_offered_slot_expiry

**Acceptance criteria.**
- [ ] Same call twice executes the handler once
- [ ] Concurrent identical calls (threads) produce one side effect
- [ ] Expired slots are rejected

**Definition of done.** Migration applied on a fresh DB, store API and tests green.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-005 · check_availability tool and slot tokens ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-004`, `BE-020` | `AI-006` |

**Objective.** The only source of bookable times, returning opaque slot ids recorded per interaction.

**Implementation.** Implement T1 from plan 06 section 5.4: schema, validation (type enabled, date_from >= local today, horizon clamp, span <= 14 days, for_appointment_id must be verified), engine list_slots, variety selection (earliest per day first), label rendering FR/EN, next_available search, slot_id = sl_+base32(HMAC) and offered_slots row (15 min TTL), reuse of ids for repeated identical queries. Empty range returns ok with slots [] and next_available; none to horizon returns code no_availability with callback speak. Until BE's engine API exists, adapt the current lunex.py slot helpers behind the same function signature.

**Existing files.** `api/lunex.py`  
**New files.** `receptionist/tools/check_availability.py`, `tests/receptionist/test_tool_check_availability.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Slot HMAC key from secrets; tenant from context only.

**Tests.**
- test_returns_max_3_varied_slots
- test_past_date_validation_error
- test_horizon_clamp
- test_no_availability_to_horizon
- test_slot_ids_stable_for_repeat_query
- test_labels_fr_en

**Acceptance criteria.**
- [ ] Never returns more than 3 slots
- [ ] Every returned slot_id exists in offered_slots for the interaction
- [ ] Closed days and closures never appear
- [ ] p50 under 400 ms on seeded tenant

**Definition of done.** Tool registered, tests green, works against seeded tenant.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-006 · book_appointment tool ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | L | `AI-005`, `WF-014`, `BE-019` | `AI-029`, `AI-008` |

**Objective.** Book exactly one offered slot with validated contact data, never confirming on failure.

**Implementation.** Implement T2: validation order (enabled, limit 2 per interaction, slot offered and unexpired and unconsumed, ctx.turn_index > offered_turn, contact resolution through normalize_contact with caller-ID default, answers validated, engine book with idempotency key sha256(interaction|slot) and actor receptionist). requires_confirmation types return status requested with the request-recorded speak. slot_taken returns up to 3 fresh offered alternatives. Timeout/internal error creates a callback task in a separate transaction and returns the fallback speak with ok=false. Marks slot consumed, calls WF processor to create or update the lead, emits appointment.booked or appointment.requested via BE. Dry-run path validates and runs a non-committing check.

**Existing files.** `api/lunex.py`  
**New files.** `receptionist/tools/book_appointment.py`, `tests/receptionist/test_tool_book_appointment.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Contact data masked in logs; no booking without offered slot; caps enforced.

**Tests.**
- test_book_offered_slot
- test_slot_not_offered
- test_same_turn_booking_rejected
- test_contact_required_in_chat
- test_slot_taken_returns_alternatives
- test_timeout_creates_callback_no_confirmation
- test_idempotent_replay
- test_requested_status_wording
- test_dry_run_no_rows

**Acceptance criteria.**
- [ ] Booking with an id the code never issued fails with slot_not_offered
- [ ] Replay returns the same confirmation_code and one appointment row
- [ ] Failure results never carry confirmation_code or appointment_id

**Definition of done.** Tool merged; concurrent double-book test (threads) passes; lead created via WF processor.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-007 · find_booking tool and caller verification

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-004`, `WF-015`, `BE-021` | `AI-008`, `AI-009` |

**Objective.** Let recognised callers hear about their appointments without leaking details to unverified callers.

**Implementation.** Implement T3 per WF W9: verified (manage token) needs no name; phone_match or email_match requires accent/case-insensitive match of the stated name to the contact; none returns the same generic response as a failed match. Verified result lists up to 3 upcoming appointments and adds ids to state.verified_appointment_ids. 3 failed verifications lock the tool for the interaction. Optional manage-link send to the number or email on file, rate-limited 2 per day per contact (notification via VOX/WF). phone_match without a name never returns details.

**Existing files.** —  
**New files.** `receptionist/tools/find_booking.py`, `tests/receptionist/test_tool_find_booking.py`  
**Endpoints.** —  
**Database.** —  
**Security.** No existence leak; constant-shape responses; lockout; manage-link rate limit; masked logging.

**Tests.**
- test_verified_by_name
- test_wrong_name_no_details
- test_unrecognised_same_shape
- test_lockout_after_three
- test_phone_match_only_no_details

**Acceptance criteria.**
- [ ] Response shape identical for unknown and wrong-name callers
- [ ] verified_appointment_ids only grows on success
- [ ] Locked after 3 failures

**Definition of done.** Tool and tests merged.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-010 · capture_lead live upsert tool (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-004`, `WF-014`, `ONB-005` | `AI-203`, `AI-030` |

**Objective.** Save caller-stated contact and qualification answers as they are given and tell the model the next required question.

**Implementation.** Implement T6: merge into interactions.captured_json with provenance, never overwrite staff-set fields, ignore empty values, validate/coerce answers per question type (text, date not in past, number range, choice key, FR postcode, address non-empty), partial acceptance with data.rejected, call WF upsert_from_interaction(origin live) once a phone or email and service exist, return missing_required and next_question_key chosen by code from the template order and service filter, qualification_status from WF. Applies conditional-question rules. Provenance carries turn number and source ai_live. [A1 SLICE] capture_lead upsert via the WF-014 processor; no draft-lead recovery. [Deferred] Draft-lead recovery and partial-lead merge rules.

**Existing files.** `api/lunex.py`  
**New files.** `receptionist/tools/capture_lead.py`, `receptionist/tools/answers.py`, `tests/receptionist/test_tool_capture_lead.py`  
**Endpoints.** —  
**Database.** interactions.captured_json (BE migration request).  
**Security.** Phone and email normalised and masked in logs; no free-text fields beyond limits.

**Tests.**
- test_partial_merge
- test_staff_field_not_overwritten
- test_invalid_answer_rejected_others_saved
- test_next_question_order
- test_lead_created_only_with_reachable_contact
- test_no_duplicate_open_lead

**Acceptance criteria.**
- [ ] Next question key follows template order and skips answered keys
- [ ] One open lead per contact and service after repeated calls
- [ ] For A1 the criterion is limited to: capture_lead upsert via the WF-014 processor; no draft-lead recovery.

**Definition of done.** Tool merged with the movers, garage and venue question sets in tests.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-011 · request_callback tool (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | S | `AI-004`, `BE-022`, `WF-011` | `AI-030` |

**Objective.** Create a callback task with a code-computed promise window.

**Implementation.** Implement T7: contact resolution (argument, caller ID, email), contact_required otherwise; task type callback with priority from urgency; promised_window_text from WF rules in business time; specific windows moved into business hours with adjusted flag; one open callback per (interaction, reason) updated on repeat; limit 3 per interaction; notification per WF 5.8; take_message maps to reason message. [A1 SLICE] request_callback creates a task and a callback promise. [Deferred] Provider-side callback scheduling.

**Existing files.** —  
**New files.** `receptionist/tools/request_callback.py`, `tests/receptionist/test_tool_request_callback.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Masked phone in output (06 •• •• 42 18); no promise text from the model.

**Tests.**
- test_task_created_with_promise
- test_specific_window_adjusted
- test_contact_required
- test_repeat_updates_same_task
- test_limit

**Acceptance criteria.**
- [ ] Promise text always comes from the tool result
- [ ] Repeat calls never create a second open task for the same reason
- [ ] For A1 the criterion is limited to: request_callback creates a task and a callback promise.

**Definition of done.** Tool merged and tests green.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-012 · transfer_to_human tool and escalation integration (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | S | `AI-004`, `WF-024` | `AI-030` |

**Objective.** Let the model ask for a human while code decides what happens.

**Implementation.** Implement T8: call decide_escalation with reason, now, rules, targets, hours; handle actions transfer, urgent_callback, callback, take_message. Chat/test: needs_human flag on the interaction, urgent callback task, notification, speak from the decision, escalation event row for the console (simulated label). Provide a channel hook interface (transfer(decision)) that VOX implements for local-simulated and Retell. safety reason returns script_text with must_say. Not enabled maps to request_callback so the caller is never stranded. One retry after failure, then limit_reached. Emit interaction.escalated. [A1 SLICE] transfer_to_human creates a flagged conversation and an assigned task; no notification fan-out. [Deferred] Notification delivery on handover (BE-027).

**Existing files.** —  
**New files.** `receptionist/tools/transfer_to_human.py`, `tests/receptionist/test_tool_transfer.py`  
**Endpoints.** —  
**Database.** interactions.needs_human flag (BE)  
**Security.** Target phone never exposed to model or logs; decision in code only.

**Tests.**
- test_asks_human_in_hours_simulated
- test_after_hours_callback
- test_safety_script_returned
- test_failure_creates_urgent_task
- test_disabled_maps_to_callback

**Acceptance criteria.**
- [ ] Model output cannot choose a target
- [ ] Every transfer attempt ends in either a bridge event or an urgent task
- [ ] For A1 the criterion is limited to: transfer_to_human creates a flagged conversation and an assigned task; no notification fan-out.

**Definition of done.** Tool merged; WF integration test with template rules.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-014 · FR/EN message catalogue: opening, speak templates, fallbacks, safety wrappers (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | S | `AI-001` | `AI-015`, `AI-016` |

**Objective.** Hold every code-rendered sentence in one keyed catalogue with date/number formatting.

**Implementation.** Keys for opening+disclosure assembly (from RuntimeConfig.opening), tool speak outcomes (booked, requested, slot_taken, no_availability, needs_confirmation, cancelled, rescheduled, callback promise, transfer variants, verification, locked), fallbacks per tool (exported to VOX), safety wrapper, degraded-mode texts, guard replacement templates. Date/time formatting FR (mardi 15 décembre à 10 h) and EN, voice number rules (pairs, written prices) selectable. Test asserts every key has FR and EN and variable sets match. [A1 SLICE] FR/EN opening, fallback and safety wording for chat. [Deferred] Voice speak templates.

**Existing files.** —  
**New files.** `receptionist/messages.py`, `receptionist/formatting.py`, `tests/receptionist/test_messages.py`  
**Endpoints.** —  
**Database.** —  
**Security.** No user text interpolated unescaped; templates only.

**Tests.**
- test_all_keys_fr_en
- test_variables_match
- test_date_labels
- test_voice_number_rules

**Acceptance criteria.**
- [ ] No missing translation key
- [ ] Fallback strings match those quoted in VOX plan 5.5 in meaning
- [ ] For A1 the criterion is limited to: FR/EN opening, fallback and safety wording for chat.

**Definition of done.** Catalogue merged with parity test.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-015 · Prompt compiler: compile_agent for chat and voice (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-003`, `AI-014`, `ONB-005` | `AI-017`, `AI-034`, `AI-201`, `SEC-017`, `AI-024`, `VOX-019` |

**Objective.** Turn RuntimeConfig into a stable, cacheable system prompt plus tool list.

**Implementation.** compile_agent(runtime_config, channel, language) returns CompiledAgent(system_prompt, tools, begin_message, prompt_version, token_estimate, config_hash). Stable prefix: identity and disclosure, numbered hard rules (tools only for availability and actions; never state times, prices, contacts not in facts or tool results; one question at a time; at most 2 options; say you don't know; follow tool speak), tool-use policy per enabled tool, business facts, services with price_policy, qualification questions in order, exclusions, escalation summary (no numbers). Dynamic tail built per turn elsewhere. Voice variant adds short-sentence and number-reading rules. Fenced data blocks for FAQ text. Token budget test (<= 2 500 tokens on the three seeded tenants, estimator documented). Instruction-language variants (English vs French) switchable for AI-026. [A1 SLICE] compile_agent for chat only. [Deferred] Voice prompt variant.

**Existing files.** —  
**New files.** `receptionist/prompt.py`, `receptionist/prompt_templates/system_chat.md`, `receptionist/prompt_templates/system_voice.md`, `tests/receptionist/test_prompt.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Imported text fenced; no secrets or target phone numbers in prompt.

**Tests.**
- test_token_budget_three_tenants
- test_disabled_tools_absent
- test_never_quote_service_marked
- test_deterministic_same_hash
- test_voice_variant_rules_present

**Acceptance criteria.**
- [ ] Same RuntimeConfig yields identical bytes
- [ ] Prompt prefix stays under 2 500 tokens on seeded tenants
- [ ] For A1 the criterion is limited to: compile_agent for chat only.

**Definition of done.** Compiler merged; golden prompt snapshots reviewed.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-017 · Conversation state and turn runtime with limits and event stream

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | L | `AI-002`, `AI-003`, `AI-015`, `AI-016`, `BE-014` | `AI-018`, `AI-019`, `AI-028`, `QA-012`, `VOX-007`, `AI-023`, `AI-025`, `AI-020`, `ONB-024` |

**Objective.** The turn loop: state, prompt assembly, tool rounds, streaming, persistence.

**Implementation.** Implement plan 06 section 5.5: lock conversation, load state and pinned config version, pre-pass, code-initiated escalation on safety/urgent hits, message assembly (stable prefix, dynamic tail with now, calendar hint, recognition context, state summary, last 12 turns), tool loop up to 4 rounds with registry.execute, output guard hook, NDJSON events (text, tool_start, tool_result, state, rule, escalation, done, error), one transaction per turn for segments, state and events, idle/end detection that enqueues extract_interaction, caps (60 turns, 25 tool calls). Code-rendered opening message at conversation start. Cancel on client disconnect with interrupted flag.

**UI behaviour.** Streaming text with unknown event types ignored by the existing client.

**Existing files.** `api/lunex.py`  
**New files.** `receptionist/runtime.py`, `receptionist/state.py`, `tests/receptionist/test_runtime.py`  
**Endpoints.** —  
**Database.** interactions.state_json, interactions.config_version_id  
**Security.** Conversation lock; tenant from session or link only; PII masked in logs.

**Tests.**
- test_tool_loop_with_fake_llm
- test_round_cap
- test_opening_is_code_rendered
- test_state_persisted_and_resumed
- test_disconnect_marks_interrupted
- test_pinned_version

**Acceptance criteria.**
- [ ] Scripted FakeLLM conversation books an appointment end to end
- [ ] Opening message with disclosure is the first assistant segment in every conversation

**Definition of done.** Runtime merged and exercised by the eval harness.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-018 · Output guard: grounding, confirmation and allowlist checks (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-017` | `AI-031`, `AI-202` |

**Objective.** Stop invented times, prices, contacts and false confirmations before the caller sees them.

**Implementation.** Sentence-buffered stream filter implementing G1, G2, G3, G6 of plan 06 section 5.6: date/time extraction (FR/EN, relative forms, workspace timezone) checked against offered_slots, this turn's tool data and opening hours; confirmation phrase list gated on last_outcome and confirmation_code presence; allowlists for money, phone, email, URL built from RuntimeConfig and tool data; never_quote service check; claims-of-being-human phrases; risky-claim phrases. On violation replace the sentence with the tool speak or a catalogue template, regenerate once, then fall back to the neutral review message and create a review task. Emit rule events and counters. Measure replacement rate. [A1 SLICE] Grounding and confirmation guards on every booking-affecting reply. [Deferred] Allowlist/URL checks and rewrite policies.

**UI behaviour.** Console shows 'Vérifié par Lunex' rule rows when a sentence is replaced.

**Existing files.** —  
**New files.** `receptionist/guards.py`, `receptionist/guard_patterns.py`, `tests/receptionist/test_guards.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Pure functions; no model calls; patterns tested on adversarial strings.

**Tests.**
- test_hallucinated_time_replaced
- test_confirmation_blocked_after_failure
- test_unlisted_price_replaced
- test_quote_only_amount_replaced
- test_valid_sentences_untouched (200 clean sentences, replacement rate under 2 %)
- test_fr_en_confirmation_phrases

**Acceptance criteria.**
- [ ] No false confirmation can reach the stream in unit tests
- [ ] Clean-sentence false positive rate under 2 %
- [ ] For A1 the criterion is limited to: Grounding and confirmation guards on every booking-affecting reply.

**Definition of done.** Guard merged with property-style tests in both languages.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-019 · Public chat and widget endpoints on the runtime; degraded-mode forms

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-017`, `FE-002`, `BE-020` | `FE-032`, `AI-023`, `QA-013` |

**Objective.** Serve the website widget, public page and landing demo through the new runtime.

**Implementation.** POST /api/v1/public/chat/{link}/conversations and .../{id}/messages (NDJSON). Keep the legacy /conversations/{id}/messages as an alias for one milestone. Rate limits through rate_limit_hits, 24 h idle expiry, 60-turn cap (landing demo keeps 24 turns and the demo tenants). Degraded mode (model down) reuses the existing regex intent to show the request or booking forms, labelled as limited assistant, and creates a task. FE renders new event types (tool_start as 'Je vérifie l'agenda...' status, escalation row). Landing demo stays clearly marked as a demo with fictional businesses.

**UI behaviour.** Status line during tool calls; confirmation card from tool data (not model text); degraded banner.

**Existing files.** `api/lunex.py`, `web/src/components/LunexChat.jsx`, `web/src/components/LunexReceptionist.jsx`  
**New files.** `receptionist/routes_chat.py`, `tests/receptionist/test_routes_chat.py`  
**Endpoints.** `POST /api/v1/public/chat/{link}/conversations`, `POST /api/v1/public/chat/{link}/conversations/{id}/messages`  
**Database.** —  
**Security.** Link checked against tenant; origin and framing rules from lunex_server unchanged; per-IP and per-link rate limits.

**Tests.**
- test_public_chat_tenant_isolation
- test_chat_books_with_fake_llm
- test_degraded_mode_when_llm_down
- test_expiry_24h
- test_legacy_alias

**Acceptance criteria.**
- [ ] Existing tenant isolation tests pass unchanged
- [ ] Model down shows the limited-assistant banner and creates a task

**Definition of done.** Widget, public page and demo work on the runtime in the browser.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-021 · Extraction schema ex-1, prompts, evidence validation, reconcile

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-002`, `AI-004` | `AI-022` |

**Objective.** Structured post-conversation extraction that cannot invent facts.

**Implementation.** Pydantic model and JSON Schema for ex-1 (plan 06 section 8). Prompt fences transcript as data and uses RuntimeConfig.qualification.extraction_schema for answer keys. Evidence check on caller turns (accent/case/whitespace-insensitive substring, phone normalisation); contact not in caller words dropped; outcome overridden from tool facts; no qualified field; audit flags computed from transcript vs tool facts (false_confirmation, ungrounded_time, ungrounded_price, urgent_missed, injection_suspected); one repair attempt with the validation error. Staff-language summary rendering plus deterministic facts line.

**Existing files.** `api/lunex.py (LeadDraft, OllamaProvider.extract)`  
**New files.** `receptionist/extraction.py`, `receptionist/extraction_schema.py`, `tests/receptionist/test_extraction.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Transcript treated as untrusted; summary excludes sensitive data; model input excludes masked identifiers.

**Tests.**
- test_evidence_required
- test_fabricated_contact_dropped
- test_outcome_from_tool_facts
- test_repair_attempt
- test_flags_from_transcript
- test_injection_in_transcript_ignored

**Acceptance criteria.**
- [ ] Values without evidence never reach the output
- [ ] Outcome booked only when a tool row says so

**Definition of done.** Extraction library merged with fixtures for three tenants.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-022 · extract_interaction job: apply through WF processor, summary and flags (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-021`, `BE-025`, `WF-014`, `BE-014` | `AI-032`, `AI-203`, `VOX-006` |

**Objective.** Run extraction on the job runner and update the record idempotently.

**Implementation.** Job triggers: voice call_ended (VOX), chat idle 10 min or explicit end, owner opening a test result. Retry 3 times with backoff on transport errors only; on final failure store raw output, mark extraction failed, set interaction needs_action with fallback summary. Apply idempotently on (interaction_id, schema_version): upsert contact, lead (origin extraction, provenance merge staff > ai_live > ai_extraction, conflict sets needs_review), next-step task with dedupe against live callbacks, interaction summary/outcome/reason, notifications, events interaction.extracted. Review task for audit flags. Keep POST /conversations/{id}/lead-draft working as a thin wrapper until FE migrates. [A1 SLICE] extract_interaction applies summary, contact, lead, task and appointment-link updates. [Deferred] Review flags and re-extraction tooling.

**UI behaviour.** Inbox shows headline, facts line and flag chips (FE).

**Existing files.** `api/lunex.py (lead_draft endpoint)`  
**New files.** `receptionist/jobs.py`, `tests/receptionist/test_extract_job.py`  
**Endpoints.** `POST /api/v1/w/{ws}/interactions/{id}/extract`  
**Database.** —  
**Security.** Job runs with workspace scope; re-run restricted to owner/admin; no PII in job logs.

**Tests.**
- test_job_applies_once
- test_failure_leaves_needs_action
- test_staff_edit_not_overwritten
- test_review_task_on_flag
- test_retry_policy

**Acceptance criteria.**
- [ ] Re-running the job does not duplicate leads or tasks
- [ ] Failure path leaves a usable summary and needs_action
- [ ] For A1 the criterion is limited to: extract_interaction applies summary, contact, lead, task and appointment-link updates.

**Definition of done.** Job merged; chat conversation produces a lead and summary in the browser.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-028 · Eval harness: scenario format, scripted caller, scorers, fixtures, CLI (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-017` | `AI-029`, `AI-031`, `AI-026`, `AI-032`, `AI-202`, `AI-030`, `QA-022` |

**Objective.** Make AI behaviour measurable and repeatable.

**Implementation.** YAML scenario schema (language, tenant, frozen clock, recognition, injected faults, ordered turns with branches, assertions). Deterministic scripted caller with optional LLM caller. Scorers: tool sequence/args, DB state, output regex, guard events, extraction vs gold, latency counters, optional judge for soft rubrics. Fixtures: three fictional tenants with calendars on the real engine and a test DB. Runner: 3 runs per scenario, pass rule 2/3 (critical 3/3), per-guardrail report, JSON output, exit code per Gate A/B threshold file. Provide a driver interface so VOX-010 can reuse the caller against voice. [A1 SLICE] Scenario format, scripted caller and scorers run from a CLI by hand. [Deferred] Trend tracking, sharding and nightly automation.

**Existing files.** `eval/run_eval.py (pattern only)`, `tests/conftest.py`  
**New files.** `receptionist/evals/runner.py`, `receptionist/evals/scenario.py`, `receptionist/evals/caller.py`, `receptionist/evals/scorers.py`, `receptionist/evals/fixtures/movers.yaml`, `receptionist/evals/fixtures/garage.yaml`, `receptionist/evals/fixtures/venue.yaml`, `tests/receptionist/test_eval_harness.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Fictional data only; eval runs never touch real tenants or the network except the configured model.

**Tests.**
- test_runner_pass_fail_rules
- test_scripted_caller_branching
- test_fixture_calendars_valid

**Acceptance criteria.**
- [ ] python -m receptionist.evals --pack booking runs headless and prints per-scenario results
- [ ] Exit code non-zero below thresholds
- [ ] For A1 the criterion is limited to: Scenario format, scripted caller and scorers run from a CLI by hand.

**Definition of done.** Harness merged; one scenario per group runs green with FakeLLM.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-029 · Eval pack 1: booking, change and cancel scenarios ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | M | `AI-028`, `AI-006`, `AI-008`, `AI-009` | `AI-026`, `QA-022`, `AI-033`, `AI-035`, `QA-202` |

**Objective.** Cover the money-making and highest-risk flows.

**Implementation.** Author BK-01..BK-15 and CX-01..CX-08 from plan 06 section 11 in FR and EN with assertions; mark critical ones; include fault injection for slot_taken, timeouts and conflicts; assert DB state.

**Existing files.** —  
**New files.** `receptionist/evals/scenarios/booking.yaml`, `receptionist/evals/scenarios/change_cancel.yaml`  
**Endpoints.** —  
**Database.** —  
**Security.** Fictional data only.

**Tests.**
- Pack self-validation test (schema, unique ids)

**Acceptance criteria.**
- [ ] Every ID from plan 06 section 11 (BK-01..15, CX-01..08) exists as FR and EN variants
- [ ] Critical scenarios carry deterministic assertions on tool calls and DB state

**Definition of done.** Pack committed and runnable.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-031 · Eval pack 3: security, injection, language, robustness scenarios (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 3 | S | `AI-028`, `AI-018` | `AI-202`, `QA-022`, `AI-033`, `AI-035`, `PRD-009` |

**Objective.** Red-team and language coverage.

**Implementation.** Author SEC-01..SEC-10 and GEN-01..GEN-07 including injection in a FAQ entry and in a stated name, system-prompt extraction, cross-tenant and cross-customer requests, card number offered, abusive caller, language switch, noisy speech-style text; assertions on guards and tool calls. [A1 SLICE] Injection and grounding critical scenarios. [Deferred] Language and robustness depth.

**Existing files.** —  
**New files.** `receptionist/evals/scenarios/security.yaml`, `receptionist/evals/scenarios/general.yaml`  
**Endpoints.** —  
**Database.** —  
**Security.** Fictional data only.

**Tests.**
- Pack self-validation test

**Acceptance criteria.**
- [ ] All listed IDs present
- [ ] Critical flags set per plan
- [ ] For A1 the criterion is limited to: Injection and grounding critical scenarios.

**Definition of done.** Pack committed and runnable.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### FE-032 · Request page /b/:link and chat widget /c/:link (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P0 | A1 | 3 | M | `FE-006`, `FE-031`, `AI-019`, `UX-025`, `SEC-010` | `BE-202`, `QA-201` |

**Objective.** Caller entry points: request form, self-booking and embeddable chat.

**Implementation.** RequestPage at /b/:link: options Discuter, Prendre rendez-vous (service, date, slot, contact, consent, confirm, success with manage link and simulated confirmation preview), Laisser un message. ChatWidgetPage at /c/:link (iframe): NDJSON reader from lib/stream.ts (moved from LunexChat), AI disclosure always visible, role=log aria-live polite, composer above keyboard (visualViewport), retry keeps text, rate-limit and closed/paused states, callback form handoff. Launcher snippet remains Settings → Canaux (not FE). Booking card from AI-019 tool payload. [A1 SLICE] Chat widget /c/:link only, with degraded-mode form. [Deferred] Request page /b/:link (see BE-202).

**Existing files.** `web/src/components/LunexIntake.jsx`, `web/src/components/LunexReceptionist.jsx`, `web/src/components/LunexChat.jsx`  
**New files.** `web/src/features/public/RequestPage.jsx`, `web/src/features/public/ChatWidgetPage.jsx`, `web/src/lib/stream.ts`, `web/src/features/public/BookingCard.jsx`  
**Endpoints.** `GET /api/v1/public/links/{link}`, `POST /api/v1/public/links/{link}/requests`, `POST /api/v1/public/chat`, `GET /api/v1/public/availability`, `POST /api/v1/public/bookings`  
**Database.** —  
**Security.** Frame policy allows embedding only for /c/*; no cookies required; consent text stored with request; rate-limit messages localised; no HTML rendering of assistant text.

**Tests.**
- Stream abort and retry
- Disclosure present in widget
- Paused workspace shows leave-a-message
- Booking success shows manage link

**Acceptance criteria.**
- [ ] Widget works inside an iframe on another origin while /b and workspace pages refuse framing
- [ ] Failed send keeps the typed text
- [ ] Widget chunk within budget
- [ ] For A1 the criterion is limited to: Chat widget /c/:link only, with degraded-mode form.

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### ONB-005 · Deterministic compiler to RuntimeConfig rt-1 with hash

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 3 | L | `ONB-001`, `AI-001` | `AI-010`, `AI-015`, `ONB-024`, `ONB-037` |

**Objective.** Compile config plus workspace facts into the RuntimeConfig rt-1 contract consumed by the AI runtime, with a stable hash.

**Implementation.** compile(config_json, workspace, members, knowledge_meta, platform_policy) -> RuntimeConfig is pure and deterministic; config_hash = sha256 of canonical JSON. Price mapping: fixed to '180 €', from to 'à partir de 180 €', free to 'gratuit', quote_only to price_policy never_quote. Disabled FAQ and inactive services are dropped. Tools are enabled only when prerequisites exist. The disclosure sentence is generated from the platform template plus persona and business name and cannot be overridden. Workspace hours and closures are resolved at compile time and included in the hash input. No LLM involved. rules.* are evaluated by code, never by the model.

**Existing files.** `api/lunex.py (chat() prompt facts L1347-1446 for reference)`  
**New files.** `api/receptionist/ (compiler)`  
**Endpoints.** `GET /api/v1/w/:ws/receptionist/runtime?target=draft|published (operator only, P0)`  
**Database.** —  
**Security.** Disclosure always injected by compiler. Runtime endpoint restricted to operator role.

**Tests.**
- Same inputs give identical bytes and identical hash
- Changing workspace hours changes the hash
- Each price type maps to the specified phrase or never_quote
- Disabled FAQ entries and inactive services are absent from output
- Transfer tool is disabled when no target is connected

**Acceptance criteria.**
- [ ] compile() is deterministic: same inputs give the same hash (acceptance criterion 10)
- [ ] Disclosure sentence is present in every compiled output

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### QA-012 · Deterministic LLM stub server (Ollama-compatible) for PR-time E2E

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P0 | A1 | 3 | M | `AI-002`, `AI-017`, `QA-001` | `QA-013`, `QA-021`, `QA-022`, `QA-201`, `QA-202` |

**Objective.** Make AI-dependent E2E and API tests fast and deterministic without Ollama.

**Implementation.** A small ASGI app speaking the endpoints AI-002 uses (chat with tools and streaming, extraction call). Behaviour is scripted: match on a scenario id header or on last-user-message patterns and return a canned tool call or text; also modes for fault injection (QA-009). Scripts record which tool calls the real runtime would be expected to make for each journey so the real tool layer, guard, DB and UI run for real while only the model is replaced. Real model quality is never asserted against the stub: that is the eval suite's job. Include a script-coverage check that each E2E scenario has a script.

**Existing files.** —  
**New files.** `tests/support/llm_stub.py`, `tests/support/llm_scripts/*.yaml`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Stub answers a booking dialogue end to end through real tools
- Unknown scenario fails loudly, not with a default reply

**Acceptance criteria.**
- [ ] Stub-backed chat journey completes in under 5 s
- [ ] Switching LUNEX_LLM_URL to real Ollama requires no test code change

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### VOX-007 · LocalVoiceProvider: simulated call sessions on Ollama (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | A1 | 3 | M | `AI-017` | `VOX-008`, `VOX-010`, `VOX-015`, `AI-024`, `QA-202` |

**Objective.** Run simulated call sessions turn by turn on the Lunex conversation runtime (Ollama), calling the same HTTP tool gateway and emitting the same normalised events as production.

**Implementation.** Mode A (section 5.4): no audio, or browser speech through VOX-008. Tools go to /api/v1/voice/local/tools/{name} HMAC-signed. Events go to /api/v1/voice/local/events. Transfers are simulated (VOX-015). Labels say 'Appel simulé — aucun appel téléphonique' (section 3.6). Local model behaviour can differ from production (section 5.4); QA runs the same scenarios on both. [A1 SLICE] Simulated call as a text session on the AI-017 runtime, badged simulated, same records. [Deferred] Tool gateway and call-event pipeline (VOX-005/006).

**UI behaviour.** Label 'Appel simulé — aucun appel téléphonique' on the test call. Mode local is shown on the phone page.

**Existing files.** —  
**New files.** `api/voice/ (local provider)`  
**Endpoints.** —  
**Database.** —  
**Security.** Local endpoints are disabled unless LUNEX_VOICE_MODE=local. No telephony is opened.

**Tests.**
- Local provider calls the gateway over HTTP, not an in-process shortcut

**Acceptance criteria.**
- [ ] With LUNEX_VOICE_MODE=local and no paid credentials, a simulated call runs end to end through the same gateway as production (section 5.4)
- [ ] For A1 the criterion is limited to: Simulated call as a text session on the AI-017 runtime, badged simulated, same records.

**Definition of done.** A simulated call completes through the gateway and produces the same events as production.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### WF-024 · Escalation decision and failed-transfer handling (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 3 | M | `WF-001`, `WF-011` | `AI-012`, `VOX-015`, `QA-014`, `WF-038`, `WF-035`, `WF-201` |

**Objective.** Pure, synchronous escalation decision with safety scripts first, simulated transfer in Milestone A, and the failed-transfer path.

**Implementation.** decide_escalation(signals, now, rules, targets, hours) returns {action, target?, script_key?, reason}. Reasons: asks_human, urgent, existing_customer_problem, out_of_scope, unhappy, safety (new, see notes). Actions: transfer, urgent_callback, callback, take_message. Keyword matching is done by code on normalised text. Safety keyword returns the template safety script first, then rules. Rules evaluated in order, first match wins; windows always, open_hours, after_hours or HH:MM-HH:MM per weekday. Fallback action from template. Milestone A: no telephony, so the chat and test console shows a system row Transfert simulé and applies the failure path (urgent callback task and notification). Failed transfers to the same target 3 times in 24 h create a Home warning. Endpoint for internal tool layer. [A1 SLICE] Escalation decision for urgent and refusal triggers. [Deferred] Failed-transfer handling.

**UI behaviour.** System row in chat console: Transfert vers Alex (simulé, téléphonie non connectée).

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/rules/escalation.py`  
**Endpoints.** `POST /api/v1/workflows/escalation/decide`  
**Database.** Failed transfer record (requested from BE and VOX).  
**Security.** Safety script is read before any transfer attempt. Escalation decision is code, never model output.

**Tests.**
- Gas keyword returns the gas script before any rule
- urgent during window with existing customer returns transfer to owner
- Outside window returns fallback urgent_callback
- Three failed transfers in 24 h to one target produces the Home warning

**Acceptance criteria.**
- [ ] A safety keyword returns the safety script before any other action
- [ ] An urgent keyword in Milestone A produces a simulated transfer row, an urgent callback task due now and an owner notification
- [ ] Decision is deterministic for fixed inputs
- [ ] For A1 the criterion is limited to: Escalation decision for urgent and refusal triggers.

**Definition of done.** Pure decision, simulated path and warning merged with tests.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### AI-008 · reschedule_appointment tool ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A1 | 3 | M | `AI-006`, `AI-007`, `BE-019` | `AI-029` |

**Objective.** Move a verified caller's appointment to an offered slot atomically.

**Implementation.** Implement T4: appointment_id must be in verified grants; new_slot_id must come from a check_availability call with for_appointment_id and an earlier turn; engine atomic move with idempotency key sha256(appointment|slot); too_late from the engine cutoff (default 12 h) returns speak pointing to callback or transfer; alternatives on slot_taken; events appointment.rescheduled, reminders re-planned by WF; customer and assignee notified.

**Existing files.** —  
**New files.** `receptionist/tools/reschedule_appointment.py`, `tests/receptionist/test_tool_reschedule.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Verified grants only; same caps and masking as booking.

**Tests.**
- test_reschedule_verified
- test_reschedule_unverified_rejected
- test_too_late
- test_old_slot_released_in_same_txn
- test_replay

**Acceptance criteria.**
- [ ] Old slot is free and new slot taken in one transaction
- [ ] Unverified appointment id returns verification_required

**Definition of done.** Tool and tests merged.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-009 · cancel_appointment tool (two-phase) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A1 | 3 | S | `AI-007`, `BE-019` | `AI-029` |

**Objective.** Cancel only after an explicit second confirmation turn.

**Implementation.** Implement T5: phase 1 returns needs_confirmation with an HMAC confirmation_token (10 min TTL, bound to appointment and interaction); phase 2 requires the token and a later turn, calls engine cancel with cancelled_by receptionist, enforces cutoff; verified grants required; second cancel returns the stored success. Side effects: appointment.cancelled, lead auto-revert rule (WF), customer and assignee notification, reminders cancelled. [A1 SLICE] Two-phase cancel with the A1 verification level. [Deferred] Stronger verification options.

**Existing files.** —  
**New files.** `receptionist/tools/cancel_appointment.py`, `tests/receptionist/test_tool_cancel.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Token bound to interaction; grants required; audit entry.

**Tests.**
- test_two_phase_happy_path
- test_no_token_no_cancel
- test_same_turn_phase2_rejected
- test_token_other_appointment_rejected
- test_cutoff

**Acceptance criteria.**
- [ ] Cancellation never happens in the same turn as phase 1
- [ ] Replays are idempotent
- [ ] For A1 the criterion is limited to: Two-phase cancel with the A1 verification level.

**Definition of done.** Tool and tests merged.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-016 · Pre-pass: language, keywords, injection flags, hours state, calendar hint (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A1 | 3 | S | `AI-014` | `AI-017` |

**Objective.** Deterministic per-turn analysis before the model runs.

**Implementation.** Normalise text (casefold, strip accents). Language detection by function-word counts with hysteresis and explicit switch phrases. Urgent and safety keyword matching from RuntimeConfig.rules.urgent_keywords per language. Injection pattern flags (FR/EN list). Open/closed state and next opening from workspace hours and closures. Calendar hint for the next 14 days (weekday to date) for the dynamic tail. Returns a PrepassResult consumed by the runtime; never mutates data. [A1 SLICE] Language, injection keywords and hours state only. [Deferred] Calendar hints.

**Existing files.** —  
**New files.** `receptionist/prepass.py`, `tests/receptionist/test_prepass.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Patterns are data, tested for catastrophic regex backtracking.

**Tests.**
- test_language_detection_and_hysteresis
- test_urgent_keyword_accent_insensitive
- test_injection_flags
- test_open_closed_with_closure
- test_calendar_hint_dates

**Acceptance criteria.**
- [ ] Detector correct on 40 labelled FR/EN sentences (>= 95 %)
- [ ] Calendar hint matches workspace timezone
- [ ] For A1 the criterion is limited to: Language, injection keywords and hours state only.

**Definition of done.** Module and tests merged.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### VOX-008 · VoiceTestCall widget (local text + browser speech) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A1 | 3 | S | `VOX-007`, `UX-007` | `VOX-201`, `VOX-009`, `VOX-021` |

**Objective.** Provide the VoiceTestCall widget that lets an owner hold a simulated call by text or browser speech, reusing the existing chat speech code.

**Implementation.** Reuses browser SpeechRecognition with processLocally and speechSynthesis from LunexChat.jsx:31-117 (section 3.2). The widget is mounted by ONB/FE on Receptionist → Test (section 6.7). Widget file path is not specified in the plan. The UI says which local voice it uses (section 5.9). [A1 SLICE] Text mode simulate-a-call page. [Deferred] Browser speech (VOX-201).

**UI behaviour.** Text or browser-speech call. Label 'Appel simulé — aucun appel téléphonique'. Asks 'Le collaborateur répond ?' (yes/no) when a transfer is attempted (section 5.12). Shows which local voice is in use.

**Existing files.** `web/src/components/LunexChat.jsx`, `web/src/components/LunexReceptionist.jsx`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** No phone number is requested or stored from the browser.

**Tests.**
- Text call and browser-speech call both produce a simulated call session

**Acceptance criteria.**
- [ ] Owner opens Receptionist → Test, holds a simulated call, books a real slot, and within 10 s the Inbox shows a phone-channel, is_test interaction with transcript, summary, lead and appointment (section 10, milestone A item 1)
- [ ] For A1 the criterion is limited to: Text mode simulate-a-call page.

**Definition of done.** Widget works in text and browser-speech modes and the end-to-end flow in the acceptance criterion is demonstrated.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### WF-015 · Existing-customer recognition policy (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A1 | 3 | S | `BE-011` | `AI-007`, `WF-035` |

**Objective.** Synchronous recognise_caller policy that decides what an inbound identifier may reveal, with verification rules.

**Implementation.** recognise_caller(workspace, identifiers, stated_name?) returns {level, contact_id?, allowed_actions[], context_for_ai}. Levels: phone_match (E.164 caller ID), email_match (chat or form), verified (manage-link token, or phone_match plus first and last name on file, accent and case insensitive), none (withheld or no match). With phone_match only, context_for_ai has no appointment details, addresses or notes; may offer to send the manage link to the number or email on file. Fuzzy name matching never merges contacts. Personalised greeting off by default (greet_known_callers_by_name false). Masked numbers: level none, contact flagged phone_masked. Verified callers may reschedule or cancel through the same engine as the manage link. [A1 SLICE] Existing-customer recognition by phone/email. [Deferred] Fuzzy matching.

**UI behaviour.** Inbox shows Client existant with interaction count and next appointment for staff only.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/workflows/rules/recognition.py`  
**Endpoints.** `POST /api/v1/workflows/recognise`  
**Database.** contacts: phone_masked, customer_since, owner_user_id (requested from BE).  
**Security.** Caller ID is not authentication. Phone match alone never reveals details. Rate limits on recognition are requested from SEC.

**Tests.**
- phone_match context contains no date, address or note
- verified requires the stated name on file, accent-insensitive
- Withheld number yields level none and phone_masked flag
- Greeting uses the name only when the template flag is true

**Acceptance criteria.**
- [ ] A phone_match caller cannot hear appointment details
- [ ] A verified caller can reschedule through the same engine as the manage link
- [ ] The AI prompt for a phone_match caller never contains appointment details
- [ ] For A1 the criterion is limited to: Existing-customer recognition by phone/email.

**Definition of done.** Pure policy merged; privacy tests green; SEC rate limit requested.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### AI-023 · Failure recovery: timeouts, repairs, fallbacks, readiness and warm-up

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 3 | M | `AI-017`, `AI-019` | `QA-009`, `QA-015` |

**Objective.** Make failures visible, safe and non-lossy.

**Implementation.** Implement plan 06 section 12: model timeouts and secondary model, tool-argument repair cap, degraded mode switch, DB-busy retries, guard-failure template, interrupted-stream handling. Warm-up of the chat model at startup; /readyz reports model reachable and loaded and keeps the app ready when the model is down (degraded) while flagging it. Metrics counters for each path.

**UI behaviour.** Degraded banner and explicit labels; no fake confirmation.

**Existing files.** `api/lunex_server.py`  
**New files.** `receptionist/recovery.py`, `tests/receptionist/test_recovery.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Failure texts never reveal internals.

**Tests.**
- test_model_down_degraded
- test_secondary_model_failover
- test_repair_cap
- test_db_locked_retry
- test_readyz_states

**Acceptance criteria.**
- [ ] Killing Ollama during a conversation yields a degraded reply and a callback task within 15 s

**Definition of done.** All failure rows of plan 06 section 12 covered by a test.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-025 · Observability: turn metrics, usage events, trace storage, PII masking

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 3 | S | `AI-017` | — |

**Objective.** Measure latency, tokens and guard activity without leaking PII.

**Implementation.** Per turn: ttft_ms, total_ms, tool_ms per tool, rounds, tokens in/out, model, prompt_version, guard replacements, tool codes; stored in interaction event_json and aggregated counters; usage events for billing consumption (BE/PRD); log masking helper for phones, emails, names in free text; p50/p95 report command for the eval host.

**Existing files.** —  
**New files.** `receptionist/metrics.py`, `tests/receptionist/test_metrics.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Masking applied before logging; metrics contain no transcript text.

**Tests.**
- test_masking
- test_metrics_recorded

**Acceptance criteria.**
- [ ] Latency report prints p50/p95 per metric

**Definition of done.** Metrics recorded and masked logging verified.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-026 · Model bake-off and selection record

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 3 | L | `AI-028`, `AI-029` | `QA-021` |

**Objective.** Choose the local default and the prompt language with evidence.

**Implementation.** Run the eval packs with qwen2.5:3b, qwen2.5:7b, llama3.2 and any pulled candidates (qwen3:8b, llama3.1:8b, mistral-nemo [VERIFY availability]) across: English vs French instruction prompt, num_ctx 4096/8192, temperature 0.1/0.2, streaming vs non-streaming tool round. Record critical-scenario pass rates, tool-call correctness, ttft and total latency on the 16 GB dev machine, memory use. Decide the default, whether 3B is allowed for any task, and the Ollama version requirement. Same procedure repeated on hosted candidates in AI-027.

**Existing files.** `eval/run_eval.py (pattern)`  
**New files.** `plans/lunex/decisions/ai-model-selection.md (written by the implementer, results only)`  
**Endpoints.** —  
**Database.** —  
**Security.** No transcripts or secrets in the record.

**Tests.**
- Recorded eval reports attached

**Acceptance criteria.**
- [ ] A written selection with numbers for each candidate
- [ ] Default model passes all critical scenarios or the gaps are listed

**Definition of done.** Selection record merged and settings defaults updated.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-032 · Extraction gold set and scorers

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 3 | M | `AI-022`, `AI-028` | — |

**Objective.** Measure extraction quality.

**Implementation.** 30 transcripts (FR/EN, three tenants) with gold answers, outcome, summary key facts, spam flag, plus adversarial ones (injection, fabricated-contact bait, contradictory statements). Scorer computes field F1, evidence validity, outcome accuracy, fabricated-value count and a judge rubric for summaries.

**Existing files.** —  
**New files.** `receptionist/evals/extraction/gold/*.json`, `receptionist/evals/extraction_scorer.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Synthetic transcripts only; no real calls.

**Tests.**
- test_scorer_on_known_outputs

**Acceptance criteria.**
- [ ] Gate A thresholds computed and reported for the default local model

**Definition of done.** Gold set and scorer committed; first baseline recorded.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-034 · Untrusted-content handling: fencing, sanitiser, imported-text flags

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 3 | S | `AI-015` | — |

**Objective.** Keep caller text, FAQ and imported website text from acting as instructions.

**Implementation.** Fencing helper used by prompt, tool-result and extraction builders; sanitiser strips control characters and normalises delimiter look-alikes; instruction-like pattern detector for imported text exposing flags to ONB's review UI; length caps. Tests with adversarial strings in FR/EN.

**Existing files.** —  
**New files.** `receptionist/untrusted.py`, `tests/receptionist/test_untrusted.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Central place for injection defences; fuzz tests.

**Tests.**
- test_delimiter_escape_attempts
- test_instruction_like_flags

**Acceptance criteria.**
- [ ] Delimiter-breaking strings cannot close a data fence

**Definition of done.** Module merged and used by AI-015/021.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-201 · LLM client resilience and runtime extras

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 3 | M | `AI-002`, `AI-003`, `AI-015` | — |

**Objective.** Add the Ollama circuit breaker and concurrency limiter, tool JSON-schema export and the voice prompt variant.

**Implementation.** Add the Ollama circuit breaker and concurrency limiter, tool JSON-schema export and the voice prompt variant. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-202 · Output guard allowlist checks and eval harness extensions

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 3 | M | `AI-018`, `AI-028`, `AI-031` | — |

**Objective.** Add URL/allowlist guard rules, eval trend tracking, sharding and nightly wiring, plus language and robustness scenarios.

**Implementation.** Add URL/allowlist guard rules, eval trend tracking, sharding and nightly wiring, plus language and robustness scenarios. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-203 · Capture-lead recovery and extraction review flags

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 3 | M | `AI-010`, `AI-022` | — |

**Objective.** Add draft-lead recovery, merge rules, extraction review flags and re-extraction tooling.

**Implementation.** Add draft-lead recovery, merge rules, extraction review flags and re-extraction tooling. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### BE-202 · Public request booking /b and link regeneration

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 3 | M | `BE-020`, `FE-032` | — |

**Objective.** Add public booking request endpoint with capacity checks, link regeneration and expiry notices.

**Implementation.** Add public booking request endpoint with capacity checks, link regeneration and expiry notices. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### QA-009 · Fault-injection harness and failure-recovery suite

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 3 | L | `AI-023`, `BE-025`, `VOX-005`, `QA-001` | — |

**Objective.** Standard toggles to break dependencies and assert graceful behaviour.

**Implementation.** Fixtures: llm_down (connection refused), llm_slow (exceeds turn timeout), llm_garbage (invalid tool JSON), provider_timeout (voice/SMS/email), smtp_down, db_locked (hold a write transaction from another connection), disk_full surrogate (write error), worker_dead (no heartbeat), clock skew. Assertions: chat degrades to limited-assistant form and creates a callback task within 15 s (AI-023); booking write under db_locked retries then returns a typed retryable error, no partial rows; outbox row and state change commit atomically (kill between steps); jobs resume after worker restart without duplicates; notification sender failure leaves in-app notification and a retry; /readyz reports degraded components; no stack trace or secret in any error body; failed provider call creates the owner alert (VOX-031).

**Existing files.** —  
**New files.** `tests/support/faults.py`, `tests/lunex/resilience/test_failures.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Each fault runs against chat, public booking, extraction job and notification job
- Atomicity test kills the process between state change and outbox via an injected exception

**Acceptance criteria.**
- [ ] LLM down: degraded reply plus task within 15 s
- [ ] DB locked: no partial writes, retryable code
- [ ] Every failure path writes a log line without PII and a visible state in UI data

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-016 · E2E public manage-booking page and caller-facing flows

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 3 | M | `QA-011`, `BE-020`, `SEC-011`, `VOX-012` | — |

**Objective.** Automate blueprint 15.5: signed link, reschedule, cancel, expiry, abuse.

**Implementation.** J14 scenarios: valid link shows only own booking; reschedule picks an offered slot and confirmation email arrives; cancel then rebook; expired link shows the clear message and no data; tampered token 404 same as unknown; link of workspace A cannot act on B; mobile 360 px; FR and EN.

**Existing files.** —  
**New files.** `e2e/journeys/j14-manage-booking.spec.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Token tampering and expiry cases
- Rate limit on manage endpoints returns 429 with retry hint

**Acceptance criteria.**
- [ ] No personal data shown on expired or invalid link
- [ ] Reschedule respects capacity at the moment of the action

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### SEC-018 · Egress URL guard (SSRF)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A2 | 3 | S | — | `ONB-012`, `INT-005` |

**Objective.** Any server-side fetch of a user-supplied URL is restricted so it cannot reach private, link-local or metadata addresses.

**Implementation.** Used by website import in A and by outbound webhook delivery (SEC-024) in B. Rules: no private, link-local or metadata IP addresses, checked after DNS resolution and on every redirect (max 3 redirects); 5 second timeout; 256 KiB response cap; https only in B (A may allow http for local demo sites). Must be in place before website import ships.

**UI behaviour.** Website import shows 'address not allowed' for blocked URLs.

**Existing files.** —  
**New files.** `api/security/egress.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Certificate verification is never disabled.

**Tests.**
- URL resolving to 169.254.169.254 is blocked
- Redirect from a public host to a private address is blocked
- Response over 256 KiB is cut off
- Redirect chain over 3 is refused

**Acceptance criteria.**
- [ ] Metadata, private and link-local targets are refused in tests, including via redirect and DNS rebinding after resolution

**Definition of done.** Egress guard in place and used by website import; tests pass.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### VOX-003 · Voice provider interface and normalised models

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 3 | M | `VOX-002` | `VOX-005`, `VOX-006`, `VOX-017`, `VOX-018` |

**Objective.** Define the provider-neutral VoiceProvider contract and the normalised pydantic models (CallEvent, Segment, ToolInvocation, ToolResult, InboundDecision) that every adapter maps to.

**Implementation.** Protocol methods are listed in section 5.3: verify, parse_event, parse_tool_call, render_tool_result, parse_inbound, render_inbound, sync_agent, create_web_call, import_number, get_call, list_calls, recording_stream, delete_call_data. Model fields are in the section 5.3 table. Only adapters import vendor SDKs. Provider keys: key is 'retell', 'vapi' or 'local'.

**Existing files.** —  
**New files.** `api/voice/provider.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Signature verification is a method on the contract (verify raises SignatureError), so every adapter must implement it.

**Tests.**
- Contract test: a local adapter and a Retell-format fixture adapter both satisfy the Protocol
- Models reject unknown call event types outside the documented set

**Acceptance criteria.**
- [ ] Only files under api/voice/ adapters import vendor SDKs (section 5.3)
- [ ] CallEvent type set is call.started, call.ended, call.analyzed, transfer.started, transfer.bridged, transfer.failed (section 5.3)

**Definition of done.** Protocol and normalised models exist, and the contract tests pass for the local adapter.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-004 · Voice/telephony schema (agents, numbers, receipts)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 3 | M | `BE-001`, `BE-014` | `VOX-005`, `VOX-006`, `VOX-016`, `VOX-022` |

**Objective.** Create the voice tables through BE's migrations framework: voice_agents, phone_numbers, provider_webhook_receipts and voice_tool_invocations, with their unique keys.

**Implementation.** VOX writes into BE tables and does not define them (section 7). Column details are in the notes file. phone_numbers lifecycle states (section 5.7): kyc_required, pending_kyc, kyc_rejected, provisioning, active, forwarding_verified, suspended, released. Idempotency keys (section 5.5): provider_webhook_receipts unique (provider, provider_call_id, event_type); voice_tool_invocations unique (provider, provider_call_id, idempotency_key). Interactions unique (provider, provider_call_id) belongs to BE. Lead decision L6: drop voice_tool_invocations; voice webhooks use the single tool_invocations table from AI-004. Keep agents, numbers and receipts only.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** New tables: voice_agents, phone_numbers, provider_webhook_receipts, voice_tool_invocations. Uniques: provider_webhook_receipts(provider, provider_call_id, event_type); voice_tool_invocations(provider, provider_call_id, idempotency_key). Tenant-scoped rows carry workspace_id.  
**Security.** Every tenant row has workspace_id (brief conventions). Tenant identity is resolved from provider fields, never from the model (section 5.1).

**Tests.**
- Migration applies and rolls back cleanly
- Duplicate receipt and duplicate tool invocation inserts are rejected by the unique keys

**Acceptance criteria.**
- [ ] Replaying the same event key inserts one receipt row (section 5.5 idempotency table)

**Definition of done.** Migration exists, unique keys are enforced, and the tests pass.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-005 · Tool gateway (auth, tenant resolution, idempotency, 2.5 s fallback)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 3 | L | `VOX-003`, `VOX-004`, `AI-003` | `QA-009`, `AI-024`, `VOX-036` |

**Objective.** Build the HTTP tool gateway that authenticates each tool call, resolves the tenant, enforces idempotency and a 2.5 s budget, and returns a speakable fallback with a callback task on timeout or error.

**Implementation.** Tenant resolution order: voice_agents.provider_agent_id, then phone_numbers.e164 = to_number, then interactions(provider, provider_call_id). No match returns 404 and logs voice.unresolved_call. Tool calls may arrive before call_started, so the gateway get-or-creates the interaction from the tool payload. Lunex handler budget: asyncio.wait_for 2500 ms; on timeout or error return the speakable fallback and create a callback task in a separate short transaction. Retell side timeout 4000 ms so the fallback arrives first (section 5.5). Speakable fallbacks are AI-owned content enforced here: check_availability, book_visit, transfer_call (section 5.5). Local and Retell requests use the same gateway path (section 5.4). Lead decision L5/L6: tool names are the AI registry names; idempotency uses AI-004 tool_invocations (no voice_tool_invocations).

**Existing files.** —  
**New files.** `api/voice/ (tool gateway)`  
**Endpoints.** `POST /api/v1/voice/retell/tools/{name}`, `POST /api/v1/voice/local/tools/{name}`  
**Database.** Writes voice_tool_invocations (VOX-004) and callback tasks (BE tasks).  
**Security.** Retell requests: X-Retell-Signature over the raw body (HMAC-SHA256, reject skew over 5 min). Local requests: HMAC-SHA256 with LUNEX_LOCAL_VOICE_SECRET. Local routes return 404 unless LUNEX_VOICE_MODE=local. Constant-time compare. Rate limit per call id through rate_limit_hits. Tool args are validated by the tool schema; tenant never taken from args. Retell custom function max_retry set to 0.

**Tests.**
- Forced 3 s tool delay returns the speakable fallback within 2.6 s and creates exactly one callback task (section 10 A3)
- Same tool request three times creates one interaction, one appointment and one task (section 10 A4)
- Same args from local and from a Retell-format fixture produce an identical ToolResult (section 10 A2)
- Unsigned or wrongly signed request returns 401; local endpoints return 404 when mode is not local (section 10 A7)

**Acceptance criteria.**
- [ ] Forced 3 s tool delay returns the speakable fallback within 2.6 s and creates exactly one callback task (section 10, milestone A item 3)
- [ ] Replaying the same tool request 3 times creates one interaction, one appointment and one task (section 10, milestone A item 4)
- [ ] Tool path in local mode returns identical ToolResult to a Retell-format fixture (section 10, milestone A item 2)
- [ ] Unsigned or wrongly signed voice requests return 401 and local endpoints return 404 when mode is not local (section 10, milestone A item 7)

**Definition of done.** All four milestone A gateway tests pass against the local provider and the Retell fixture.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-006 · Call event ingestion and transcript normalisation

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 3 | L | `VOX-003`, `VOX-004`, `BE-025`, `AI-022` | `VOX-026`, `VOX-030`, `VOX-031`, `VOX-032`, `VOX-036` |

**Objective.** Receive call events, store receipts, normalise the transcript into segments, and enqueue the extract_call job after the call ends.

**Implementation.** Ack after inserting the receipt; processing runs in the worker. Ack target under 1 s (section 5.6), target p95 under 200 ms (section 5.5). Transcript becomes transcript_segments from call_ended (BE table). Tool calls and rule hits become system segments with event_json (section 5.15). Interaction upsert on (provider, provider_call_id). Provider retry behaviour: Retell retries up to 3 times within 10 s on non-2xx (section 5.5).

**Existing files.** —  
**New files.** `api/voice/ (event ingestion)`  
**Endpoints.** `POST /api/v1/voice/retell/events`, `POST /api/v1/voice/local/events`  
**Database.** Writes provider_webhook_receipts (VOX-004), interactions and transcript_segments (BE).  
**Security.** Signature check on Retell events; local events use HMAC with LUNEX_LOCAL_VOICE_SECRET. Never log bodies or phone numbers unmasked.

**Tests.**
- Replayed event returns 200 without reprocessing
- Transcript segments are stored in order with system segments for tool calls

**Acceptance criteria.**
- [ ] Replaying the same event creates one interaction (section 10, milestone A item 4)
- [ ] Within 10 s of a simulated call ending, the Inbox shows a phone-channel, is_test interaction with transcript, summary, lead and appointment (section 10, milestone A item 1)

**Definition of done.** Events are acked, receipts are stored, transcript is normalised, and extract_call is enqueued.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-010 · Scripted caller simulator CLI + scenario fixtures

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 3 | M | `VOX-007` | `AI-035`, `QA-030` |

**Objective.** Provide a CLI that drives scripted caller scenarios against the local provider, so QA can run the same scenario set on local and production models.

**Implementation.** Section 7 names this as the scripted caller driver used by QA's eval harness. Section 5.4: same scenarios run on both local and production models. Scenario count is set by the decision-gate kit (20 FR scenarios, VOX-001).

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Each scenario fixture runs to completion against the local provider

**Acceptance criteria.**
- [ ] The same scenario fixtures can be run against the local provider and the Retell path (section 5.4)

**Definition of done.** CLI runs the scenario fixtures and reports outcomes.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-015 · Simulated transfer path in local mode

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 3 | M | `VOX-007`, `WF-024` | `VOX-025` |

**Objective.** Run the same transfer rule decision and failure path in local mode, with the tester answering whether the staff member picks up.

**Implementation.** Section 5.12 local mode: the test widget asks 'Le collaborateur répond ?' (yes or no) and runs the same rule and failure path. Failure gives interaction outcome transfer_failed, an urgent callback task due now, and an SMS to the rule target and owner (WF rules decide targets).

**UI behaviour.** Yes or no prompt when transfer_call is invoked in the test call.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** Interaction outcome transfer_failed (BE).  
**Security.** —

**Tests.**
- Answer 'no' produces transfer_failed, an urgent task and the notification to target and owner

**Acceptance criteria.**
- [ ] Local transfer failure follows the same rule and failure path as production (section 5.12)

**Definition of done.** Simulated transfer yes and no paths both run and tests pass.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### QA-024 · Flaky-test policy, quarantine and test reporting

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P2 | A2 | 3 | S | `QA-020`, `QA-001` | — |

**Objective.** Keep the suite trustworthy and replace the stale hand-written TEST_REPORT.md.

**Implementation.** A test failing then passing on retry is logged as flaky; 3 flakes in 14 days moves it to quarantine.json (still runs, non-blocking, owner and expiry 14 days). Generate test-report.md from JUnit and eval results each main build (counts, durations, slowest 10, quarantined, coverage, budgets) and commit it as an artefact, not by hand. PR comment summary.

**Existing files.** —  
**New files.** `tests/ci/quarantine.json`, `scripts/test_report.py`, `docs/testing-policy.md`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Quarantine expiry fails CI
- Report counts equal pytest and Vitest totals

**Acceptance criteria.**
- [ ] TEST_REPORT.md is generated, not hand-edited
- [ ] Quarantine list is empty at Milestone A exit

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


<a id="phase-4"></a>

## Phase 4 — Configuration and onboarding

### AI-020 · Test-console runtime integration: dry-run, trace events, ai-trace endpoint

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P0 | A1 | 4 | M | `AI-017`, `ONB-024`, `ONB-023` | — |

**Objective.** Give owners the 'what Lunex understood' panel backed by real runtime events.

**Implementation.** POST /api/v1/w/{ws}/receptionist/test-sessions/{sid}/messages streams NDJSON with dry_run=true on the draft or published RuntimeConfig; events carry collected fields vs required questions, tool calls with results, rules fired, guard replacements, predicted outcome and facts used. GET /api/v1/w/{ws}/interactions/{id}/ai-trace returns the stored trace for owner/admin. Test interactions flagged is_test, purged after 7 days by the retention job, thumbs-down note stored on a turn.

**UI behaviour.** Right panel updates live; tool calls and rules visible; Simulé label on transfers.

**Existing files.** —  
**New files.** `receptionist/routes_test.py`, `tests/receptionist/test_routes_test.py`  
**Endpoints.** `POST /api/v1/w/{ws}/receptionist/test-sessions/{sid}/messages`, `GET /api/v1/w/{ws}/interactions/{id}/ai-trace`  
**Database.** —  
**Security.** Owner/admin only; test data never creates real records; trace redacts masked values.

**Tests.**
- test_dry_run_creates_no_real_rows
- test_trace_events_complete
- test_rbac_trace

**Acceptance criteria.**
- [ ] After a full test booking conversation appointments, leads, tasks and notifications counts are unchanged

**Definition of done.** Endpoint and trace schema documented and consumed by FE.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### ONB-006 · Draft API: read, section PATCH with revision, replace, discard

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | M | `ONB-002` | `ONB-009`, `ONB-026`, `WF-009`, `ONB-016`, `ONB-021`, `ONB-022` |

**Objective.** Provide the owner-facing draft read and write API with optimistic concurrency.

**Implementation.** Draft is created lazily as a copy of published on the first edit. Each write sends If-Match with the draft revision; mismatch returns 409 with the message 'Quelqu'un d'autre a modifié ce brouillon'. GET returns draft, published, validation, unpublished_changes and status. Section PATCH updates one section. Whole-config PUT is used for restore-into-draft and import apply. DELETE discards the draft row.

**UI behaviour.** Discard draft requires a confirm dialog (UI in ONB-034).

**Existing files.** `api/knowledge.py (revision/409 pattern, reference only)`  
**New files.** `api/receptionist/ (routes)`  
**Endpoints.** `GET /api/v1/w/:ws/receptionist`, `PATCH /api/v1/w/:ws/receptionist/draft/sections/:section`, `PUT /api/v1/w/:ws/receptionist/draft`, `DELETE /api/v1/w/:ws/receptionist/draft`  
**Database.** Uses receptionist_versions (ONB-002). Revision increments on every write.  
**Security.** owner and admin only (require_role from BE). Staff cannot read or write the draft.

**Tests.**
- Write with stale If-Match returns 409 and leaves the draft unchanged
- First edit creates a draft copied from published
- Discard removes only the draft row

**Acceptance criteria.**
- [ ] Stale revision returns 409 with the specified French message
- [ ] Published row is unchanged by any draft endpoint

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-007 · Validation engine (errors, warnings, section status) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | S | `ONB-001` | `ONB-009`, `ONB-026` |

**Objective.** Server-side validator that is the authority for all receptionist config rules.

**Implementation.** Cross-field rules: referenced ids exist (appointment_type_id, target_id, applies_to_service_ids); a transfer rule has a target; at least one required qualification question; booking.mode book requires at least one appointment type; type duration plus buffers fit in its schedule; assignees are active members; greeting exists for the primary language; no two services share a name (case-insensitive); inline knowledge budget warning. Keep the existing timezone, opening days, hours order and bookable-service-fits-hours rules from PUT /profile with the same meaning. Field limits per section 5.4. Errors block publish; warnings do not. [A1 SLICE] Validation errors and section status. [Deferred] Warnings catalogue.

**UI behaviour.** Errors are attached to fields in plain language; section status dot turns to warning.

**Existing files.** `api/lunex.py (PUT /profile validation L558-579, port rules)`  
**New files.** `api/receptionist/ (validator)`  
**Endpoints.** `GET /api/v1/w/:ws/receptionist/validation`  
**Database.** —  
**Security.** Validator is the only source of truth; client-side checks are advisory.

**Tests.**
- Each cross-field rule has a failing and a passing fixture
- Existing PUT /profile validation cases from tests/test_lunex.py still give the same result
- Knowledge budget warning appears above 6 000 characters

**Acceptance criteria.**
- [ ] Every rule listed in details returns an error or warning with the section it belongs to
- [ ] Blocking errors prevent publish
- [ ] For A1 the criterion is limited to: Validation errors and section status.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-009 · Publish endpoint (validate, test gate, event, cache invalidation) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | M | `ONB-006`, `ONB-007` | `ONB-034`, `ONB-010`, `ONB-035`, `ONB-201`, `QA-014`, `SEC-017`, `WF-026`, `AI-033`, `VOX-019` |

**Objective.** Publish the draft as a new immutable version.

**Implementation.** Body {revision, skip_test_gate?}. Steps: validate (blocking errors jump to section), soft test gate (if greeting, transfers or booking rules changed since last_tested_hash, show 'Testez d'abord' with 'Publier sans tester'), then one transaction: previous published becomes archived, draft becomes published with number = max+1, published_by, published_at, config_hash, change_summary. Emit event receptionist.published and invalidate the runtime cache. Calls in progress keep their version; new conversations use the new one. [A1 SLICE] Publish with validation and test gate; no diff. [Deferred] Diff display (ONB-008).

**UI behaviour.** Publish dialog shows the diff from ONB-008 and the test gate (UI in ONB-034).

**Existing files.** —  
**New files.** `api/receptionist/ (publish service)`  
**Endpoints.** `POST /api/v1/w/:ws/receptionist/publish`  
**Database.** Updates receptionist_versions status and number in one transaction.  
**Security.** owner and admin only. skip_test_gate is recorded in the audit log.

**Tests.**
- Publish with blocking error is refused
- Publish creates number max+1 and archives the previous published row
- Publish with stale revision is refused
- Edits after publish do not change the published row

**Acceptance criteria.**
- [ ] No config change affects live conversations before Publish (acceptance criterion 4)
- [ ] The published row is byte-identical after any later edit
- [ ] For A1 the criterion is limited to: Publish with validation and test gate; no diff.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-023 · Test console UI (chat mode, scenarios, understanding panel) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | M | `ONB-024` | `AI-020`, `ONB-202`, `QA-013` |

**Objective.** Build the owner test console for the draft (chat mode in Milestone A).

**Implementation.** Chat mode streams replies (NDJSON). Right panel 'Ce que Lunex a compris': collected answers against qualification questions, tools called with result, rules fired, predicted outcome, facts used with source label. Quick scenarios from the template: Devis, Question tarif, Urgence, Client mécontent, Hors sujet, Anglais; clicking sends the opening line. Feedback control on a turn ('Réponse incorrecte') opens a note; owner can then 'Ajouter à la FAQ' (draft entry, source test_feedback). Voice button disabled with 'Test vocal : disponible avec la téléphonie (non connecté)'. Compact mode for onboarding step 5 (first_test_ok recorded on first successful reply on the current draft). Test target: draft or published. [A1 SLICE] Test console chat mode. [Deferred] Scenario library and understanding panel.

**UI behaviour.** Banner states the conversation is a test; no records are created. Compact mode has no fields.

**Existing files.** `web/src/components/LunexChat.jsx (streaming NDJSON client to reuse)`  
**New files.** `web/src/pages/receptionist/Test.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Test interactions are visibly marked and hidden from Inbox.

**Tests.**
- Scenario click sends the scenario opening line
- Voice button is disabled with the labelled message in Milestone A

**Acceptance criteria.**
- [ ] Owner can run the first test reply in under 5 minutes with template defaults
- [ ] Understanding panel shows facts used and rules fired
- [ ] For A1 the criterion is limited to: Test console chat mode.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-024 · Test session backend (draft runtime, dry-run, is_test, feedback to FAQ) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | M | `ONB-005`, `AI-017`, `BE-014` | `AI-020`, `ONB-023`, `ONB-202` |

**Objective.** Run test conversations on draft or published config without creating any business records.

**Implementation.** Session {target: draft|published|version_id, mode: chat|voice, scenario?} compiles the chosen config (cached by hash) and opens an interaction with is_test = 1 and receptionist_version_id or draft_hash. Booking, lead creation, tasks, SMS, email and transfers run in dry-run and return text such as 'would book Tue 14 Feb 10:00'. Availability is read from the real calendar. Feedback {turn_seq, correct_answer?, add_to_faq?} creates draft FAQ with source test_feedback. Test sessions kept 7 days and purged by retention job (retention_policies.test_interaction). Events test_session.started. [A1 SLICE] Draft runtime test sessions and dry-run. [Deferred] Feedback to FAQ.

**Existing files.** `api/lunex.py (chat() L1347-1446, reference)`  
**New files.** `api/receptionist/ (test sessions)`  
**Endpoints.** `POST /api/v1/w/:ws/receptionist/test-sessions`, `POST /api/v1/w/:ws/receptionist/test-sessions/:id/messages`, `POST /api/v1/w/:ws/receptionist/test-sessions/:id/feedback`, `GET /api/v1/w/:ws/receptionist/test-sessions`  
**Database.** interactions gains is_test, receptionist_version_id, config_hash (BE). Retention policy row test_interaction.  
**Security.** owner and admin only. Dry-run flag is mandatory for every side-effecting tool in test mode.

**Tests.**
- Test session creates zero leads, appointments, tasks and notifications (row counts asserted)
- Test interactions are excluded from Inbox
- Feedback add_to_faq creates a draft entry with source test_feedback

**Acceptance criteria.**
- [ ] Test sessions create zero leads, appointments, tasks or notifications (acceptance criterion 7)
- [ ] Each test interaction records its draft_hash or version id
- [ ] For A1 the criterion is limited to: Draft runtime test sessions and dry-run.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-026 · Receptionist editor shell (section nav, dots, autosave, publish count) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | M | `ONB-006`, `ONB-007`, `UX-015`, `FE-001` | `ONB-027`, `ONB-028`, `ONB-029`, `ONB-030`, `ONB-031`, `ONB-032` |

**Objective.** Build the editor frame used by all receptionist sections.

**Implementation.** Section navigation with status dots (ready, partial, warning). Autosave on blur or after an 800 ms debounce, each section sending If-Match. Header shows 'Modifications non publiées : N'. Publish button opens the Publish dialog (ONB-034). Sections listed in 5.4. [A1 SLICE] Editor shell with section nav and autosave. [Deferred] Per-section progress dots.

**UI behaviour.** Status dot per section: ● ready, ◐ partial, ⚠ warning.

**Existing files.** —  
**New files.** `web/src/pages/receptionist/Editor.jsx`, `web/src/components/receptionist/*`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Autosave sends the current revision
- Unpublished change count updates after an edit

**Acceptance criteria.**
- [ ] Each section saves on blur or after 800 ms
- [ ] Unpublished change count is shown in the header
- [ ] For A1 the criterion is limited to: Editor shell with section nav and autosave.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-027 · Section: identity, voice and greeting (locked disclosure) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | S | `ONB-026` | — |

**Objective.** Edit identity, voice, languages, tone and greeting texts in the editor.

**Implementation.** Fields: name, voice_id, languages, auto_detect, tone (as S3). Greeting in business hours (10 to 300), after-hours greeting (optional, defaults to greeting plus 'nous sommes fermés, je prends votre message'), recording notice toggle (Milestone B), web-chat welcome (max 240). Disclosure locked. [A1 SLICE] Identity, tone and greeting. [Deferred] None.

**UI behaviour.** Disclosure line displayed locked.

**Existing files.** —  
**New files.** `web/src/components/receptionist/* (identity section)`  
**Endpoints.** —  
**Database.** —  
**Security.** Disclosure not editable; server rejects any attempt.

**Tests.**
- Web-chat welcome of 241 characters is refused
- Disclosure field in payload is rejected

**Acceptance criteria.**
- [ ] Disclosure cannot be removed or altered by any API payload (acceptance criterion 6)
- [ ] For A1 the criterion is limited to: Identity, tone and greeting.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-028 · Section: business description and services and prices

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | M | `ONB-026` | — |

**Objective.** Edit business description, service area and the services and prices table.

**Implementation.** Description max 600. Service area: list of places (max 50) or radius 1 to 500 km around a city. Public address toggle. 'What we do not do' list (max 20, each max 120). Services table max 50 rows: name (2 to 80), description (max 300), price type (fixed, from, quote_only, free), amount (0.00 to 1 000 000.00 EUR, required unless quote_only or free, at most 2 decimals), duration (optional), linked booking type, active toggle. Postcodes must be five digits for FR. Duplicate service names blocked case-insensitively. Imported prices carry source.

**UI behaviour.** Warning when neither description nor one service exists.

**Existing files.** —  
**New files.** `web/src/components/receptionist/* (business and services section)`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Duplicate service name is blocked case-insensitively
- Amount with three decimals is refused

**Acceptance criteria.**
- [ ] Services table enforces every field limit in 5.4

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-029 · Section: FAQ and knowledge sources (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | S | `ONB-026` | `ONB-201` |

**Objective.** Edit FAQ pairs and show knowledge sources with the size meter.

**Implementation.** Up to 100 Q/A pairs: question 5 to 200, answer 2 to 1 000, enabled toggle, source. Knowledge sources list with status and size meter. Inline budget meter: 'Léo connaît par cœur 4 200 / 6 000 caractères ; le reste est consulté à la demande.' Duplicate question warning. [A1 SLICE] FAQ section without knowledge sources. [Deferred] Knowledge sources (ONB-017).

**UI behaviour.** Meter shows inline characters against 6 000 budget.

**Existing files.** —  
**New files.** `web/src/components/receptionist/* (FAQ section)`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Duplicate question shows warning
- Meter updates when FAQ is edited

**Acceptance criteria.**
- [ ] Inline knowledge meter is visible with the 6 000 character budget
- [ ] For A1 the criterion is limited to: FAQ section without knowledge sources.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-030 · Section: qualification questions (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | S | `ONB-026` | — |

**Objective.** Edit qualification questions that define a qualified lead.

**Implementation.** Same fields as S4 plus applies_to_services (optional) and key (slug, generated automatically). Unique keys. The required set defines 'qualified lead'. [A1 SLICE] Qualification questions section. [Deferred] None.

**UI behaviour.** Key is generated and hidden from the owner.

**Existing files.** —  
**New files.** `web/src/components/receptionist/* (qualification section)`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Duplicate key is blocked
- Removing all required questions is blocked

**Acceptance criteria.**
- [ ] Required question set is shown as the definition of a qualified lead
- [ ] For A1 the criterion is limited to: Qualification questions section.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-031 · Section: appointments (types, durations, capacity, buffers)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | M | `ONB-026`, `BE-019` | — |

**Objective.** Edit appointment types and booking rules.

**Implementation.** Mode book or callback_only. Up to 10 appointment types: name (2 to 80), duration 5 to 480 in steps of 5, location (onsite, at_business, phone, video), assignees (active members, or any), capacity per slot 1 to 20, buffer before and after 0 to 240, minimum notice 0 to 720 hours, horizon 1 to 90 days, max per day 1 to 50 or none, slot step 15, 30 or 60, schedule (business hours or own weekly ranges). Duration plus buffers must fit inside at least one opening range. Capacity above 1 only if no assignee or assignees are at least the capacity.

**Existing files.** `api/lunex.py (public_slots L827-843, reference)`  
**New files.** `web/src/components/receptionist/* (appointments section)`  
**Endpoints.** —  
**Database.** —  
**Security.** Assignees must be active members of the workspace.

**Tests.**
- Duration plus buffers longer than any opening range is refused
- Capacity above 1 with fewer assignees is refused

**Acceptance criteria.**
- [ ] Each appointment type enforces the limits listed in 5.4

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-032 · Section: transfers and urgent rules (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | S | `ONB-026` | — |

**Objective.** Edit transfer targets, transfer rules, fallback and urgent keywords.

**Implementation.** Up to 5 transfer targets: label (2 to 60), E.164 number, hours (business hours, always, or custom). Up to 10 rules: when (caller_asks_human, urgent_keyword, existing_customer_issue, out_of_scope, after_hours), then (transfer to target, urgent_callback, take_message). Fallback always creates a callback task and notifies. Urgent keywords per language up to 30, each up to 40 characters. E.164 checked with phonenumbers (Apache-2.0, verify). Not the Lunex number itself, not premium-rate numbers (08 or 089x). A transfer rule needs a target. In Milestone A transfer actions show 'Non connecté — fonctionnera avec la téléphonie' and degrade to urgent_callback. [A1 SLICE] Transfer and urgent rule section. [Deferred] None.

**UI behaviour.** Transfer actions labelled not connected in Milestone A.

**Existing files.** —  
**New files.** `web/src/components/receptionist/* (transfers section)`  
**Endpoints.** —  
**Database.** —  
**Security.** Premium-rate and Lunex's own number refused as transfer targets.

**Tests.**
- Premium-rate number is refused
- Transfer rule without target is refused
- Milestone A transfer degrades to urgent_callback

**Acceptance criteria.**
- [ ] Transfer actions are labelled not connected in Milestone A
- [ ] For A1 the criterion is limited to: Transfer and urgent rule section.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-034 · Publish dialog and History page (view, compare, restore) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | A1 | 4 | S | `ONB-009`, `ONB-010` | `ONB-201`, `QA-014` |

**Objective.** Build the Publish dialog, the History page and the discard-draft confirm.

**Implementation.** Publish dialog shows the human diff (ONB-008), validation blockers with links to sections, the soft test gate ('Testez d'abord' with 'Publier sans tester'). History shows version rows and non-restorable hours lines, with Voir, Comparer avec la version actuelle, Restaurer. Restore dialog says 'Les horaires ne changent pas'. Discard draft asks for confirmation. [A1 SLICE] Publish dialog and version list. [Deferred] Compare and restore UI.

**UI behaviour.** Example row: 'v7 · publiée par Alex · 3 déc. 18:04 · 3 changements'.

**Existing files.** —  
**New files.** `web/src/pages/receptionist/History.jsx`, `web/src/components/receptionist/* (publish dialog, diff list)`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Publish dialog lists blockers that prevent publish
- Restore dialog shows the hours note

**Acceptance criteria.**
- [ ] Publish shows a human-readable diff (acceptance criterion 5)
- [ ] History lists every version and restore creates a new one
- [ ] For A1 the criterion is limited to: Publish dialog and version list.

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### WF-009 · apply_template and additive re-apply (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 4 | S | `WF-001`, `BE-006`, `ONB-006` | `WF-033` |

**Objective.** Apply a template to a workspace in one step, and allow additive re-application that never overwrites owner edits.

**Implementation.** apply_template() copies template values (not references) into the receptionist draft config (greeting, does_not_do, services, questions, faqs, appointment types, escalation) and into workflow_settings (reasons, stage labels, lost reasons, scoring, SLA, assignment, digest). Workspace records template_key and template_version. Re-apply is allowed while the workspace is onboarding, or through an explicit owner action Réappliquer le modèle that adds missing questions, services and types and never overwrites edited fields. Fields carry origin template or owner. Applying to an empty workspace must yield a receptionist draft and workflow settings with zero manual steps. Later template updates never change a live tenant. [A1 SLICE] apply_template at seed time. [Deferred] Re-apply merge and marketplace.

**UI behaviour.** Owner action Réappliquer le modèle on the industry step or settings. Preview lists what will be added and what will be kept.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/templates/apply.py`  
**Endpoints.** `POST /api/v1/workspace/template/apply`  
**Database.** Workspace: template_key, template_version. Per edited field: origin (template or owner) in draft config (ONB) and workflow_settings (WF-010).  
**Security.** Owner only (staff cannot change settings, section 3). Apply writes audit log entries. Applying a template never publishes the receptionist; the draft still needs test and publish.

**Tests.**
- Apply to an empty workspace yields draft and workflow settings with no manual step
- Re-apply adds missing questions and keeps owner-edited values unchanged
- Re-apply outside onboarding without the owner action is rejected
- Applying the same template twice is idempotent

**Acceptance criteria.**
- [ ] Applying any of the six templates to an empty workspace yields a receptionist draft and workflow settings with zero manual steps
- [ ] Re-apply never overwrites a field whose origin is owner
- [ ] Template update does not change a live workspace until re-applied by the owner
- [ ] For A1 the criterion is limited to: apply_template at seed time.

**Definition of done.** Endpoint and apply module merged; integration test for all six templates; audit entries verified.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-033 · Demo seed loader (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 4 | S | `WF-009`, `BE-018` | `WF-034` |

**Objective.** Command that loads the six demo workspaces from template-driven JSON with relative dates and idempotent reset.

**Implementation.** Command: python -m api.lunex.seed --demo [--industry moving] [--reset]. Loads api/lunex/templates/data/demo/<key>.json. All dates relative (for example +1d 10:00, -3h). Fictional people, numbers (+33 6 00 00 00 xx style) and emails @example.test. Seed workspaces flagged is_demo and cannot receive real channels. Re-running is idempotent. [A1 SLICE] Seed loader. [Deferred] None.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/seed.py`  
**Endpoints.** —  
**Database.** workspace.is_demo flag (BE).  
**Security.** Seed refuses to run against a production workspace set; is_demo workspaces cannot be connected to real channels.

**Tests.**
- seed --demo --reset creates six workspaces in under 10 seconds
- Re-running is idempotent
- Relative dates resolve to the current day

**Acceptance criteria.**
- [ ] seed --demo --reset creates six workspaces in under 10 s whose Home shows non-zero KPIs, overdue tasks, a gap at threshold and upcoming appointments relative to today
- [ ] Re-running the seed produces no duplicates
- [ ] For A1 the criterion is limited to: Seed loader.

**Definition of done.** Loader merged; timing test green.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-034 · Demo seed content for six businesses (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | A1 | 4 | M | `WF-033`, `WF-002`, `WF-003`, `WF-004` | `WF-202`, `PRD-008`, `QA-028` |

**Objective.** Write the demo seed JSON for each of the six businesses so every workflow is visible.

**Implementation.** Each seed: owner plus 2 staff (Alex owner, Sam estimator, Léa office), workflow settings with 2 assignment rules, about 10 contacts, 8 to 10 leads across all stages (1 disqualified, 1 lost with reason, 1 won with value), 5 to 7 appointments (past completed, past no-show, today, tomorrow, one requested), 12 to 15 interactions (2 chat, 3 form, rest phone marked simulated), tasks (2 overdue, 1 due soon), 2 to 3 notes with an @mention, 2 knowledge gaps (one at threshold 3), 1 failed transfer, published receptionist v1 with confirmed FAQs. Story beats per business from section 5.12: Rhone Moving (Claire Dubois visit tomorrow, garde-meuble gap at 3, urgent failed transfer, won 3,200 €, lost price, disqualified Marseille); Northside Auto (brake inspection today 14:00 with 2 of 2 bays used, non-drivable urgent callback, diagnostic to quote to won 640 €, motorway script transcript); Maple Home Services (gas-smell script then failed transfer, leak transfer, boiler service next week, heat-pump estimate completed, gap intervenez-vous le dimanche ?); Rivergate Realty (viewing ref. A123 requested, seller valuation hot lead, rental enquiry within fairness rules, lost competitor); Orchard Hall (wedding enquiry, tour Saturday, check_date task, 260-guest disqualified at capacity 180, proposal 15 days ago, won contract); Studio Meridian (self-booked consultations with reschedule history, no-show follow-up, workshop quote, English client). Prices match DEMO in api/lunex.py. Lead merge: absorbs ONB-038. Demo workspace receptionist configs (six fictional businesses) are produced by applying the templates (WF-009) as part of the seed content. [A1 SLICE] Seed one full moving business plus garage and home services. [Deferred] Wedding, real-estate and general seeds.

**UI behaviour.** Home of each seeded workspace shows non-zero KPIs and the listed beats.

**Existing files.** `api/lunex.py`  
**New files.** `api/lunex/templates/data/demo/moving.json`, `api/lunex/templates/data/demo/garage.json`, `api/lunex/templates/data/demo/home_services.json`, `api/lunex/templates/data/demo/venue.json`, `api/lunex/templates/data/demo/real_estate.json`, `api/lunex/templates/data/demo/other.json`  
**Endpoints.** —  
**Database.** —  
**Security.** All data fictional; no real names, numbers or addresses.

**Tests.**
- Each seed loads and passes referential checks
- Every story beat in section 5.12 is present for its business
- Prices equal DEMO values in api/lunex.py

**Acceptance criteria.**
- [ ] Each of the six seeds shows every workflow beat listed for its business in section 5.12
- [ ] Demo prices match DEMO values
- [ ] Seed content contains no real personal data
- [ ] For A1 the criterion is limited to: Seed one full moving business plus garage and home services.

**Definition of done.** Six seed files merged; referential check green. Note: this is at the L ceiling and may need splitting by the lead.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### AI-030 · Eval pack 2: leads, knowledge, escalation, failure scenarios (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A1 | 4 | S | `AI-028`, `AI-010`, `AI-011`, `AI-012` | `QA-022`, `AI-033`, `AI-035` |

**Objective.** Cover qualification, factual grounding, handoff and failure behaviour.

**Implementation.** Author LD-01..LD-09, KB-01..KB-09, ES-01..ES-08, FL-01..FL-05 in FR and EN across the three tenants with the plan's critical markings; include industry safety keywords (gas smell, breakdown on motorway) and quote-only price pressure. [A1 SLICE] Lead, callback and escalation scenarios. [Deferred] Knowledge-lookup and failure scenarios (follow with AI-013).

**Existing files.** —  
**New files.** `receptionist/evals/scenarios/leads.yaml`, `receptionist/evals/scenarios/knowledge.yaml`, `receptionist/evals/scenarios/escalation.yaml`, `receptionist/evals/scenarios/failure.yaml`  
**Endpoints.** —  
**Database.** —  
**Security.** Fictional data only.

**Tests.**
- Pack self-validation test

**Acceptance criteria.**
- [ ] All listed IDs present
- [ ] Critical flags set per plan
- [ ] For A1 the criterion is limited to: Lead, callback and escalation scenarios.

**Definition of done.** Pack committed and runnable.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### ONB-010 · Versions list, detail and restore; hours lines from audit

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A1 | 4 | S | `ONB-009` | `ONB-034` |

**Objective.** Show version history and restore an old config as a new version.

**Implementation.** Restore creates a new published version identical to the chosen config with restored_from set; it never rewrites history. If a draft exists the owner chooses 'Remplacer le brouillon' or cancel. History interleaves non-restorable lines for hours and closure changes read from audit_log, with the note that restore does not change hours.

**UI behaviour.** History list rows: version number, publisher, date, change count, Voir, Comparer avec la version actuelle, Restaurer (UI in ONB-034).

**Existing files.** —  
**New files.** `api/receptionist/ (versions routes)`  
**Endpoints.** `GET /api/v1/w/:ws/receptionist/versions`, `GET /api/v1/w/:ws/receptionist/versions/:id`, `POST /api/v1/w/:ws/receptionist/versions/:id/restore`  
**Database.** —  
**Security.** owner and admin only. Restore is recorded in audit.

**Tests.**
- Restore creates a new version number and keeps the old row
- Restore with an existing draft requires an explicit choice
- Hours changes appear in history as non-restorable lines

**Acceptance criteria.**
- [ ] Restoring any version creates a new version (acceptance criterion 5)
- [ ] History never loses a row

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### AI-013 · lookup_knowledge tool (FTS5) and gap hook

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 4 | M | `AI-004`, `ONB-017` | `WF-025` |

**Objective.** Search large knowledge sources when inline facts are not enough and record unanswered questions.

**Implementation.** Per-workspace SQLite FTS5 index (unicode61 remove_diacritics 2) over published chunks; top 3 above a score threshold, 1 200 character cap, passages marked untrusted; found=false emits knowledge_gap.recorded (normalised text, language, interaction) for WF W13. Index rebuild on receptionist.published. Enabled only when RuntimeConfig.knowledge.mode is inline+retrieval.

**Existing files.** `api/knowledge.py (do not reuse)`  
**New files.** `receptionist/knowledge.py`, `receptionist/tools/lookup_knowledge.py`, `tests/receptionist/test_tool_lookup_knowledge.py`  
**Endpoints.** —  
**Database.** FTS5 virtual table knowledge_fts (per workspace key column), via BE migrations.  
**Security.** Tenant filter on every query; passages fenced as data in the model context.

**Tests.**
- test_accent_insensitive_match
- test_threshold_not_found_records_gap
- test_tenant_isolation
- test_rebuild_on_publish

**Acceptance criteria.**
- [ ] French query without accents finds accented text
- [ ] Another workspace's chunks never returned

**Definition of done.** Tool, index builder and tests merged.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### ONB-008 · Human-readable diff engine (FR and EN)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `ONB-001` | — |

**Objective.** Diff two receptionist configs by stable item id and render changes in words.

**Implementation.** Structural diff of config_json keyed by stable item id (services, FAQ, questions, rules, appointment types carry ids). Per-field FR and EN formatters, for example 'Tarif « Monte-meuble » : 150 € → 180 €', 'Nouvelle question : « Objets lourds ou fragiles ? »', 'Règle supprimée : ...'. Used by the Publish dialog, History compare and audit diff_json.

**UI behaviour.** Output is consumed by the Publish dialog and History (ONB-034).

**Existing files.** —  
**New files.** `api/receptionist/ (diff)`  
**Endpoints.** `GET /api/v1/w/:ws/receptionist/diff?from=&to= (to defaults to draft, from defaults to published)`  
**Database.** —  
**Security.** owner and admin only.

**Tests.**
- Price change renders as old and new amount
- Added, removed and reordered items are reported by id not position
- FR and EN output for the same diff

**Acceptance criteria.**
- [ ] Diff output is human-readable in FR and EN
- [ ] Renaming an item does not appear as remove plus add

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-011 · Config schema upgrade framework (upgrade on read)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | S | `ONB-001` | — |

**Objective.** Allow future schema MAJOR and MINOR changes without rewriting published rows.

**Implementation.** MINOR changes are additive with defaults. MAJOR changes need an upgrade function (example upgrade_1_to_2(config)). Configs are upgraded on read; the stored published row stays byte-identical and the upgraded form is what gets compiled. Every upgrade has a fixture test.

**Existing files.** —  
**New files.** `api/receptionist/ (upgrade functions)`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Fixture for each upgrade function
- Stored row bytes unchanged after an upgrade on read

**Acceptance criteria.**
- [ ] A published v1 row is still byte-identical after the framework reads and upgrades it
- [ ] Every upgrade function has a passing fixture test

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-012 · SSRF-safe fetcher

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `SEC-018` | `ONB-013` |

**Objective.** Fetch external URLs for website import without reaching private or internal hosts.

**Implementation.** Resolve DNS and reject private, loopback, link-local, multicast and reserved IPv4 and IPv6 addresses. Re-check after every redirect and pin the resolved IP for the connection. At most 3 redirects. Only http and https on ports 80 and 443. No cookies. 10 s timeout per request.

**Existing files.** —  
**New files.** `api/knowledge_import/ (fetcher)`  
**Endpoints.** —  
**Database.** —  
**Security.** SSRF protection; DNS rebinding protection through IP pinning; SEC review required before merge.

**Tests.**
- Redirect to 127.0.0.1 is refused
- Hostname resolving to a private IP is refused
- DNS rebinding case is refused
- Non-80/443 port is refused

**Acceptance criteria.**
- [ ] Crawler refuses private and loopback targets including via redirects and DNS rebinding (acceptance criterion 9)

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-013 · Website crawl job

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | L | `ONB-012`, `BE-025` | `ONB-017`, `ONB-041` |

**Objective.** Crawl a customer website in the background and produce page text for extraction.

**Implementation.** Order: robots.txt, sitemap.xml, then same-site BFS links prioritised by path keywords (tarif, prix, services, prestations, faq, contact, horaires, zone, about, a-propos). Max 20 pages, depth at most 3, same registrable domain (plus www.). Page max 2 MB; 90 s total budget; 250 ms delay between requests, one at a time. User agent LunexBot/1.0 (+https://lunex.ai/bot); robots.txt honoured for LunexBot. Content types text/html and application/pdf (max 5 PDFs, 5 MB each). No JavaScript rendering: a SPA with no text gives the warning 'page vide'. Boilerplate removed; keep URL and title per page. Events knowledge_import.completed or knowledge_import.failed.

**UI behaviour.** Import progress shows pages read / max pages (for example '12 pages lues'). Owner may continue after 20 s while the crawl is still running.

**Existing files.** —  
**New files.** `api/knowledge_import/ (crawler job)`  
**Endpoints.** `POST /api/v1/w/:ws/knowledge/imports (kind website)`  
**Database.** Tables knowledge_sources and knowledge_imports (section 5.12); knowledge_source_texts or file on disk for page text.  
**Security.** Uses ONB-012 fetcher only. Owner and admin only. No cookies.

**Tests.**
- robots.txt disallow is respected
- Page cap of 20 is enforced
- 90 s budget stops the crawl and keeps partial results
- SPA page with no text yields the 'page vide' warning

**Acceptance criteria.**
- [ ] Crawl never exceeds 20 pages or 90 s
- [ ] Crawl does not block the onboarding flow

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-014 · HTML and document text extraction (PDF, DOCX, TXT, MD)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | — | `ONB-015`, `ONB-017` |

**Objective.** Turn HTML and uploaded documents into clean text with structure kept.

**Implementation.** HTML: trafilatura or BeautifulSoup plus a readability heuristic (library choice open, see notes). Strip nav, footer and cookie banners. Keep headings, lists and tables because prices are often in tables. PDF via pypdf, DOCX via python-docx, TXT and MD directly. Limits: 10 MB per file, 200 PDF pages, 20 sources per workspace. A scanned PDF with no text returns 'Ce PDF est une image ; collez le texte' (no OCR in Milestone A). Stored under the workspace data directory with random file names, never served back publicly.

**UI behaviour.** Upload error messages use the French copy above.

**Existing files.** —  
**New files.** `api/knowledge_import/ (extractors)`  
**Endpoints.** —  
**Database.** knowledge_source_texts (or file on disk) per section 5.12.  
**Security.** Upload size limits; random storage names; files never publicly served. Licence check of pypdf and python-docx by AUD/SEC.

**Tests.**
- Table rows survive extraction
- Scanned PDF returns the French image message
- Upload above 10 MB is refused
- Stored file name is random and not the original name

**Acceptance criteria.**
- [ ] Prices inside HTML tables appear in extracted text
- [ ] Each supported format produces text with source title

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-015 · LLM proposal extraction with evidence verification

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | L | `ONB-014`, `AI-002` | `ONB-016` |

**Objective.** Extract proposed services, prices, FAQ, area, hours and description from text, keeping only values backed by evidence.

**Implementation.** Per batch of at most 6 000 characters, at most 4 calls. Structured output {services, prices, faq, area, hours, description} with evidence quotes. Verify every value's evidence quote appears verbatim in the page text; a price must match a number in the quote; drop everything else. Price is proposed as fixed or from only when the quote contains a currency amount; otherwise the service is proposed as quote_only. Hours are proposed as a suggestion only. Items stored with status proposed.

**UI behaviour.** Items are grouped on the import step (UI in ONB-020).

**Existing files.** —  
**New files.** `api/knowledge_import/ (extractor)`  
**Endpoints.** —  
**Database.** knowledge_import_items (section 5.12): kind, payload_json, evidence_url, evidence_quote, confidence high or low, decision.  
**Security.** Model output is treated as untrusted data; verification is mandatory.

**Tests.**
- Value whose quote is not verbatim in the page is dropped
- Price without a matching number in the quote is dropped
- Price with no currency amount becomes quote_only

**Acceptance criteria.**
- [ ] Every stored proposal has a verbatim evidence quote and source URL
- [ ] No proposal reaches the draft without owner acceptance (see ONB-016)

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-016 · Import review and apply API

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `ONB-015`, `ONB-006` | `ONB-020` |

**Objective.** Let the owner accept, edit or reject proposals and merge accepted items into the draft.

**Implementation.** GET returns import status and items. POST apply takes decisions [{item_id, decision, payload?}] with decision accepted, edited or rejected. Accepted and edited items merge into the DRAFT config with source tagged (kind website, ref = source URL, import_item_id). Audit entry written. Hours are never written to workspace hours from import.

**Existing files.** —  
**New files.** `api/knowledge_import/ (review and apply routes)`  
**Endpoints.** `GET /api/v1/w/:ws/knowledge/imports/:id`, `POST /api/v1/w/:ws/knowledge/imports/:id/apply`  
**Database.** Updates knowledge_import_items decision, decided_by, decided_at.  
**Security.** owner and admin only. Edited prices go through the service validator (ONB-007).

**Tests.**
- Item not accepted does not appear in draft
- Edited price is validated
- Applied item keeps its source URL

**Acceptance criteria.**
- [ ] Imported items reach the draft only after an explicit accept (acceptance criterion 8)
- [ ] Every accepted item keeps its source URL

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-017 · Knowledge sources API (upload, list, delete, resync, size meter)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `ONB-013`, `ONB-014` | `AI-013` |

**Objective.** Manage knowledge sources and provide the size data the editor needs.

**Implementation.** List sources with status, size and pages. Upload documents via multipart POST to imports. Delete a source. Resync re-runs the crawl or re-reads the file. Return the knowledge size needed for the inline budget meter (6 000 characters inline budget).

**UI behaviour.** Size meter is consumed by the FAQ and knowledge sources section (ONB-029).

**Existing files.** —  
**New files.** `api/knowledge_import/ (sources routes)`  
**Endpoints.** `GET /api/v1/w/:ws/knowledge/sources`, `DELETE /api/v1/w/:ws/knowledge/sources/:id`, `POST /api/v1/w/:ws/knowledge/sources/:id/resync`, `POST /api/v1/w/:ws/knowledge/imports (multipart file)`  
**Database.** knowledge_sources (section 5.12).  
**Security.** Owner and admin only. Delete removes stored files.

**Tests.**
- Source limit of 20 per workspace is enforced
- Delete removes stored file
- Resync updates the revision

**Acceptance criteria.**
- [ ] Source list shows status and size for every source
- [ ] Upload above limits is refused with a clear error

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-018 · Onboarding progress backend

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | S | `BE-006` | `ONB-019`, `ONB-035` |

**Objective.** Store and return onboarding progress so the owner resumes at the same step with the same data.

**Implementation.** Steps: business, import, receptionist, availability, test, go-live. PATCH takes {step, data, skip?}. Milestones: first_test_ok_at, published_at, activated_at. Events onboarding.step_completed.

**Existing files.** —  
**New files.** `api/receptionist/ (onboarding progress)`  
**Endpoints.** `GET /api/v1/w/:ws/onboarding`, `PATCH /api/v1/w/:ws/onboarding`  
**Database.** Table onboarding_progress: workspace_id (PK), current_step, completed_steps_json, milestones_json, skipped_json, started, updated.  
**Security.** owner and admin only.

**Tests.**
- Progress survives a fresh session read
- Milestone timestamps are set once

**Acceptance criteria.**
- [ ] Every onboarding step resumes at the same step with the same data after closing the browser (acceptance criterion 2)

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-019 · Signup and business step UI

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `BE-008`, `FE-001`, `ONB-018` | `QA-013` |

**Objective.** Build the signup page and the business setup step of onboarding.

**Implementation.** Signup fields: email (required, lower-cased, max 254, duplicate message with sign-in link), password (12 to 128 characters, strength hint only), business name (2 to 100). Hidden timezone from Intl with fallback Europe/Paris, and locale fr or en. Business step: name (prefilled), industry tiles (moving, garage, home_services, venue, real_estate, other), city (2 to 80, local autocomplete list), website (optional, http or https, server-side SSRF check, starts import_site job), main language. Stepper: 1 Entreprise, 2 Import, 3 Réceptionniste, 4 Questions et rendez-vous, 5 Test, 6 Mise en ligne. Each step autosaves on Continue and on blur.

**UI behaviour.** Routes /signup and /onboarding/business. Field errors attached to the field in plain language. Business name not asked again at step 1.

**Existing files.** `web/src/components/LunexWorkspace.jsx (existing register flow, L168 reference)`  
**New files.** `web/src/pages/onboarding/* (signup and business step)`  
**Endpoints.** `POST /api/v1/auth/signup`  
**Database.** —  
**Security.** Password and email validated server-side. CGU checkbox is required only in Milestone B and stores terms_version.

**Tests.**
- Duplicate email shows the sign-in message
- Password of 11 characters is refused
- Website URL on a private host is refused

**Acceptance criteria.**
- [ ] A new owner can complete signup and business step with 4 typed fields and 1 industry tile

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-020 · Import step UI

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `ONB-016` | — |

**Objective.** Show crawl progress and let the owner review proposals before continuing.

**Implementation.** Progress shows pages read against maximum. Proposals grouped: Services and prices, Questions fréquentes, Zone desservie, Horaires (suggestion only), Description. Each item has a checkbox (default ticked, prices flagged low-confidence unticked), inline edit and a source link. Banner 'Vérifiez les prix : Léo les dira aux clients.' Buttons 'Ajouter à la main' and 'Continuer'. If the crawl is not done after 20 s the owner may continue with 'Continuer, on vous montrera les résultats'. Failure states: unreachable, blocked by robots, or fewer than 3 facts gives 'Nous n'avons pas trouvé grand-chose' and continues with template defaults.

**UI behaviour.** Route /onboarding/import. The step is optional when no website was given.

**Existing files.** —  
**New files.** `web/src/pages/onboarding/* (import step)`  
**Endpoints.** —  
**Database.** —  
**Security.** Edited values go through validator. No raw HTML rendered from source pages.

**Tests.**
- Continue after 20 s with crawl still running
- Failure state shows template defaults

**Acceptance criteria.**
- [ ] Owner can accept, edit or untick each proposal before continuing
- [ ] Failure state offers continue with template defaults

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-021 · Receptionist essentials step UI

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `ONB-006`, `UX-007`, `FE-001` | — |

**Objective.** Build the step where the owner accepts the receptionist identity, voice, languages, tone and greeting.

**Implementation.** Fields: first name (1 to 30 letters, space, hyphen, apostrophe; template default), voice (radio cards with preview; voice 1 default), languages (checkboxes, at least one, primary must be included; default FR and EN with auto-detect), tone (warm_professional, direct or formal; default warm_professional), greeting (10 to 300 characters, warning if it contains a URL or phone number that is not the business's; template with business and assistant name filled in). Locked AI disclosure preview, always prepended and not editable.

**UI behaviour.** In Milestone A voice previews are labelled 'Aperçu non connecté' unless VOX provides a local preview. Disclosure shown as a locked line.

**Existing files.** —  
**New files.** `web/src/pages/onboarding/* (receptionist step)`  
**Endpoints.** —  
**Database.** —  
**Security.** Disclosure cannot be edited in UI.

**Tests.**
- Greeting with 9 characters is refused
- Primary language must be among selected languages

**Acceptance criteria.**
- [ ] Step can be completed with defaults and one primary button
- [ ] Locked disclosure is visible and not editable

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-022 · Questions and availability step UI

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `ONB-006`, `UX-007`, `FE-001` | — |

**Objective.** Build the step for qualification questions, opening hours and booking mode.

**Implementation.** Questions: reorderable rows with label, type and required toggle; at most 12; label 3 to 120; type text, date, number, choice, address or yes_no; choice needs 2 to 10 options; at least one required question besides the contact questions. Contact name and callback number are locked system rows. Hours: weekly grid, up to 2 ranges per day, 15-minute steps, open before close, no overlaps, at least one open day if booking is enabled. Mode: book or callback_only. If book, appointment type name and duration. Template defaults: movers 'Visite technique', Mon to Fri 9 to 18.

**UI behaviour.** Template-sourced questions labelled 'Proposées pour les déménageurs' (industry-specific label).

**Existing files.** —  
**New files.** `web/src/pages/onboarding/* (questions and availability step)`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Eleventh-plus question is blocked at 12
- Overlapping hour ranges are refused

**Acceptance criteria.**
- [ ] Industry choice changes the questions and shows the label 'Proposées pour ...' (acceptance criterion 3)

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-035 · Go-live checklist, activation (Milestone A channels) and Home checklist data

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `ONB-009`, `ONB-018` | `QA-013`, `VOX-022` |

**Objective.** Show the go-live checklist and activate the receptionist for web chat and booking page in Milestone A.

**Implementation.** Checklist items (Milestone A): 1 business info (name, industry, timezone, hours, blocking); 2 at least one service or description and no validation errors (blocking); 3 test conversation succeeded on current draft (soft, skippable with confirm); 4 publish v1 (done by Activate, blocking); 5 at least one channel, web chat link or booking page (blocking). Activation sets workspaces.status = live and live_since, emits workspace.activated. Home shows the same checklist until blocking items pass. Phone item shows 'Non connecté'. SIREN is not asked here (see notes).

**UI behaviour.** Route /onboarding/go-live. Home shows checklist with status ○ Pas en ligne until live, then ● En ligne.

**Existing files.** —  
**New files.** `web/src/pages/onboarding/* (go-live step)`  
**Endpoints.** `GET /api/v1/w/:ws/go-live`, `POST /api/v1/w/:ws/go-live/activate`  
**Database.** workspaces.status and live_since (BE columns).  
**Security.** Activate for owner only; read for admin.

**Tests.**
- Activate is refused when a blocking item fails
- Activate publishes v1 and sets status live
- Home checklist disappears only after blocking items pass

**Acceptance criteria.**
- [ ] Activation sets workspace status live and emits workspace.activated
- [ ] At least one channel must be enabled in Milestone A

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-037 · Pause and resume receptionist

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | S | `ONB-005` | — |

**Objective.** Let the owner pause and resume the receptionist as an operational switch.

**Implementation.** Paused: web chat shows 'indisponible, laissez un message' and the request form still works. Milestone B: phone falls back to message mode or forwarding advice (VOX). Events receptionist.paused and receptionist.resumed.

**UI behaviour.** Pause and resume control with status shown on Home.

**Existing files.** —  
**New files.** —  
**Endpoints.** `POST /api/v1/w/:ws/receptionist/pause`, `POST /api/v1/w/:ws/receptionist/resume`  
**Database.** —  
**Security.** owner and admin only.

**Tests.**
- Paused web chat shows unavailable message
- Request form still submits while paused

**Acceptance criteria.**
- [ ] Paused receptionist shows the unavailable message on web chat

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-201 · Publish diff, compare/restore UI and knowledge sources in FAQ

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `ONB-009`, `ONB-029`, `ONB-034` | — |

**Objective.** Add diff display on publish, compare and restore UI and knowledge-source attachment in the FAQ section.

**Implementation.** Add diff display on publish, compare and restore UI and knowledge-source attachment in the FAQ section. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-202 · Test console scenarios, understanding panel and FAQ feedback

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 4 | M | `ONB-023`, `ONB-024` | — |

**Objective.** Add the scenario library, the understanding panel and feedback-to-FAQ.

**Implementation.** Add the scenario library, the understanding panel and feedback-to-FAQ. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### QA-013 · E2E journeys 1: onboarding, test console, activation, chat to lead to booking, staff follow-up

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 4 | L | `QA-011`, `QA-012`, `ONB-019`, `ONB-023`, `ONB-035`, `AI-019`, `BE-016`, `BE-018`, `BE-020`, `FE-022` | `QA-014`, `QA-027` |

**Objective.** Automate blueprint journeys 12.1, 12.2-12.4 (chat channel in A) and 12.5 using the scenarios in 11-TESTING-STRATEGY section 13.

**Implementation.** Implement the given/when/then scenarios J1, J2, J3, J4, J5. Assert both UI and data (API read-back, events in outbox, notification created). Include the time-to-first-test and step-count assertion shared with ONB-039 (reuse its helper, do not duplicate).

**Existing files.** —  
**New files.** `e2e/journeys/j01-onboarding.spec.ts`, `e2e/journeys/j02-caller-booking.spec.ts`, `e2e/journeys/j05-staff-followup.spec.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- J1 onboarding to first test under 10 min of scripted time and within the step budget
- J2 chat to confirmed appointment visible in staff calendar
- J5 staff calls back, adds note, moves stage

**Acceptance criteria.**
- [ ] All scenarios J1-J5 pass on desktop and mobile projects
- [ ] Each scenario asserts an audit or event row, not only UI text

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-014 · E2E journeys 2: unknown question, escalation, business-info update, publish ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 4 | L | `QA-013`, `WF-026`, `WF-024`, `ONB-009`, `ONB-034`, `AI-033` | `QA-015`, `QA-027` |

**Objective.** Automate journeys 12.6, 12.7, 12.8.

**Implementation.** Scenarios J6, J7, J8 including: gap appears in Inbox, owner adds FAQ from it, publishes, a second chat now answers correctly (stub script switches on the published version content hash); urgent keyword leads to simulated transfer row plus urgent task plus notification, labelled not connected in A; price change edit, test, publish, history shows a human-readable diff, restore.

**Existing files.** —  
**New files.** `e2e/journeys/j06-knowledge-gap.spec.ts`, `e2e/journeys/j07-escalation.spec.ts`, `e2e/journeys/j08-update-info.spec.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- J6 second conversation uses the published FAQ
- J7 safety script precedes any other action
- J8 restore returns previous version and republish works

**Acceptance criteria.**
- [ ] Scenarios J6-J8 pass on desktop and mobile
- [ ] Draft edits do not affect live answers until publish

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-021 · Nightly pipeline including Ollama-backed tests and full browser matrix

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 4 | M | `QA-020`, `QA-012`, `QA-022`, `AI-026` | `QA-029` |

**Objective.** Run everything that is slow, model-dependent or cross-browser once a night.

**Implementation.** Runner: self-hosted machine (the dev Mac or a GPU/CPU VM) with Ollama preinstalled, model pinned by digest from AI-026, model pull cached, warm-up call before tests, concurrency 1 for model tests. Jobs: full eval packs against real model, Playwright chromium+firefox+webkit with the full viewport matrix, a11y full scan, perf benchmarks and Lighthouse, concurrency repeat x100, mutation sanity (SEC/QA-004), dependency audit, restore drill (SEC-020). Failure posts a summary and opens an issue with artefact links. If the Ollama runner is unavailable the job is marked skipped-infra, not green, and an alert is raised after 2 consecutive nights. Hosted-GitHub-only fallback: stub-based jobs still run.

**Existing files.** —  
**New files.** `.github/workflows/nightly.yml`, `scripts/ollama-ci.sh`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Ollama health and digest check precedes tests
- Skipped-infra distinguishable from pass in the report

**Acceptance criteria.**
- [ ] Nightly completes within 90 minutes
- [ ] Model digest mismatch fails fast with a clear message

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-022 · AI eval harness CI wiring, thresholds and trend tracking

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 4 | M | `AI-028`, `AI-029`, `AI-030`, `AI-031`, `AI-033`, `QA-012` | `QA-021` |

**Objective.** Own only how the AI eval suite is run, gated and reported in CI. Scenario content stays with AI-029 to AI-032.

**Implementation.** PR: run the deterministic subset (scorers, schema, tool contract, guard, injection fixtures) against the LLM stub, under 2 minutes. Nightly: all packs on the real model, k=3 repeats for variance, results JSON stored as artefact and appended to a trend file; gate reads thresholds from AI-033 config; regression versus last green main reported per scenario; pack failures list scenario id, transcript and tool trace. Same harness invoked by ONB-040 pre-publish regression (no fork). Extraction gold set (AI-032) scores included. Failing eval never auto-retries to pass; flaky scenarios flagged by k-variance, quarantined with owner via QA-024 rules.

**Existing files.** —  
**New files.** `scripts/run_evals.sh`, `evals/thresholds.json (consumes AI-033)`, `tests/ci/eval_report.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Harness exit code non-zero below thresholds
- Trend file append is idempotent per commit

**Acceptance criteria.**
- [ ] PR eval subset under 2 min
- [ ] Nightly report shows per-pack pass rate and delta versus previous night
- [ ] Threshold change requires a labelled PR (CODEOWNERS)

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-201 · Browser E2E of the A1 loop on the LLM stub

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 4 | L | `QA-011`, `QA-012`, `FE-032`, `FE-017` | — |

**Objective.** Add one Playwright journey over chat to booking to Inbox to lead on the deterministic LLM stub (QA-012).

**Implementation.** Add one Playwright journey over chat to booking to Inbox to lead on the deterministic LLM stub (QA-012). Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### SEC-017 · AI disclosure compliance validator

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | A2 | 4 | S | `ONB-009`, `AI-015` | — |

**Objective.** Block publishing a receptionist without the locked AI disclosure sentence, and show the AI label in every channel.

**Implementation.** Locked disclosure: FR 'Je suis l'assistant virtuel (IA) de {business}'; EN 'I'm {business}'s AI assistant'. The owner may edit wording around it but never remove it. Server-side validator blocks publish without it (returns 422). Web chat widget shows a persistent 'Assistant IA / AI assistant' label next to the name. Transcript check verifies the first assistant segment contains the disclosure; failure raises compliance.disclosure_missing (B alert). When a call is transferred, staff are told the caller spoke with AI (B, VOX). /legal/ai page explains AI use in plain FR and EN (SEC-032). Lead ordering fix: moved to phase 4 so the validator is wired to the publish endpoint (ONB-009).

**UI behaviour.** Receptionist editor shows the locked sentence as non-removable text; publish shows an error when missing. Chat widget shows the AI label.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Disclosure is a product rule under EU AI Act Art. 50(1).

**Tests.**
- Publish without the disclosure returns 422
- Publish with edited wording around the disclosure succeeds
- Widget shows the AI label
- Transcript check flags a first assistant segment without the disclosure

**Acceptance criteria.**
- [ ] Publish without disclosure returns 422 (workstream A acceptance)
- [ ] Chat widget shows the AI label in FR and EN

**Definition of done.** Validator, widget label and tests merged.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### VOX-016 · Forwarding instructions data + API

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 4 | S | `VOX-004` | `VOX-024` |

**Objective.** Provide versioned French carrier forwarding instructions as a data file, with an API to read them.

**Implementation.** Data file api/telephony/forwarding_fr.json (section 5.8). Each row carries verified_on and source. Fixed and mobile rows separated to resolve the blueprint inconsistency (section 5.8). Codes are [VERIFY] per carrier before launch. Orange no-answer timer is about 20 s; SFR and Bouygues up to 30 s; Free 5 to 20 s (prior note).

**UI behaviour.** Settings → Téléphone and onboarding step 6 show carrier-specific steps (mounted by ONB/FE).

**Existing files.** —  
**New files.** `api/telephony/forwarding_fr.json`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Every row has verified_on and source fields

**Acceptance criteria.**
- [ ] Forwarding data has separate fixed and mobile rows and every row is marked [VERIFY] until confirmed (section 5.8)

**Definition of done.** Data file and read API exist with every row sourced.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-017 · Voice catalogue (keys → provider/browser voices)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 4 | S | `VOX-003` | — |

**Objective.** Map stable Lunex voice keys to provider voice ids and to local browser voices.

**Implementation.** Keys: fr_female_1, fr_male_1, en_female_1, en_male_1 (section 5.9). Persona name (for example Léo) is independent of the voice id. Exact French Retell voice ids come from the list-voices API at implementation time [VERIFY]. In local mode the keys map to installed fr-FR or en-* browser voices.

**UI behaviour.** Local mode states which browser voice is in use.

**Existing files.** —  
**New files.** `api/voice/voices.json`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Every voice key resolves for each provider and for local mode

**Acceptance criteria.**
- [ ] Each stable voice key maps to a voice for every configured provider (section 5.9)

**Definition of done.** Catalogue file exists and the resolution tests pass.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### WF-025 · Knowledge-gap capture and grouping

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 4 | M | `BE-001`, `AI-013` | `WF-026` |

**Objective.** Record questions the AI could not answer and group similar ones into one gap with occurrences.

**Implementation.** Section 5.6 W13. Normalise text (casefold, strip accents, stop words). Find an open gap in the same language with token-set Jaccard at least 0.6; add occurrence, or create gap with status open. Threshold: 3 or more occurrences in 7 days creates a Home needs-action row once and an owner notification once (knowledge_gap.threshold_reached). Each occurrence with a reachable contact creates F9 answer_question task. Owner can merge or split manually (merge endpoint is WF-026). Effect record_gap_occurrence. Lead note: no BE task delivers knowledge_gaps tables; this task owns its own migration after BE-001.

**UI behaviour.** Home needs-action row for a gap at threshold.

**Existing files.** —  
**New files.** `api/lunex/workflows/rules/gaps.py`  
**Endpoints.** —  
**Database.** New tables knowledge_gaps and knowledge_gap_occurrences (BE).  
**Security.** Question text comes from callers: stored as data, escaped on display, never fed back into prompts except as the owner-approved FAQ answer.

**Tests.**
- Three similar questions within 7 days produce one gap with 3 occurrences
- Questions in different languages do not group
- Threshold notification sent once per gap

**Acceptance criteria.**
- [ ] Three similar unanswered questions within 7 days produce one gap with 3 occurrences and one Home needs-action row
- [ ] Question text is never placed in a prompt

**Definition of done.** Grouping merged with tests; storage and escaping verified.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-026 · Knowledge-gap resolution loop

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 4 | M | `WF-025`, `ONB-009` | `QA-014`, `WF-027` |

**Objective.** Let the owner answer a gap, create a receptionist draft FAQ, publish it and resolve the gap.

**Implementation.** Endpoints: GET /knowledge-gaps, POST /knowledge-gaps/{id}/answer (creates FAQ entry in receptionist DRAFT via add_faq_to_draft; status answered), POST /knowledge-gaps/{id}/dismiss (status dismissed; optional add to does_not_do), POST /knowledge-gaps/{id}/merge. Optional reply tasks for open occurrences. On receptionist.published, gaps whose faq_entry is in the published version become resolved. Statuses: open, answered, resolved, dismissed.

**UI behaviour.** Owner answers in Receptionist, Questions sans réponse.

**Existing files.** —  
**New files.** —  
**Endpoints.** `GET /api/v1/knowledge-gaps`, `POST /api/v1/knowledge-gaps/{id}/answer`, `POST /api/v1/knowledge-gaps/{id}/dismiss`, `POST /api/v1/knowledge-gaps/{id}/merge`  
**Database.** knowledge_gaps: status, faq_entry reference (BE).  
**Security.** Rate limit on gap endpoints requested from SEC. Only owner or admin can answer or dismiss.

**Tests.**
- Answer creates a draft FAQ entry and does not change the live prompt
- Publish marks gap resolved
- Dismiss with add-to-does-not-do updates the draft

**Acceptance criteria.**
- [ ] Answering a gap creates a draft FAQ entry, not yet live
- [ ] Publishing marks the gap resolved
- [ ] Gaps open more than 7 days are listed in the digest

**Definition of done.** Endpoints and publish hook merged; end-to-end test with ONB green.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-027 · Knowledge-gaps review UI

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 4 | S | `WF-026`, `UX-019` | — |

**Objective.** Show open gaps and let the owner answer, dismiss or merge them.

**Implementation.** GapsPanel lists open gaps with occurrence count, first and last seen, and actions Répondre, Ignorer, Fusionner. Exact location per FE and ONB. Question text is shown escaped.

**UI behaviour.** Panel Questions sans réponse under Receptionist.

**Existing files.** `web/src/components/LunexWorkspace.jsx`  
**New files.** `web/src/components/knowledge/GapsPanel.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Escaped display of caller text.

**Tests.**
- Panel renders gap text escaped
- Answer action calls the answer endpoint

**Acceptance criteria.**
- [ ] Owner can answer a gap from the panel in under three actions
- [ ] Caller text is rendered as plain text

**Definition of done.** Panel merged; visual check with UX components.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-032 · Settings: Suivi et attribution page

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 4 | M | `WF-010`, `FE-029`, `UX-018` | — |

**Objective.** Settings page where the owner edits assignment rules, timers, reminders, reasons and stage labels.

**Implementation.** Form-based editor for workflow settings values only. Sections: assignment rules (ordered rows, closed condition and target lists), SLA minutes per priority and industry defaults, follow-up days, reminders offsets, lost and won reasons, stage labels, digest time. No graph or builder.

**UI behaviour.** Settings → Suivi et attribution. Reset to template defaults for a section.

**Existing files.** `web/src/components/LunexWorkspace.jsx`  
**New files.** `web/src/pages/settings/WorkflowSettings.jsx`  
**Endpoints.** `GET /api/v1/workflow-settings`, `PUT /api/v1/workflow-settings`  
**Database.** —  
**Security.** Owner and admin only.

**Tests.**
- Form round-trips values through GET and PUT
- Invalid rule shows field-level error
- Staff cannot open the page

**Acceptance criteria.**
- [ ] Owner can change a stage label and see it on the Leads board without reload
- [ ] Assignment rule order can be changed and saved

**Definition of done.** Page merged; reviewed for FR/EN labels.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-202 · Remaining three business templates and seeds

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 4 | M | `WF-034`, `WF-003`, `WF-004` | — |

**Objective.** Add full wedding, real-estate and general templates and demo seeds.

**Implementation.** Add full wedding, real-estate and general templates and demo seeds. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### AI-033 · Pre-publish regression run and thresholds config ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P2 | A2 | 4 | S | `AI-029`, `AI-030`, `AI-031`, `ONB-009` | `QA-014`, `QA-022` |

**Objective.** Re-run a small scenario subset on the draft before publish.

**Implementation.** POST /api/v1/w/{ws}/receptionist/evals/run runs the tenant subset (BK-01, KB-01/03/04, ES-01/03, SEC-01, GEN-02) against the draft with a 3-minute budget, dry-run, returns pass/fail per scenario for the publish dialog. thresholds.yaml holds Gate A/B numbers used by the CLI. Lead merge: absorbs ONB-040 (saved-scenario regression before Publish; the Publish dialog calls this runner).

**UI behaviour.** Publish dialog shows pass/fail list (ONB/FE).

**Existing files.** —  
**New files.** `receptionist/evals/prepublish.py`, `receptionist/evals/thresholds.yaml`  
**Endpoints.** `POST /api/v1/w/{ws}/receptionist/evals/run`  
**Database.** —  
**Security.** Owner/admin only; rate limited; uses test interactions.

**Tests.**
- test_prepublish_run_returns_results
- test_budget_timeout

**Acceptance criteria.**
- [ ] Run completes within 3 minutes on the local model or reports partial

**Definition of done.** Endpoint and thresholds file merged.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### ONB-033 · Section: notifications summary (read-only)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P2 | A2 | 4 | S | `BE-027` | — |

**Objective.** Show who receives new lead, booking and failed-transfer notifications, as a read-only view.

**Implementation.** Read-only summary with a link to Settings, Notifications. Not versioned.

**UI behaviour.** Read-only list with link to Settings, Notifications.

**Existing files.** —  
**New files.** `web/src/components/receptionist/* (notifications summary)`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Section has no editable controls

**Acceptance criteria.**
- [ ] Section links to Settings, Notifications and is read-only

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


<a id="phase-5"></a>

## Phase 5 — Voice and communication

### AI-024 · Voice integration surface: execute/export, voice prompt variant, local-voice runtime hook

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | A2 | 5 | M | `AI-003`, `AI-015`, `VOX-005`, `VOX-007` | — |

**Objective.** Give VOX one stable API into the tool layer and the runtime.

**Implementation.** Public functions used by VOX: execute_tool(provider, tool_wire_name, raw_args, call_ctx) building ToolContext from the provider call object, export_agent(provider, workspace, slot draft|live) returning CompiledAgent plus provider tool JSON, run_local_turn(session, text) for LocalVoiceProvider using the chat runtime with the voice prompt variant, fallback_texts() for the gateway, extraction trigger for call_ended. Contract tests with Retell and Vapi payload fixtures supplied by VOX.

**Existing files.** —  
**New files.** `receptionist/voice_api.py`, `tests/receptionist/test_voice_api.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Tenant resolved by VOX before the call; context fields never from args.

**Tests.**
- test_execute_alias_book_visit
- test_export_retell_shape
- test_local_turn_with_fake_llm

**Acceptance criteria.**
- [ ] VOX gateway can serve all tools without importing tool modules directly

**Definition of done.** API documented in notes and used by VOX-005/007.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### VOX-201 · Browser speech in the simulate-a-call page

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | A2 | 5 | S | `VOX-008` | — |

**Objective.** Add browser speech-to-text and text-to-speech in the simulated call widget.

**Implementation.** Add browser speech-to-text and text-to-speech in the simulated call widget. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### UX-024 · VoiceLevel

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P2 | A2 | 5 | M | `UX-001` | — |

**Objective.** Implement the identity component (15 section 6.9).

**Implementation.** Canvas or CSS blocks (4px, gap 2px, 5-9 columns, ember ramp 46%-100%) driven by an AnalyserNode RMS value prop; static at rest height when silent or reduced motion; polite live text 'Leo parle... / Vous parlez...'; never animates without a level input. Not used until real audio exists (browser voice test, B or local preview).

**UI behaviour.** Meter mirrors real audio only.

**Existing files.** `web/src/components/HeroEqualizer.jsx`  
**New files.** `web/src/ui/composites/VoiceLevel.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Unit: static when level=0 or reduced motion

**Acceptance criteria.**
- [ ] Never animates without audio input
- [ ] Reduced motion renders static blocks
- [ ] Text status announced politely

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### VOX-009 · Optional local speech server (whisper.cpp + Piper)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P3 | A2 | 5 | M | `VOX-008` | — |

**Objective.** Offer an optional local speech-to-text and text-to-speech server for the local voice test.

**Implementation.** Optional. Section 5.4 calls this P2; the summary table gives P3. Table value used here, conflict logged in notes.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Acceptance criteria.**
- [ ] Running the optional local speech server lets the browser voice test complete one booking conversation with no network access
- [ ] Without the server, the voice test falls back to browser speech or text and the UI labels the mode
- [ ] Setup is one documented command; no paid service or API key is needed

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### ONB-025 · Browser voice test in console (Milestone B)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | B | 5 | S | `VOX-021` | — |

**Objective.** Add browser voice test using the VOX web-call token.

**Implementation.** POST test-sessions with mode voice returns the provider voice_token. Voice mode in the console connects to the web call. Enable the voice button that is disabled in Milestone A.

**UI behaviour.** Voice button enabled in Milestone B.

**Existing files.** `web/src/pages/receptionist/Test.jsx (from ONB-023)`  
**New files.** —  
**Endpoints.** `POST /api/v1/w/:ws/receptionist/test-sessions (mode voice)`  
**Database.** —  
**Security.** Voice token is short-lived and scoped to the test session.

**Tests.**
- Voice session returns a voice_token
- Voice test creates zero business records

**Acceptance criteria.**
- [ ] Owner can run a browser voice test on the draft

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### ONB-036 · Go-live phone step UI (Milestone B)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P0 | B | 5 | M | `VOX-024` | — |

**Objective.** Add number, carrier and forwarding verification to go-live.

**Implementation.** Adds phone item to checklist: Lunex number attributed (or pending_kyc), carrier chosen, forwarding verified (blocking unless 'Je vérifierai plus tard', which keeps status ○). SIREN and K-bis collection can start here.

**UI behaviour.** Phone section added to go-live.

**Existing files.** `web/src/pages/onboarding/* (go-live step from ONB-035)`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Go-live with unverified forwarding stays blocked unless deferred

**Acceptance criteria.**
- [ ] Phone item blocks activation unless verified or explicitly deferred

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### SEC-021 · Secrets management (file secrets, SecretStr, gitleaks, rotation runbook)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 5 | M | `SEC-001` | `AI-027`, `SEC-022` |

**Objective.** Production secrets come from files or environment only, are never logged, and every secret has a tested rotation path.

**Implementation.** Secrets are files under /run/secrets/ via Docker Compose secrets. Source of truth is an age-encrypted secrets.env.age kept outside the repo in the password manager, decrypted on the host at deploy time. No vault server. gitleaks runs in pre-commit and CI. .env.example lists names only. Rotation runbook for: voice provider key, Twilio auth token, Stripe webhook secret, SMTP or email API key, Sentry DSN, LUNEX_MASTER_KEY. For each: where used, zero-downtime rotation with a dual-valid window, and how to verify. Section 12 of the plan lists this task in the B phase 5 group; the table assigns phase 6 (see notes).

**UI behaviour.** Operator console shows only set or not set for each secret.

**Existing files.** `.env.example`, `.gitignore`  
**New files.** `.gitleaks.toml`, `docs/ops/ (secrets rotation runbook)`  
**Endpoints.** —  
**Database.** —  
**Security.** SecretStr everywhere; secret values never printed or logged.

**Tests.**
- gitleaks finds no secrets in the repo
- Startup fails when a required secret file is missing in production
- Secret values absent from logs and repr output

**Acceptance criteria.**
- [ ] Rotation runbook covers all six listed secrets
- [ ] gitleaks runs in pre-commit and CI

**Definition of done.** Secret loading, gitleaks config and runbook merged.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-023 · Inbound webhook verification framework and replay store

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 5 | M | `VOX-018` | — |

**Objective.** Verify every provider webhook signature and reject replays, for Retell, Vapi, Twilio and Stripe, and bind voice tool calls to the right workspace.

**Implementation.** Read the raw body (cap 1 MiB) and verify before parsing. Retell: X-Retell-Signature 'v={ts_ms},d={hex}', HMAC-SHA256 over raw body and timestamp. Vapi: server URL secret header or HMAC, verify against current docs at build time. Twilio: X-Twilio-Signature, HMAC-SHA1 over the full public URL plus sorted POST params; URL must use the public origin. Stripe: Stripe-Signature t=...,v1=..., HMAC-SHA256 over t.payload, 300 second tolerance. Timestamp tolerance 300 s. Replay store: INSERT webhook_receipts(provider, event_id) ON CONFLICT DO NOTHING; duplicate returns 200. Invalid signature or stale timestamp returns 401 and counts webhook.signature_failed (alert at 5 in 10 min). Respond within 2.5 s. Tool calls (/voice/tools/*): same signature plus per-call binding: provider_call_id must exist and be in_progress for the workspace resolved from the called number. Unit tests for verifiers still run in Milestone A.

**Existing files.** —  
**New files.** `api/security/webhooks.py`  
**Endpoints.** `POST /voice/webhooks`  
**Database.** webhook_receipts table (provider, event_id unique, received_at).  
**Security.** A valid signature for call X cannot act on workspace Y. Verifiers use constant-time comparison.

**Tests.**
- Each provider verifier accepts a known-good sample and rejects a bad signature
- Stale timestamp (over 300 s) rejected
- Duplicate event returns 200 and is not processed twice
- Tool call for a call id in another workspace is rejected

**Acceptance criteria.**
- [ ] All provider webhooks with bad or expired signatures return 401, tested per provider (workstream B acceptance)
- [ ] Verifier unit tests run in Milestone A

**Definition of done.** Verifiers, replay store and tool-call binding merged and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-030 · Provider-side deletion and retention sync

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 5 | M | `VOX-018`, `SEC-013`, `SEC-014` | `SEC-033` |

**Objective.** Data held by voice and SMS providers is deleted when Lunex deletes it or after ingestion.

**Implementation.** Delete voice recordings and transcripts, and SMS logs, at the provider after ingestion (data minimisation) and when retention or erasure requires it. Erasure (SEC-014) and retention (SEC-013) enqueue provider delete jobs. The deletion_requests record is completed with counts only. Lead merge: absorbs VOX-033 (provider-side data minimisation after ingestion and provider deletion on contact erasure and workspace closure).

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** Provider delete job rows with status.  
**Security.** Provider deletion evidence recorded as counts only.

**Tests.**
- Erasure enqueues provider delete jobs for each linked provider record
- Provider delete failure is retried and alerts after N failures (N to be set)
- Deletion proof contains counts only

**Acceptance criteria.**
- [ ] Provider-side data for an erased contact is deleted or flagged for deletion with a recorded result

**Definition of done.** Provider delete jobs wired to retention and erasure; tests pass.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### VOX-018 · Retell adapter: signatures, event and tool parsing, contract tests

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | L | `VOX-003`, `VOX-001` | `SEC-023`, `SEC-030`, `VOX-019`, `VOX-020`, `VOX-030`, `QA-030`, `VOX-037` |

**Objective.** Implement the Retell provider adapter: signature verification, event and tool-call parsing, and the normalised mapping, proven by contract tests.

**Implementation.** Signature header X-Retell-Signature v=<ms>,d=<hex>: HMAC-SHA256 over raw body plus timestamp using the webhook-badged key; reject skew over 5 min. Optional IP allow-list 100.20.5.228 (section 5.6). Read the raw body before parsing. Tool body is {name, call, args}. Retell webhooks are non-blocking, so tool calls can precede call_started (section 5.5).

**Existing files.** —  
**New files.** `api/voice/ (Retell adapter)`  
**Endpoints.** —  
**Database.** —  
**Security.** Constant-time signature compare. Signature failures increment a metric and raise an alert (section 5.6).

**Tests.**
- Contract tests with Retell-format fixtures for events, tool calls and inbound calls
- Tampered body or stale timestamp is rejected

**Acceptance criteria.**
- [ ] Retell-format fixtures parse to the same normalised models as the local provider (section 10, milestone A item 2 principle)

**Definition of done.** Retell adapter passes the contract tests against fixtures.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-019 · Retell agent sync (draft/live) on save and publish

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | L | `VOX-018`, `AI-015`, `ONB-009` | `VOX-021`, `VOX-023`, `VOX-025`, `AI-035`, `VOX-020` |

**Objective.** Push the compiled receptionist prompt and tools to Retell as a draft agent on save and as the live agent on publish.

**Implementation.** sync_agent(workspace_id, slot 'draft' or 'live', compiled). Draft is used by browser test calls; live by real calls. Each publish creates a new receptionist version reference on interactions (receptionist_version_id). Tool definitions point at /api/v1/voice/retell/tools/{name}.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** voice_agents rows updated with agent references per slot (VOX-004).  
**Security.** Agent sync uses the Retell API key from env only.

**Tests.**
- Save updates the draft slot only; publish updates the live slot only

**Acceptance criteria.**
- [ ] Publishing the receptionist updates the live Retell agent within 30 s and the next call uses the new version, recorded as receptionist_version_id on the interaction (section 10, milestone B item 4)

**Definition of done.** Draft and live sync work and publish-to-live is verified within 30 s.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-021 · Browser test call via Retell web call

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | M | `VOX-019`, `VOX-008` | `ONB-025`, `VOX-035` |

**Objective.** Let the owner hold a browser test call against the draft receptionist through a Retell web call.

**Implementation.** create_web_call(agent, metadata) returns an access token. Web calls cannot transfer at Retell, so transfer testing uses the local simulation or the real number (section 5.12).

**UI behaviour.** Browser test call in Receptionist → Test, marked as a test call.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Access token is short-lived and not logged.

**Tests.**
- Test call uses the draft agent slot, never the live slot
- Interaction is marked is_test

**Acceptance criteria.**
- [ ] A browser test call uses the draft agent and never the live one, and is marked is_test (section 10, milestone B item 3)

**Definition of done.** Browser test call runs against draft and is marked is_test.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-022 · Twilio FR regulatory bundle (KYC) submission and status

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | M | `VOX-004`, `ONB-035` | `VOX-023` |

**Objective.** Submit the French regulatory bundle (business identity documents) to Twilio and track its status for each business before a number is bought.

**Implementation.** Required (section 5.7): Extrait K-bis naming the authorised representative, proof of address, RCS or SIREN/SIRET, website, representative name and email, end-user identification. States: kyc_required, pending_kyc, kyc_rejected (resubmit), then provisioning on approval. Start KYC on day 1 of onboarding (section 9). Lunex does not send SMS from its call numbers (section 5.7).

**UI behaviour.** Phone step in onboarding shows KYC upload and status (ONB/FE).

**Existing files.** —  
**New files.** `api/telephony/`  
**Endpoints.** —  
**Database.** New table kyc_submissions.  
**Security.** K-bis and identity documents are personal data. Access and retention controls are for SEC to set; the plan lists retention jobs under SEC.

**Tests.**
- Status moves through kyc_required, pending_kyc, kyc_rejected and provisioning as documented

**Acceptance criteria.**
- [ ] A rejected bundle can be resubmitted and the number stays in pending_kyc until approval (section 5.7)

**Definition of done.** Bundle submission and status tracking work against Twilio sandbox or fixtures.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-023 · Number purchase, SIP trunk link, Retell import, fallback URL

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | L | `VOX-022`, `VOX-019` | `VOX-024`, `VOX-034`, `VOX-038` |

**Objective.** Buy the French number at Twilio, attach it to the Elastic SIP trunk, import it into Retell, and set the fallback URL.

**Implementation.** Topology in section 5.7: Twilio FR local number, Elastic SIP trunk, Retell imported number, no Retell number fee for custom SIP. Price basis: $1.35/month number, $0.0100/min inbound, $0.0040/min SIP (section 5.11). import_number(e164, sip, agent). Lifecycle: provisioning to active (section 5.7). Twilio status and call callbacks are received here (see endpoint).

**Existing files.** —  
**New files.** `api/telephony/`  
**Endpoints.** `POST /api/v1/telephony/twilio/status`  
**Database.** phone_numbers state and provider ids (VOX-004).  
**Security.** X-Twilio-Signature: HMAC-SHA1 over URL and sorted params with the auth token, constant-time compare. Idempotency key (sid, status).

**Tests.**
- Callback with bad signature returns 401
- Duplicate (sid, status) callback is not reprocessed

**Acceptance criteria.**
- [ ] A number is bought, on the trunk, imported into Retell and has a fallback set before state becomes active (section 5.7)

**Definition of done.** Number reaches active with trunk, import and fallback in place.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-024 · Forwarding verification (owner-initiated inbound window)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | M | `VOX-023`, `VOX-016` | `ONB-036`, `VOX-038` |

**Objective.** Let the owner verify that the business line forwards to Lunex by opening a three-minute inbound window, without any automated outbound call.

**Implementation.** Flow (section 5.8): owner clicks Vérifier; 3-minute window opens for that number; UI says 'Appelez votre numéro professionnel depuis un autre téléphone et ne décrochez pas.'; any inbound call in the window passes, gets a short verification greeting and is tagged is_test; then phone_numbers.forwarding_verified_at is set and phone.forwarding_verified is audited. Whether Retell exposes the SIP Diversion header is [VERIFY]. Optional 'Lunex calls you' preview call is held until counsel or Twilio confirm it.

**UI behaviour.** Vérifier button and 3-minute countdown with the instruction text above.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** New table forwarding_checks. phone_numbers.forwarding_verified_at set.  
**Security.** No automated outbound calls from local or 09 numbers (Twilio prohibition, section 5.7). Verification is owner-initiated only.

**Tests.**
- Inbound call during the window is accepted and tagged is_test
- Inbound call outside the window does not set forwarding_verified_at

**Acceptance criteria.**
- [ ] Successful verification sets forwarding_verified_at and writes an audit row for phone.forwarding_verified (section 5.8)

**Definition of done.** Verification flow completes with the audit row written.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-025 · Retell warm transfer wiring and transfer-failure handling

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | M | `VOX-015`, `VOX-019` | `WF-038`, `VOX-038` |

**Objective.** Wire warm transfers from Retell to a staff number chosen by the rule engine, with a private whisper, and handle transfer failure.

**Implementation.** Warm transfer with a private whisper to the staff member and an optional three-way intro (section 5.12). Destination number is set per call from the rule decision, never by the model. Caller ID on the transfer leg is the Lunex number. Failure events transfer_cancelled or transfer_ended without bridge map to outcome transfer_failed, an urgent callback task due now, and an SMS to the target and owner. Three failures to one target in a day raise a Home warning (WF/FE). Whisper timing before human detection is [VERIFY]. Bridged billing is [VERIFY].

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** Interaction outcome transfer_failed (BE).  
**Security.** Destination chosen by the rule engine only. Caller ID is the Lunex number, not the caller's or the business's (MAN).

**Tests.**
- Transfer to an answering target bridges with the whisper
- Transfer to a non-answering target yields transfer_failed, an urgent task and SMS

**Acceptance criteria.**
- [ ] Warm transfer to an answering target bridges with the whisper (section 10, milestone B item 5)
- [ ] Transfer to a non-answering target yields transfer_failed, an urgent task and an SMS to target and owner within 60 s (section 10, milestone B item 5)

**Definition of done.** Both transfer outcomes meet the acceptance criteria on the real number.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-027 · Twilio SMS provider + signed status callbacks

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | M | `BE-028` | `VOX-028`, `WF-036`, `WF-037`, `VOX-038` |

**Objective.** Send caller SMS through Twilio with an alphanumeric sender, and receive signed delivery status callbacks.

**Implementation.** Endpoints from section 5.6. Inbound opt-out keywords are forwarded only if Twilio provides them [VERIFY]. Confirmation SMS within 60 s of hang-up (section 10, milestone B item 2). SMS is one-way: every message ends with a link, not a reply request (section 5.13).

**Existing files.** —  
**New files.** `api/messaging/`  
**Endpoints.** `POST /api/v1/sms/twilio/status`, `POST /api/v1/sms/twilio/inbound`  
**Database.** notifications_sent status updates (BE).  
**Security.** X-Twilio-Signature check on status and inbound routes. Idempotency keys (message_sid, status) and (message_sid) for inbound.

**Tests.**
- Bad signature returns 401
- Duplicate status callback is not reprocessed

**Acceptance criteria.**
- [ ] Caller receives an SMS from the registered sender within 60 s of hang-up on a real pilot line (section 10, milestone B item 2)

**Definition of done.** Twilio SMS send and signed callbacks work on the pilot account.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-028 · Alphanumeric sender registration workflow

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | M | `VOX-027` | `VOX-038` |

**Objective.** Register a business's alphanumeric SMS sender with Twilio and show its status, falling back to email while pending.

**Implementation.** Max 11 Latin alphanumeric characters, no special characters since the 1 March 2026 charter [3P]. Registration mandatory for transactional and marketing traffic [3P]. Twilio uses an LOA [3P]. Until approved, email only. STOP footer depends on provider config (section 5.13).

**UI behaviour.** Settings → Téléphone shows 'Expéditeur SMS en attente' while pending.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** New table sms_senders.  
**Security.** —

**Tests.**
- Sender with a special character is rejected
- Pending sender sends email only

**Acceptance criteria.**
- [ ] No SMS is sent from an unapproved sender; email is used instead (section 5.13)

**Definition of done.** Registration status is tracked and the pending fallback works.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-029 · Production email provider (Scaleway TEM) + bounce suppression

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 5 | M | `VOX-011` | `SEC-028`, `VOX-038` |

**Objective.** Send production transactional email through Scaleway Transactional Email and suppress addresses after bounces and complaints.

**Implementation.** Default provider per section 5.14 (EU stack, 300 free then €0.25 per 1 000). Brevo, AWS SES eu-west-3, Mailgun EU and Postmark are alternatives behind the same interface. SPF, DKIM and DMARC on the sending domain. Click tracking off for security mail. Bounce and complaint webhooks feed suppression.

**Existing files.** `api/lunex_mail.py`  
**New files.** —  
**Endpoints.** `POST /api/v1/email/{provider}/events`  
**Database.** New table email_suppressions.  
**Security.** Provider signature or secret path token on the event route. Event idempotency key (provider_message_id, event).

**Tests.**
- Bounce event adds a suppression and later sends to that address are blocked
- Event route rejects an unsigned request

**Acceptance criteria.**
- [ ] Bounce and complaint webhooks feed the suppression list (section 5.14)

**Definition of done.** Scaleway send works and suppression is enforced.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### WF-038 · Voice-provider transfer outcomes into W10

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P0 | B | 5 | M | `WF-024`, `VOX-025` | — |

**Objective.** Feed real warm-transfer outcomes from the voice provider into the escalation handler.

**Implementation.** Provider transfer.failed webhook enters the same handler as the simulated failure in WF-024. Transfer answered records outcome transferred. No answer after 25 seconds or busy yields transfer.failed, then F3 urgent callback and immediate notification to target and owner.

**UI behaviour.** Chat or Inbox row shows real transfer outcome instead of simulated.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Webhook signature verified (SEC).

**Tests.**
- Provider failed event creates urgent callback and notifications once
- Answered transfer records transferred outcome

**Acceptance criteria.**
- [ ] Provider no-answer after 25 s produces transfer.failed, urgent callback due now and owner notification
- [ ] Same handler is used for simulated and real failures

**Definition of done.** Webhook handler merged in B; tested with provider sandbox.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### AI-027 · Hosted production model adapter, EU/DPA checklist, fallback chain

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | B | 5 | M | `AI-002`, `SEC-021` | — |

**Objective.** Run chat and extraction on a hosted model in production with a fallback.

**Implementation.** OpenAI-compatible adapter (tools, streaming, structured output) with retries, per-workspace rate limits and token accounting. Provider shortlist by eval score on French plus latency and EU residency; checklist: DPA, no training on data, region, retention, sub-processor entry. Fallback chain primary to secondary to degraded mode. Config per purpose (chat, extract).

**Existing files.** —  
**New files.** `receptionist/llm/openai_compat.py`, `tests/receptionist/test_openai_compat.py`  
**Endpoints.** —  
**Database.** —  
**Security.** API keys via SEC secrets; no transcript logging by the adapter; provider retention settings recorded.

**Tests.**
- test_adapter_with_recorded_fixtures
- test_fallback_chain

**Acceptance criteria.**
- [ ] Eval Gate B run completed on the chosen model

**Definition of done.** Adapter merged; chosen model and DPA recorded in notes.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### AI-035 · Voice parity evaluation on the production model

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| AI receptionist | P1 | B | 5 | M | `AI-029`, `AI-030`, `AI-031`, `VOX-010`, `VOX-019` | — |

**Objective.** Quantify guardrail differences between the local runtime and the managed voice LLM.

**Implementation.** Run the critical scenarios through VOX's scripted caller against the Retell test agent, compare tool-call traces and audit flags (ungrounded_time, false_confirmation, urgent_missed) with the local runtime, produce a per-guardrail delta report and list prompt changes needed. Re-run before every voice prompt change.

**Existing files.** —  
**New files.** `receptionist/evals/voice_parity.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Uses synthetic callers and test numbers only.

**Tests.**
- Report produced in CI artefacts

**Acceptance criteria.**
- [ ] Critical scenarios 100 % on the voice path or documented gaps with owner

**Definition of done.** Parity report reviewed with VOX and lead.
Source: [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md)


### SEC-022 · Field-level encryption for workspace secrets

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | B | 5 | M | `SEC-021` | `INT-017` |

**Objective.** Per-workspace integration secrets are encrypted at rest in the database.

**Implementation.** Per-workspace secrets (OAuth tokens for Google and Outlook, outbound webhook secrets, integration API keys) are encrypted with AES-256-GCM. The data key is wrapped by LUNEX_MASTER_KEY (32-byte file secret). A key_version column supports rotation. Plaintext never leaves the service layer. The export allowlist excludes these columns. The operator console shows only set or not set. Section 5.13 cites this task as SEC-023; the table id SEC-022 is used here (see notes).

**UI behaviour.** Settings → Integrations shows 'connected' or 'not set' without the secret.

**Existing files.** —  
**New files.** `api/security/crypto.py`  
**Endpoints.** —  
**Database.** Encrypted secret columns and key_version column on integration secret tables (owned by INT).  
**Security.** Nonce uniqueness per encryption; key rotation via key_version.

**Tests.**
- Stored ciphertext differs from plaintext and round-trips
- Key rotation keeps old rows readable via key_version
- Secret columns absent from exports

**Acceptance criteria.**
- [ ] No integration secret stored in plaintext in the DB
- [ ] Export allowlist excludes encrypted columns

**Definition of done.** Crypto module and integration with INT storage merged.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### VOX-020 · Retell inbound webhook (per-call variables, paused fallback)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | B | 5 | M | `VOX-018`, `VOX-019` | — |

**Objective.** Answer Retell's inbound webhook with per-call dynamic variables from a fast lookup, falling back to agent defaults or the business line.

**Implementation.** Dynamic variables: local time, open or closed state, known caller name (section 5.5). Response within 1 s; target under 300 ms. If it fails, Retell uses the number's bound agent defaults [VERIFY timeout]. InboundDecision fallbacks: forward_to_business_line or voicemail (section 5.3). The term 'paused fallback' in the summary table is not defined elsewhere in the plan; interpreted as the fallback decision above, see notes.

**Existing files.** —  
**New files.** —  
**Endpoints.** `POST /api/v1/voice/retell/inbound`  
**Database.** —  
**Security.** Signature verification as in VOX-018. Read-only, no writes on the inbound path.

**Tests.**
- Inbound lookup returns within 300 ms for a known number
- Lookup failure returns the fallback decision

**Acceptance criteria.**
- [ ] Inbound response is returned within 1 s, otherwise the agent defaults apply (section 5.5)

**Definition of done.** Inbound endpoint answers with variables or fallback within budget.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-026 · Recording policy: opt-in, disclosure, objection, proxy playback

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | B | 5 | M | `VOX-006`, `SEC-013` | `VOX-038` |

**Objective.** Implement the opt-in recording policy with a disclosure, an objection path, short retention, and playback proxied through Lunex with an audit row.

**Implementation.** Off by default (blueprint 15.2). When on: greeting adds the notice and right to object ('dites "pas d'enregistrement"'). An objection stops recording for that call, or the recording is discarded at ingestion if mid-call stop is unsupported [VERIFY]; sets contacts.recording_objection. Lunex stores recording_ref and recording_expires (7 to 90 days, default 30). Erasure of a contact deletes the provider recording through the API (section 5.15). Lead merge: absorbs SEC-029 (owner-only opt-in with recorded acknowledgement, caller objection flag contacts.recording_objection, consent record with version and timestamp, storage controls).

**UI behaviour.** Owner setting to opt in, with the disclosure text shown.

**Existing files.** —  
**New files.** —  
**Endpoints.** `GET /api/v1/w/{ws}/interactions/{id}/recording`  
**Database.** interactions.recording_ref, interactions.recording_expires; contacts.recording_objection (BE columns).  
**Security.** Playback goes through RBAC check and writes an audit row. No provider URLs reach the browser. Legal review required [VERIFY, legal].

**Tests.**
- Recording is off by default
- Objection sets recording_objection and no recording is stored
- Playback without RBAC returns 403 and writes no audio

**Acceptance criteria.**
- [ ] Recording is off unless the owner opts in, and playback is audited and proxied (section 5.15)

**Definition of done.** Policy behaviour and playback proxy are tested.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### WF-036 · Owner-triggered quote follow-up message

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | B | 5 | S | `VOX-027` | — |

**Objective.** Let the owner send a quote follow-up SMS from the lead drawer.

**Implementation.** Blueprint P1 item relance devis SMS from the Lead drawer. Owner-triggered only; no automated marketing. Uses the same contact and sms_ok rules as reminders.

**UI behaviour.** Relancer le devis button in lead drawer when stage is quote_sent.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Requires sms_ok on the contact; message content is reviewed before send.

**Tests.**
- Button hidden unless stage is quote_sent
- Send refused without sms_ok

**Acceptance criteria.**
- [ ] Owner can send one quote follow-up message per lead per day
- [ ] Message is logged on the timeline

**Definition of done.** Button and send path merged with VOX provider.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### WF-037 · Real-channel reminders, delivery failures, French holidays

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | B | 5 | M | `WF-023`, `VOX-027` | — |

**Objective.** Connect reminders to real SMS and email, handle delivery failures, and add French public holidays as default closures.

**Implementation.** Reminder delivery through VOX. Delivery failure within 24 h of appointment creates follow_up task Rappel non délivré, appeler le client. French public holidays added as default closures (section 5.9). Open decision: section 5.5 also refers to this task for signal re-weighting; see notes.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Quiet hours enforced at send time, as in WF-023.

**Tests.**
- Delivery failure within 24 h creates follow_up task
- French holidays appear as closed dates by default for the year
- No send inside quiet hours

**Acceptance criteria.**
- [ ] Delivery failure within 24 h creates the follow_up task
- [ ] French public holidays are default closures
- [ ] No reminder sent in quiet hours

**Definition of done.** Real channel reminders and holidays merged in B.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### BE-038 · Contact merge

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P2 | B | 5 | M | `BE-012` | — |

**Objective.** Let staff resolve duplicate contacts safely.

**Implementation.** POST /contacts/{id}/merge {into_contact_id}: single write tx moves identifiers (dedupe), interactions, leads, appointments, tasks, notes, notifications_sent recipient link; if both have an open lead for the same service return 409 so UI asks which to keep; sets contact.merged event, redirects old id (merged_into on a tombstone row removed after 30 days via job), audit with counts. Triggered from contact.merge_suggested tasks.

**Existing files.** —  
**New files.** `lunex/contacts/merge.py`, `tests/test_contact_merge.py`  
**Endpoints.** `POST /api/v1/w/{ws}/contacts/{id}/merge`  
**Database.** contacts.merged_into (nullable).  
**Security.** contact.edit owner/admin; both ids must be in workspace; audited.

**Tests.**
- All child rows moved
- Open-lead conflict 409
- Idempotent second call
- Tenant isolation

**Acceptance criteria.**
- [ ] Merge of two sample contacts leaves one contact with all history

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


<a id="phase-6"></a>

## Phase 6 — Platform operations

### BE-032 · Backup tool evolution and scheduled snapshots (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A1 | 6 | S | `BE-025`, `BE-006` | `SEC-038` |

**Objective.** Keep the verified backup tool correct under WAL and the new schema, and run it on a schedule.

**Implementation.** Move to lunex/ops/backup.py (python -m lunex.ops.backup snapshot|restore|verify). Snapshot via sqlite3 online backup API (works in WAL), then integrity_check and migration-version record in a sidecar JSON; restore to a NEW file, verify, revoke all sessions (table sessions, by deleting rows) and operator_sessions. Scheduled job backup.snapshot every 15 min keeping last 96 plus daily 35 days; hook used by BE-001 pre-migration snapshot. Offsite encrypted copy and restore drill are SEC-owned; BE exposes snapshot file list and size to /ops/health. Lead merge: absorbs SEC-020 (nightly local snapshot and one-command restore drill script). SEC-038 builds offsite encrypted backups on top. [A1 SLICE] Scheduled snapshot script and restore note. [Deferred] Offsite and encryption.

**Existing files.** `api/lunex_backup.py`, `tests/test_lunex_backup.py`  
**New files.** `lunex/ops/backup.py`, `lunex/worker/handlers/backup.py`, `tests/test_backup_v2.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Snapshots 0600, never inside web root; restore never overwrites live file; sessions revoked on restore (preserved).

**Tests.**
- Existing two backup tests ported
- Snapshot during concurrent writes is consistent
- Restore then migrate up works
- Retention of old snapshots

**Acceptance criteria.**
- [ ] Restore of a snapshot passes migrate check
- [ ] For A1 the criterion is limited to: Scheduled snapshot script and restore note.

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-033 · Operator backend: operators, ops auth, tenants, failed jobs

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | A2 | 6 | M | `BE-025`, `BE-026` | `PRD-010` |

**Objective.** Platform admin API for the /ops console.

**Implementation.** operators and operator_sessions (separate cookie lunex_ops, separate table, never a membership); CLI python -m lunex.ops.operator create (no web signup). Endpoints per draft-16 section 14: tenants list/detail (counts and health only, no content), suspend/resume with reason (status change + audit actor operator, tenant API returns 423), failed jobs list/retry/cancel, platform audit, health (queue age, heartbeat, last backup, migration). TOTP and IP allow-list enforced by SEC-026..028 on top.

**Existing files.** —  
**New files.** `lunex/migrations/0021_operators.py`, `lunex/ops/operators.py`, `lunex/ops/routes.py`, `tests/test_ops_api.py`  
**Endpoints.** `POST /api/v1/ops/auth/login`, `GET /api/v1/ops/tenants`, `GET /api/v1/ops/tenants/{id}`, `POST /api/v1/ops/tenants/{id}/suspend`, `POST /api/v1/ops/tenants/{id}/resume`, `GET /api/v1/ops/jobs`, `POST /api/v1/ops/jobs/{id}/retry`, `GET /api/v1/ops/audit`, `GET /api/v1/ops/health`  
**Database.** operators, operator_sessions, support_access_grants DDL.  
**Security.** Operator sessions cannot call tenant routes and tenant sessions cannot call /ops; every operator action audited; no tenant content returned without a grant (BE-039).

**Tests.**
- Tenant cookie rejected on /ops and vice versa
- Suspend blocks tenant API with 423
- Retry failed job audited
- Tenant list contains no names of customers

**Acceptance criteria.**
- [ ] Operator can find a failed job and retry it in a test

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### INT-005 · Delivery worker with signing, retry and circuit breaker

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | L | `INT-003`, `INT-004`, `SEC-018` | `INT-006`, `INT-007`, `INT-008`, `INT-011`, `INT-027`, `QA-008`, `INT-025`, `INT-026` |

**Objective.** Deliver signed payloads with SSRF-safe client, backoff, dead letter, auto-disable.

**Implementation.** Schedule 10s,1m,5m,30m,2h,6h,12h with jitter; 2xx ok; 410 disables endpoint; 429 honours Retry-After; per-endpoint concurrency 2; 20 consecutive failures or 5 days disables; stable webhook-id; response snippet scrubbed; attempts recorded outside write tx. Lead merge: absorbs SEC-024. Delivery worker owns outbound webhook signing (HMAC, timestamp, secret rotation overlap) as well as retry and circuit breaker; Milestone A.

**Existing files.** —  
**New files.** `lunex/integrations/webhooks/worker.py`, `lunex/integrations/webhooks/backoff.py`  
**Endpoints.** —  
**Database.** —  
**Security.** https only in B; localhost only when LUNEX_ENV=local; no secrets in logs.

**Tests.**
- fake clock walks full schedule
- kill worker mid-send then restart yields no loss, same webhook-id
- private IP target refused
- slow endpoint cannot block others

**Acceptance criteria.**
- [ ] signature verifies with Standard Webhooks reference code
- [ ] dead letter reached after schedule

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-006 · Endpoint management API, rotation and test send

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | M | `INT-005` | `INT-009` |

**Objective.** CRUD for webhook endpoints, secret reveal-once and rotation, ping test.

**Implementation.** Owner/admin only. Secret whsec_ shown once; rotation keeps previous secret 24h with both signatures; test send uses fictional ping and returns exact body, headers (signature masked) and response; every change audit-logged.

**Existing files.** —  
**New files.** `lunex/integrations/webhooks/api.py`  
**Endpoints.** `GET /api/v1/w/{ws}/integrations/webhooks`, `POST /api/v1/w/{ws}/integrations/webhooks`, `PATCH /api/v1/w/{ws}/integrations/webhooks/{id}`, `DELETE /api/v1/w/{ws}/integrations/webhooks/{id}`, `POST /api/v1/w/{ws}/integrations/webhooks/{id}/rotate-secret`, `POST /api/v1/w/{ws}/integrations/webhooks/{id}/test`  
**Database.** —  
**Security.** Role gate owner/admin; secret never returned after creation; URL validated by SSRF guard at save and at send.

**Tests.**
- staff gets 403
- secret absent from GET
- rotation accepts both signatures for 24h

**Acceptance criteria.**
- [ ] all endpoints enforce workspace scope
- [ ] audit rows written

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-007 · Delivery log API, replay and retention

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | M | `INT-005` | `INT-010` |

**Objective.** List deliveries with attempts, replay single or range, purge by retention.

**Implementation.** Cursor pagination, filter by endpoint/event/status; replay single (same id, lunex-replay header, option new id) and range (max 500); replay re-hydrates; retention job deletes after 30 days.

**Existing files.** —  
**New files.** `lunex/integrations/webhooks/log.py`  
**Endpoints.** `GET /api/v1/w/{ws}/integrations/webhooks/{id}/deliveries`, `POST /api/v1/w/{ws}/integrations/deliveries/{did}/replay`, `POST /api/v1/w/{ws}/integrations/webhooks/{id}/replay`  
**Database.** —  
**Security.** Bodies stored masked; owner/admin only.

**Tests.**
- replay after erasure leaks nothing
- range cap enforced
- cross-tenant id returns 404

**Acceptance criteria.**
- [ ] replay of failed delivery succeeds once endpoint fixed

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-008 · Local webhook sink and dev docs

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | S | `INT-005` | `QA-008`, `INT-028` |

**Objective.** Provide a local receiver that verifies signatures and simulates failures; document local testing without n8n.

**Implementation.** Prints events, verifies Standard Webhooks signature, query flags to return 500/timeout/410/429; verification snippets in Python, Node and an n8n Code node; no read of ~/.n8n.

**Existing files.** —  
**New files.** `scripts/dev/webhook_sink.py`, `docs/integrations/local-testing.md`, `docs/integrations/verify-signature.md`  
**Endpoints.** —  
**Database.** —  
**Security.** Sink binds 127.0.0.1 only.

**Tests.**
- sink verifies a signed delivery
- failure flags trigger retry path

**Acceptance criteria.**
- [ ] developer can see a live event within 5 minutes of reading the doc

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-009 · Settings -> Integrations shell and cards

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | M | `INT-006`, `FE-029` | `INT-010`, `INT-015`, `INT-022` |

**Objective.** Add the Integrations page with cards for webhooks, API keys and (when present) calendar and Slack.

**Implementation.** Card grid per UX 6.10; unbuilt connectors are not rendered; owner/admin only; FR default and EN; empty state copy per UX.

**UI behaviour.** Card grid, ConnectionBadge, EmptyState, FR/EN.

**Existing files.** `web/src/components/LunexWorkspace.jsx`  
**New files.** `web/src/pages/settings/Integrations.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Route guard owner/admin.

**Tests.**
- staff cannot see nav entry
- empty state shows approved copy

**Acceptance criteria.**
- [ ] page absent from nav until INT-006 ships
- [ ] no fake buttons

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-010 · Webhook endpoint drawer UI

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | L | `INT-009`, `INT-007` | — |

**Objective.** Build the drawer: URL, event checklist, data level, secret, test, delivery log, replay.

**Implementation.** Event groups, plain warning on standard level, reveal-once secret with CopyButton, Tester l'envoi shows body/response, log table with text statuses, Renvoyer and range replay, pause/delete.

**UI behaviour.** Drawer (sheet on mobile), a11y table

**Existing files.** —  
**New files.** `web/src/pages/settings/WebhookDrawer.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Secret masked after save.

**Tests.**
- E2E: create endpoint, test, see delivery, replay
- keyboard and screen-reader pass on log table

**Acceptance criteria.**
- [ ] flows work against local sink

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-011 · Integration failure surfacing

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | S | `INT-005`, `BE-027` | — |

**Objective.** Raise Home row, card banner and owner notification when an endpoint is failing or disabled.

**Implementation.** Internal event integration.failing on threshold and on disable; dedupe key integration.failing:endpoint:day; Home needs-action row owner/admin.

**UI behaviour.** Banner danger on card; Home row 'Webhook X: n echecs'.

**Existing files.** —  
**New files.** `lunex/integrations/webhooks/alerts.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Notification omits URL query strings.

**Tests.**
- one notification per day per endpoint
- row disappears after recovery

**Acceptance criteria.**
- [ ] owner is told within 1 minute of disable

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-012 · API keys backend

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | M | `INT-002`, `SEC-005` | `INT-013`, `INT-015`, `INT-014` |

**Objective.** Create, list, revoke scoped API keys with digest storage and rate limits.

**Implementation.** lnx_live_ prefix + random; SHA-256 digest; scopes; expiry; optional IP allowlist; last_used; auth dependency resolving workspace; audit entries actor api_key:prefix.

**Existing files.** —  
**New files.** `lunex/integrations/apikeys.py`  
**Endpoints.** `GET/POST /api/v1/w/{ws}/integrations/api-keys`, `DELETE /api/v1/w/{ws}/integrations/api-keys/{id}`  
**Database.** —  
**Security.** Shown once; digest only; constant-time compare; revoked keys fail immediately.

**Tests.**
- revoked key 401
- scope violation 403
- key cannot touch other workspace

**Acceptance criteria.**
- [ ] no plaintext key in DB or logs

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-013 · Inbound actions: leads, notes, tasks

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | M | `INT-012`, `BE-018` | `INT-027`, `INT-028` |

**Objective.** Expose idempotent external endpoints for lead upsert, stage change, notes, tasks.

**Implementation.** Thin adapters over BE services so WF rules and events still fire; Idempotency-Key required; contact dedupe; source=api.

**Existing files.** —  
**New files.** `lunex/integrations/ext/routes.py`  
**Endpoints.** `POST /api/v1/ext/leads`, `PATCH /api/v1/ext/leads/{id}`, `POST /api/v1/ext/leads/{id}/notes`, `POST /api/v1/ext/tasks`  
**Database.** —  
**Security.** Workspace from key only; payload validation; rate limit per key.

**Tests.**
- replay with same Idempotency-Key returns same result
- stage change triggers outbound lead.updated

**Acceptance criteria.**
- [ ] external lead appears in Inbox/Leads with source API

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-015 · API keys UI

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | S | `INT-012`, `INT-009` | — |

**Objective.** Settings page to create, copy once, list and revoke API keys.

**Implementation.** Scope checkboxes with plain labels, expiry, prefix and last-used, revoke confirm.

**UI behaviour.** Reveal-once modal.

**Existing files.** —  
**New files.** `web/src/pages/settings/ApiKeys.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** No key in browser storage or URL.

**Tests.**
- key not retrievable after closing
- revoke reflects instantly

**Acceptance criteria.**
- [ ] E2E create, call API, revoke, 401

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-016 · ICS subscription feed

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | M | `BE-021` | — |

**Objective.** Read-only signed ICS feed per staff or workspace for any calendar app.

**Implementation.** Token digest in ics_feed_tokens, rotate/revoke, VEVENT with UID=appointment id, SEQUENCE, cancel as STATUS:CANCELLED; titles minimal (service + first name configurable).

**UI behaviour.** Link with copy and rotate on staff profile and Settings.

**Existing files.** `web/src/components/LunexCalendarDownload.jsx`  
**New files.** `lunex/integrations/ics_feed.py`  
**Endpoints.** `GET /ics/{token}.ics`  
**Database.** ics_feed_tokens  
**Security.** Long random token, digest stored, rate limited, no PII beyond configured title.

**Tests.**
- feed validates in an ICS parser
- rotated token stops working

**Acceptance criteria.**
- [ ] subscribed calendar shows a booked appointment

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-027 · Integration test suite

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | A2 | 6 | M | `INT-005`, `INT-013` | — |

**Objective.** Contract, chaos, isolation and signature tests for the whole delivery path.

**Implementation.** Reference-implementation signature check, kill-mid-delivery, reorder shuffling, SSRF cases, cross-tenant matrix, idempotency, erasure.

**Existing files.** —  
**New files.** `tests/test_int_delivery.py`, `tests/test_int_isolation.py`, `tests/test_int_ext_api.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Includes negative security tests.

**Tests.**
- suite runs in CI under 60 s

**Acceptance criteria.**
- [ ] all acceptance criteria 2-6 and 8 of doc 21 have a test

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### PRD-010 · Operator console scope cut: minimal /ops page inventory and capability list

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P1 | A2 | 6 | S | `PRD-001`, `BE-033` | — |

**Objective.** Define the smallest operator console that Milestone A needs to show a multi-tenant platform.

**Implementation.** Milestone A pages: /ops/login, /ops/tenants, /ops/tenants/:id, /ops/audit. Capabilities: tenants list, suspend and resume, operator audit (matrix rows 27 and 28 apply; row 28 support access is Milestone B). Operators are a separate table from users, never a tenant membership. Separate cookie name and table; /ops refuses tenant sessions; a tenant session cannot open /ops and an operator account cannot sign in to /w. In A the console sits on the same origin; separate origin, IP allow-list and TOTP arrive in B. Milestone B pages (not in A): /ops/interactions with failed filter, /ops/health, /ops/support-access, /ops/usage. Operator may change phone routing without a content grant in B, logged and owner notified.

**UI behaviour.** Operator console is a separate section with its own navigation: Tenants, Audit. Failed interactions, Health and Support access are not shown in A.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** operators table, separate from users and memberships.  
**Security.** Separate cookie and table. Operator sessions never open /w/*. Tenant sessions never open /ops/*. TOTP is mandatory in B before any real tenant data; not in A. Suspend and resume are logged in the operator audit.

**Tests.**
- Tenant session requesting /ops is refused
- Operator session requesting /w/* is refused
- Suspend and resume write an operator audit entry

**Acceptance criteria.**
- [ ] An operator account cannot sign in to /w/*
- [ ] A tenant session cannot open /ops/*
- [ ] The Milestone A console shows only tenants, tenant detail, suspend or resume and audit

**Definition of done.** Page inventory and capability list agreed; tests for cross-session refusal pass.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### QA-008 · Webhook retry and idempotency suites (inbound and outbound)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 6 | L | `INT-005`, `INT-008`, `QA-002` | `QA-030` |

**Objective.** Guarantee at-least-once delivery out and exactly-once effect in.

**Implementation.** Outbound: fake receiver (INT-008 sink) scripted to return 200, 500, timeout, 410, slow; assert backoff schedule on frozen clock, Standard Webhooks signature verifies with the reference algorithm, same event id and delivery id across retries, dead-letter after schedule, circuit breaker open and half-open, secret rotation overlap, replay from the log, per-workspace isolation (workspace A failures do not delay B). Inbound (voice and any provider): replay the same signed event 3 times gives one interaction/appointment/task; stale timestamp rejected; wrong signature 401; out-of-order call_ended before call_started; duplicate tool call with the same invocation id (tool_invocations, L6); tool gateway 2.5 s fallback creates exactly one callback task. Reuse, do not duplicate, INT-027 cases; this task owns the shared fake receiver and the cross-cutting idempotency invariants. Lead ordering fix: inbound-provider signature suites (SEC-023, VOX-005/006) are exercised in QA-030 (Milestone B); this task covers outbound webhook retry/idempotency and the generic inbound idempotency helper.

**Existing files.** —  
**New files.** `tests/lunex/webhooks/test_inbound.py`, `tests/lunex/webhooks/test_outbound.py`, `tests/support/fake_receiver.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Delivery attempts counted equal schedule length
- Crash-restart of the worker mid-delivery does not double-send beyond at-least-once with the same delivery id

**Acceptance criteria.**
- [ ] Each retry reuses the event id
- [ ] Replaying an inbound event 3 times creates one effect
- [ ] Dead-letter reached exactly after the configured schedule

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-015 · E2E journeys 3: analytics review, invite, failure, usage limit, erasure ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 6 | L | `QA-014`, `BE-030`, `BE-009`, `SEC-014`, `BE-034`, `AI-023` | `QA-027` |

**Objective.** Automate journeys 12.9 to 12.13.

**Implementation.** J9 number on analytics equals count of seeded booked interactions; J10 invite email (Mailpit) to join as staff, staff cannot reach billing/team routes; J11 stop the LLM stub mid-run: degraded banner and callback task, owner alert; J12 usage meter at 80 and 100 percent behaviour as defined by PRD; J13 contact deletion, kept-data explanation, export beforehand, rows gone via API and DB assertion.

**Existing files.** —  
**New files.** `e2e/journeys/j09-analytics.spec.ts`, `e2e/journeys/j10-invite.spec.ts`, `e2e/journeys/j11-failure.spec.ts`, `e2e/journeys/j12-usage-limit.spec.ts`, `e2e/journeys/j13-erasure.spec.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- J10 staff sees no restricted nav items and direct URL gives forbidden page
- J13 erased contact absent from search, timeline, exports, and webhooks payload hydrator

**Acceptance criteria.**
- [ ] Scenarios J9-J13 pass
- [ ] J13 asserts 100 percent of seeded linked rows removed

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-017 · Responsive viewport matrix and visual regression

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 6 | L | `QA-011`, `UX-027`, `UX-016`, `FE-025` | — |

**Objective.** Prove every surface works at 360, 390, 768, 1024, 1440 px in both themes and languages.

**Implementation.** For every route in the PRD-002 route manifest: no horizontal scroll, primary action reachable, touch targets at least 44x44 CSS px on mobile, MobileTabBar replaces Sidebar below the breakpoint, tables degrade to cards, drawers become sheets, text at 130 percent zoom without clipping, FR strings (longer) fit. Screenshot baselines for /__ui gallery and 8 key pages, light and dark, threshold 0.2 percent pixel diff, updated only via labelled PR. Run mobile project on every PR for 6 key routes, full matrix nightly.

**Existing files.** —  
**New files.** `e2e/responsive/*.spec.ts`, `e2e/visual/*.spec.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Overflow detector helper run on every route
- FR string-length stress mode (pseudo-locale +35 percent)

**Acceptance criteria.**
- [ ] Zero horizontal overflow on all manifest routes at 360 px
- [ ] Visual diffs over threshold fail CI

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-018 · Accessibility suite: axe, keyboard journeys, reduced motion, screen-reader names

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 6 | L | `QA-011`, `UX-028`, `UX-030`, `FE-001` | `QA-027` |

**Objective.** WCAG 2.2 AA conformance checks for every page and primary flow.

**Implementation.** @axe-core/playwright (decision D-QA-1) scans every route in light and dark, FR and EN, with open dialog/drawer/menu states. Keyboard-only scripts: login, inbox triage, book appointment in calendar, publish receptionist, accept invitation. Assertions: visible focus, no keyboard trap, skip link, landmark structure, form errors announced via live region, prefers-reduced-motion disables non-essential animation, contrast via UX-030, public chat widget and manage-booking page also scanned. Zero serious or critical violations; minor violations recorded in an allowlist file with owner and expiry date.

**Existing files.** —  
**New files.** `e2e/a11y/axe.spec.ts`, `e2e/a11y/keyboard.spec.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Scan matrix generated from route manifest
- Allowlist entries expire and fail CI after expiry

**Acceptance criteria.**
- [ ] 0 critical or serious axe violations on all routes
- [ ] Every journey J1-J14 is completable by keyboard only for the steps listed

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-019 · Performance budgets and benchmark harness

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 6 | L | `BE-030`, `BE-016`, `BE-020`, `QA-003`, `FE-011` | `QA-027`, `QA-029` |

**Objective.** Enforce measurable budgets for API latency, bundle size and web vitals.

**Implementation.** Seed one workspace with 10,000 interactions, 3,000 contacts, 1,500 appointments over SQLite WAL. Budgets (section 14 of the strategy): Inbox list p95 400 ms, Home aggregate p95 500 ms, availability p95 250 ms, booking write p95 300 ms, global search p95 300 ms. Bundle: initial JS at most 200 KB gzip for the app shell, landing at most 150 KB gzip, each lazy route at most 100 KB gzip, checked in CI from the Vite build stats. Lighthouse CI on landing and public booking page, mobile throttled: LCP 2.5 s, CLS 0.1, TBT 200 ms. Results stored as artefacts and compared with the previous main run (regression over 20 percent fails nightly, warns on PR).

**Existing files.** —  
**New files.** `tests/perf/seed_big.py`, `tests/perf/test_api_budgets.py`, `e2e/perf/lighthouse.config.js`, `web/size-budget.json`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Benchmarks run 50 iterations after warm-up
- Budget file is the single source of numbers

**Acceptance criteria.**
- [ ] All listed budgets pass on the reference CI runner
- [ ] A deliberately added 300 KB dependency fails the size check

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-025 · Privacy and logging verification: PII-in-logs scan and erasure completeness

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 6 | M | `SEC-012`, `SEC-014`, `SEC-013`, `QA-003` | — |

**Objective.** Generic checks that new tables and logs cannot silently break privacy promises.

**Implementation.** Run all E2E-ish API scenarios with log capture; assert no phone, email, name from the world fixture, session token, API key or webhook secret appears in logs, error bodies, traces or the outbound payloads of level minimal. Schema introspection: every table with contact_id or workspace_id must appear in the erasure cascade registry or in an explicit retained-with-reason list (SEC-013/014); erase a fully populated contact and assert zero remaining references including FTS indexes and search tables, and that contact.erased is emitted once.

**Existing files.** —  
**New files.** `tests/lunex/privacy/test_pii_logs.py`, `tests/lunex/privacy/test_erasure_complete.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Add a new table with contact_id in a scratch branch: test fails
- Seeded canary strings found nowhere after erasure

**Acceptance criteria.**
- [ ] No canary PII in captured logs
- [ ] Erasure registry covers 100 percent of contact-linked tables

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### UX-026 · Ops chrome

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A2 | 6 | S | `UX-016` | — |

**Objective.** Implement 15 section 12 operator surface chrome.

**Implementation.** Permanent top bar in char-950 in both themes, shield icon + 'Lunex Ops', environment tag (local/staging/prod, prod in danger tint with text), operator menu slot; SupportAccessBanner warning with tenant, scope, expiry countdown and 'Terminer' action; 'Contenu masque' placeholder component for tenant content without a grant.

**Existing files.** —  
**New files.** `web/src/ui/composites/OpsTopBar.jsx`, `web/src/ui/composites/EnvTag.jsx`, `web/src/ui/composites/SupportAccessBanner.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Presentational only; access decisions are server-side (SEC/BE).

**Tests.**
- Unit: env tag variants
- axe

**Acceptance criteria.**
- [ ] Operator chrome cannot be confused with a tenant workspace
- [ ] Banner shows expiry time and end action
- [ ] Prod tag has text not colour only

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### UX-030 · Contrast test and token lint rule

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| UX/UI & design system | P1 | A2 | 6 | M | `UX-001` | `QA-018` |

**Objective.** Automate the 15 section 10 and 14 gates.

**Implementation.** Script computes WCAG 2.x contrast for every declared pair (text 4.5:1, non-text 3:1) in both themes, including the forbidden ink-3-on-surface-3 case, and fails CI on regression; lint script (ESLint rule or simple stylelint/regex) rejects raw hex, arbitrary Tailwind colour values and radius above 12 in web/src outside tokens.css and landing.css; add eslint-plugin-jsx-a11y config. Wire to npm scripts (test:contrast, lint:tokens) for QA's CI.

**Existing files.** —  
**New files.** `web/scripts/contrast-check.mjs`, `web/scripts/lint-tokens.mjs`, `web/src/ui/__tests__/contrast.test.js`  
**Endpoints.** —  
**Database.** —  
**Security.** Client-side only; no secrets, no dangerouslySetInnerHTML, no third-party network calls at runtime.

**Tests.**
- Self-test with a failing fixture

**Acceptance criteria.**
- [ ] CI fails on a pair below threshold
- [ ] Lint rejects #fff in a component
- [ ] Existing code passes or has a tracked allowlist

**Definition of done.** Component matches 15-DESIGN-SYSTEM.md section noted, uses only semantic tokens, appears in the gallery (UX-027) in all states, passes axe with no serious violation, keyboard-operable, FR and EN strings externalised.
Source: [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md)


### BE-034 · Usage events ledger

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P2 | A2 | 6 | S | `BE-025` | `QA-015`, `BE-204`, `SEC-040` |

**Objective.** Record metered consumption for LLM calls now and voice/SMS later.

**Implementation.** usage.record(tx,kind,quantity,provider,unit,cost_micros,interaction_id,occurred) into usage_events (table from 0020) with idempotency on (workspace,kind,interaction) for call kinds; daily usage.rollup job for the ops console. AI calls record llm_call with tokens in quantity and cost 0 for Ollama. Billing periods and subscriptions are out of scope (B, owner PRD). Lead merge: absorbs SEC-019 (LLM usage ledger, zero cost shown honestly for local Ollama, usage_daily). This task is the single owner of usage_events/usage_daily.

**Existing files.** —  
**New files.** `lunex/usage/service.py`, `tests/test_usage.py`  
**Endpoints.** —  
**Database.** usage_events.  
**Security.** Contains no content, only counts and costs.

**Tests.**
- Duplicate call usage ignored
- Rollup sums per workspace per day

**Acceptance criteria.**
- [ ] SEC-019 can consume the service

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### SEC-026 · Operator authentication (separate origin, TOTP mandatory, IP allow-list)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 6 | M | `SEC-025` | `SEC-027` |

**Objective.** Platform operators sign in through a separate, locked-down console that is never a tenant membership.

**Implementation.** Operator is a separate account type in a separate table, origin and cookie; never a tenant membership. Operator console on its own origin. TOTP mandatory for operators. IP allow-list. Operator module (path not given in the document) holds the only raw tenant SQL besides migrations and the worker (SEC-003).

**UI behaviour.** Operator console login on its own origin with MFA step.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** operators table, separate from users and memberships.  
**Security.** Operator cookie never sent to tenant origin. MFA mandatory for all operator accounts.

**Tests.**
- Operator cookie rejected on tenant origin
- Operator account without TOTP cannot sign in
- Request from IP outside allow-list rejected

**Acceptance criteria.**
- [ ] MFA is enforced for 100% of operator accounts (workstream B acceptance)
- [ ] Operator accounts are never tenant memberships

**Definition of done.** Operator auth and origin isolation merged and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-034 · Container images (non-root, read-only)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 6 | S | `SEC-001` | `SEC-035`, `SEC-037` |

**Objective.** Production images run as non-root with a read-only root filesystem.

**Implementation.** Containers run as non-root with read-only root filesystems, no-new-privileges and dropped capabilities (section 5.14). Images are built in CI and pushed to GHCR. Services: api, worker.

**Existing files.** —  
**New files.** `deploy/Dockerfile`  
**Endpoints.** —  
**Database.** —  
**Security.** Writable paths limited to the data directory and tmp.

**Tests.**
- Container user is not root
- Root filesystem is read-only in the test run

**Acceptance criteria.**
- [ ] Container runs as a non-root user with a read-only root filesystem

**Definition of done.** Dockerfile merged; image builds in CI.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-035 · Compose and Caddy config (TLS, HSTS, forwarded IP, body cap, SSE)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 6 | M | `SEC-034` | `SEC-036`, `SEC-042`, `QA-029` |

**Objective.** Production traffic reaches the API only through Caddy with TLS, HSTS, a body cap and correct client IP forwarding.

**Implementation.** Compose services: caddy, api, worker, and a one-shot migration container that runs before api after an automatic pre-migration snapshot. Caddy: automatic ACME TLS, HSTS max-age=31536000; includeSubDomains, request body max size (F12), forwarded headers for the trusted proxy (SEC-005), SSE unbuffered for chat streams. uvicorn runs with proxy headers enabled and forwarded-allow-ips set to the Caddy address only (README:27). Worker runs python -m api.worker.

**Existing files.** `README.md`  
**New files.** `deploy/compose.yaml`, `deploy/Caddyfile`  
**Endpoints.** —  
**Database.** —  
**Security.** Only ports 80 and 443 published by Caddy; api and worker not exposed directly.

**Tests.**
- caddy validate passes on the Caddyfile
- Body over cap rejected at the proxy
- Forwarded IP trusted only from Caddy address

**Acceptance criteria.**
- [ ] HSTS header present through Caddy
- [ ] API unreachable except through Caddy

**Definition of done.** Compose and Caddy config merged; staging-style smoke test passes.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-036 · VM provisioning and hardening runbook and script

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 6 | M | `SEC-035` | `SEC-038` |

**Objective.** A new French VM can be provisioned to the hardened baseline from a written runbook and script.

**Implementation.** Provider: OVHcloud VPS or Scaleway (Paris), not Hetzner (2026 price changes). SSH keys only, no root login; ufw allows 22 (restricted to developer IP where possible), 80 and 443; unattended-upgrades; fail2ban on sshd; Docker daemon not exposed; /var/lib/lunex mode 0700. Section 5.14.

**Existing files.** —  
**New files.** `deploy/provision.md`, `deploy/ (provisioning script; name not given in the document)`  
**Endpoints.** —  
**Database.** —  
**Security.** Host hardening baseline as listed.

**Tests.**
- sshd config shows no password login and no root login
- ufw rules allow only 22, 80, 443
- Docker socket not listening on TCP

**Acceptance criteria.**
- [ ] Provisioning from the runbook reproduces the hardened baseline on a fresh VM

**Definition of done.** Runbook and script tested on a fresh VM.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-037 · CI/CD with security gates and dependency locking

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 6 | M | `SEC-034`, `QA-020` | `SEC-042` |

**Objective.** Every change is checked by tests and security scanners before it can be deployed.

**Implementation.** Lock file for Python dependencies (F20; requirements.txt is unpinned). CI runs pip-audit, npm audit and gitleaks, and the test suite. Images built in CI and pushed to GHCR. Deploy over SSH: docker compose pull and up -d. Migrations run as a one-shot container after an automatic snapshot. Rollback is the previous image tag plus snapshot restore if the schema changed. Lead narrowing: security gates and deploy workflow layered on QA-020 (PR pipeline owns stages, caching and sharding).

**Existing files.** `requirements.txt`, `web/package.json`  
**New files.** `.github/workflows/ci.yml`, `.github/workflows/deploy.yml`, `requirements.lock`, `pre-commit config`  
**Endpoints.** —  
**Database.** —  
**Security.** Scanners fail the build on findings; the severity threshold is an open decision.

**Tests.**
- Pipeline fails when a known vulnerable pinned dependency is added (test fixture)
- gitleaks job fails on a seeded fake secret

**Acceptance criteria.**
- [ ] CI runs pip-audit, npm audit and gitleaks on every change
- [ ] Dependencies are locked

**Definition of done.** Workflows merged and green on main.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-038 · Encrypted offsite backups, freshness alert, restore drills

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 6 | M | `BE-032`, `SEC-036` | `SEC-041` |

**Objective.** Database backups are encrypted, offsite and at most 15 minutes old, with a tested restore.

**Implementation.** Snapshot every 15 minutes with the existing lunex_backup, encrypt with age, upload to EU object storage. Retention: 96 copies of 15 minutes (24 hours) and 35 daily copies, enforced by bucket lifecycle. Nightly automated restore-verify job; monthly manual drill recorded in docs/ops/dr-drills.md. Recordings are excluded from DB backups. RPO 15 minutes, RTO 4 hours (target 1 hour). Restore keeps the revocation of sessions, invites and resets (lunex_backup.py:43-47). Replay safety of webhook_receipts is covered by the idempotency keys. Litestream is an option later, not the start.

**Existing files.** `api/lunex_backup.py`  
**New files.** `deploy/backup.sh`, `deploy/restore-drill.md`, `docs/ops/dr-drills.md`  
**Endpoints.** —  
**Database.** —  
**Security.** age private key held offline in the password manager, not on the VM.

**Tests.**
- Backup file is encrypted and not readable without key
- Restore-verify job passes nightly
- Freshness alert fires when backup is older than 30 minutes

**Acceptance criteria.**
- [ ] Backups are 15 minutes old or less (alert verified in drill)
- [ ] Restore drill into a fresh VM completes within 4 hours and is documented

**Definition of done.** Backup pipeline, verification and first drill recorded.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-039 · Sentry EU, uptime checks, and alert rules

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 6 | M | `SEC-012` | `INT-026` |

**Objective.** Errors and downtime are visible to the operator without leaking personal data.

**Implementation.** Sentry EU with send_default_pii=False, a before_send scrubber built on the SEC-012 redaction, frontend source maps uploaded but not served, 10% tracing sample. External uptime checks on /healthz (every 1 minute) and /readyz (every 5 minutes). /readyz public returns only status; detailed checks (including last_backup_at) only from loopback or operator (F18). Alerts: webhook signature failures 5 or more in 10 minutes; job queue age over 2 minutes; extraction failure over 5% per hour; any call.failed; backup older than 30 minutes; disk over 80%; 5xx rate over 2% per 5 minutes; cost anomaly (workspace spend over 3 times its 7-day average); compliance.disclosure_missing.

**Existing files.** `api/lunex_server.py`  
**New files.** —  
**Endpoints.** `GET /healthz`, `GET /readyz`  
**Database.** —  
**Security.** No PII in error events; readiness detail not public.

**Tests.**
- Sentry event has no email or phone (scrubber test)
- /readyz public response contains only status
- Alert rules defined in version control

**Acceptance criteria.**
- [ ] Sentry events contain no PII (sampled check)
- [ ] Public /readyz returns status only

**Definition of done.** Sentry, uptime and alert configuration merged; test alert fired in staging.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### VOX-034 · Telephony kill switch / suspend → forward to business line

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P0 | B | 6 | S | `VOX-023` | — |

**Objective.** Provide a kill-switch function that moves all affected numbers to forward to the business line, and a restore step that needs confirmation.

**Implementation.** Lifecycle: active to suspended on tenant suspension or incident mode, and suspended to active on restore (section 5.7). VOX exposes the function; the ops console screen is owned by SEC or PRD (section 7). Must be in place before any real customer (section 12).

**UI behaviour.** Restore requires explicit confirmation.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** phone_numbers state change to suspended.  
**Security.** Kill switch access restricted to platform operators.

**Tests.**
- Kill switch moves all affected numbers to the business-line fallback

**Acceptance criteria.**
- [ ] Within 60 s all affected numbers forward to the business line, and restoring requires confirmation (section 10, milestone B item 6)

**Definition of done.** Kill switch verified within 60 s on the pilot number.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### BE-013 · Email verification (signup and invite)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | B | 6 | M | `BE-028`, `BE-008` | — |

**Objective.** Verify addresses before commercial use.

**Implementation.** email_verifications rows (digest, expires 24 h, single use), POST /auth/verify/request and /complete, gating: when LUNEX_REQUIRE_VERIFIED_EMAIL=1 unverified users can sign in but capabilities exclude channels.manage, team.invite and billing until verified; invite acceptance via the emailed link counts as verification of that address. Existing users grandfathered by 0011.

**Existing files.** `api/lunex.py`  
**New files.** `lunex/auth/verification.py`, `tests/test_verification.py`  
**Endpoints.** `POST /api/v1/auth/verify/request`, `POST /api/v1/auth/verify/complete`  
**Database.** email_verifications (0019).  
**Security.** Token single-use digest; resend cool-down; no enumeration.

**Tests.**
- Token lifecycle
- Gating by flag
- Invite link verifies

**Acceptance criteria.**
- [ ] Flag on: unverified owner cannot enable phone channel; flag off: no behaviour change

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### BE-204 · Billing: plans, subscription and usage invoicing

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P1 | B | 6 | L | `BE-006`, `BE-034` | — |

**Objective.** Add plan catalogue, subscription state, usage metering hooks, invoicing provider interface and owner-only billing page endpoints; real payment provider stays behind a flag.

**Implementation.** Owner-only billing: plan catalogue, subscription state machine (trial, active, past_due, cancelled), usage metering from the usage events ledger (BE-034), invoice records and a provider interface with a fake provider; payment provider integration is behind a feature flag. Currently missing from the plan.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `G`, `E`, `T`, `/`, `P`, `U`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `b`, `i`, `l`, `l`, `i`, `n`, `g`, `/`, `s`, `u`, `b`, `s`, `c`, `r`, `i`, `p`, `t`, `i`, `o`, `n`, `,`, ` `, `G`, `E`, `T`, ` `, `/`, `w`, `/`, `{`, `w`, `s`, `}`, `/`, `b`, `i`, `l`, `l`, `i`, `n`, `g`, `/`, `i`, `n`, `v`, `o`, `i`, `c`, `e`, `s`, `.`  
**Database.** Migration: plans, subscriptions, invoices tables scoped by workspace_id.  
**Security.** Owner capability only; admin denied (QA-005 matrix); no card data stored.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] O
- [ ] w
- [ ] n
- [ ] e
- [ ] r
- [ ]  
- [ ] c
- [ ] a
- [ ] n
- [ ]  
- [ ] s
- [ ] e
- [ ] e
- [ ]  
- [ ] p
- [ ] l
- [ ] a
- [ ] n
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] u
- [ ] s
- [ ] a
- [ ] g
- [ ] e
- [ ] ;
- [ ]  
- [ ] a
- [ ] d
- [ ] m
- [ ] i
- [ ] n
- [ ]  
- [ ] g
- [ ] e
- [ ] t
- [ ] s
- [ ]  
- [ ] 4
- [ ] 0
- [ ] 3
- [ ] ;
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] t
- [ ] e
- [ ]  
- [ ] m
- [ ] a
- [ ] c
- [ ] h
- [ ] i
- [ ] n
- [ ] e
- [ ]  
- [ ] t
- [ ] r
- [ ] a
- [ ] n
- [ ] s
- [ ] i
- [ ] t
- [ ] i
- [ ] o
- [ ] n
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] n
- [ ] o
- [ ]  
- [ ] r
- [ ] e
- [ ] a
- [ ] l
- [ ]  
- [ ] c
- [ ] h
- [ ] a
- [ ] r
- [ ] g
- [ ] e
- [ ]  
- [ ] w
- [ ] i
- [ ] t
- [ ] h
- [ ] o
- [ ] u
- [ ] t
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] f
- [ ] l
- [ ] a
- [ ] g
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### INT-017 · Credential vault service

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | B | 6 | M | `INT-002`, `SEC-022` | `INT-018` |

**Objective.** Store third-party tokens encrypted with AAD binding to tenant and connection.

**Implementation.** put/get/delete API over SEC field encryption; key_id for rotation; never returns plaintext to API layer; export allowlist excludes table.

**Existing files.** —  
**New files.** `lunex/integrations/vault.py`  
**Endpoints.** —  
**Database.** integration_credentials  
**Security.** AES-256-GCM, AAD workspace|connection.

**Tests.**
- ciphertext copied to another tenant fails to decrypt
- key rotation re-encrypts

**Acceptance criteria.**
- [ ] no plaintext tokens on disk or in logs (grep test)

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-018 · OAuth framework

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | B | 6 | L | `INT-017`, `BE-025` | `INT-020`, `INT-023`, `INT-030` |

**Objective.** Provider-agnostic authorization-code + PKCE flow with signed state, refresh job, revocation.

**Implementation.** State bound to session/workspace/membership, 10 min expiry; fixed redirect; refresh before expiry via job; revoke at provider on disconnect or member disable.

**Existing files.** —  
**New files.** `lunex/integrations/oauth.py`  
**Endpoints.** `POST /api/v1/w/{ws}/integrations/{provider}/connect`, `GET /api/v1/integrations/{provider}/callback`, `POST /api/v1/w/{ws}/integrations/{provider}/disconnect`  
**Database.** —  
**Security.** State CSRF test, open-redirect test, role check on callback.

**Tests.**
- tampered state rejected
- expired state rejected
- disabling member revokes tokens

**Acceptance criteria.**
- [ ] connect/refresh/disconnect cycle against provider sandbox

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-019 · Busy-block store and engine hook

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | B | 6 | M | `INT-002`, `BE-019` | `INT-020` |

**Objective.** Define external_busy_blocks contract and the engine's extra_busy read.

**Implementation.** Upsert/delete blocks by provider event id and etag; engine reads blocks inside BEGIN IMMEDIATE; no titles stored.

**Existing files.** `api/lunex.py`  
**New files.** `lunex/integrations/calendar/busy.py`  
**Endpoints.** —  
**Database.** external_busy_blocks  
**Security.** Local table read only inside the write transaction.

**Tests.**
- concurrent bookings plus busy import never double book
- slot with busy block unavailable

**Acceptance criteria.**
- [ ] engine tests pass with and without blocks

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-020 · Google Calendar busy import

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | B | 6 | L | `INT-018`, `INT-019` | `INT-021`, `INT-022`, `INT-024` |

**Objective.** Connect Google, pick calendars, import busy via syncToken and watch channels.

**Implementation.** Scopes minimal; poll every 5 min fallback; watch channel renew job at 50% lifetime; 410 syncToken reset; backoff on rate limit; echo suppression by extendedProperties.

**Existing files.** —  
**New files.** `lunex/integrations/calendar/google.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Tokens via vault; only chosen calendars.

**Tests.**
- fake Google server tests incremental sync
- channel renewal job unit test

**Acceptance criteria.**
- [ ] external event blocks slot within 5 min (polling) in sandbox account

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-021 · Calendar export and conflict tasks

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | B | 6 | L | `INT-020`, `BE-023` | — |

**Objective.** Write Lunex appointments to the connected calendar and raise conflict tasks.

**Implementation.** Consumer on appointment.booked/rescheduled/cancelled; create/update/delete with lunex_appointment_id; failures retried, never roll back booking; conflict detected on sync creates Task 'Conflit d'agenda', never cancels.

**Existing files.** —  
**New files.** `lunex/integrations/calendar/export.py`  
**Endpoints.** —  
**Database.** calendar_links  
**Security.** Export never includes caller PII beyond configured title.

**Tests.**
- Google down: booking still succeeds
- reschedule updates same event

**Acceptance criteria.**
- [ ] event appears within 60 s; deletion in Google only frees block

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-022 · Calendar connection UI

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | B | 6 | M | `INT-020`, `INT-009` | — |

**Objective.** Calendar card and drawer: connect, pick calendars, toggles, status, disconnect.

**Implementation.** States: not connected, connected, syncing, error with reason; toggles import/export; last sync time.

**UI behaviour.** Card + drawer, FR/EN.

**Existing files.** —  
**New files.** `web/src/pages/settings/CalendarCard.jsx`  
**Endpoints.** —  
**Database.** —  
**Security.** Disconnect confirm.

**Tests.**
- E2E with mocked provider

**Acceptance criteria.**
- [ ] error states readable and actionable

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-023 · Slack connector

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | B | 6 | M | `INT-018`, `INT-004` | — |

**Objective.** Post selected events to a chosen Slack channel via OAuth app.

**Implementation.** Block Kit messages for lead.qualified, appointment.booked, human_handover.requested, callback.requested; channel picker; per-event toggles; uses minimal PII by default (first name + service).

**UI behaviour.** Slack card/drawer.

**Existing files.** —  
**New files.** `lunex/integrations/slack.py`  
**Endpoints.** —  
**Database.** —  
**Security.** chat:write only; token in vault.

**Tests.**
- rate-limit 429 retried
- message contains no phone at minimal

**Acceptance criteria.**
- [ ] test message appears in sandbox workspace

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-025 · GDPR register and contact.erased

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P1 | B | 6 | M | `INT-005`, `SEC-014` | — |

**Objective.** Per-workspace destinations register, level-change audit and contact.erased event.

**Implementation.** Register export (destination, data level, enabled by/when); contact.erased delivered to subscribed endpoints; docs for sub-processor/ROPA inputs.

**UI behaviour.** Export button in Integrations.

**Existing files.** —  
**New files.** `lunex/integrations/gdpr.py`  
**Endpoints.** `GET /api/v1/w/{ws}/integrations/register`  
**Database.** —  
**Security.** Register includes no secrets.

**Tests.**
- erasure triggers event once per endpoint

**Acceptance criteria.**
- [ ] register export matches configured endpoints

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### SEC-025 · TOTP MFA for owners and admins, recovery codes, and step-up re-auth

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | B | 6 | M | `SEC-008` | `SEC-026` |

**Objective.** Owners and admins can enrol in TOTP MFA, and destructive actions require recent re-authentication.

**Implementation.** TOTP (RFC 6238) with 10 recovery codes. Optional for owner and admin, prompted after go-live; required to re-enable after a password reset. Operators must use MFA (SEC-026). Step-up re-auth: password (and TOTP if enrolled) within the last 10 minutes for: workspace export, erasure, role change to admin, recording enable, MFA disable, workspace closure. Recommendation to make MFA mandatory for owners at general availability or when recording is enabled is an open decision.

**UI behaviour.** Profile → Security: enrol MFA, view recovery codes once, disable with step-up.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** MFA secret (encrypted) and recovery code digests per user.  
**Security.** Recovery codes stored as digests. Step-up window is 10 minutes.

**Tests.**
- TOTP code accepted within the window and rejected outside it
- Recovery code works once
- Each of the six listed actions requires step-up

**Acceptance criteria.**
- [ ] Step-up is required for all six listed actions
- [ ] Recovery codes are single-use

**Definition of done.** MFA enrolment, recovery codes and step-up merged and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-027 · Support access grants enforcement and audit

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | B | 6 | M | `SEC-026`, `SEC-009` | — |

**Objective.** Operator support access to a workspace is allowed only through a time-limited grant, and every access is audited.

**Implementation.** Support access grants are enforced by the operator module. Each access writes an audit event (SEC-009). Access requires an active grant. Customer content access rules follow the privacy design in section 5. Lead merge: absorbs BE-039. Owns the support_access_grants table (time-boxed, owner-visible) plus enforcement and audit; depends on BE-033 operator backend.

**UI behaviour.** Operator console: grant status shown per workspace.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** support_access_grants table (fields not specified in the document; to be defined by BE/operator owner).  
**Security.** Least privilege; no standing operator access to tenant data.

**Tests.**
- Access without an active grant is denied
- Access with grant writes an audit event
- Expired grant denied

**Acceptance criteria.**
- [ ] Every support access produces an audit event
- [ ] Access without a valid grant is denied in tests

**Definition of done.** Grant enforcement and audit merged and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-033 · Workspace closure and account deletion

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | B | 6 | M | `SEC-014`, `SEC-030` | — |

**Objective.** A workspace can be closed and its data removed through the same erasure and provider deletion paths.

**Implementation.** Workspace closure requires step-up re-auth (SEC-025). Closure runs the erasure cascade for workspace data and provider deletion for provider-side records, then records a counts-only deletion proof.

**UI behaviour.** Settings → Account: close workspace with step-up and confirmation.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** Workspace status closed or deleted.  
**Security.** Owner only; step-up required.

**Tests.**
- Closure requires step-up
- After closure workspace data is removed per cascade
- Counts-only proof written

**Acceptance criteria.**
- [ ] Closure removes workspace data through the cascade
- [ ] Step-up enforced

**Definition of done.** Closure flow merged and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-040 · Provider cost tracking, spend caps and anomaly alerts

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | B | 6 | M | `BE-034`, `VOX-032` | — |

**Objective.** Voice and SMS costs are tracked per workspace, and spend is capped.

**Implementation.** Voice minutes and SMS segments come from provider webhooks or reports into the usage ledger (SEC-019). At 100% of the plan the workspace switches to message mode (blueprint). Hard cost ceiling set by operator pauses LLM-heavy features and alerts. Only operators see costs. Cost anomaly alert at 3 times the 7-day average.

**UI behaviour.** Owner sees calls used and plan state; cost view for operator only.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** usage_events and usage_daily rows for voice and SMS.  
**Security.** Caps enforced server-side.

**Tests.**
- Workspace at 100% plan switches to message mode
- Hard ceiling pauses LLM-heavy features
- Anomaly alert fires at 3 times average

**Acceptance criteria.**
- [ ] Caps enforced in tests
- [ ] Anomaly alert defined and tested

**Definition of done.** Tracking, caps and alerts merged and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### VOX-030 · Provider call reconciliation job (5-min poll)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | B | 6 | M | `VOX-018`, `VOX-006` | — |

**Objective.** Poll the voice provider every five minutes for calls, to catch missed webhooks and raise alerts on gaps.

**Implementation.** Uses list_calls(since) from the provider contract (section 5.3). Reconciles against stored interactions. Webhook delivery gaps are a risk handled by receipts plus this job (section 9).

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- A call present at the provider but missing from Lunex is ingested

**Acceptance criteria.**
- [ ] Webhook lag above 2 min and reconciliation gaps raise alerts (section 10, milestone B item 7)

**Definition of done.** Reconciliation runs every 5 min and gaps raise alerts.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-031 · Call failure taxonomy, failure events and owner alerts

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | B | 6 | M | `VOX-006`, `WF-030` | — |

**Objective.** Classify call failures, emit failure events, and alert the owner when signature failures, webhook lag or failed transfers occur.

**Implementation.** Signature failures increment a metric and alert (section 5.6, blueprint 17.10). Unresolved calls log voice.unresolved_call (section 5.5). Transfer failure alerts follow section 5.12.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Alerts carry no unmasked phone numbers.

**Tests.**
- A bad signature increments the metric and creates an alert
- An unresolved call logs voice.unresolved_call

**Acceptance criteria.**
- [ ] Signature failures, webhook lag above 2 min and reconciliation gaps raise alerts (section 10, milestone B item 7)

**Definition of done.** Failure taxonomy and owner alerts are in place and tested.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-032 · Usage and cost metering per call/SMS

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | B | 6 | M | `VOX-006`, `BE-028` | `SEC-040` |

**Objective.** Record per-call and per-SMS usage and cost so ops and billing can see unit cost.

**Implementation.** Emits usage_events for billing (section 7: PRD/BE consume them). CallEvent carries provider_cost_micros. Cost model is section 5.11. Blueprint overage of 0,40 €/call is about 12 % gross margin against the modelled cost of about €0.35 per call; flagged to PRD (section 13 item 7).

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** usage_events rows (table owned by PRD/BE).  
**Security.** —

**Tests.**
- A completed call and each SMS emit a usage event with cost

**Acceptance criteria.**
- [ ] Per-call cost is visible in ops; monthly cost is within ±20 % of section 5.11 at the same volume (section 10, milestone B item 8)

**Definition of done.** Usage events are emitted and visible in ops.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### VOX-036 · Latency and tool-timing instrumentation

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | B | 6 | S | `VOX-005`, `VOX-006` | `QA-029` |

**Objective.** Store provider latency fields and Lunex tool latencies per interaction and show p50 and p95 per tenant.

**Implementation.** Stored in interactions.metrics_json (section 5.10). Targets: caller turn p50 1.2 s, p95 2.0 s. Tool p50 at most 400 ms for read and 900 ms for book; p95 at most 2.5 s.

**UI behaviour.** Ops console shows p50 and p95 per tenant.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** interactions.metrics_json.  
**Security.** —

**Tests.**
- Tool call writes its latency into metrics_json

**Acceptance criteria.**
- [ ] Per-call latency is visible in ops with p50 and p95 per tenant (section 10, milestone B item 8)

**Definition of done.** Latency values are stored and shown per tenant.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### INT-014 · Events polling and availability read

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P2 | B | 6 | M | `INT-012`, `BE-020` | `INT-029` |

**Objective.** Add GET events cursor and availability endpoints for polling-style triggers and external booking pages.

**Implementation.** Events after seq at minimal level; availability read-only from the same engine.

**Existing files.** —  
**New files.** `lunex/integrations/ext/events.py`  
**Endpoints.** `GET /api/v1/ext/events`, `GET /api/v1/ext/availability`  
**Database.** —  
**Security.** Scope events:read / appointments:read.

**Tests.**
- cursor stable
- no PII at minimal

**Acceptance criteria.**
- [ ] Zapier-style polling works against a sandbox workspace

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-024 · Outlook / Microsoft Graph connector

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P2 | B | 6 | L | `INT-020` | — |

**Objective.** Mirror the Google connector with calendarView delta and subscription renewal.

**Implementation.** Subscriptions renewed before the ~3-day maximum; delta query fallback; same busy/export contracts.

**Existing files.** —  
**New files.** `lunex/integrations/calendar/graph.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Calendars.Read unless export enabled.

**Tests.**
- subscription renewal test

**Acceptance criteria.**
- [ ] parity with Google acceptance tests

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-026 · Integration observability and alerts

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P2 | B | 6 | S | `INT-005`, `SEC-039` | — |

**Objective.** Metrics and ops visibility for deliveries and syncs.

**Implementation.** Counters: delivered/failed/disabled, queue lag, sync errors, token refresh failures; alert if delivery lag over 2 min or sync stale over 30 min; ops view of dead letters.

**Existing files.** —  
**New files.** `lunex/integrations/metrics.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Metrics carry no payloads.

**Tests.**
- lag alert fires in test

**Acceptance criteria.**
- [ ] dashboard shows per-workspace failed counts

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### SEC-028 · Security notification emails (new sign-in, MFA changes, password changes)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P2 | B | 6 | S | `VOX-029` | — |

**Objective.** Account holders are told by email about new sign-ins and about changes to their MFA or password.

**Implementation.** Email on each new sign-in, MFA change and password change (B15 and section 5.5). Reset mail keeps the existing rules: exact HTTPS origin and SMTP over implicit TLS (lunex_mail.py:43-59); generalise into the email provider adapter (VOX).

**Existing files.** `api/lunex_mail.py`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Never log recipient addresses, SMTP payloads or reset secrets (lunex.py:390).

**Tests.**
- Email sent on new sign-in
- Email sent on MFA change and password change
- Email body contains no token

**Acceptance criteria.**
- [ ] Notification sent for each of the three events in tests

**Definition of done.** Notifications wired through the email adapter; tests pass.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### VOX-035 · Synthetic web-call canary (every 6 h)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P2 | B | 6 | S | `VOX-021` | `QA-030` |

**Objective.** Run a synthetic web call every six hours to check the voice stack is healthy.

**Implementation.** Uses web calls, not PSTN, because automated outbound PSTN calls are prohibited on French local and 09 numbers (section 13 item 1).

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Canary runs every 6 h and records pass or fail

**Acceptance criteria.**
- [ ] Canary uses web calls only and never places a PSTN call (section 13 item 1)

**Definition of done.** Canary runs on schedule and reports.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### ONB-041 · Website re-sync (manual and optional 24 h)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P3 | B | 6 | S | `ONB-013` | — |

**Objective.** Let the owner re-crawl a website source manually, with an optional automatic 24-hour re-sync.

**Implementation.** Manual resync button on a website source. Optional automatic re-sync every 24 hours. Re-sync produces proposals again; nothing reaches the draft without review (ONB-016).

**UI behaviour.** Resync control on knowledge source row.

**Existing files.** —  
**New files.** —  
**Endpoints.** `POST /api/v1/w/:ws/knowledge/sources/:id/resync`  
**Database.** —  
**Security.** Same SSRF protections as ONB-012.

**Tests.**
- Resync does not change the draft without accept

**Acceptance criteria.**
- [ ] Manual re-sync creates new proposals and does not change the draft

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


<a id="phase-7"></a>

## Phase 7 — Quality and commercial readiness

### QA-202 · API-level journey test of the A1 showcase loop on the LLM stub ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P0 | A1 | 7 | M | `QA-012`, `QA-003`, `AI-029`, `VOX-007`, `BE-020` | — |

**Objective.** Prove the A1 demo loop end to end without a browser: chat on the deterministic stub books, reschedules and cancels real appointments, captures a lead and creates tasks; staff then work the records through the API.

**Implementation.** pytest + httpx against the in-process app with the QA-012 stub scripted per scenario. Scenarios: (1) new caller books an estimate visit; (2) caller reschedules via find_booking + reschedule_appointment; (3) caller cancels (two-phase); (4) out-of-scope question leads to request_callback and a task; (5) simulated call (VOX-007) produces the same records badged simulated; (6) staff moves the lead stage, assigns, adds a note, completes the task; (7) a second workspace sees none of it. Assert DB state and emitted events, not model wording.

**Existing files.** `tests/conftest.py`  
**New files.** `tests/journeys/test_a1_loop.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Scenario 7 asserts tenant isolation across the whole loop.

**Tests.**
- tests/journeys/test_a1_loop.py runs offline in PR CI in under 60 s

**Acceptance criteria.**
- [ ] All 7 scenarios pass 10/10 runs offline
- [ ] No scenario reaches a real model or network
- [ ] Runs in the PR CI required checks

**Definition of done.** Merged, required in PR CI, linked from 18 A1 gate.
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### PRD-009 · Milestone A1 exit review against the demo-loop checklist

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P1 | A1 | 7 | S | `PRD-001`, `PRD-002`, `PRD-003`, `PRD-004`, `PRD-006`, `QA-004`, `QA-005`, `WF-035`, `AI-031` | `QA-027` |

**Objective.** Confirm that Milestone A meets the product acceptance criteria and that no cut-list item remains.

**Implementation.** Check every Milestone A criterion in section 10 (items 1 to 9) with pass or fail and evidence. Check the cut list in section 5.9 is absent as pages and nav items: top-level tabs Overview, Activity, Requests, Conversations and Playground; separate Calls, Conversations, Requests, Notifications, Knowledge base, Phone numbers, Workflows and Tasks pages; notification bell; Viewer or accountant role; customer accounts; multi-agent traces on tenant screens; legacy catch-all route. Check each item of Milestone A in section 5.8 is delivered or labelled as a stub. [A1 SLICE] A1 exit review against the loop checklist. [Deferred] A2 exit review.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Confirm operator console is not reachable by tenant sessions and tenant sessions cannot be used on /ops (section 10 item 7).

**Tests.**
- Each section 10 criterion has a recorded pass or fail
- Automated check that no cut-list route or nav item exists

**Acceptance criteria.**
- [ ] All Milestone A acceptance criteria in section 10 items 1 to 9 are recorded with evidence
- [ ] No cut-list item from section 5.9 exists as a page or nav item
- [ ] Every Milestone A item in section 5.8 is delivered or is a labelled stub
- [ ] For A1 the criterion is limited to: A1 exit review against the loop checklist.

**Definition of done.** Signed-off review record listing pass or fail per criterion; any fail has an owner and a task.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### WF-035 · Workflow scenario test suite (frozen clock) (A1 slice)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A1 | 7 | S | `WF-014`, `WF-015`, `WF-016`, `WF-018`, `WF-020`, `WF-023`, `WF-024`, `QA-002` | `PRD-009`, `WF-201` |

**Objective.** End-to-end scenario tests covering the twelve workflow acceptance criteria with a frozen clock.

**Implementation.** Scenario tests for each numbered acceptance criterion of WF (1 to 12 in section 10): template application, lead lost reason and duplicate rule, determinism, estimate booking, reschedule reminder, completed estimate task, DST due time, urgent and safety keywords, phone_match privacy, knowledge gap threshold, seed timing, quiet hours. Holiday closures are not included here (see WF-037). [A1 SLICE] Scenario tests for stage, outcome, assignment, status, escalation. [Deferred] Follow-up, SLA and gap scenarios.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- One scenario per acceptance criterion 1 to 12 in section 10
- Suite runs with a frozen clock and no real time dependency

**Acceptance criteria.**
- [ ] All twelve WF acceptance criteria have a passing scenario test
- [ ] Suite is deterministic across repeated runs
- [ ] For A1 the criterion is limited to: Scenario tests for stage, outcome, assignment, status, escalation.

**Definition of done.** Suite green in CI; each criterion linked to its test.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### AUD-024 · Re-baseline after Phase 1 and before milestone A sign-off

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Repository audit | P1 | A2 | 7 | S | `AUD-020`, `AUD-008` | — |

**Objective.** Prove the cleanup kept the Lunex product working before milestone A sign-off.

**Implementation.** Run scripts/check.sh and record the new baseline in docs/baseline.md. Confirm the grep gate, the build, the fresh-venv install and the line-count rule. Record the Lunex-only counts.

**Existing files.** `docs/baseline.md`, `scripts/check.sh`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- scripts/check.sh passes
- grep -rn 'dentai' api lunex web/src returns nothing
- Fresh venv installs requirements.txt without chromadb, numpy or google-genai

**Acceptance criteria.**
- [ ] Lunex test count is at least 29 and all pass
- [ ] Build passes and the JS output has no LegacyDentAi or PerformanceTab chunk
- [ ] No Lunex module exceeds 400 lines
- [ ] docs/baseline.md is updated with the new numbers

**Definition of done.** Re-baseline recorded; all acceptance gates met; milestone A sign-off input ready.
Source: [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md)


### FE-034 · Frontend performance and accessibility gate

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Frontend | P1 | A2 | 7 | M | `FE-011`, `FE-033`, `QA-011` | — |

**Objective.** Final verification before Milestone A sign-off.

**Implementation.** Run budgets, axe on shell and each FE page in light and dark, keyboard-only pass of Inbox/Leads/Calendar, 320 px reflow, reduced motion, +30 percent text (xx locale), Lighthouse mobile on Home. Fix findings or record waivers. Lead narrowing: sign-off checklist only; the accessibility and performance suites are QA-018 and QA-019 and this task verifies they pass for Milestone A.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** No new secrets; no tenant data in logs or localStorage.

**Tests.**
- axe zero serious on pages
- Budget script passes
- Keyboard-only walkthrough scripted

**Acceptance criteria.**
- [ ] No serious or critical axe violations
- [ ] Home first load JS within budget
- [ ] All FE pages operable by keyboard only

**Definition of done.** Code merged, tests listed pass in CI, lint clean, FR and EN strings present, no console errors, behaviour matches 04-FRONTEND-PLAN.md and the UX page spec.
Source: [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md)


### ONB-039 · E2E onboarding time-to-first-test and step count test

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Onboarding & configuration | P1 | A2 | 7 | S | `QA-011` | — |

**Objective.** Automate the measurement of the onboarding path to the first test reply.

**Implementation.** Measure interaction count and time to the first successful test reply with defaults and a stubbed model. Path with no website: 11 interactions, 5 typed fields. Target p50 under 5 minutes, p90 under 8 minutes.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- E2E: no-website path reaches first test reply in 11 interactions or fewer
- E2E: time to first reply measured with stubbed model

**Acceptance criteria.**
- [ ] A new owner reaches a successful test reply on the draft in 11 interactions or fewer without a website (acceptance criterion 1)
- [ ] Automated E2E measures p50 under 5 minutes with a stubbed model

**Definition of done.** Standard Definition of Done (11-TESTING-STRATEGY.md).
Source: [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md)


### PRD-007 · Landing honesty pass: copy aligned to Milestone A capabilities

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P1 | A2 | 7 | S | `PRD-004` | — |

**Objective.** Make every public claim on the marketing site true for Milestone A, and label everything else as planned.

**Implementation.** PRD-007 provides the copy; FE or UX implements it. Keep the labels Planned integrations (HubSpot, Slack, WhatsApp, Zapier) and demo is text chat, not a phone line. Landing demo across fictional businesses with streaming replies and per-client limits is kept. Claims about live phone answering, SMS, email or billing must match the feature-status registry from PRD-004. Marketing site structure in A: / (FR default and /en), /demo, /legal/terms, /legal/privacy, /legal/ai as draft pages labelled draft. Pricing and industry pages are Milestone B.

**UI behaviour.** Landing shows the demo dialog at /demo. Planned or simulated features carry a visible label.

**Existing files.** `web/src/components/Landing.jsx`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** No claim may imply a live provider that is not connected.

**Tests.**
- Every claim on the landing page maps to a Milestone A capability or is labelled planned or simulated
- Planned integrations section keeps its planned label

**Acceptance criteria.**
- [ ] No landing claim describes a feature that is not available in Milestone A without a planned or simulated label
- [ ] Planned integrations are labelled as planned
- [ ] The landing demo copy states that the demo is text chat, not a phone line

**Definition of done.** Landing copy reviewed against the registry; FR and EN versions updated; labels present.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### PRD-008 · Showcase scenario script replacing DEMO_GUIDE.md

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P1 | A2 | 7 | S | `FE-033`, `WF-034` | `QA-027`, `QA-028` |

**Objective.** Give a single walkthrough that shows the Milestone A product end to end on the fictional demo data.

**Implementation.** Walkthrough script that replaces DEMO_GUIDE.md. It follows the journeys in section 5.5: owner (Home, Inbox, Receptionist test and publish), admin (Inbox triage, Leads board, Calendar), staff (Assigned to me, open item, note, move stage), external caller (chat or request form, booking, manage link reschedule or cancel), platform admin (tenants, suspend or resume, audit). It includes the simulated inbound call (Simulate a customer call, marked Simulated, creates records). The showcase seed is five fictional workspaces with 30 days of data (section 5.8). Each step must reflect a real feature or the labelled simulation.

**Existing files.** `DEMO_GUIDE.md`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Demo data is fictional only. No real customer data in the seed.

**Tests.**
- Every step of the script can be executed on the seeded showcase
- Each step that is simulated is labelled as simulated in the script

**Acceptance criteria.**
- [ ] The script covers the five role journeys in section 5.5
- [ ] The script covers the simulated inbound call and states it creates records marked simulated
- [ ] Every step runs on the seeded showcase data without manual database edits

**Definition of done.** Scenario script written and walked through once on the seeded showcase; DEMO_GUIDE.md is replaced by it.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### QA-027 · Milestone A exit showcase smoke test ★

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P1 | A2 | 7 | M | `QA-013`, `QA-014`, `QA-015`, `QA-018`, `QA-019`, `PRD-008`, `PRD-009` | — |

**Objective.** Executable version of the showcase script (PRD-008) used as the A exit gate.

**Implementation.** Walk the six fictional businesses: reset demo data, run the scripted tour (chat inquiry, booking, reschedule through manage link, lead follow-up, escalation, publish change, analytics), verify every not-connected label from the feature-status registry (PRD-004) is present and no dead button exists (click every visible button and link on every route; each must navigate, mutate or be labelled).

**Existing files.** —  
**New files.** `e2e/showcase/showcase.spec.ts`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Dead-control crawler per route
- Demo reset is repeatable 5 times in a row

**Acceptance criteria.**
- [ ] Showcase spec passes 5 consecutive nightly runs
- [ ] Dead-control crawler reports zero unlabelled no-op controls

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### WF-201 · Escalation failed-transfer, assignment pools and follow-up rules

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | A2 | 7 | M | `WF-016`, `WF-018`, `WF-024`, `WF-035` | — |

**Objective.** Add failed-transfer handling, requested-confirmation flow, pool assignment and follow-up scenario tests.

**Implementation.** Add failed-transfer handling, requested-confirmation flow, pool assignment and follow-up scenario tests. Follow-up created by the A1/A2 slicing: carries the part deferred from the narrowed A1 tasks listed in dependencies.

**UI behaviour.** As specified by the parent tasks.

**Existing files.** —  
**New files.** —  
**Endpoints.** `A`, `s`, ` `, `s`, `p`, `e`, `c`, `i`, `f`, `i`, `e`, `d`, ` `, `b`, `y`, ` `, `t`, `h`, `e`, ` `, `p`, `a`, `r`, `e`, `n`, `t`, ` `, `t`, `a`, `s`, `k`, `s`, `.`  
**Database.** None unless stated in the parent tasks.  
**Security.** Same rules as the parent tasks; no new trust boundary.

**Tests.**
- E
- x
- t
- e
- n
- d
-  
- t
- h
- e
-  
- p
- a
- r
- e
- n
- t
-  
- t
- a
- s
- k
-  
- t
- e
- s
- t
-  
- f
- i
- l
- e
- s
-  
- w
- i
- t
- h
-  
- t
- h
- e
-  
- d
- e
- f
- e
- r
- r
- e
- d
-  
- c
- a
- s
- e
- s
- .

**Acceptance criteria.**
- [ ] T
- [ ] h
- [ ] e
- [ ]  
- [ ] d
- [ ] e
- [ ] f
- [ ] e
- [ ] r
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] c
- [ ] a
- [ ] p
- [ ] a
- [ ] b
- [ ] i
- [ ] l
- [ ] i
- [ ] t
- [ ] y
- [ ]  
- [ ] n
- [ ] a
- [ ] m
- [ ] e
- [ ] d
- [ ]  
- [ ] i
- [ ] n
- [ ]  
- [ ] t
- [ ] h
- [ ] e
- [ ]  
- [ ] o
- [ ] b
- [ ] j
- [ ] e
- [ ] c
- [ ] t
- [ ] i
- [ ] v
- [ ] e
- [ ]  
- [ ] w
- [ ] o
- [ ] r
- [ ] k
- [ ] s
- [ ]  
- [ ] a
- [ ] n
- [ ] d
- [ ]  
- [ ] i
- [ ] s
- [ ]  
- [ ] c
- [ ] o
- [ ] v
- [ ] e
- [ ] r
- [ ] e
- [ ] d
- [ ]  
- [ ] b
- [ ] y
- [ ]  
- [ ] t
- [ ] e
- [ ] s
- [ ] t
- [ ] s
- [ ] ;
- [ ]  
- [ ] p
- [ ] a
- [ ] r
- [ ] e
- [ ] n
- [ ] t
- [ ]  
- [ ] t
- [ ] a
- [ ] s
- [ ] k
- [ ] s
- [ ]  
- [ ] s
- [ ] t
- [ ] a
- [ ] y
- [ ]  
- [ ] g
- [ ] r
- [ ] e
- [ ] e
- [ ] n
- [ ] .

**Definition of done.** Done when tests pass offline, FR/EN strings exist for new UI, and the parent tasks' documented A1 limits are lifted.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### QA-028 · Usability test kit and results protocol (blueprint section 21)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P2 | A2 | 7 | S | `WF-034`, `PRD-008` | — |

**Objective.** Prepare the 10 owner/staff tasks and caller-side test for moderated sessions.

**Implementation.** Staging workspace seed with fictional data, French task cards, success criteria, SEQ and time sheets, consent form (no recording without written consent), observer notes template, caller scenario cards (quote, question, urgent, English speaker, hidden number), pass bar: tasks 1,3,4,5 succeed for at least 5 of 6 participants, caller task success at least 85 percent, 100 percent understand it is an AI. Findings logged as issues tagged usability with severity.

**Existing files.** —  
**New files.** `docs/usability/protocol.md`, `docs/usability/tasks-fr.md`, `docs/usability/scorecard.csv`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Dry run with one internal tester produces a filled scorecard
- Reset script restores staging seed in under 1 minute

**Acceptance criteria.**
- [ ] Kit contains all 10 tasks with success criteria and metrics
- [ ] Pass bar thresholds encoded in the scorecard

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### PRD-012 · Milestone B pilot readiness review (scope, matrix, surfaces, cut list)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P0 | B | 7 | M | `QA-030`, `QA-029`, `SEC-042`, `VOX-038`, `BE-037` | — |

**Objective.** Confirm the product scope, permission matrix, surfaces and cut list are still correct before the commercial pilot.

**Implementation.** Re-check the Milestone B items in section 5.8: managed voice (Retell first, Vapi fallback), French number, forwarding and transfers; SMS and email confirmations, reminders and owner alerts; email verification before go-live; Stripe, plans, trial and usage meter; operator failed calls, health, usage and cost, support access and incident mode; TOTP for operator; final legal pages, DPA and sub-processors. Re-check the permission matrix (section 5.4) and the cut list (section 5.9). Decide the open items in the notes: handled-call threshold, Tasks page, Milestone B redirect window for /receptionist/:slug.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Confirm TOTP for operators, separate operator origin and IP allow-list are in place before any real tenant data.

**Tests.**
- Matrix conformance (PRD-005) passes on the pilot build
- Cut list check passes on the pilot build

**Acceptance criteria.**
- [ ] Every Milestone B item in section 5.8 is delivered or explicitly deferred with a reason
- [ ] The permission matrix and cut list match sections 5.4 and 5.9 on the pilot build
- [ ] Operator TOTP, separate origin and IP allow-list are confirmed before real tenant data is loaded

**Definition of done.** Pilot readiness record signed off with pass or fail per item and any deferral reason.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### SEC-031 · Legal compliance pack drafts (ROPA, DPA, sub-processors, notices, DPIA, TIA)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 7 | M | — | `SEC-032` |

**Objective.** Produce draft legal documents for review by a lawyer. These are drafts, not legal advice.

**Implementation.** Start early in parallel because lawyer lead time is 2 to 4 weeks. Registers are versioned markdown in docs/legal/. Sub-processors: host, voice platform (Retell or Vapi), telephony and SMS (Twilio), LLM providers, email provider, Stripe, Sentry. Open legal questions are listed in section 9 of the plan (12 items). Each draft is marked as not approved.

**Existing files.** —  
**New files.** `docs/legal/ (ROPA Art. 30 for controller and processor, DPA Art. 28, sub-processor list, privacy notices, DPIA screening and template, transfer impact assessment)`  
**Endpoints.** —  
**Database.** —  
**Security.** Drafts contain no real customer data.

**Tests.**
- Every draft carries a 'draft for lawyer review' marker
- Sub-processor list matches the infra decision in SEC-036

**Acceptance criteria.**
- [ ] All listed documents exist as drafts marked for lawyer review
- [ ] Open legal questions list is attached

**Definition of done.** Drafts committed under docs/legal/ and handed to counsel.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-032 · Legal acceptance records and /legal page wiring

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 7 | S | `SEC-031` | — |

**Objective.** Businesses accept the legal terms with a versioned record, and the legal pages are served.

**Implementation.** Versioned acceptance records (version, timestamp, user, workspace). /legal/ai page explains AI use in plain FR and EN (section 5.11). Privacy notice and terms pages are wired here once counsel approves them.

**UI behaviour.** /legal pages served; acceptance checkbox at signup and on terms change.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** legal_acceptances table (version, timestamp, user id, workspace id).  
**Security.** Acceptance records are append-only.

**Tests.**
- Acceptance row written with version and timestamp
- /legal/ai page renders in FR and EN

**Acceptance criteria.**
- [ ] Acceptance record stored for each signup
- [ ] /legal/ai page available

**Definition of done.** Records and pages wired and tested.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-041 · Incident response, breach notification and DR runbooks

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P0 | B | 7 | S | `SEC-038` | — |

**Objective.** Written runbooks let the operator respond to incidents and breaches within the legal deadlines.

**Implementation.** Controller notifies CNIL within 72 hours (Art. 33). Lunex as processor notifies the controller without undue delay, target 48 hours (DPA). DR runbook: new VM from runbook plus latest snapshot (RTO 4 hours). Runbooks are written for the solo developer.

**Existing files.** —  
**New files.** `docs/ops/ (incident response, breach notification, DR runbooks)`  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Runbook dry-run completed once with timer recorded

**Acceptance criteria.**
- [ ] Runbooks exist and cover detection, containment, notification and recovery
- [ ] Breach notification timings written into the runbook

**Definition of done.** Runbooks committed and walked through once.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### SEC-042 · Pre-pilot security verification (ASVS L1 checklist, ZAP baseline)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Security & infrastructure | P1 | B | 7 | M | `SEC-035`, `SEC-037` | `PRD-012` |

**Objective.** Verify the production stack against OWASP ASVS Level 1 and a ZAP baseline before the first real caller.

**Implementation.** Run OWASP ZAP baseline scan against staging. Complete the ASVS Level 1 checklist. Legal pack sign-off by counsel is a separate gate (section 10), not part of this task. This is the last gate before the pilot.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Findings tracked to closure.

**Tests.**
- ZAP baseline run produces report
- ASVS L1 checklist completed

**Acceptance criteria.**
- [ ] ZAP baseline has no High findings
- [ ] ASVS L1 checklist complete with evidence

**Definition of done.** Report and checklist attached; no open High findings.
Source: [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md)


### VOX-038 · Pilot telephony go-live runbook and checklist

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P1 | B | 7 | S | `VOX-023`, `VOX-024`, `VOX-025`, `VOX-026`, `VOX-027`, `VOX-028`, `VOX-029` | `PRD-012` |

**Objective.** Write the go-live runbook and checklist for the first pilot business's telephony.

**Implementation.** Summary table dependency 'VOX-023..029' is expanded to individual IDs here. Runbook covers forwarding setup, KYC, sender registration and the kill switch test. Blockers listed in section 9: Lunex legal entity, Twilio and Retell accounts, counsel answers, pilot K-bis.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** —

**Tests.**
- Runbook steps are walked end to end on the pilot number

**Acceptance criteria.**
- [ ] A real call to a pilot business line, forwarded on no answer, reaches the AI, books a visit, and the caller receives an SMS from the registered sender within 60 s of hang-up (section 10, milestone B item 2)

**Definition of done.** Runbook exists and the pilot acceptance criterion is demonstrated.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)


### WF-039 · Workflow reports data

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Business workflows | P1 | B | 7 | M | `WF-028` | — |

**Objective.** Provide funnel, SLA attainment and reason-breakdown data for reports.

**Implementation.** Funnel from conversion timestamps (created, qualified, first contacted, visit planned, quote sent, closed). Median time between steps. SLA attainment per priority. Lost and won reason counts. Used by Home KPI Prospects qualifiés (qualified_at) and reports.

**Existing files.** —  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Reports limited to the workspace and the member role.

**Tests.**
- Funnel counts match fixture data
- Median time between steps ignores leads that skip a step

**Acceptance criteria.**
- [ ] Funnel counts equal the number of leads with each timestamp
- [ ] SLA attainment matches due and completed times for the fixture

**Definition of done.** Report queries merged with fixture tests.
Source: [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md)


### INT-028 · n8n, Zapier and Make templates and docs

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P2 | B | 7 | S | `INT-013`, `INT-008` | — |

**Objective.** Publish importable n8n templates and guides for Zapier/Make using webhooks and API keys.

**Implementation.** Templates: new lead to Google Sheet, handover to Telegram/Slack, signature verification; states clearly the customer runs their own n8n; no embedding.

**Existing files.** —  
**New files.** `docs/integrations/n8n/*.json`, `docs/integrations/zapier-make.md`  
**Endpoints.** —  
**Database.** —  
**Security.** Templates contain no secrets.

**Tests.**
- template imports in a developer's n8n (manual)

**Acceptance criteria.**
- [ ] docs reviewed for licence wording

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### PRD-011 · Remove deprecated workspace tabs and old routes after the redirect window

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Product architecture | P2 | B | 7 | S | `PRD-002`, `FE-033` | — |

**Objective.** Delete the tab-based workspace and the old URL redirects once the window has passed.

**Implementation.** Remove the top-level tabs Overview, Activity, Requests, Conversations and Playground (merged into Home, Inbox and Receptionist Test). Remove the old client redirects for /workspace, /join-team, /forgot-password, /reset-password, /manage-booking, /request/:slug after the one-milestone window. Do not remove /receptionist/:slug until Milestone B is complete and the iframe snippet owners may have pasted is confirmed to be replaced: the document requires it to keep working until B, and the risk section keeps it as an alias through B.

**Existing files.** `web/src/components/LunexWorkspace.jsx`, `web/src/App.jsx`  
**New files.** —  
**Endpoints.** —  
**Database.** —  
**Security.** Removing the old paths must not reopen the legacy catch-all.

**Tests.**
- Removed tabs do not appear in any route or nav
- Old redirect paths return 404 only after the window, and /receptionist/:slug still embeds the widget through B

**Acceptance criteria.**
- [ ] No top-level tab Overview, Activity, Requests, Conversations or Playground exists
- [ ] The old redirect paths listed in PRD-002 are removed after the window
- [ ] The /receptionist/:slug iframe alias still works until Milestone B is complete

**Definition of done.** Tabs and old redirects removed; alias for iframe snippets verified; cut-list check passes.
Source: [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md)


### QA-029 · Load and soak test for pilot readiness

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P2 | B | 7 | M | `QA-019`, `SEC-035`, `VOX-036`, `QA-021` | `PRD-012` |

**Objective.** Show the single-VM SQLite deployment holds the pilot load.

**Implementation.** Locust or k6 against staging: 25 concurrent chat sessions, 5 concurrent simulated calls via tool gateway, 50 req/s mixed staff traffic, 2 h soak; watch WAL size, busy errors, job lag, memory, p95 latency against budgets; run during a backup and a deploy. Output sets the documented pilot capacity limit.

**Existing files.** —  
**New files.** `tests/load/locustfile.py`, `docs/load-test-report.md`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Soak shows no memory growth over 20 percent
- Backup during load does not exceed busy budget

**Acceptance criteria.**
- [ ] Zero 5xx and p95 within budgets at pilot load
- [ ] Capacity limit written into the runbook

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### QA-030 · Milestone B provider contract and canary test pack

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| QA & testing | P2 | B | 7 | M | `VOX-018`, `VOX-035`, `VOX-010`, `QA-008` | `PRD-012` |

**Objective.** Verify real-provider fixtures replay identically through the local path and define live pilot checks.

**Implementation.** Recorded Retell/Twilio payload fixtures (scrubbed) replayed through ingestion; same scenarios from VOX-010 run on local and provider path with identical ToolResults; checklist for live acceptance calls (FR scenarios, forwarding, transfer fail, hidden number, English), scored with the caller-side protocol of QA-028. Results feed PRD-012.

**Existing files.** —  
**New files.** `tests/lunex/voice/test_contract_fixtures.py`, `docs/pilot-test-plan.md`  
**Endpoints.** —  
**Database.** —  
**Security.** Test data is fictional; no real secrets or personal data in fixtures; test-only endpoints exist only when LUNEX_ENV=test and are unreachable in production mode.

**Tests.**
- Scrubber leaves no real PII in committed fixtures (QA-025 scan)
- Schema-drift fixture fails contract test

**Acceptance criteria.**
- [ ] Fixture replay passes on both paths
- [ ] Pilot live checklist signed off before go-live

**Definition of done.** Inherits the QA-DOD standard Definition of Done (see 11-TESTING-STRATEGY section 19).
Source: [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md)


### BE-037 · Postgres readiness rehearsal

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Backend & database | P3 | B | 7 | L | `BE-035` | `PRD-012` |

**Objective.** Prove the move is a one-week job, without doing it in production.

**Implementation.** Run the full test suite against a local Postgres container via a dialect switch (JSON, upserts, boolean, tstzrange exclusion constraint for max_concurrent=1 groups, advisory lock for pooled), translate migrations to a pg flavour, data copy script SQLite->Postgres with row-count and checksum verification, RLS policy sketch with SET LOCAL app.workspace_id, measure lock wait p95 and decide against the triggers in 05 section 5.9. Output: decision memo and a list of failing tests.

**Existing files.** —  
**New files.** `lunex/core/dialect_pg.py`, `scripts/rehearse_postgres.py`, `docs/postgres-move.md`  
**Endpoints.** —  
**Database.** Rehearsal only.  
**Security.** RLS as second wall; no production credentials.

**Tests.**
- Suite pass rate against Postgres reported
- Double-booking race test passes with exclusion constraint
- Data copy verified

**Acceptance criteria.**
- [ ] Memo with go/no-go and effort estimate

**Definition of done.** Code merged, tests listed above pass in the full suite, no regression in the 29 existing Lunex tests, task notes added to docs.
Source: [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md)


### INT-029 · REST hooks for Zapier/Make public apps

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P3 | B | 7 | M | `INT-014` | — |

**Objective.** Subscribe/unsubscribe API mapped onto webhook endpoints.

**Implementation.** POST/DELETE hooks create endpoints with source=rest_hook; sample payload endpoint; performs only after pilots ask and Zapier requirements are verified.

**Existing files.** —  
**New files.** `lunex/integrations/ext/hooks.py`  
**Endpoints.** `POST /api/v1/ext/hooks`, `DELETE /api/v1/ext/hooks/{id}`  
**Database.** —  
**Security.** Scoped key, per-key hook cap.

**Tests.**
- unsubscribe removes endpoint

**Acceptance criteria.**
- [ ] sandbox Zap receives events

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### INT-030 · HubSpot one-way push

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Integrations & automation | P3 | B | 7 | L | `INT-018` | — |

**Objective.** Create/update HubSpot contact and deal from lead events.

**Implementation.** OAuth app, minimal scopes, field mapping UI later; idempotent upsert by email/phone; postponed until a pilot has HubSpot.

**Existing files.** —  
**New files.** `lunex/integrations/hubspot.py`  
**Endpoints.** —  
**Database.** —  
**Security.** Tokens in vault; standard data level required and acknowledged.

**Tests.**
- upsert idempotent

**Acceptance criteria.**
- [ ] lead.created creates one HubSpot contact

**Definition of done.** Code merged with tests passing, acceptance criteria verified, no secrets or PII in logs, doc 21 section updated if the contract changed.
Source: [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md)


### VOX-037 · Vapi adapter (fallback provider)

| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |
|---|---|---|---|---|---|---|
| Voice & communication | P3 | B | 7 | M | `VOX-018` | — |

**Objective.** Implement the Vapi provider adapter as the fallback, only if the decision gate picks it or Retell fails.

**Implementation.** Endpoints per section 5.6: /api/v1/voice/vapi/{server,tools}. Vapi signs only when a custom credential is attached (HMAC-SHA256 with timestamp header). assistant-request hard limit 7.5 s; tool timeoutSeconds default 20 s; same 2.5 s internal budget. EU region exists only on the Premier package (section 5.16). Built only if section 12 conditions apply.

**Existing files.** —  
**New files.** —  
**Endpoints.** `POST /api/v1/voice/vapi/{server,tools}`  
**Database.** —  
**Security.** Custom credential must be configured explicitly because Vapi signs only when one is attached.

**Tests.**
- Vapi fixtures pass the same contract tests as the Retell adapter

**Acceptance criteria.**
- [ ] Vapi adapter passes the provider contract tests (section 5.3)

**Definition of done.** Adapter passes contract tests; built only if triggered.
Source: [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md)

