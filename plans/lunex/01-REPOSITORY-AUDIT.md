# 01 · Repository audit (AUD)

Audit date 8 December 2026. Repo `/Users/macos/DentAi`, branch `main` at `2b087cf`. Everything below was read in the code or run on this machine unless marked otherwise. Evidence labels: **[REPO]** seen in this repo, **[RUN]** command run during this audit, **[REC]** recommendation.

---

## 1. Current implementation assessment

### 1.1 Summary in eight lines

1. **All of Lunex is uncommitted.** `api/lunex*.py`, every `Lunex*.jsx`, `Landing.jsx`, `landing.css`, the Lunex tests, the status docs and the blueprint are untracked (`??`). `README.md`, `App.jsx`, `index.css`, `vite.config.js`, `index.html`, `api/main.py` and `.env.example` have uncommitted edits. The last commit (`2b087cf`) is the dental product. One bad `git clean` or `git checkout .` loses the whole product. [REPO, git status]
2. **The Lunex backend works and is well tested for its size.** `api/lunex.py` (1,446 lines, 53 functions, 46 route handlers) is a coherent, defensive, tenant-scoped FastAPI router. 29 Lunex tests pass, including real concurrency tests for double-booking, rate limiting and password reset. [RUN]
3. **The test baseline is green: 455 passed in 9.6 s, offline, no Ollama needed.** 426 of the 455 tests (94 %) test the legacy DentAi dental agent, not Lunex. [RUN]
4. **The production build passes** (`vite build`, 412 ms, 3,250 modules). 634 kB of the 1.0 MB JS output is legacy DentAi (`LegacyDentAi` 228 kB, `PerformanceTab` 405 kB with recharts). [RUN]
5. **The AI receptionist cannot act.** The Lunex chat is a single Ollama call with a system prompt that says it "cannot access schedules, save leads, confirm appointments". Regex intent detection shows a booking or callback form; the visitor submits it. There is no tool layer, no extraction on conversation end, no voice. [REPO `api/lunex.py:1334-1446`]
6. **The workspace UI is one 433-line component with nine tab buttons**, English only, styled with the dark landing CSS. No router, no state library, no design system. [REPO `web/src/components/LunexWorkspace.jsx`]
7. **Lunex still depends on the legacy package**: `api/lunex.py:27` imports `dentai.config` for `LOGS_DIR` and `OLLAMA_URL`, which also runs `load_dotenv` and legacy settings at import. The development entry point is still the legacy `api/main.py`, which mounts the Lunex router next to the unauthenticated dental API. [REPO]
8. **The data model is the pre-blueprint one**: `businesses.profile` JSON blob, `owners` with a `business` column, separate `customer_requests` / `conversations` / `leads` stores, no contacts, interactions, tasks, notes, audit log, events or jobs. [REPO `api/lunex.py:47-151`]

### 1.2 Test baseline [RUN]

Command: `cd /Users/macos/DentAi && .venv/bin/python -m pytest -q --durations=25` (Python 3.13.11, pytest 9.2.0).

| File | Tests | Area | Notes |
|---|---:|---|---|
| `tests/test_lunex.py` | 20 | Lunex API | Tenant isolation, concurrent booking (ThreadPool), rate limit, team, recovery, privacy, retention, public chat |
| `tests/test_lunex_server.py` | 6 | Lunex server | Headers, readiness, lifespan job |
| `tests/test_lunex_backup.py` | 2 | Backup tool | WAL snapshot, restore revocation |
| `tests/test_lunex_mail.py` | 1 | SMTP config | TLS-only, link shape |
| `tests/test_audit.py` | 149 | Legacy DentAi | |
| `tests/test_safety.py` | 82 | Legacy DentAi | Emergency triage |
| `tests/test_performance.py` | 78 | Legacy DentAi | Includes triage text fingerprints |
| `tests/test_pipeline.py` | 62 | Legacy DentAi | |
| `tests/test_symptoms_first.py` | 21 | Legacy | |
| `tests/test_slots.py` | 15 | Legacy | |
| `tests/test_promises.py` | 11 | Legacy | |
| `tests/test_knowledge.py` | 5 | Legacy knowledge API | |
| `tests/test_booking_context.py` | 3 | Legacy | |
| **Total** | **455 passed, 0 failed, 0 skipped** | | **9.59 s** wall (10.3 s incl. start-up) |

- No test needs Ollama or network. `tests/conftest.py` forces `DENTAI_MOCK=1` and patches `socket.socket.connect` to refuse connections. Lunex tests stub `lunex.provider.stream/extract`.
- Slowest tests are under 0.5 s (`test_audit::test_moving_the_appointment_just_booked_needs_no_reference` 0.48 s, `test_knowledge::test_failed_index_write…` 0.45 s, `test_lunex::test_team_invites_roles_and_session_revocation` 0.38 s). No slow-test problem.
- `TEST_REPORT.md` says "449 passed" and "442 passed"; the real count today is 455. The docs lag the code.
- There are **no frontend tests**, no E2E tests, no lint, no type checks and **no CI** (no `.github/`, no Dockerfile). [REPO]

### 1.3 Build baseline [RUN]

`cd web && npm run build` (node_modules present, not reinstalled): **passed**, 412 ms.

| Chunk | Size (gzip) | Owner |
|---|---:|---|
| `index-*.js` (React, framer-motion via `main.jsx` `MotionConfig`) | 224 kB (70.5) | shared |
| `PerformanceTab-*.js` (recharts) | 405 kB (115.5) | legacy |
| `LegacyDentAi-*.js` | 228 kB (76.3) | legacy |
| `LunexWorkspace-*.js` | 28.5 kB (7.8) | Lunex |
| `KnowledgeBase-*.js` | 21.5 kB | legacy |
| `Landing-*.js` + `landing-*.js` | 26.9 kB | Lunex |
| CSS: `index` 34 kB, `landing` 25 kB | | both |

Every Lunex route pays for framer-motion in the entry chunk because `web/src/main.jsx:3` wraps the app in `MotionConfig`, but no Lunex component imports framer-motion. recharts is used only by the legacy inspector.

### 1.4 Module inventory and verdicts

Verdicts: **keep** (use as is), **refactor** (keep behaviour, restructure), **replace** (blueprint supersedes it), **remove** (delete), **legacy-isolate** (move out of the product path, then remove).

#### Backend — Lunex

| Module | Lines | What it does | Works? (evidence) | Quality | Tests | Verdict |
|---|---:|---|---|---|---|---|
| `api/lunex.py` | 1,446 | Whole Lunex API: schema + migrations, auth, sessions, team, recovery, profile, leads, intake inbox, public intake, public booking, manage-booking, staff appointments, analytics, workspace summary, conversations, privacy export, retention, Ollama chat + lead draft | Yes. 20 API tests incl. concurrency [RUN] | High care on security and transactions; poor modularity (one file, SQL inline everywhere, `profile` JSON blob, schema strings concatenated) | Good on happy paths, isolation and races; gaps listed in §1.8 | **refactor** (split into a package, §7) and later **replace** the schema via BE migrations 11–15 |
| `api/lunex_server.py` | 148 | Lunex-only ASGI app: mounts router at `/api/lunex`, CSP/framing/cache headers, origin check, `/healthz`, `/readyz` (build, DB, Ollama), SPA routes, hourly retention task | Yes, 6 tests [RUN] | Good. HTML route list is hard-coded (`:22-23`) | 6 | **keep**, becomes the only server (dev and prod) |
| `api/lunex_mail.py` | 59 | TLS-only SMTP for password reset links and change notices | Yes with test double; never sent a real mail [REPO TEST_REPORT] | Good, narrow | 1 | **keep** until the email provider adapter (VOX/BE) replaces it |
| `api/lunex_backup.py` | 75 | Operator CLI: SQLite online snapshot + restore to a new file, integrity checks, token revocation on restore | Yes, 2 tests [RUN] | Good | 2 | **keep**. Note: this is the *backup tool*, not a stale backup copy. Do not delete it |

#### Backend — legacy DentAi

| Module | Lines | What it does | Works? | Verdict |
|---|---:|---|---|---|
| `api/main.py` | 137 | Legacy dental API: in-memory sessions, `/chat`, `/summary`, `/health`, `/session`; now also mounts the Lunex router at `/lunex` (uncommitted edit) | Yes (legacy tests). **No auth on any route** | **legacy-isolate**, then remove. Stop using it as the Lunex dev server (AUD-006) |
| `api/knowledge.py` | 178 | Unauthenticated "local only" editor for the dental corpus; loopback + X-Forwarded-For checks | Yes, 5 tests | **legacy-isolate → remove** |
| `dentai/orchestrator.py`, `dentai/agents/*` (router, triage, booking, info, evaluator, chat, summary, schedule) | ~1,900 | Dental multi-agent pipeline | Yes (426 tests) | **legacy-isolate → remove**. Blueprint 04 §17.1 says do not import into Lunex |
| `dentai/llm/*` (providers, router, cache, semantic_cache, costs) | ~740 | Gemini + Ollama routing, caches, cost log | Yes | **legacy-isolate → remove**. AI agent may reuse ideas, not code |
| `dentai/rag/*` | ~670 | Chroma + BM25 hybrid retrieval over the dental corpus | Yes | **legacy-isolate → remove**. Blueprint 04 §17.6: retrieval only above 12,000 chars; AI owns any new retrieval |
| `dentai/tools/calendar.py` | 150 | Single-clinic SQLite calendar with sample bookings | Yes | **remove** (Lunex has its own engine) |
| `dentai/config.py` | 91 | Env settings; creates `logs/`; `load_dotenv` | Yes | **replace** for Lunex with its own settings module (AUD-004) |
| `dentai/i18n.py`, `guardrails.py`, `templates.py` | ~250 | Dental FR/EN strings, masking | Yes | remove with legacy; phone masking idea noted for SEC |
| `dentai/plan/` | 0 | Empty directory (only `__pycache__`), left over from the removed "Clinic plan" | n/a | **remove** |
| `eval/` | ~290 + data | Retrieval and pipeline eval for the dental bot | Runs offline per README | **legacy-isolate**. AI/QA may reuse the harness pattern |
| `scripts/` | ~200 | `check_key.py` (Gemini), `conversation_test.py`, `local_mode_bench.py` | Legacy only | **legacy-isolate → remove** |
| `data/corpus`, `data/templates` | 12 md files | Dental clinic facts and templates | Legacy only | **legacy-isolate → remove** |
| `docs/decisions/emergency-replies.md` | | Dental emergency wording decision | Legacy | archive |

#### Frontend

| Module | Lines | What it does | Works? | Verdict |
|---|---:|---|---|---|
| `web/src/App.jsx` | 28 | Pathname `if` chain → lazy pages; **falls back to `LegacyDentAi` for any unknown path** | Yes (build) | **replace** with react-router (FE) |
| `web/src/main.jsx` | 13 | Root, global framer-motion `MotionConfig` | Yes | refactor (drop global MotionConfig when legacy leaves) |
| `Landing.jsx` + `landing.css` + `HeroEqualizer.jsx` | 282 + 687 + 109 | Marketing page, FR/EN toggle, demo dialog with live Ollama chat | Yes. Honest copy: phone and integrations labelled "planned" | **keep** for marketing (blueprint 02 §11.1) |
| `LunexWorkspace.jsx` | 433 | Whole signed-in app: auth forms, 9 tabs, inline forms, uses landing CSS | Works; untested | **replace** with routed pages (FE/UX). Reuse logic only |
| `LunexChat.jsx` | 257 | NDJSON streaming chat, browser dictation and speech; **also exports the API client `lunexRequest`** used by every Lunex component | Works | **refactor**: move `lunexRequest` to `web/src/api/` (FE); keep chat as the Test console text mode until AI/VOX replace it |
| `LunexIntake.jsx` | 165 | Public request form + self-booking + confirmation with manage link + `.ics` | Works | **refactor** (restyle, i18n) |
| `LunexBooking.jsx` | 115 | Manage-booking page (key in URL fragment) | Works | **keep** logic, restyle |
| `LunexReceptionist.jsx` | 74 | Embeddable chat widget | Works | keep, restyle |
| `LunexTeam.jsx`, `LunexJoinTeam.jsx`, `LunexPasswordRecovery.jsx`, `LunexRetention.jsx`, `LunexAnalytics.jsx`, `LunexCalendarDownload.jsx` | 43–93 each | Team admin, invite accept, recovery, retention, activity numbers, ICS export | Work | keep logic behind new design (blueprint 04 §17.1) |
| Legacy UI: `LegacyDentAi.jsx`, `Conversation.jsx`, `Message.jsx`, `Sidebar.jsx`, `Dialogs.jsx`, `BookingCard.jsx`, `TriageBlocks.jsx`, `Brand.jsx`, `ui.jsx`, `inspector/*`, `knowledge/*`, `api/store.js`, `api/clinic.js`, `api/models.js`, `lib/i18n.js`, `lib/useDentAi.jsx`, `lib/context.js`, `lib/knowledge.js`, `lib/useWidth.js` | ~2,700 | Dental chat app, inspector, knowledge editor | Builds | **legacy-isolate → remove**. Nothing in Lunex imports them (checked with grep) |
| `web/src/index.css` | 77 | DM Sans `@font-face`, legacy Tailwind tokens (porcelain/navy/teal) | Yes | refactor into the UX token set |

#### Config, docs and other files

| Path | State | Verdict |
|---|---|---|
| `requirements.txt` | 8 unpinned lines; includes legacy-only `chromadb`, `numpy`, `google-genai`; misses `httpx` (needed by `TestClient`) and `pydantic` (transitive) | **refactor** (AUD-009) |
| `web/package.json` | name `dentai-web`, caret ranges, lockfile present, no `engines`, no test/lint scripts | refactor (AUD-010) |
| `pytest.ini` | `testpaths = tests`, `pythonpath = .` | keep, add markers |
| `.env.example` | Lunex section (uncommitted) + legacy `DENTAI_*` block | refactor (AUD-012) |
| `.claude/launch.json` | Starts `api.main:app` (legacy) and Vite | update after AUD-006 |
| `README.md` | Lunex section on top (uncommitted) + long legacy section | rewrite (AUD-013) |
| `PLAN.md`, `PROGRESS.md`, `PRODUCT_STATUS.md`, `TEST_REPORT.md`, `DEMO_GUIDE.md` | Untracked; partly stale (test counts) | consolidate into `docs/` (AUD-013) |
| `web/README.md` | Describes the dental app only | rewrite |
| `reports/*.md`, `research_notes/**` | Market research (DentAI + sectors) and the Lunex blueprint | keep; move DentAI-only research to `docs/archive/` |
| `web/public/` | 28 files; 9 unused (see §1.7) | clean (AUD-011) |
| `logs/`, `vectorstore/`, `.pytest_cache`, `__pycache__` | gitignored runtime data; `logs/lunex.sqlite3` is the live local DB (schema v10, journal mode `delete`, 1 business, 1 lead, 1 appointment, 3 conversations) | keep out of git; never commit |

### 1.5 Database schema actually in `api/lunex.py` (version 10) [REPO, verified on `logs/lunex.sqlite3` RUN]

Connection: `sqlite3.connect(DB, timeout=5)`, `PRAGMA foreign_keys = ON`, row factory `Row`. **No `journal_mode=WAL`, no `busy_timeout` pragma** (the 5 s `timeout` argument is used instead). The local DB reports `journal_mode = delete`. The blueprint (04 §17.9) assumes WAL already.

Migration mechanism (`api/lunex.py:153-172`): `PRAGMA user_version`; under `_schema_lock` (a per-process `threading.Lock`), runs one `executescript("BEGIN IMMEDIATE;" + …)` that concatenates the `CREATE … IF NOT EXISTS` blocks for each version gap and sets `user_version = 10`. Only additive `CREATE` statements are possible; there is no `ALTER`, data migration or down step. Versions 8–10 blocks are re-run unconditionally (harmless because of `IF NOT EXISTS`).

| Table | Columns | Keys, constraints, indexes | Since |
|---|---|---|---|
| `businesses` | `id TEXT PK`, `name TEXT NOT NULL`, `profile TEXT NOT NULL` (JSON of `Profile`: name, industry, timezone, open_days, closed_dates, opens, closes, assistant, greeting, knowledge ≤8000, escalation, public_booking, booking_service, booking_minutes, public_chat, public_faq ≤4000, public_callback_note, public_welcome, reply_tone) | — | v1 |
| `owners` (all accounts, not only owners) | `id PK`, `email UNIQUE NOT NULL`, `password` (`salthex:scrypt hex`), `business FK→businesses` | index `accounts_business(business)` | v1 |
| `sessions` | `token PK` (**stores `sha256(raw token)`**, not the raw token), `owner FK→owners`, `expires INTEGER` | — | v1 |
| `conversations` | `id PK`, `business FK NULL` (NULL = landing demo), `demo INTEGER` (demo profile index), `created`, `busy` (reservation timestamp) | `conversation_business(business, created)` | v1 |
| `messages` | `id INTEGER PK`, `conversation FK ON DELETE CASCADE`, `role CHECK IN ('user','assistant')`, `text` | `message_conversation(conversation, id)` | v1 |
| `leads` | `id PK`, `business FK`, `name`, `contact` (normalised email or digits), `service`, `status` (API enum New/Qualified/Contacted/Booked/Converted/Lost; no DB CHECK), `notes`, `created` | **`UNIQUE lead_contact(business, contact)`** | v1 |
| `appointments` | `id PK`, `business FK`, `name`, `service`, `starts INTEGER`, `ends INTEGER` (UTC epoch s), `status` (`confirmed`/`cancelled`; no CHECK) | `appointment_lookup(business, status, starts, ends)` | v1 |
| `intake_links` | `business PK FK`, `slug UNIQUE` | one public slug per business; slug also gates chat and booking | v2 |
| `customer_requests` | `id PK`, `business FK`, `name`, `contact`, `details`, `created`, `handled` | `customer_requests_inbox(business, created DESC)` | v2 |
| `booking_management` | `appointment PK FK`, `digest UNIQUE` (sha256 of key), `request_id FK→customer_requests` | **no expiry column** | v3 |
| `public_chats` | `conversation PK FK CASCADE`, `slug` | — | v4 |
| `request_chats` | `request_id PK FK CASCADE`, `conversation FK CASCADE` | — | v5 |
| `team_roles` | `account PK FK→owners`, `role CHECK IN ('admin','staff')`, `disabled` | absent row ⇒ implicit owner | v6 |
| `team_invites` | `id PK`, `digest UNIQUE`, `business FK`, `email`, `role CHECK`, `expires` | `UNIQUE(business, email)` | v6 |
| `password_resets` | `account PK FK`, `digest UNIQUE`, `expires` | — | v7 |
| `transcript_retention` | `business PK FK`, `days CHECK 7–365` | — | v8 |
| `rate_limit_hits` | `scope`, `subject` (sha256 of client IP), `created` | `rate_limit_subject(scope, subject)`, `rate_limit_expiry(created)` | v9 |
| `public_reply_timings` | `conversation FK CASCADE`, `started`, `first_text_ms`, `total_ms` | `reply_timings_conversation(conversation, started)` | v10 |

IDs: `secrets.token_urlsafe(24)` (32 chars, unprefixed). Times: integer UTC epoch seconds. Tenant column is called `business`, not `workspace_id`.

### 1.6 Auth and session mechanism [REPO]

- **Passwords:** `hashlib.scrypt(n=16384, r=8, p=1)`, 16-byte random salt, stored `salt_hex:hash_hex` (`:187-188`). Length 12–128. Login does a constant-time compare and hashes a dummy salt when the email is unknown (`:350-370`), then re-checks inside `BEGIN IMMEDIATE` so a concurrent reset or removal wins.
- **Sessions:** random 32-char token in cookie `lunex_session`, `HttpOnly`, `SameSite=Strict`, `Secure` only when `LUNEX_SECURE_COOKIE=1`, 7-day absolute expiry, no sliding renewal. The DB stores the SHA-256 digest (`issue_session`, `:311-316`). Expired rows are deleted on each new login.
- **Authorisation:** `workspace_account()` (`:191-202`) joins `sessions → owners → team_roles`; role = `team_roles.role` or `'owner'` when there is no row; disabled members are rejected. Route guards pass `MANAGERS=("owner","admin")` or `OWNER_ONLY`. Role changes apply to existing sessions immediately (role is read per request). Removing a member deletes their sessions and reset links.
- **Workspace binding:** one account belongs to exactly one business (`owners.business`). No multi-workspace, no `/w/:ws` routes.
- **CSRF:** relies on `SameSite=Strict` plus, in `lunex_server`, an `Origin` check for non-GET `/api/` requests **only when `LUNEX_ORIGIN` is set** (`lunex_server.py:96-100`). No CSRF token.
- **Invites:** owner creates; the API returns the raw key (24 h expiry) which the owner copies; accepting requires key + the invited email; email is not verified.
- **Recovery:** single-use digest, 30 min, cool-down 60 s, revokes all sessions, sends a "password changed" notice. Disabled unless `LUNEX_ORIGIN` (https) and SMTP are configured.
- **Rate limits:** `rate_limit()` (`:216-235`) per scope and SHA-256 of `request.client.host`, 60-second window, in SQLite, serialised with `BEGIN IMMEDIATE`. Shared across processes using the same DB file.
- **No platform admin / operator role, no 2FA, no email verification, no audit log.**

### 1.7 Booking engine and the atomic overlap check [REPO]

- **Overlap predicate** (`api/lunex.py:809-813`): `SELECT 1 FROM appointments WHERE business=? AND status='confirmed' AND id<>? AND starts<? AND ends>?` (half-open intervals; back-to-back slots are allowed). Capacity is **one appointment at a time per business**; there are no staff, resources or buffers.
- **Atomicity:** every writer that checks overlap opens `BEGIN IMMEDIATE` first, which takes SQLite's database-wide RESERVED lock, then checks and inserts/updates in the same transaction: staff create/reschedule (`save_appointment`, `:978-1014`), public booking (`confirm_public_booking`, `:863-891`), customer reschedule (`change_managed_booking`, `:945-975`). Two concurrent confirmations produce exactly one 201 and one 409 (tests `test_transactional_conflict_reschedule_and_cancel`, `test_public_booking_is_opt_in_atomic_and_tenant_scoped`, `test_private_booking_management_rejects_stale_and_conflicting_changes` [RUN]).
- **Correctness depends on SQLite's single-writer lock.** It is not portable: on Postgres the same code would allow double-booking under READ COMMITTED. The Postgres move (blueprint 04 §17.9) needs an exclusion constraint (`tstzrange` + `btree_gist`) or `SELECT … FOR UPDATE` on a per-workspace/assignee lock row. There is no DB-level constraint today.
- **Slot generation** (`public_slots`, `:827-843`): workspace IANA timezone, next 14 days, open days and closed dates from `profile`, a single daily `opens`–`closes` hour range, 30-minute grid, one configured service and duration, lead time 1 hour, skips DST-ambiguous wall times. Staff bookings validate business hours, open days, future start and unambiguous local time (`:986-1001`), duration 5–240 min.
- **Manage links:** 32-char random key shown once, only its SHA-256 stored in `booking_management.digest`, sent in a POST body (the page reads it from the URL fragment). Reschedule/cancel requires `expected_starts` (optimistic concurrency) and is allowed until the start time. Each change writes a `customer_requests` row so staff see it. **The key never expires and can view the booking forever.**
- **Status model:** `confirmed` / `cancelled` only. Staff cancellation (`:1017-1025`) has no role restriction (staff may cancel), no reason, no audit trail, no notification.

### 1.8 Security issues and tech debt (with file:line)

Severity for the local showcase (A) / commercial pilot (B). None is exploitable from the internet today because nothing is deployed.

| # | Issue | Where | A | B | Suggested owner |
|---|---|---|---|---|---|
| S1 | Entire product untracked in git | `git status` | High | High | AUD-001 |
| S2 | Legacy dental API mounted in the same process as Lunex in dev; `/chat`, `/summary`, `/session`, `/health` and the knowledge editor have no auth; `/health` exposes model config | `api/main.py:31-34,71`; `api/knowledge.py:34-50` | Med | High (if ever exposed) | AUD-006/008 |
| S3 | `Secure` cookie flag is opt-in (`LUNEX_SECURE_COOKIE` default `0`) | `api/lunex.py:315-316`, `.env.example` | Low | High | SEC |
| S4 | Origin/CSRF check disabled unless `LUNEX_ORIGIN` is set | `api/lunex_server.py:96-100,148` | Low | High | SEC |
| S5 | Rate-limit subject is `request.client.host`: behind a reverse proxy all users share one bucket unless uvicorn runs with trusted `--proxy-headers`; README mentions it, code does not enforce it | `api/lunex.py:217` | Low | High | SEC |
| S6 | Global circuit breaker: once 1,024 distinct (scope, subject) pairs are active in the window, every *new* client gets 429 for 60 s. An attacker with many IPs (IPv6) can lock out all new visitors | `api/lunex.py:229-233` | Low | Med | SEC |
| S7 | Account enumeration: register returns 409 "That email is already registered"; invite returns 409 for existing emails | `api/lunex.py:346-347,463-464` | Low | Med | SEC |
| S8 | No email verification on registration or invite acceptance | `api/lunex.py:329-347,484-504` | Low | High | BE/SEC |
| S9 | Manage-booking key never expires; blueprint 03 §15 says it "expires at the appointment's end" and is "already implemented" | `api/lunex.py:904-919` | Low | Med | BE |
| S10 | No audit log for any change (role changes, cancellations, deletes, exports) | whole module | Low | High | BE |
| S11 | SQLite in rollback-journal mode, readers block during writes; blueprint assumes WAL | `api/lunex.py:153-157` | Med (chat streaming + booking) | High | BE |
| S12 | `_model_slots = BoundedSemaphore(2)` and `_schema_lock` are per process; multiple workers would exceed Ollama capacity and rely only on SQLite for migration safety | `api/lunex.py:213,150` | Low | Med | AI/SEC |
| S13 | Sync `requests` streaming inside a sync generator; each streaming reply holds a threadpool thread up to 55 s | `api/lunex.py:1270-1297` | Low | Med | AI |
| S14 | Workspace endpoint silently truncates leads, appointments, conversations to 100 rows; appointments ordered `starts DESC` so far-future rows crowd out near ones | `api/lunex.py:1088-1093` | Med | High | BE/FE |
| S15 | Error shape is FastAPI default `{"detail": "..."}`; English-only messages; brief convention is `{error:{code,message,details}}` | all routes | Low | Med | BE |
| S16 | Lunex imports legacy `dentai.config` (runs `load_dotenv`, creates `logs/`, reads Gemini keys) | `api/lunex.py:27` | Low | Med | AUD-004 |
| S17 | Retention purge runs only in `lunex_server` lifespan, not in the `api.main` dev server; dev data never purges | `api/lunex_server.py:68-85` | Low | n/a | AUD-006 |
| S18 | Inline SQL migrations cannot alter tables or move data; blueprint migrations 11–15 need a real framework | `api/lunex.py:153-172` | Med | High | BE |
| S19 | No CI, no lint, no type check, no frontend tests | repo | Med | High | QA (CI), AUD (lint) |
| S20 | Unpinned Python deps; `httpx` (test client) undeclared | `requirements.txt` | Low | Med | AUD-009 |
| S21 | Public chat expires after 1 h (`DEMO_SECONDS` reused for public chats); long visitor sessions break with 410 | `api/lunex.py:1370-1371` | Low | Low | AI |
| S22 | `api/lunex.py` single module: every new feature edits the same file → merge conflicts across 12 agents | `api/lunex.py` | High | High | AUD-014…020 |

Dead or redundant files: `dentai/plan/` (empty); unused public assets `capability-{booking,chat,leads,phone}.webp`, `story-{garage,home,moving}.jpg`, `lunex-script.ttf` + licence, `lunex-vibes.ttf` + licence (≈ 1.2 MB, no reference in `src/` or CSS); dead `.service-story-*` CSS rules (`landing.css:545-583`); `web/README.md` describes the dental app; `TEST_REPORT.md` counts are stale. There is **no** `*_backup` source copy in the repo: `api/lunex_backup.py` and `tests/test_lunex_backup.py` are the live backup feature and its tests.

### 1.9 i18n [REPO]

- **Lunex** has no i18n infrastructure. `Landing.jsx` and `LunexChat.jsx` use an inline `t(fr, en)` helper with a local `english` state (default English, toggle in the footer, sets `<html lang>`). The landing has 54 `t()` calls, the chat 21. `LunexWorkspace`, `LunexIntake`, `LunexBooking`, `LunexReceptionist`, `LunexTeam`, `LunexAnalytics` and the recovery/join pages are **English only**. Backend messages and the CSV export headers are English only.
- The assistant answers "in the customer's language" through the prompt; the regex intent detector covers English and French (`api/lunex.py:1334-1344`).
- `web/src/lib/i18n.js` (453 lines) and `dentai/i18n.py` are the **legacy** dental string tables and are not used by Lunex.
- Blueprint 02 §11.8: i18next + react-i18next with FR as source locale. That is a full replacement (FE owns).

### 1.10 Landing page visual identity [REPO]

- **Colours** (`landing.css:3-9`): `--paper #100e0c`, `--panel #1b1715`, `--stroke #3a2b23`, `--ember #f8520f`, `--muted #c4b8af`, text `#fff8f1`; ember radial glows (`#f8520f` at 5–16 % alpha) on the page background.
- **Fonts:** DM Sans, self-hosted variable woff2 (`index.css:3-11`, preloaded in `index.html`). The two script fonts in `public/` are **not referenced anywhere**, contrary to blueprint 02 §11.1 ("two custom script fonts").
- **Motion:** CSS only. `service-glow-wave` ambient glow (17 s and 21 s loops), `service-border-orbit` conic border on the hero kicker (7 s), 180–300 ms hover transitions, a canvas `HeroEqualizer` with an `IntersectionObserver` pause and reduced-motion handling. All loops are wrapped in `prefers-reduced-motion: no-preference`. framer-motion is not used by any Lunex component.
- **Imagery:** five industry photos, a hand-off photo, an abstract hero `.webp` (768 kB, the heaviest asset), partner SVG logos for the "planned integrations" band.
- **App styling:** the workspace reuses the dark landing panels (`service-panel`, `service-primary`) plus `lunex-*` classes; legacy light tokens (porcelain/navy/teal) live in `index.css` for the dental UI.

### 1.11 Uncommitted changes and what they are [REPO, git]

| Change | What it appears to be |
|---|---|
| `M api/main.py` (+2/−1) | Retitles the API "Lunex.ai" and mounts `api.lunex.router` at `/lunex` in the legacy app (dev path) |
| `M web/src/App.jsx` (+28/−110) | Replaces the dental shell with the Lunex pathname router; dental app moved into `LegacyDentAi.jsx` |
| `M web/src/index.css`, `web/index.html`, `web/vite.config.js` | DM Sans preload, Lunex title/description, framing-policy middleware for `/receptionist/*` |
| `M README.md`, `.env.example` | Lunex setup, staging, backup docs; `LUNEX_*` variables |
| `?? api/lunex*.py`, `tests/test_lunex*.py` | The entire Lunex backend and its tests |
| `?? web/src/components/Lunex*.jsx`, `Landing.jsx`, `landing.css`, `HeroEqualizer.jsx`, `LegacyDentAi.jsx` | The entire Lunex frontend |
| `?? web/public/*` (27 files) | Landing images, fonts, logos |
| `?? PLAN.md`, `PROGRESS.md`, `PRODUCT_STATUS.md`, `TEST_REPORT.md`, `DEMO_GUIDE.md` | Status docs from the previous build agent |
| `?? reports/`, `research_notes/`, `plans/` | Market research, the Lunex blueprint, this planning work |
| `?? .claude/launch.json` | Local preview launcher (starts the legacy `api.main`) |

---

## 2. Relevant repository files

Backend: `api/lunex.py`, `api/lunex_server.py`, `api/lunex_mail.py`, `api/lunex_backup.py`, `api/main.py`, `api/knowledge.py`, `dentai/**`. Frontend: `web/src/App.jsx`, `web/src/main.jsx`, `web/src/index.css`, `web/src/components/*.jsx`, `web/src/components/landing.css`, `web/src/api/*`, `web/src/lib/*`, `web/vite.config.js`, `web/package.json`, `web/public/*`. Tests: `tests/conftest.py`, `tests/test_lunex*.py`, legacy `tests/test_*.py`. Config: `requirements.txt`, `pytest.ini`, `.gitignore`, `.env.example`, `.claude/launch.json`. Docs: root `*.md`, `reports/lunex-blueprint/*`, `research_notes/**`, `docs/decisions/*`.

## 3. Existing functionality to preserve

Each item has passing automated tests unless noted.

1. Tenant isolation on every Lunex route (two-workspace tests return 404).
2. Atomic overlap check and its three concurrency tests; DST and closed-day handling in slots.
3. Manage-booking digest storage, URL-fragment key, optimistic `expected_starts`.
4. Session digest storage, scrypt hashing, timing-safe login, role read per request, session revocation on removal/reset.
5. Single-use digest invites and password resets with expiry and cool-down.
6. SQLite-backed rate limits shared across processes.
7. Privacy export allowlist (no secrets), transcript delete that preserves linked bookings, opt-in retention job.
8. CSV export formula-injection guard (`api/lunex.py:782-784`).
9. `lunex_server` headers (CSP, frame-ancestors except the widget, no-store on API), `/healthz` vs `/readyz` split.
10. Backup/restore CLI with integrity checks and token revocation.
11. Lead-draft extraction with JSON schema and "contact must appear in the customer's words" guard (`api/lunex.py:1321-1323`).
12. Landing identity and honest "planned" labelling (no automated test).
13. The legacy test fingerprints for dental emergency wording, **until** the legacy code is removed (then they go with it).

## 4. Missing functionality (repo-level, details belong to other workstreams)

No contacts, interactions, tasks, notes, audit log, events outbox, job runner, SSE, receptionist versions, knowledge sources, phone numbers, notifications, usage, billing, operator console, contact erasure, email verification, multi-workspace memberships, `/api/v1` or `/w/:ws` routes, AI tool layer, voice, SMS, transactional email beyond reset, i18n infra, router, design system, frontend tests, E2E, CI, deployment artefacts. See the capability matrix (§13).

## 5. Proposed architecture (repository shape)

Target layout after AUD tasks, before BE/AI/FE feature work lands:

```mermaid
flowchart TB
  subgraph repo["/Users/macos/DentAi (renamed later)"]
    subgraph lunexpkg["lunex/ (Python package, was api/lunex.py)"]
      core["core/: settings.py, db.py, clock.py, ids.py, security.py, ratelimit.py, errors.py"]
      auth["auth.py · team.py · recovery.py"]
      ws["workspace.py · analytics.py · privacy.py"]
      leads["leads.py · intake.py"]
      booking["booking/: availability.py (pure), engine.py (tx), routes.py, manage.py"]
      rec["receptionist/: chat.py, providers/ollama.py, drafts.py"]
      app["app.py (was lunex_server.py) + router.py"]
      ops["ops/: backup.py, mail.py"]
    end
    web["web/ (Lunex only)"]
    tests["tests/ (Lunex only) · tests/legacy removed"]
    legacy["(removed) dentai/, api/main.py, api/knowledge.py, eval/, scripts/, data/ → git tag dentai-final"]
  end
  app --> auth & ws & leads & booking & rec
  auth & ws & leads & booking & rec --> core
```

Rules for the split [REC]:
- One FastAPI app, one process for API (plus BE's worker later). No new services.
- Keep the URL surface (`/api/lunex/...`) byte-identical during the split. BE introduces `/api/v1/w/:ws/...` afterwards.
- Pure functions (slots, overlap predicate, contact normalisation) get their own modules so AI tools and the voice adapter can call the same code.
- Test seams that are monkeypatched today (`lunex.DB`, `lunex.now`, `lunex.provider`, `lunex.reset_mailer`, `lunex.MODEL`) move to `lunex.core.settings` / `lunex.core.clock` / provider registry, and every call site reads them by attribute (`clock.now()`), never via `from … import now`, so patches keep working.

Split order:

```mermaid
flowchart LR
  A1[AUD-001 commit baseline] --> A2[AUD-002 baseline script]
  A2 --> A3[AUD-003 split test suites]
  A3 --> A14[AUD-014 route inventory test]
  A14 --> A4[AUD-004 own settings]
  A4 --> A15[AUD-015 package + core]
  A15 --> A16[AUD-016 auth/team]
  A15 --> A17[AUD-017 leads/intake]
  A15 --> A18[AUD-018 booking]
  A15 --> A19[AUD-019 receptionist]
  A16 & A17 & A18 & A19 --> A20[AUD-020 remaining + remove shim]
  A20 --> BE[BE migrations 11-15]
  A2 --> A6[AUD-006 lunex_server as dev server]
  A6 --> A7[AUD-007 remove legacy web]
  A6 --> A8[AUD-008 remove legacy backend]
```

## 6. Required changes (AUD scope only)

1. Commit and tag what exists (baseline), then record baselines in a repeatable script.
2. Separate Lunex tests from legacy tests so each can run alone.
3. Make `lunex_server` the only server for dev and prod; retire `api/main.py`.
4. Remove the legacy DentAi frontend and backend after a git tag, and drop legacy dependencies.
5. Split `api/lunex.py` into a package without changing behaviour or URLs.
6. Dependency hygiene (pins, dev/runtime split, Node engines), lint baseline, dead assets, docs consolidation, env var renaming.

## 7. Dependencies on other agents

| Need | From | Why |
|---|---|---|
| Migrations framework and schema 11–15 start **after** AUD-015 (package + core) | BE | Avoid two agents rewriting `api/lunex.py` at once |
| CI workflow running `scripts/check.sh` | QA | QA owns test infra |
| API client extraction from `LunexChat.jsx` and router replacing `App.jsx` fallback | FE | FE owns app shell and API client |
| Token set replacing `index.css` legacy tokens | UX | UX owns tokens |
| Decision whether marketing keeps the unused script fonts | UX | AUD-011 removes them by default |
| WAL + busy_timeout, manage-link expiry, error envelope, pagination | BE | Found here; BE owns DB and API conventions |
| Proxy-header trust, Secure cookie default, Origin check default, enumeration, rate-limit breaker | SEC | Found here |
| Async streaming provider and cross-process model concurrency | AI | Found here |

## 8. Implementation tasks (summary)

Full details in `_work/tasks-AUD.json`.

| ID | Title | Priority | Milestone | Phase | Deps |
|---|---|---|---|---|---|
| AUD-001 | Commit the uncommitted Lunex baseline on a branch and tag it | P0 | A | 0 | — |
| AUD-002 | Baseline check script and recorded baseline numbers | P0 | A | 0 | AUD-001 |
| AUD-003 | Separate Lunex and legacy test suites with markers | P0 | A | 0 | AUD-002 |
| AUD-004 | Give Lunex its own settings module (drop `dentai.config` import) | P0 | A | 0 | AUD-003 |
| AUD-005 | Tag and archive the legacy DentAi product | P0 | A | 0 | AUD-001 |
| AUD-006 | Make `lunex_server` the development server; retire `api/main.py` from the Lunex path | P0 | A | 0 | AUD-004 |
| AUD-007 | Remove the legacy DentAi frontend | P1 | A | 1 | AUD-006, AUD-005 |
| AUD-008 | Remove the legacy DentAi backend, data, eval, scripts and tests | P1 | A | 1 | AUD-006, AUD-005 |
| AUD-009 | Python dependency hygiene: runtime/dev split, pins, lock | P1 | A | 1 | AUD-008 |
| AUD-010 | Frontend dependency hygiene: package name, engines, audit, unused deps | P1 | A | 1 | AUD-007 |
| AUD-011 | Remove unused public assets and dead landing CSS | P2 | A | 1 | AUD-007 |
| AUD-012 | Rename `DENTAI_*`/`VITE_DENTAI_*` env vars to `LUNEX_*`; clean `.env.example` | P1 | A | 1 | AUD-008 |
| AUD-013 | Consolidate status docs and rewrite READMEs | P2 | A | 1 | AUD-008 |
| AUD-014 | Route inventory characterisation test | P0 | A | 0 | AUD-003 |
| AUD-015 | Create `lunex` package with `core` (settings, db, clock, ids, security, rate limit) | P0 | A | 1 | AUD-004, AUD-014 |
| AUD-016 | Move auth, team and recovery routes into modules | P1 | A | 1 | AUD-015 |
| AUD-017 | Move leads, intake inbox and public intake into modules | P1 | A | 1 | AUD-015 |
| AUD-018 | Move the booking engine into `booking/` with a pure availability module | P0 | A | 1 | AUD-015 |
| AUD-019 | Move chat, provider and lead draft into `receptionist/` | P1 | A | 1 | AUD-015 |
| AUD-020 | Move workspace, analytics, privacy; delete the `api/lunex.py` shim | P1 | A | 1 | AUD-016, AUD-017, AUD-018, AUD-019 |
| AUD-021 | Python lint/format baseline (ruff) | P2 | A | 1 | AUD-020 |
| AUD-022 | Frontend lint baseline (ESLint flat config, react-hooks) | P2 | A | 1 | AUD-007 |
| AUD-023 | Tech-debt register in `docs/` linked to owners | P2 | A | 0 | AUD-002 |
| AUD-024 | Re-baseline after Phase 1 and before milestone A sign-off | P1 | A | 7 | AUD-020, AUD-008 |

24 tasks.

## 9. Risks and blockers

| Risk | Impact | Mitigation |
|---|---|---|
| Work is lost before AUD-001 runs | Total | Do AUD-001 first, before any other agent writes code |
| Parallel agents edit `api/lunex.py` during the split | Merge conflicts, lost behaviour | Freeze `api/lunex.py` for feature work until AUD-015; split modules in parallel only after `core` exists |
| Monkeypatch seams break silently (patch applies to a module that no longer reads it) | Tests pass while testing the wrong thing, or hit real Ollama | Route inventory test (AUD-014); conftest guard that fails if `requests` reaches Ollama; read seams by attribute |
| Removing legacy deletes 426 tests; the suite looks weaker | Perceived regression | Report Lunex-only counts separately from AUD-003 on; tag preserves history |
| Legacy removal deletes something Lunex uses | Broken import | AUD-004 removes the only import first; `grep -r dentai api web/src` gate |
| User wants to keep DentAi as a second product | Rework | Open decision D1 in notes; default is tag-and-remove |
| SQLite overlap guarantee assumed on Postgres later | Double-booking | Documented in §1.7; BE must add a constraint at the Postgres move |

## 10. Acceptance criteria (AUD as a whole)

1. `git status` shows no untracked Lunex source; a tag `lunex-baseline-2026-12` and `dentai-final` exist.
2. `scripts/check.sh` runs Lunex tests, legacy tests (until removed) and the web build, and prints counts; baseline recorded in `docs/baseline.md`.
3. `grep -rn "dentai" api lunex web/src` returns nothing after AUD-008.
4. `api/lunex.py` no longer exists; no Lunex module exceeds 400 lines; the route inventory test is unchanged from AUD-014.
5. Lunex test count after the split ≥ count before; build passes; JS output no longer contains `LegacyDentAi` or `PerformanceTab` chunks.
6. `pip install -r requirements.txt` in a fresh venv installs no `chromadb`, `numpy` or `google-genai`.

## 11. Estimated complexity

S × 13, M × 10, L × 1 ≈ 18–22 developer-days for AUD, mostly in Phase 0–1. The split (AUD-014…020) is about 7 days and is the critical path before BE schema work.

## 12. Recommended implementation order

AUD-001 → AUD-002 → AUD-005 → AUD-003 → AUD-014 → AUD-004 → AUD-006 → AUD-015 → (AUD-018, AUD-016, AUD-017, AUD-019 in parallel) → AUD-020 → AUD-007 / AUD-008 → AUD-009, AUD-010, AUD-012 → AUD-011, AUD-013, AUD-021, AUD-022, AUD-023 → AUD-024 at the end of milestone A.

## 13. Capability matrix: blueprint feature → current state

States: **absent**, **partial** (some code, not the blueprint behaviour), **working** (code works, manual or no automated test), **verified** (automated test in this repo passes [RUN]).

| Blueprint feature (04 §18 and §17) | State | Evidence |
|---|---|---|
| Owner / admin / staff roles, role guard | verified | `api/lunex.py:191-210`; `test_team_invites_roles_and_session_revocation` |
| Explicit owner membership, multi-workspace `/w/:ws` | absent | owner = no `team_roles` row; one business per account |
| Platform operator role and console | absent | — |
| Invitations (digest, single-use, expiry) | verified | `:455-504`; tests; expiry 24 h (blueprint says 7 days) |
| Invitation email delivery, email verification | absent | key returned in JSON for manual copy |
| Password reset by email | verified (test double) | `:394-437`, `lunex_mail.py`; no real email sent |
| Session list, 2FA | absent | — |
| Contacts and contact timeline | absent | contact is a string on `leads` / `customer_requests` |
| Interactions (call/chat/form/sms) unified | absent | three stores: `customer_requests`, `conversations`, `leads` |
| Inbox with states, assignment, snooze | partial | `customer_requests` with `handled` flag + status filter + offset pagination (`:654-686`) |
| Home KPIs "what needs me now" | partial | 4 counters (`/workspace` metrics) + Activity tab |
| Leads CRUD, search, CSV export | verified | `:590-805`; tests |
| Lead stages per blueprint, one open lead per contact+service | partial | 6 different statuses; `UNIQUE(business, contact)` |
| Lead board view | absent | — |
| Calendar (week/day/list) | partial | flat list of last 100 appointments; no calendar view |
| Booking engine with atomic overlap | verified | `:809-1025`; 3 concurrency tests |
| Per-assignee capacity, buffers, multiple services | absent | one capacity, one public service |
| Public self-booking page | verified | `:846-891`; test |
| Signed manage-booking link (reschedule/cancel) | verified | `:894-975`; test; no expiry, shown on screen only |
| Booking confirmations by SMS/email | absent | — |
| Tasks (callback, follow-up) | absent | — |
| Notes with mentions | absent | `leads.notes` free text only |
| Receptionist editor (sections, templates) | partial | flat `profile` form: knowledge, FAQ, tone, greeting, hours |
| Draft / publish / version history / restore | absent | profile save is immediate |
| Industry templates | partial | 6 hard-coded landing demo profiles (`:38-45`); none for workspaces |
| Website import | absent | — |
| Browser test console (text) | working | Playground tab streams via Ollama; no test with a real model |
| Browser test console (voice) | partial | browser dictation + speech synthesis in landing demo only (`LunexChat.jsx`) |
| Embeddable web chat widget | verified | `/receptionist/:slug`; `test_embedded_chat_uses_only_public_facts…` |
| AI performs actions (book, capture lead, callback) via tools | absent | prompt forbids actions; regex suggests a form (`:1334-1344`) |
| Deterministic rules (hours, availability) used by AI | partial | hours/closures injected as facts; booking rules enforced only on form submit |
| Post-conversation extraction → contact/lead/task | partial | manual "Draft lead" button, owner reviews (`:1303-1327`) |
| AI disclosure locked | absent | — |
| Voice provider (Retell/Vapi), webhooks, tools, transfer | absent | landing copy says "planned" |
| Phone numbers, forwarding verification | absent | — |
| Email notifications (lead, booking, digest) | absent | only reset mail |
| SMS confirmations / owner alerts | absent | — |
| Usage metering, Stripe billing | absent | — |
| Onboarding flow (6 steps) | partial | 3-item "Set up your receptionist" checklist on Overview |
| Events outbox, SSE realtime | absent | — |
| Job runner / worker | partial | one asyncio retention loop in `lunex_server` lifespan |
| Audit log | absent | — |
| Workspace JSON export | verified | `:1134-1164`; test |
| Transcript deletion, opt-in retention | verified | `:1118-1207`; tests |
| Contact erasure cascade, per-type retention | absent | — |
| Rate limits on auth/public/chat | verified | `:216-235`; test |
| Tenant isolation test over all routes (table-driven) | partial | per-feature isolation tests; not table-driven over all routes |
| CSP / framing / health / readiness | verified | `lunex_server.py`; 6 tests |
| Backups (snapshot/restore) | verified | `lunex_backup.py`; 2 tests; not scheduled, no offsite |
| Monitoring, Sentry, structured logs | absent | `logging` warning in one place |
| Deployment (Caddy, Docker Compose, CI) | absent | Caddy smoke test claimed in `PRODUCT_STATUS.md`, no artefact in repo |
| FR/EN UI | partial | landing + chat only; workspace English only |
| Design system / tokens / routed shell | absent | one component with tab buttons; legacy tokens in `index.css` |
| Reports page (P1) | partial | Activity tab: counts, daily bars, reply timing |
| Calendar sync, Slack/WhatsApp/HubSpot/Zapier (P1–P2) | absent | landing labels them "planned" |

## 14. Disagreements with the blueprint

Factual corrections (blueprint vs code):

1. **04 §17.3 `sessions` row:** "Store a digest, not the raw token (today the raw token is the PK)". The code already stores `sha256(token)` (`api/lunex.py:313`, `workspace_account` hashes the cookie before lookup). Migration 11 step "Hash existing session tokens into `sessions.token_digest`" must **not** hash them again, or every user is logged out (acceptable) or, worse, the lookup double-hashes. Rename the column only.
2. **03 §15 manage link:** "expires at the appointment's end … already implemented". It does not expire (`booking_management` has no expiry; `view` works forever). Treat expiry as new BE work.
3. **03 §12 invites:** "7-day expiry … existing flow". Code uses 24 h (`api/lunex.py:458`).
4. **02 §11.1:** "two custom script fonts" in the landing. They are in `web/public/` but not used by any CSS or component.
5. **04 §17.9:** "WAL mode … the existing booking transaction already relies on this". The DB runs in rollback-journal mode; the booking transaction relies on `BEGIN IMMEDIATE`, not WAL. Turning on WAL is new work (BE) and should come with a test that readers do not block during a write.
6. **04 §17.1:** "`require(...roles)` check … ~L193–201". The function is `workspace_account(connection, token, roles)` at `api/lunex.py:191-202`. Line references in the blueprint drift as soon as the split happens; tasks should cite function names.
7. **04 §17.3.1 step 14:** "Map free-text `status` onto the stage enum". `status` is already a closed enum in the API (New, Qualified, Contacted, Booked, Converted, Lost); the mapping is deterministic, not free text. Proposed map: New→new, Qualified→new (+`qualified=1`), Contacted→contacted, Booked→visit_planned, Converted→won, Lost→lost.
8. **04 §17.11:** "Session cookies `SameSite=Lax`". Code uses `Strict`. Lax is needed for links from emails to open the app signed in; agree with the change, but note it weakens CSRF protection, so the `Origin` check must become always-on (SEC).
9. **04 §17.1 "Leave `dentai/` alone. Do not import it into Lunex."** Lunex already imports `dentai.config` (`api/lunex.py:27`), and the dev server is the legacy `api/main.py`. I recommend going further than the blueprint: remove the legacy code from the main branch after tagging it (AUD-005/007/008), because "leave it alone" keeps 94 % of the test suite and 60 % of the JS bundle on a product nobody is building, and every agent must reason around it. This needs the user's confirmation (notes D1).
10. **Conventions conflict (BRIEF vs blueprint):** the BRIEF says timestamps are "UTC ISO-8601"; blueprint 04 §17.3 says "UTC epoch seconds" and the code uses epoch integers. I recommend: epoch integers in the DB (as today), ISO-8601 with offset in the API. Lead to decide.
