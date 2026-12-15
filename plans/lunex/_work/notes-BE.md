# Notes from BE (Agent 4)

## (a) Shared interfaces proposed or depended on

**Package and layering.** Package `lunex/` (AUD-015). Layers: routes -> service(ctx, tx) -> repo(Scoped). In-process service API that other workstreams call (same code path as HTTP):
- `contacts.resolve_or_create(tx, ctx, phone=, email=, name=, source=, name_source=)`
- `interactions.ingest(tx, ctx, IngestPayload)` idempotent on `(workspace_id, provider, provider_call_id)`; `append_segment`
- `leads.open_or_update(tx, ctx, contact_id, service_key, answers, ...)`, `leads.set_stage(tx, ctx, lead_id, to, **args)` (WF plugs the guard)
- `booking.policy_for(tx, ws, type_key)`, `booking.engine.reserve | reschedule | cancel | confirm | set_status`, `booking.availability.slots(policy, ...)` (pure)
- `tasks.create(tx, ctx, ..., dedupe_key=)`, `notes.add`
- `events.emit(tx, type, entity, data, actor, workspace_id)`; `@on_event(pattern, consumer=)`
- `jobs.enqueue(tx, kind, payload, workspace_id=, run_after=, dedupe_key=, pool=)`, `jobs.cancel_by_key(tx, prefix)`; `@job(kind, pool=)`
- `audit.record(tx, actor, action, target, diff, reason)`
- `notifications.request(tx, template, to, data, dedupe_key)` (emits `notification.requested`)
- `usage.record(...)`, `privacy.erase_contact(tx, contact_id)` (SEC implements)
- Contexts: `Ctx(user_id, workspace_id, slug, role, caps)`, `PublicCtx`, `SystemCtx(workspace_id, actor)`; dependency `require("lead.edit")`.

**Entities and fields:** full list in `draft-17-DATABASE-SCHEMA.md` (workspaces, users, memberships, invitations, sessions, contacts, contact_identifiers, interactions, transcript_segments, leads, appointments, booking_management, tasks, notes, intake_links, receptionist_versions, events, jobs, worker_heartbeats, idempotency_keys, audit_log, notification_rules, notifications, notifications_sent, retention_policies, deletion_requests, usage_events, operators, operator_sessions, support_access_grants).

**Endpoints:** `draft-16-API-CONTRACTS.md`. Base `/api/v1`; tenant routes `/api/v1/w/{slug}/...`; public `/api/v1/public/b|m|c/{link}`; ops `/api/v1/ops/...`.

**Events (BE emits):** `workspace.*, member.*, contact.*, interaction.*, lead.*, appointment.requested|booked|rescheduled|cancelled|confirmed|completed|no_show, task.*, note.created, notification.requested|sent|failed, job.failed, retention.purged`. Envelope: `{id, seq, type, workspace_id, occurred_at, actor, entity, data(no PII), schema, trace_id}`.

**Conventions:** ids `<prefix>_<ULID>` (migrated rows keep old ids); storage epoch seconds, API RFC 3339 UTC; cursor pagination `{data,next_cursor}`; errors `{error:{code,message,details,request_id}}` FR default; `Idempotency-Key` on creating POSTs; `If-Match` / `expected_version`; `version` column on mutable rows.

**Migration number ranges (single global sequence, one runner):** BE 0010-0099, ONB 0100-0199, WF 0200-0299, VOX 0300-0399, SEC 0400-0499, INT 0500-0599, cleanup 0900+. Migrations must not import app modules except `lunex.core`. Header comment `-- owner:` and `requires:`.

**Appointment status enum proposed:** `requested, confirmed, completed, no_show, cancelled` (only `confirmed` holds capacity). Lead stage enum: blueprint (`new, contacted, visit_planned, quote_sent, won, lost`) + `qualification_status`.

## (b) Requests to other workstreams

- **AUD:** finish AUD-015..020 before BE-006 (rename touches every SQL string); put `settings`, `clock`, provider registry as module attributes (test seams); pin `phonenumbers` in AUD-009; make `lunex_server` the only server; keep `/api/lunex` URLs byte-identical during the split.
- **PRD:** (1) capability catalogue file (PRD-001) as importable data; (2) decide appointment statuses (conflict C2); (3) confirm one-active-owner rule and ownership transfer timing; (4) staff Inbox scope setting default.
- **FE:** use `/me` capabilities, `If-Match`/`expected_version`, `Idempotency-Key` for create buttons (double-click safety), SSE invalidation (no data in stream), cursor pagination, FR/EN `Accept-Language`; migrate off `/api/lunex` so BE-035 can remove it; handle `409 duplicate` on lead create (offer "open existing").
- **AI:** write conversation turns through `interactions.ingest/append_segment`, create leads through `leads.open_or_update`, bookings through `booking.engine.reserve`; keep landing-demo chat on `demo_conversations`; LLM jobs use the `llm` pool (1 thread) and never hold a write transaction; the `reply_lock_until` column replaces `conversations.busy`.
- **WF:** register `workflow` consumer with `@on_event`; implement stage guard for `leads.set_stage` and status transitions via `booking.engine.set_status`; emit `notification.requested {template,to,data,dedupe_key}` (not direct sends); use `tasks.create(dedupe_key)` and `jobs.enqueue(run_after, dedupe_key)`; policy shape for `rules.booking` (types, duration, buffers, lead_time, horizon, max_per_day, assignees, capacity{mode,max_concurrent}); own the task `kind` list (no DB CHECK); your extra tables go in migrations 0200-0299; notification default routing table to seed `notification_rules`.
- **ONB:** you own `receptionist_versions` logic and endpoints; BE creates the table (0015). Profile -> v1 backfill is yours as migration 0100 (frozen code). Knowledge/import/onboarding tables are yours in 0101+. Decide the staff-booking vs published-config question (see C4).
- **VOX:** implement `EmailProvider/SmsProvider` against BE's `notifications/providers/base.py`; your tables in 0300-0399; webhooks call `interactions.ingest` (idempotent); emit `usage.record`; `/readyz` additions via `ops/health.py` hook.
- **SEC:** route permission registry reads BE's capability catalogue; SEC-003 SQL guard allowlist marker `-- tenant-safe:`; erasure cascade implementation (`privacy.erase_contact`) and UI; session policy (cookie SameSite, idle vs absolute expiry values); TOTP columns exist (`users.totp_secret_enc`, `operators.*`); offsite encrypted backups and restore drill (BE-032 gives the snapshot tool and schedule); rate-limit numbers; action catalogue for `audit_log`.
- **INT:** register consumer `webhooks` through `@on_event`; delivery state is your own table (0500+); event payloads are id-only by contract, so fetch the entity through services when building webhook bodies.
- **QA:** CI must run migrations from the v10 fixture, the cross-tenant matrix, and the OpenAPI snapshot test; frozen-clock helper is `clock.freeze()`.

## (c) Conflicts and contradictions

- **C1 package path:** AUD says `lunex/` top-level; WF, SEC and the blueprint say `api/lunex/` (and `python -m api.worker`). I used `lunex/`. Lead to pick one and the others substitute.
- **C2 appointment statuses:** blueprint `booked/done/no_show/cancelled`; PRD 02 says use the blueprint enum with `confirmed -> booked`; WF 08 and the existing engine use `confirmed/completed/no_show/cancelled/requested`. I used WF's (smaller change to the preserved engine). **Lead to decide**; BE-017 blocks on it.
- **C3 owners of the Tasks page:** PRD rejects a Tasks page; BRIEF lists Tasks as FE Phase-2 page. BE exposes `/tasks` regardless (Home block and contact page need it).
- **C4 booking rules source of truth:** ONB puts appointment types/booking rules in the versioned receptionist config (changes need publish); WF/BE manual staff booking also needs them immediately. I resolved with `policy_for` reading the *published* version (fallback default; admin `override_rules`). If the product wants staff calendar rules to change instantly, the alternative is an `appointment_types` table (BE) that the config references. Needs a decision from lead with ONB.
- **C5 cookie `SameSite`:** repo Strict, blueprint Lax; Strict breaks first navigation from emailed links. Recommend Lax + always-on Origin check (SEC-002).
- **C6 interaction column naming:** blueprint `assignee_user_id`, WF has interaction assignee and lead owner and task assignee as three owners; BE schema has all three (`interactions.assignee_user_id`, `leads.owner_user_id`, `tasks.assignee_user_id`, plus `contacts.owner_user_id`).
- **C7 `events.processed_at` (blueprint) vs fan-out:** blueprint's single `processed_at/attempts` cannot represent several consumers; BE uses `dispatched_at` + per-consumer `jobs`.
- **C8 blueprint "jobs may share events":** I keep them separate.
- **C9 audit S9 vs blueprint 03 §15:** blueprint says the manage link "expires at the appointment's end" and "already implemented"; repo has no expiry. BE-017/020 implement expiry (ends + 24 h so a customer can still see a past booking).
- **C10 02 says one account = one workspace today; blueprint wants multi-workspace.** BE supports multiple memberships from 0011; the picker UI is FE/PRD, `POST /workspaces` for an existing user is not scheduled (P3, mention to PRD).
- **C11 SSE vs "no WebSockets"**: consistent; payload-free stream chosen to avoid leaking data and to keep PII out of event rows.

## (d) Open decisions for the user

1. Appointment status names (C2).
2. Staff booking rules: instant (`appointment_types` table) or follows published config (C4).
3. SQLite for the B pilot (default) vs Postgres from day one (RPO 15 min with snapshots; Litestream would lower it). Decide at the B gate; BE-037 provides the evidence.
4. Package path `lunex/` vs `api/lunex/` (C1).
5. Session lifetimes (7 d idle / 30 d absolute proposed) and `SameSite` (C5).
6. Duplicate-email behaviour on signup in A (reveal 409 vs neutral) before public exposure.
7. Whether existing local account(s) should be treated as verified (proposed: yes, grandfathered).
8. Billing tables (`subscriptions`, `usage_periods`) have no owner in BE scope; assign to PRD/BE for B.
