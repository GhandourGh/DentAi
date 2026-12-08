# 05 · Backend and database plan (BE)

Author: Agent 4, Backend and Database Architect. Date 8 December 2026. Evidence labels: **[REPO]** seen in this repo, **[BP]** blueprint `reports/lunex-blueprint/04-technical-and-roadmap.md` §17, **[REC]** my recommendation. Companion drafts (merged into `15-…`/`16-API-CONTRACTS.md` and `17-DATABASE-SCHEMA.md` by the lead): `_work/draft-16-API-CONTRACTS.md`, `_work/draft-17-DATABASE-SCHEMA.md`. Tasks: `_work/tasks-BE.json` (39). Notes for other agents: `_work/notes-BE.md`.

Package name used below: `lunex/` (top-level, as created by AUD-015). WF, SEC and the blueprint write `api/lunex/`; this is a path substitution, see notes (conflict C1).

---

## 1. Current implementation assessment

Source: audit `01-REPOSITORY-AUDIT.md` §1.5–1.8, plus spot checks of `api/lunex.py` (route list, `db()`, `workspace_account`, `overlaps`). [REPO]

| Area | State today | Verdict |
|---|---|---|
| Module shape | One 1,446-line module, 88 top-level defs, 46 routes at `/api/lunex/*`, sync handlers, SQL inline, schema strings concatenated | Split is AUD-014…020 (behaviour-preserving). BE starts after AUD-015 and adds the layering below |
| Database | SQLite, `sqlite3.connect(timeout=5)`, `foreign_keys=ON`, **journal mode `delete`, no WAL, no `busy_timeout` pragma** | Turn on WAL + pragmas (BE-002) |
| Migrations | `PRAGMA user_version` + `executescript` of `CREATE … IF NOT EXISTS`, per-process lock, schema v10. No ALTER, no data steps, no record of what ran | Replace (BE-001) |
| Tenant column | `business` (not `workspace_id`); `owners.business` binds one account to one business | Rename + memberships (BE-006) |
| IDs / time | `token_urlsafe(24)` unprefixed; integer UTC epoch seconds | Keep epoch storage; prefixed sortable ids for new rows |
| Auth | scrypt, 7-day absolute session, token stored as SHA-256 digest, role read per request | Keep mechanism, extend columns (BE-006/007) |
| Booking | Atomic overlap check in `BEGIN IMMEDIATE`, business-wide capacity of 1, statuses `confirmed`/`cancelled`, manage key never expires | Preserve; generalise capacity (BE-019) |
| Eventing / jobs | None. One hourly retention task in the `lunex_server` lifespan | Outbox + job runner (BE-023, BE-025) |
| Audit / notifications / contacts / tasks | None | New |
| Rate limit | SQLite table, per-scope per-IP-hash, 1,024-subject breaker | Keep; fix with SEC |
| Error shape | FastAPI `{"detail": …}`, English only | `{error:{code,message,details}}` FR/EN (BE-004) |

What is good and must survive the work: tenant isolation by construction, `BEGIN IMMEDIATE` around every check-then-write, digest-only storage of secrets, race-safe login/reset, the concurrency tests.

## 2. Relevant repository files

`api/lunex.py` (routes, schema, auth, booking), `api/lunex_server.py` (app, headers, `/healthz`, `/readyz`, retention lifespan task), `api/lunex_mail.py` (TLS SMTP), `api/lunex_backup.py` (online snapshot + restore), `tests/test_lunex.py` (20), `tests/test_lunex_server.py` (6), `tests/test_lunex_backup.py` (2), `tests/test_lunex_mail.py` (1), `tests/conftest.py`. Spot-checked lines: `db()` 150–172, `workspace_account` 191–202, `rate_limit` 216–235, `normalize_contact` 614, `overlaps` 809–813, slots 827–843, `confirm_public_booking` 863–891, `change_managed_booking` 945–975, `save_appointment` 978–1014.

## 3. Existing functionality to preserve, and exactly where each piece moves

"Moves" = file/function destination after AUD-015…020 and the BE tasks. Behaviour is unchanged unless the Change column says so. Each move keeps its existing test green (tests are ported, never deleted, until the legacy route is removed in BE-035).

| # | Behaviour | Today | Moves to | Change |
|---|---|---|---|---|
| P1 | **Atomic overlap check** (check + insert in one `BEGIN IMMEDIATE`) | `overlaps()` 809, `save_appointment`, `confirm_public_booking`, `change_managed_booking` | `lunex/booking/engine.py`: one function `reserve(tx, …)`; the three callers become thin. `lunex/booking/rules.py` holds the pure predicate | Predicate gains capacity group, assignee, buffers (BE-019). Single-writer lock remains the guarantee on SQLite; Postgres plan in §5.8 |
| P2 | Slot generation, DST handling, closed dates, lead time | `public_slots` 827–843 | `lunex/booking/availability.py` (pure, no DB) | Reads a `BookingPolicy` (types, buffers, hours) instead of the single profile service |
| P3 | Optimistic reschedule (`expected_starts`) | `change_managed_booking` | `lunex/booking/manage.py` | Adds `expected_version`; same 409 |
| P4 | Manage-booking links (digest only, key in URL fragment, POST body) | `booking_management`, 904–975 | `lunex/booking/manage.py`, table kept | Expiry at appointment end + 24 h (audit S9); regenerate endpoint |
| P5 | **Sessions** (scrypt, digest in DB, role per request, revocation on remove/reset) | `workspace_account`, `issue_session`, `/login`, `/logout` | `lunex/auth/sessions.py`, `lunex/auth/passwords.py`, `lunex/deps.py` (`Ctx`) | Table rebuilt with `id`, `last_seen`, `user_agent`, `workspace_id`; **existing digests are copied, so nobody is logged out** |
| P6 | Invites (digest, 24 h, email must match) | `team_invites`, 455–504 | `lunex/team/invitations.py`; table → `invitations` | Admin may invite staff; response never returns key in B (emailed) |
| P7 | Password reset (digest, 30 min, 60 s cool-down, revokes sessions, change notice) | 394–438, `api/lunex_mail.py` | `lunex/auth/recovery.py`; mailer → `lunex/notifications/providers/smtp.py` (keeps TLS-only rule) | Uses the notification pipeline once BE-028 lands; same tests |
| P8 | Rate limits in SQLite | `rate_limit()` | `lunex/core/ratelimit.py` | Same table; SEC fixes proxy/breaker issues |
| P9 | Privacy export allowlist, transcript delete that keeps bookings, opt-in retention | 1107–1200 | `lunex/privacy/` ; purge becomes job `retention.purge` | Generalised to `retention_policies` (BE-031) |
| P10 | CSV export formula guard | 782–784 | `lunex/leads/export.py` | Roles widened to admin (PRD) |
| P11 | Backup/restore CLI, integrity checks, token revocation on restore | `api/lunex_backup.py` | `lunex/ops/backup.py`, `python -m lunex.ops.backup` | Revokes `sessions` (new name), takes pre-migration snapshot, scheduled by job runner (BE-032) |
| P12 | `/healthz`, `/readyz`, headers, origin check | `api/lunex_server.py` | `lunex/app.py` (+ `lunex/ops/health.py`) | `/readyz` adds worker heartbeat and migration version |
| P13 | Lead-draft extraction guard ("contact must appear in customer's words") | 1303–1345 | `lunex/receptionist/drafts.py` (AI-owned from here) | BE only supplies `contacts.resolve_or_create` |
| P14 | Tenant isolation tests (404 cross-tenant) | `tests/test_lunex.py` | stay; SEC-004 generalises | — |

## 4. Missing functionality (BE scope)

Memberships/explicit owner, workspaces with slug/industry/hours, contacts with dedupe, interactions + transcript segments, tasks, notes, audit log, events outbox, job runner, SSE, notification store and delivery pipeline, retention policies, usage ledger, operators, idempotency keys, `/api/v1` surface, `GET /me` capabilities, cursor pagination, FR/EN errors, email verification, contact merge, support-access grants. Detailed in §7 and the drafts.

## 5. Proposed architecture

### 5.1 Decisions at a glance

| Question | Decision | Why |
|---|---|---|
| SQLite vs Postgres, Milestone A | **SQLite in WAL mode** | One-command local showcase, zero infra, existing tests and booking lock depend on it [BP §17.9] |
| SQLite vs Postgres, Milestone B | **SQLite (WAL) + 15-minute snapshots + encrypted offsite copy for the pilot (≤ ~20 workspaces); Postgres only on a trigger** (§5.9) | Matches blueprint; one solo dev; migration cost stays low because of portability rules. Re-decide at the B go-live gate, not before |
| Migration framework | **Own ~200-line runner** over numbered `.sql`/`.py` files, `schema_migrations` table, one transaction per migration, pre-migration snapshot | Alembic needs SQLAlchemy models we do not have; SQLite ALTER limits need a table-rebuild helper either way; the repo already writes raw SQL |
| Layering | `routes → services → repositories`, one directory per domain | Services are called in-process by routes, AI tools, voice gateway and workers: one code path per business action |
| Multi-tenancy | Path `/w/{ws}` → `Ctx` → `Scoped` repositories → composite FKs → SQL static guard → table-driven cross-tenant test (Postgres RLS later) | Defence in depth; the first two make a mistake hard, the rest make it visible |
| Record model | Contact (deduped by identifiers) → Interactions → Lead / Appointments / Tasks / Notes | Blueprint decision 1 |
| Config versioning | `receptionist_versions` table created by BE migration 0015, logic and endpoints owned by ONB | One migration timeline, one owner of the table's behaviour |
| Eventing | Transactional outbox `events`; dispatcher fans out to `jobs`; SSE reads `events` | Atomic with the change; multiple independent consumers without a broker |
| Jobs | DB-backed `jobs` table, worker `python -m lunex.worker`, `LUNEX_WORKER=inline` runs it as a thread for dev/showcase | Zero extra processes for a solo dev; same code in prod |
| Time | Storage: UTC epoch seconds INTEGER. API: ISO-8601 `…Z`. Appointments also expose `timezone` of the workspace | Repo + blueprint; conversion only at the API edge |
| IDs | New rows: `<prefix>_<ULID>` (e.g. `ct_01J…`); migrated rows keep their old ids | Sortable, greppable, prefix prevents type confusion |

### 5.2 Layered package layout

```mermaid
flowchart TB
  subgraph edge["HTTP edge (lunex/app.py)"]
    MW["middleware: request_id, CSRF/origin, headers, body cap"]
    R1["/api/v1 routers"]
    R0["/api/lunex legacy adapter (until BE-035)"]
    SSE["SSE stream"]
  end
  subgraph deps["lunex/deps.py"]
    CTX["Ctx(user_id, workspace_id, role, caps)\nrequire(capability)"]
  end
  subgraph dom["domain packages"]
    AUTH["auth · team"]
    CON["contacts"]
    INT["interactions (inbox)"]
    LEAD["leads"]
    BOOK["booking (availability, engine, manage)"]
    TASK["tasks · notes"]
    NOTIF["notifications"]
    PRIV["privacy"]
    OPS["ops (operators)"]
    RX["receptionist (ONB/AI)"]
  end
  subgraph core["lunex/core"]
    TX["db.py: connect, Tx, Scoped"]
    EV["events.py: emit()"]
    AU["audit.py: record()"]
    JB["jobs.py: enqueue()"]
    NM["normalize.py · ids.py · clock.py · errors.py"]
  end
  subgraph worker["lunex/worker (same codebase)"]
    DISP["dispatcher"]
    RUN["job runner + scheduler"]
    H["handlers: workflow, notify, extract, retention, backup"]
  end
  DB[("SQLite WAL")]
  MW --> R1 & R0 & SSE
  R1 & R0 --> CTX --> dom
  dom --> core --> DB
  worker --> dom
  worker --> core
  SSE --> DB
```

Rules (enforced by review and by a small import-lint test, BE-002):

1. `routes.py` parses/validates, calls **one** service function, shapes the response. No SQL, no business rules.
2. `service.py` functions take `(ctx: Ctx | SystemCtx, tx: Tx, …)`. They enforce rules, call repositories, call `events.emit`, `audit.record`, `jobs.enqueue` **inside the caller's transaction**. They never open their own connection, never call a provider (network) while holding a write transaction.
3. `repo.py` classes are `Scoped(tx, workspace_id)`: every method on a tenant table binds `workspace_id`. Raw SQL on tenant tables outside repos is allowed only in migrations, the worker with an explicit `workspace_id`, and `lunex/ops/`.
4. Pure rule modules (`booking/rules.py`, `booking/availability.py`, `core/normalize.py`, WF's `workflows/rules/*`) import nothing from the DB layer.
5. Tests monkeypatch via module attributes (`settings.DB`, `clock.now`, provider registry), as the audit prescribes, so the 29 existing tests keep working through the split.

Directory (BE-owned parts; other agents add their own domain directories):

```
lunex/
  app.py  deps.py  router_v1.py  router_legacy.py
  core/    settings.py db.py migrate.py ids.py clock.py normalize.py errors.py
           pagination.py idempotency.py events.py audit.py jobs.py ratelimit.py security.py capabilities.py
  auth/    passwords.py sessions.py recovery.py verification.py routes.py service.py
  team/    invitations.py service.py routes.py
  workspaces/ service.py repo.py routes.py home.py search.py settings.py
  contacts/   repo.py service.py routes.py merge.py
  interactions/ repo.py service.py routes.py ingest.py
  leads/      repo.py service.py routes.py export.py
  booking/    rules.py availability.py engine.py manage.py policy.py ics.py routes.py
  tasks/  notes/  notifications/ (rules.py planner.py sender.py templates/ providers/)
  privacy/  ops/ (backup.py health.py operators.py routes.py)
  worker/     __main__.py runner.py scheduler.py dispatcher.py handlers/
  migrations/ 0010_baseline.py 0011_… (see §5.6)
  testing/    factories.py v10_fixture.py
```

### 5.3 Multi-tenant enforcement

```mermaid
flowchart LR
  U["URL /w/{slug}"] --> D["deps.ctx: cookie → sessions → users → memberships(slug)\n(one query; 404 if not a member)"]
  D --> C["Ctx(workspace_id, role, caps)"]
  C --> S["service(ctx, tx)"]
  S --> R["Scoped repo: WHERE workspace_id = ctx.workspace_id"]
  R --> FK["composite FKs (workspace_id, x_id) → parent(workspace_id, id)"]
  FK --> G["SEC-003 static SQL guard · SEC-004 cross-tenant matrix test"]
```

- The workspace is selected **only** by the path slug and verified against the membership; ids in bodies or queries are never trusted for scoping. Cross-tenant ids return **404**, never 403.
- Composite foreign keys on every link between tenant tables (`appointments(workspace_id, contact_id) → contacts(workspace_id, id)`) mean even a buggy service cannot attach another tenant's contact. Parent tables carry `UNIQUE (workspace_id, id)`. [REC]
- Public (caller) routes resolve the tenant from the unguessable link (`intake_links.slug`) and thereafter use the same `Scoped` repos with a `PublicCtx`.
- Workers carry `workspace_id` in the job payload and build a `SystemCtx(workspace_id, actor='system')`; a job without a workspace id may only touch platform tables.
- Postgres later: row-level security with `SET LOCAL app.workspace_id` as a second wall (SEC-owned) [10 §tenant].

### 5.4 Unified record model and contact dedupe

```mermaid
flowchart LR
  CH["channel input (chat, form, simulated call, staff)"] --> RC["contacts.resolve_or_create(phone, email, name)"]
  RC --> CT[(contacts)]
  RC --> ID[(contact_identifiers)]
  CH --> IA["interactions.create (idempotent on provider+call id)"]
  IA --> TS[(transcript_segments)]
  IA -->|extraction / staff| LD["leads.open_or_update (one open lead per contact + service_key)"]
  IA --> AP["appointments (via booking engine)"]
  IA --> TK["tasks"]
  IA --> EV["events (same tx)"]
```

`resolve_or_create` runs inside a write transaction:
1. Normalise: phone → E.164 with `phonenumbers` using the workspace `country` (FR default; accepts `06 12 34 56 78`, `+33 6…`, `0033…`, `+33 (0)6…`); email → NFKC, trimmed, lower-cased. Invalid or withheld numbers produce **no identifier** (contact is name-only, `phone_masked=1` when the provider said "withheld").
2. Look up `contact_identifiers (workspace_id, kind, value)`. Phone match wins over email match.
3. If phone and email point to **different** contacts: use the phone contact, do not auto-merge, emit `contact.merge_suggested` (staff decide, BE-038).
4. If none: insert contact + identifiers. The unique index is the backstop: on `IntegrityError` re-select (two simultaneous calls from one number yield one contact).
5. Staff-entered values never get overwritten by AI/automation (`contacts.name_source`: `staff` > `customer` > `ai`).

Leads: one **open** lead per `(contact_id, service_key)` (partial unique index on `COALESCE(service_key,'')`), replacing `UNIQUE(business, contact)`. A second job from the same customer for another service is a second lead.

### 5.5 Events, jobs and notifications

```mermaid
sequenceDiagram
  participant API as API request
  participant DB as SQLite
  participant D as Dispatcher job
  participant W as Worker runner
  participant H as Handlers (WF, notify, INT webhooks)
  API->>DB: BEGIN IMMEDIATE: change + events(INSERT) + audit_log + jobs(INSERT)
  API->>DB: COMMIT
  API-->>API: after_commit: wake worker (inline) / SSE poller
  D->>DB: SELECT events WHERE dispatched_at IS NULL
  D->>DB: INSERT jobs(kind='event.handle', dedupe_key='event:ID:consumer') per registered consumer; mark dispatched
  W->>DB: claim job (BEGIN IMMEDIATE, lock 60 s)
  W->>H: handler(ctx, payload)   (no tx held during network/LLM)
  H->>DB: short tx: effects + new events
  W->>DB: succeeded | retry run_after (backoff) | failed after 6
```

- **Outbox rule:** domain events are written in the same transaction as the change via `emit(tx, type, entity, data)`. Payloads contain ids and changed field names, **no PII** (so erasure never rewrites events). Envelope in the drafts (§17).
- **Delivery ownership:** BE owns the table, `emit`, the dispatcher, the consumer registry (`@on_event("lead.created", consumer="workflow")`) and retry/dead-letter. INT registers a consumer `webhooks` that writes its own delivery rows; WF registers `workflow`; the notification planner is BE's consumer.
- **Ordering:** events carry a global `seq`; per-entity order is **not** guaranteed across consumers, so handlers must be idempotent and read current state (WF already works this way).
- **SSE:** one shared poller per process reads `MAX(seq)` every 500 ms, wakes subscribers; each connection streams `{seq,type,entity}` only; the client refetches (no data on the stream).
- **Job runner:** `jobs` claimed with an immediate transaction; lock 60 s with heartbeat extension; exponential backoff (5 s, 20 s, 80 s, 5 min, 20 min, 1 h), 6 attempts, then `failed` (dead letter, visible in `/ops`). `dedupe_key` makes enqueue idempotent (also used for WF `run_after` reminders and cancel-by-key). Pools: `default` (4 threads), `llm` (1 thread, matches the Ollama semaphore of 2 minus chat). Scheduler: code-declared periodic kinds (`retention.purge` hourly, `backup.snapshot` every 15 min, `jobs.reap` 1 min, `events.prune` daily, `usage.rollup` daily) enqueue with `dedupe_key = kind:time-bucket`.
- **Modes:** `LUNEX_WORKER=inline` (dev and Milestone A: thread inside the API process), `external` (prod: `python -m lunex.worker`), `off` (tests, which call `run_pending()` synchronously).
- **Notifications:** WF/others emit `notification.requested {template, to, data, dedupe_key}`. The planner (BE consumer) resolves recipients through `notification_rules` + per-membership prefs, writes in the same transaction one `notifications` row per in-app recipient and one `notifications_sent` row per `(event, channel, recipient, template)` (unique ⇒ no duplicate on retry), then enqueues `notification.send`. The sender calls the channel provider (email: SMTP now, provider later; SMS: VOX adapter; in-app: marks sent). Failure writes `status='failed'` + `error`, retried by the job; permanent failure raises `notification.failed`.

### 5.6 Migration framework and path

- Files `lunex/migrations/NNNN_name.sql` (portable SQL) or `.py` (`def up(conn, ctx)` for data steps, no app imports except `core`). Header comment: `-- owner: BE | requires: 0011 | risk: rebuild`.
- Table `schema_migrations(version, name, checksum, applied_at, duration_ms, app_version)`. A changed checksum on an applied migration is a startup error (never edit applied migrations).
- Apply = ascending order of all unapplied files; each in one `BEGIN IMMEDIATE` transaction; a `requires` header is checked, so a late migration from another workstream cannot run before its prerequisite. Number ranges per owner to avoid collisions: **BE 0010–0099, ONB 0100–0199, WF 0200–0299, VOX 0300–0399, SEC 0400–0499, INT 0500–0599, cleanup 0900+**.
- **Baseline:** a database with `PRAGMA user_version = 10` and no `schema_migrations` is stamped `0010_baseline` without running it; an empty database runs `0010_baseline` (creates the exact v10 schema) and then 0011+. A v10-fixture builder (BE-005) is the test input for every migration.
- Before applying any pending migration on a non-empty DB the runner calls the online-backup API to `backups/pre-<version>-<ts>.sqlite3` (disable with `LUNEX_MIGRATE_NO_SNAPSHOT=1` in tests). `python -m lunex.migrate status|up|check` exist; `check` verifies checksums and that the live schema matches `schema_snapshot.sql` (generated, committed).
- `rebuild_table(conn, name, new_ddl, copy_sql)` helper implements the SQLite 12-step rebuild (foreign keys off inside the migration transaction via `PRAGMA defer_foreign_keys`, then `foreign_key_check`).
- **Expand/contract:** 0011–0015 only add/rename; legacy tables are kept renamed `legacy_*` until **0900_drop_legacy** (after one release and a verified backup).
- Order and content: see the table in `draft-17-DATABASE-SCHEMA.md` §Migration path. Summary: 0011 identity (rename `businesses→workspaces`, `owners→users`, `memberships`, `invitations`, `sessions` rebuild, column `business→workspace_id` everywhere), 0012 contacts, 0013 interactions + backfill, 0014 leads/appointments, 0015 receptionist_versions DDL, 0016 tasks/notes, 0017 events/jobs/idempotency, 0018 audit_log, 0019 notifications, 0020 retention/deletion/usage, 0021 operators, 0900 drop legacy.

### 5.7 API surface

`/api/v1` as in the drafts: `/auth/*`, `/me`, `/w/{ws}/…`, `/public/…`, `/ops/…`, `/healthz`, `/readyz`. Legacy `/api/lunex/*` stays byte-identical through the split and is served by thin adapters over the same services until the frontend has moved (BE-035 removes it and runs a route-parity test while it lives). Conventions: cursor pagination `{data,next_cursor}`, `Idempotency-Key` on creating POSTs, `If-Match`/`expected_version` optimistic concurrency, errors `{error:{code,message,details,request_id}}` with FR/EN messages chosen by `Accept-Language` (default `fr`). Handlers stay **synchronous** (`def`, FastAPI threadpool) because the DB layer is synchronous; only SSE is async, and it reads through `run_in_threadpool`.

### 5.8 Booking engine v2 (what changes, what stays)

Stays: check and write in one `BEGIN IMMEDIATE`; half-open intervals; optimistic `expected_starts`; DST-ambiguity skipping; staff and public paths call the same function.

Changes (BE-019):

| Concern | Rule |
|---|---|
| Which rows count | `status = 'confirmed'` only. `requested` does **not** hold capacity (WF §5.4) |
| Capacity group | Frozen on the row at booking: `capacity_group` (default `'default'`). `per_assignee` types use `assignee:<user_id>` (or `unassigned`), `pooled` types use `pool:<type_key>`, legacy/no policy uses `default` (= today's business-wide 1) |
| Capacity | Allowed when `COUNT(overlapping confirmed rows in the same group) < max_concurrent` (1 for per-assignee) |
| Buffers | Row stores `blocks_from = starts − buffer_before`, `blocks_until = ends + buffer_after`; overlap test uses these columns; `starts/ends` stay the customer-visible times |
| Policy source | `BookingPolicy` resolved by `policy_for(tx, workspace_id, type_key)` from the **published** receptionist version `rules.booking` (types, durations, buffers, lead time, horizon, per-day max, eligible assignees, capacity) with fallback to a default derived from the old profile. Staff may override with an admin-only `override_rules` flag, audited |
| Errors | `409 slot_taken` (+ up to 3 nearest free slots in `details.suggestions`), `409 version_conflict`, `422 outside_hours`, `422 closed_day`, `422 too_soon`, `422 beyond_horizon`, `422 max_per_day` |
| Postgres equivalent | Max-concurrent 1 groups: `EXCLUDE USING gist (workspace_id WITH =, capacity_group WITH =, tstzrange(blocks_from, blocks_until) WITH &&) WHERE (status='confirmed')`. Pooled groups (n>1): `pg_advisory_xact_lock(hashtext(workspace_id||capacity_group))` then count. The service already isolates this in `engine.reserve` |

### 5.9 SQLite → Postgres: portability rules and triggers

Rules now (so the move stays about a week): standard SQL only; no SQLite-specific functions outside `core/dialect.py` (JSON access, `strftime`, `INSERT OR IGNORE` → `ON CONFLICT DO NOTHING`); `RETURNING` allowed; booleans as `INTEGER CHECK IN (0,1)`; JSON as TEXT with `json_valid` check; every uniqueness rule is an index; no reliance on rowid; write transactions only through `Tx(write=True)`; no ATTACH.

Move when **any** holds (blueprint §17.9 plus two): >20 live workspaces; a second API process or a worker on another host; write-lock wait p95 > 50 ms; DB > 5 GB; second engineer; **RPO < 15 minutes demanded by a customer contract**; operator needs read replicas for the ops console. BE-037 prepares the rehearsal; it does not run in production.

### 5.10 Audit log

Append-only table written by `audit.record(tx, actor, action, target, diff, reason)` in the caller's transaction. SQLite triggers reject `UPDATE`, and `DELETE` of rows younger than 12 months (the retention job deletes older rows). `diff_json` is built from an allowlist per target type (no passwords, tokens, full transcripts, no free-text PII beyond ids and field names). The SEC-009 event catalogue defines actions; BE ships the writer, `GET /w/{ws}/audit` (owner, admin) and wiring for the mutations that exist when BE-026 lands.

## 6. Required changes

1. Land migration framework and DB layer before any schema work (BE-001/002). Everything else is a numbered migration.
2. Perform the `business → workspace_id` and `owners → users` rename once (BE-006) with a mechanical rewrite of all SQL inside the AUD-split modules; the 29 Lunex tests prove it.
3. Introduce v1 services domain by domain; legacy routes become adapters (BE-035), then disappear.
4. Add outbox + job runner before WF/VOX/INT/ONB consumers are written; they register handlers, not tables.
5. Remove ad-hoc background work (`lunex_server` lifespan retention loop) in favour of scheduled jobs.
6. Generate the OpenAPI document and a contract snapshot test so FE can generate its client (BE-036).

## 7. Dependencies on other agents

| Needs from | What | Task |
|---|---|---|
| AUD | `lunex/` package, `core/` skeleton, `tests` split, test seams as module attributes, `lunex_server` as the only server (AUD-003, 004, 006, 014–020) | all BE tasks start after AUD-015; BE-035 after AUD-020 |
| PRD | Capability catalogue (PRD-001) and matrix; appointment status enum decision (conflict C2) | BE-007, BE-017 |
| AI | Conversation runtime writes through `interactions.ingest` and `contacts.resolve_or_create`; extraction job writes lead/tasks through services; demo chat tables stay | BE-014, BE-015 |
| WF | Stage machine plugged into `leads.set_stage`; appointment status transitions into `booking.engine`; effects use BE services; `notification.requested` contract; booking policy shape | BE-018, 019, 027 |
| ONB | Config schema (`rules.booking`) and `receptionist_versions` logic; profile→v1 backfill as migration 0100+ | BE-019, BE-029 |
| VOX | `EmailProvider`/`SmsProvider` implementations; provider tables as their own migrations 0300+; webhook idempotency uses `interactions(provider, provider_call_id)` | BE-014, BE-028 |
| SEC | Static SQL guard, route permission registry, erasure cascade and its UI, session security (cookie flags, idle/absolute expiry), TOTP, offsite backups | BE-007, BE-031, BE-032, BE-033 |
| INT | Webhook delivery consumer on the outbox; no table changes in BE | BE-023 |
| FE | Consumes `/api/v1`, `/me` capabilities, SSE invalidation; handles `If-Match` and `Idempotency-Key` | BE-007, BE-024, BE-036 |
| QA | CI, frozen-clock utilities, E2E; BE supplies factories and fixtures | BE-005 |

## 8. Implementation tasks (summary)

Full detail in `_work/tasks-BE.json`. Pri P0–P3, MS = milestone, Cx = S/M/L.

| ID | Title | Pri | MS | Ph | Cx | Deps |
|---|---|---|---|---|---|---|
| BE-001 | Migration framework, baseline stamp, snapshot-before-migrate | P0 | A | 1 | L | AUD-015 |
| BE-002 | DB layer: WAL pragmas, `Tx`, `Scoped` repo, layering lint | P0 | A | 1 | M | BE-001 |
| BE-003 | Core primitives: prefixed ULIDs, clock, phone/email normalisation | P0 | A | 1 | M | AUD-015 |
| BE-004 | API conventions: error envelope FR/EN, cursor pagination, Idempotency-Key, `/api/v1` skeleton | P0 | A | 1 | M | BE-002, BE-003 |
| BE-005 | Test harness: v10 fixture DB, factories, migration test pattern | P0 | A | 1 | M | BE-001 |
| BE-006 | Migration 0011: workspaces, users, memberships, invitations, sessions | P0 | A | 1 | L | BE-001, BE-005 |
| BE-007 | RBAC: capability catalogue, `Ctx`, `/w/{ws}` resolution, `GET /me` | P0 | A | 1 | M | BE-006, BE-004, PRD-001 |
| BE-008 | Auth v1: signup, login, logout, sessions list/revoke, profile | P0 | A | 1 | M | BE-007 |
| BE-009 | Team and invitations v1 (admin manages staff) | P1 | A | 1 | M | BE-007 |
| BE-010 | Password recovery v1 | P1 | A | 1 | S | BE-008 |
| BE-011 | Migration 0012: contacts, identifiers, `resolve_or_create` | P0 | A | 1 | L | BE-006, BE-003 |
| BE-012 | Contacts API: CRUD, search, timeline, export, lookup | P0 | A | 2 | M | BE-011, BE-007 |
| BE-013 | Email verification (signup and invite) | P1 | B | 6 | M | BE-028, BE-008 |
| BE-014 | Migration 0013 + interactions service and idempotent ingest | P0 | A | 1 | L | BE-011 |
| BE-015 | Backfill legacy requests/chats into interactions; switch intake and public chat storage | P0 | A | 1 | L | BE-014, AI:chat runtime |
| BE-016 | Inbox API: views, state, assign, snooze, spam, bulk, delete | P0 | A | 2 | M | BE-014, BE-007 |
| BE-017 | Migration 0014: leads and appointments evolution | P0 | A | 1 | L | BE-011, BE-014 |
| BE-018 | Leads service and API (open-lead rule, stage hook, export) | P0 | A | 2 | M | BE-017 |
| BE-019 | Booking engine v2: capacity groups, buffers, policy, `requested` | P0 | A | 2 | L | BE-017 |
| BE-020 | Availability, public booking v1, manage links (expiry, regenerate) | P0 | A | 2 | L | BE-019 |
| BE-021 | Staff appointments API, calendar range, ICS builder | P0 | A | 2 | M | BE-019 |
| BE-022 | Tasks and notes (migration 0016, service, API) | P0 | A | 2 | M | BE-011, BE-014 |
| BE-023 | Event outbox: table, `emit`, dispatcher, consumer registry | P0 | A | 1 | M | BE-002, BE-025 |
| BE-024 | SSE stream per workspace | P1 | A | 2 | M | BE-023, BE-007 |
| BE-025 | Job runner, scheduler, worker process, heartbeat | P0 | A | 1 | L | BE-002 |
| BE-026 | Audit log (immutable table, writer, endpoint, wiring) | P0 | A | 1 | M | BE-007 |
| BE-027 | Notifications core: rules, prefs, in-app, planner, `notifications_sent` | P1 | A | 2 | L | BE-023, BE-025 |
| BE-028 | Notification delivery: sender job, provider interface, FR/EN templates, SMTP adapter | P1 | A | 2 | M | BE-027 |
| BE-029 | Migration 0015: `receptionist_versions` DDL and interaction links | P0 | A | 1 | S | BE-014 |
| BE-030 | Workspace settings, Home aggregate, global search, analytics port | P0 | A | 2 | M | BE-018, BE-021, BE-022 |
| BE-031 | Retention policies on the job runner; extended export; `deletion_requests` | P1 | A | 6 | M | BE-025 |
| BE-032 | Backup tool evolution and scheduled snapshots | P1 | A | 6 | M | BE-025, BE-006 |
| BE-033 | Operator backend: operators, ops auth, tenants, failed jobs | P1 | A | 6 | M | BE-025, BE-026 |
| BE-034 | Usage events ledger | P2 | A | 6 | S | BE-025 |
| BE-035 | Legacy `/api/lunex` adapters, parity test, drop legacy tables | P1 | A | 2 | M | BE-018, BE-021, FE migration |
| BE-036 | OpenAPI export and contract snapshot test | P1 | A | 2 | S | BE-004 |
| BE-037 | Postgres readiness rehearsal | P3 | B | 7 | L | BE-035 |
| BE-038 | Contact merge | P2 | B | 5 | M | BE-012 |
| BE-039 | Support-access grants | P2 | B | 6 | S | BE-033 |

## 9. Risks and blockers

| Risk | Mitigation |
|---|---|
| Rename `business→workspace_id` touches every SQL string while AUD is still splitting the module | BE-006 starts after AUD-020 (or after the AUD module it touches is split); hard dependency stated in the JSON. Alternative if AUD slips: add `workspace_id` as an alias via the new tables only (rejected: two names for one thing) |
| Two agents numbering migrations concurrently | Numeric ranges per owner + `requires` header + checksum check in CI |
| SQLite writer contention once worker, SSE poller and API share one file | WAL, 5 s busy timeout, short transactions, no network/LLM inside a transaction, LLM jobs in a 1-thread pool; measure p95 lock wait in BE-025 |
| Data migration corrupts the one local dev DB | Pre-migration snapshot is automatic; fixture-based migration tests per step; migrations idempotent |
| Appointment status enum disagreement (conflict C2) | Blocks BE-017; decision requested from the lead |
| Policy-from-published-config makes staff bookings depend on a publish | Documented; admin override flag; fallback default policy |
| `phonenumbers` dependency size (~5 MB) | Acceptable; pinned in AUD-009 |
| Event handlers assume order | Contract says no; WF handlers read state; test in BE-023 shuffles delivery |
| Idempotency table growth | 24 h TTL pruned by scheduler |
| SQLite `ALTER` limits during rename of tables referenced by FKs | Rebuild helper + `foreign_key_check`; tested on the v10 fixture and on a copy of the real `logs/lunex.sqlite3` |

## 10. Acceptance criteria (workstream level)

1. A copy of the current v10 database upgrades to head in one command with a snapshot taken first, no user logged out, all 29 Lunex tests green (ported where routes moved).
2. A new empty database reaches the same schema as an upgraded one (`migrate check` compares to `schema_snapshot.sql`).
3. Two parallel requests for the same slot produce one 201 and one 409 for: staff create, public booking, customer reschedule, and (new) per-assignee and pooled capacity cases.
4. The same phone typed in four formats, or the same email in two cases, resolves to one contact; two simultaneous first calls from one number create one contact.
5. Every domain mutation writes its event and audit row in the same transaction (kill-after-write test shows all or none).
6. A job that fails six times lands in `failed`; killing the worker mid-job lets another claim it after the lock expires; duplicate `dedupe_key` enqueues once.
7. Cross-tenant ids return 404 on every v1 route (table-driven test over the route registry).
8. FE can generate a client from `GET /api/v1/openapi.json`; the committed snapshot fails CI on an unreviewed contract change.
9. No handler holds a write transaction across a network or LLM call (lint + test).

## 11. Estimated complexity

39 tasks: 11 L, 23 M, 5 S → roughly 55–65 working days for one developer, of which about 30 days sit on the critical path to a usable Milestone A foundation (BE-001…006, 011, 014, 017, 019, 023, 025). Milestone B items (BE-013, 037, 038, 039 and the provider side of 028) add about 8 days.

## 12. Recommended implementation order

1. After AUD-015: BE-001 → BE-002/003 in parallel → BE-004, BE-005.
2. BE-006 (needs the split modules) → BE-007 → BE-008 → BE-009/010.
3. BE-025 + BE-023 + BE-026 early (every later service emits events, audit and jobs).
4. BE-011 → BE-014 → BE-029 → BE-015 → BE-016/BE-012.
5. BE-017 → BE-019 → BE-018/BE-020/BE-021 → BE-022.
6. BE-024, BE-027 → BE-028, BE-030, BE-036.
7. BE-031…034 (platform ops), BE-035 (retire legacy) when FE has moved.
8. B: BE-013, BE-038, BE-039, BE-037.

Critical path: AUD-015 → BE-001 → BE-005 → BE-006 → BE-007 → BE-011 → BE-014 → BE-017 → BE-019 → BE-020.

## 13. Disagreements with the blueprint

1. **`contact_identifiers` now, not P1.** Blueprint [§17.3] defers it until merge. Dedupe by phone **or** email (the brief's decision) needs both identifiers from day one; a single `phone_e164` plus `emails_json` cannot be uniquely indexed per email. Cost is one small table.
2. **Appointment status names.** Blueprint says `booked/done/no_show/cancelled`; WF's state machine (08 §5.4) and the existing engine use `confirmed`, plus `requested`, `completed`, `no_show`, `cancelled`. I side with WF: it keeps the preserved engine and its three SQL call sites and tests unchanged. Event names stay `appointment.booked`. Needs a lead decision (C2).
3. **Appointment buffers and capacity groups stored on the row** (`blocks_from/until`, `capacity_group`), not computed from a type table, so the overlap check stays one simple indexed query and survives later config edits. Blueprint only says "per assignee when set".
4. **`events` is not a per-event `processed_at` outbox.** One column cannot track several consumers (workflow, notifications, webhooks). The dispatcher fans out to `jobs` with a per-consumer dedupe key; `events.dispatched_at` records fan-out only.
5. **`jobs` separate from `events`** — agreed with the blueprint's preferred reading.
6. **`sessions` primary key.** Blueprint says "today the raw token is the PK"; the repo already stores the digest (02 §5.10). I only rename/extend.
7. **Existing accounts count as verified** at migration time (grandfathered) so email verification (B) applies to new sign-ups only.
8. **Cookie `SameSite`.** Blueprint says Lax, repo uses Strict. Strict drops the cookie on the first navigation from an email link (invite, manage). I recommend Lax for the session cookie with the Origin check always on; the decision is SEC's (SEC-002).
9. **Appointment types are not a BE table.** Blueprint and ONB put them in the versioned receptionist config; I follow that (policy resolver) rather than adding an `appointment_types` table, and flag the staff-override caveat.
