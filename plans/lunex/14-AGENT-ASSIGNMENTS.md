# 14 · Agent assignments and file ownership

How implementation work is split between coding agents (or between sessions of one developer) so that parallel work never edits the same files. Task-level assignment is the `workstream` column in [12](12-IMPLEMENTATION-TASKS.md) and [20](20-PROGRESS-TRACKER.md); this file defines the lanes, the ownership rules and the model to use for each kind of work.

## 1. Lanes (one writer per lane at a time)

| Lane | Owns (write access) | Workstreams that write here | Notes |
|---|---|---|---|
| **CORE** | `lunex/app.py`, `lunex/deps.py`, `lunex/router_v1.py`, `lunex/router_legacy.py`, `lunex/core/*` (db, migrate, ids, clock, errors, pagination, idempotency, events catalogue, jobs, capabilities) | BE (AUD for the initial split) | Hot lane. Strictly sequential. Other lanes request changes through a task, never edit directly. |
| **LEGACY** | `api/lunex.py`, `api/lunex_server.py`, `api/main.py`, `dentai/` | AUD, then BE adapters | One writer at a time until BE-035 retires the legacy routes. |
| **AUTH** | `lunex/auth/`, `lunex/team/`, `lunex/workspaces/` | BE, then SEC hardening | SEC tasks start only after the BE task for the same module is merged. |
| **RECORDS** | `lunex/contacts/`, `lunex/interactions/`, `lunex/leads/`, `lunex/tasks/`, `lunex/notes/` | BE | WF adds behaviour through `lunex/workflows/` hooks, not by editing these modules. |
| **BOOKING** | `lunex/booking/` | BE only | Everyone else calls `engine.reserve/move/cancel`. Any change needs the concurrency tests in QA. |
| **WORKFLOWS** | `lunex/workflows/`, `config/templates/`, `config/demo/` | WF | Template JSON and seed data live here. |
| **AI** | `lunex/ai/` (runtime, tools, guards, extraction, summaries, knowledge retrieval), `eval/` scenarios | AI | Tools call services from RECORDS/BOOKING; they never write SQL. |
| **RECEPTIONIST** | `lunex/receptionist/` (config schema, versions, compile, publish), `lunex/knowledge/` (import) | ONB | Compiles structured settings into the AI runtime config consumed by AI. |
| **VOICE** | `lunex/voice/`, `lunex/notifications/providers/` | VOX | Provider adapters behind one interface. |
| **INTEGRATIONS** | `lunex/integrations/`, `lunex/worker/handlers/webhooks*` | INT | Consumes the `events` outbox; never writes core tables. |
| **SECURITY/OPS** | `lunex/core/security.py`, `lunex/core/ratelimit.py`, `lunex/privacy/`, `lunex/ops/`, `deploy/`, CI security jobs | SEC | `core/security.py` and `ratelimit.py` are the only CORE files SEC owns. |
| **MIGRATIONS** | `lunex/migrations/` | every backend lane, **by number range** (see 17 §amendment 2) | Two agents may add migrations in parallel only in different ranges. |
| **DESIGN SYSTEM** | `web/src/design/` (tokens, theme, primitives, composites) | UX | Pages import from here; they don't fork components. |
| **APP SHELL** | `web/src/app/` (router manifest, layouts, guards, providers), `web/src/api/`, `web/src/lib/` (i18n runtime, formatters) | FE | Route manifest edits are serialized: a feature lane adds one line through the FE lane, or registers through its own `routes.ts` that the manifest imports. |
| **FEATURES** | `web/src/features/{home,inbox,leads,contacts,calendar,tasks,settings-core}/` → FE; `{onboarding,receptionist,knowledge}/` → ONB; `settings/integrations/` → INT; `ops/` → PRD/SEC; `public/{manage,booking,widget}` → FE | as listed | Each feature folder has one owner. i18n strings live in per-feature namespaces to avoid catalogue conflicts. |
| **TESTS** | `tests/<lane>/` → the lane's owner; `tests/matrix/`, `tests/e2e/`, `tests/perf/`, CI workflow files → QA | as listed | QA owns the cross-cutting suites and CI; lanes own their unit/integration tests. |
| **PLANS** | `plans/lunex/` | lead only | Agents report status; the lead updates 20. |

## 2. Parallel-work rules

1. **One writer per lane.** Two coding agents may run at the same time only if their tasks are in different lanes (or in MIGRATIONS with different number ranges).
2. **Contracts before code.** A task that adds or changes an endpoint, event, table or capability first updates [16](16-API-CONTRACTS.md) or [17](17-DATABASE-SCHEMA.md) (lead approves), then implements.
3. **Hot files are serialized:** `api/lunex.py`, `lunex/core/*`, `lunex/router_v1.py`, the web route manifest, `package.json`, `requirements.txt`, CI workflow files.
4. **Branch per task**, named after the task ID (`be-017-booking-engine`); merge only with CI green and the task's acceptance criteria checked.
5. **Dependency gate:** a task starts only when every ID in its `Depends on` column is `done` in 20.
6. **Cross-lane needs** become a new task in the owning lane, never an edit across the boundary.

## 3. Recommended parallel streams (after Phase 1 core lands)

| Stream | Lanes | Can run alongside |
|---|---|---|
| S1 · Records & booking API | RECORDS, BOOKING, MIGRATIONS 0001–0199 | S2, S3, S4 |
| S2 · Design system & app shell | DESIGN SYSTEM, APP SHELL | S1, S3, S4 (uses MSW mocks from 16 until S1 lands) |
| S3 · AI runtime & tools | AI | S1 (against the engine interface), S2 |
| S4 · Workflows & templates | WORKFLOWS, MIGRATIONS 0200–0299 | S1, S2, S3 |
| S5 · Receptionist config & onboarding | RECEPTIONIST, ONB features | after S1 core entities and S2 shell |
| S6 · QA suites & CI | TESTS (cross-cutting) | all; matrix suites must exist before S1 merges new endpoints |
| S7 · Security hardening | SECURITY/OPS, AUTH (after BE) | S2–S5 |

Phase 0 and the CORE/LEGACY work at the start of Phase 1 are **sequential** — nothing else runs until the package split and baseline migration are merged (critical path in [13](13-DEPENDENCY-GRAPH.md)).

## 4. Which model runs which work (cost rule)

| Work | Model | Why |
|---|---|---|
| Mechanical edits, renames, moving code, writing fixtures/seed data, extracting tables, updating the tracker | **Haiku** | Cheap; low judgment. |
| Implementing a single well-specified task (one lane), writing its tests | **Sonnet** | Default for coding tasks. |
| CORE/LEGACY split, booking engine changes, AI guardrails, tenant isolation, security reviews, cross-lane contract changes, plan consolidation | **Opus** | High blast radius; needs the strongest judgment. |

Run at most **3 coding agents at once**, each in its own git worktree, and never two in the same lane. Agents read the task in 12 and the relevant plan section only — not the whole repository.

## 5. Workstream summary

Task counts and effort per workstream and slice are generated in [13](13-DEPENDENCY-GRAPH.md) §4 and [20](20-PROGRESS-TRACKER.md).
