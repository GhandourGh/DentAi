# 17 · Database schema (authoritative)

Status: lead-approved draft from the Backend workstream (05), amended by the lead. Change the schema here first, then in migrations.

## Lead amendments

1. **Engine.** SQLite (WAL, `busy_timeout`, short transactions) for Milestone A and the B pilot; move to Postgres when any trigger in 05 fires (decided at the B gate with BE-037 evidence). Portability rules in 05 apply.
2. **Migrations.** Own numbered-file runner with checksums and an automatic snapshot before migrating; baseline stamp for the current schema. Number ranges per workstream to avoid clashes (BE 0001–0199, WF 0200–0299, ONB 0300–0399, AI 0400–0499, VOX 0500–0599, INT 0600–0699, SEC 0700–0799).
3. **Appointment statuses** `requested | confirmed | cancelled | completed | no_show` (L2).
4. **Columns WF needs that the draft lacked (C8, C9):** `leads.value_cents` (won value) alongside `leads.quote_cents`; `interactions.is_test`, `interactions.is_spam`, `interactions.is_simulated`; `workspaces.is_demo`; `contacts.phone_masked`, `contacts.sms_ok`; tables `timeline_entries`, `knowledge_gaps` (migration owned by WF-025), `call_attempts`, `workflow_settings`, `workflow_state`.
5. **Tasks** must link to at least one of lead, interaction or contact (CHECK constraint, C25).
6. **One idempotency table** `tool_invocations` for chat and voice tool calls (L6). **One outbox** `events` with `dispatched_at` and per-consumer `jobs` (L8).
7. **Hours and closures** stay on `workspaces` and are not part of receptionist versions (C2). Staff booking rules read the published receptionist version plus admin overrides (C1, pending user decision U6).
8. **Retention:** landing demo chats 1 h; embedded business chat sessions expire after 24 h; transcripts follow the workspace retention setting (default 180 days) (C3).
9. Every tenant table carries `workspace_id` and composite foreign keys that include it; repositories are `Scoped` by construction (SEC-003 static guard enforces it).


Target: SQLite 3.40+ in WAL mode (A and B pilot), written so it ports to Postgres (see 05 §5.9). Author: BE. Status: draft for the lead to merge.

## Conventions

- **IDs:** `TEXT`. New rows `<prefix>_<ULID>` (26-char Crockford base32, time-sortable). Migrated rows keep their existing 32-char ids. Prefixes: `ws_ usr_ mem_ inv_ ses_ ct_ cid_ ix_ ld_ ap_ tk_ nt_ rv_ ev_ jb_ ntf_ nts_ aud_ op_ dr_ ug_`.
- **Time:** `INTEGER` UTC epoch seconds, columns named `created`, `updated`, `*_at`. API converts to ISO-8601. Events/jobs use seconds too (ordering by `seq`/`id`).
- **Tenant:** every tenant table has `workspace_id TEXT NOT NULL REFERENCES workspaces(id)` and every index starts with it, except where a global unique key is required (marked). Parents referenced across tenant tables carry `UNIQUE (workspace_id, id)` so children use **composite FKs** `(workspace_id, x_id)`.
- **Booleans:** `INTEGER NOT NULL DEFAULT 0 CHECK (c IN (0,1))`. **JSON:** `TEXT CHECK (json_valid(c))`, default `'{}'`/`'[]'`. **Enums:** `TEXT CHECK (c IN (...))` (CHECKs are cheap in SQLite and give the DB a say; the table list below states them).
- **Concurrency:** `version INTEGER NOT NULL DEFAULT 1` on mutable user-edited rows (contacts, leads, appointments, interactions, tasks); incremented in the same UPDATE. `updated` set on every change.
- **No soft delete.** Erasure is a real delete (GDPR). Cancelled/lost are statuses, not deletes.
- **Migration column "M"** = migration that creates the table (see Migration path).

## ER diagram

```mermaid
erDiagram
  workspaces ||--o{ memberships : has
  users ||--o{ memberships : joins
  workspaces ||--o{ invitations : issues
  users ||--o{ sessions : holds
  users ||--o{ password_resets : requests
  users ||--o{ email_verifications : verifies
  workspaces ||--o{ contacts : owns
  contacts ||--o{ contact_identifiers : "identified by"
  contacts ||--o{ interactions : has
  interactions ||--o{ transcript_segments : contains
  contacts ||--o{ leads : has
  interactions }o--o| leads : "opens or updates"
  leads ||--o{ appointments : schedules
  contacts ||--o{ appointments : attends
  interactions }o--o| appointments : "booked in"
  appointments ||--o| booking_management : "manage link"
  workspaces ||--o{ tasks : has
  tasks }o--o| leads : about
  tasks }o--o| interactions : from
  tasks }o--o| contacts : about
  contacts ||--o{ notes : has
  notes }o--o| interactions : "written on"
  notes }o--o| leads : about
  workspaces ||--o{ receptionist_versions : versions
  interactions }o--o| receptionist_versions : "handled by"
  workspaces ||--o| intake_links : "public link"
  workspaces ||--o{ events : emits
  events ||--o{ jobs : "fans out to"
  workspaces ||--o{ jobs : queues
  workspaces ||--o{ notification_rules : configures
  workspaces ||--o{ notifications : "in-app"
  workspaces ||--o{ notifications_sent : delivers
  events ||--o{ notifications_sent : triggers
  memberships ||--o{ notifications : receives
  workspaces ||--o{ audit_log : records
  workspaces ||--o{ retention_policies : sets
  workspaces ||--o{ deletion_requests : logs
  workspaces ||--o{ usage_events : meters
  workspaces ||--o{ idempotency_keys : dedupes
  operators ||--o{ operator_sessions : holds
  operators ||--o{ support_access_grants : uses
  workspaces ||--o{ support_access_grants : grants
```

## Tables

Types shorthand: T = TEXT, I = INTEGER. "PK", "FK→". "NN" = NOT NULL.

### Identity and access (M 0011, 0021)

**workspaces** (renamed from `businesses`, id preserved)
| Column | Type | Constraints / notes |
|---|---|---|
| id | T | PK |
| slug | T NN | UNIQUE; URL-safe `[a-z0-9-]{3,40}`; derived from name, suffix on collision; **immutable in A** (no vanity change) |
| name | T NN | |
| legal_name | T | |
| siren | T | 9 digits, nullable, CHECK length 9 when not null |
| industry | T NN default 'other' | CHECK IN (moving, garage, home_services, venue, real_estate, other) |
| country | T NN default 'FR' | ISO-3166 alpha-2; default region for phone parsing |
| timezone | T NN default 'Europe/Paris' | IANA, validated in service |
| locale | T NN default 'fr' | CHECK IN (fr, en) |
| address | T | |
| hours_json | T NN | `{"mon":[["09:00","12:00"],["14:00","18:00"]],…}` weekly ranges in workspace tz |
| closures_json | T NN | `[{"from":"2026-12-24","to":"2026-12-26","label":"…"}]` |
| avg_job_value_cents | I | ≥ 0 |
| status | T NN default 'onboarding' | CHECK IN (onboarding, live, paused, suspended, closed) |
| live_since | I | |
| receptionist_paused_at | I | set by `receptionist.pause`; separate from `status` (operator `suspended`) |
| receptionist_paused_by | T | user id |
| profile | T | **legacy JSON**, kept read-only until 0900; AI/ONB stop reading it after ONB-003 |
| created, updated | I NN | |
Indexes: UNIQUE(slug). `UNIQUE(id)` is the PK (children reference `workspaces(id)`).

**users** (renamed/rebuilt from `owners`; id preserved)
| Column | Type | Notes |
|---|---|---|
| id | T | PK |
| email | T NN | UNIQUE, stored normalised (lower-case, NFKC) |
| email_verified_at | I | NULL until verified; existing rows get migration time (grandfathered) |
| password_hash | T NN | `salthex:scrypt hex` (unchanged format) |
| name | T | |
| locale | T NN default 'fr' | fr, en |
| theme | T NN default 'system' | light, dark, system |
| totp_secret_enc | T | B (SEC-026); NULL |
| failed_logins | I NN default 0 | for SEC lockout (optional) |
| created | I NN | |
| last_seen | I | |
| disabled_at | I | platform-level disable (operator) |

**memberships**
| Column | Type | Notes |
|---|---|---|
| id | T | PK |
| user_id | T NN | FK→users ON DELETE CASCADE |
| workspace_id | T NN | FK→workspaces ON DELETE CASCADE |
| role | T NN | CHECK IN (owner, admin, staff) |
| disabled | I NN default 0 | |
| display_name | T | per-workspace name shown to colleagues |
| notification_prefs_json | T NN default '{}' | per-event channel overrides + quiet hours |
| last_seen_in_workspace | I | |
| created | I NN | |
UNIQUE(user_id, workspace_id); UNIQUE(workspace_id, id); **partial UNIQUE (workspace_id) WHERE role='owner' AND disabled=0** (exactly one active owner); INDEX(workspace_id, role).

**invitations** (from `team_invites`)
| id T PK · workspace_id NN FK · email NN · role NN CHECK IN (admin, staff) · digest NN UNIQUE (sha256 of key) · expires NN · invited_by NN FK→users · accepted_at · accepted_by FK→users · created NN |
Partial UNIQUE (workspace_id, email) WHERE accepted_at IS NULL (pending unique, as today). Key is 32-char random, returned once (A) or emailed (B).

**sessions** (rebuilt; **existing rows copied**: `token`→`token_digest`)
| id T PK (public id for the Sessions list) · token_digest T NN UNIQUE · user_id NN FK CASCADE · workspace_id FK (last used) · created NN · last_seen NN · expires NN (idle/sliding) · absolute_expires NN · user_agent T (≤200) · ip_hash T · revoked_at I |
INDEX(user_id, expires). Lookup is by `token_digest` with `revoked_at IS NULL AND expires > now`.

**password_resets** · user_id PK FK→users (renamed from `account`) · digest UNIQUE · expires · created (for 60 s cool-down; new column, backfilled with expires−1800).

**email_verifications** (B, M 0019... see migration) · id PK · user_id FK · email NN (address being verified) · digest UNIQUE · expires · created · verified_at.

**operators** (M 0021) · id PK · email UNIQUE · password_hash · totp_secret_enc · disabled · created · last_login. Never a tenant membership. **operator_sessions** · id, token_digest UNIQUE, operator_id FK, created, expires, ip_hash, user_agent.
**support_access_grants** (B) · id PK · workspace_id FK · operator_id FK · reason NN · scope CHECK IN (read, config) · granted_by CHECK IN (tenant_toggle, ticket) · starts NN · expires NN · revoked_at.

**rate_limit_hits** (unchanged) `scope, subject, created`; indexes unchanged. Global (no workspace).

### Records (M 0012–0014, 0016)

**contacts** (M 0012)
| Column | Type | Notes |
|---|---|---|
| id | T PK | `ct_` |
| workspace_id | T NN | FK |
| name | T | display name; NULL allowed (anonymous caller) |
| name_source | T NN default 'customer' | CHECK IN (staff, customer, ai, import) — staff beats others |
| primary_phone | T | denormalised E.164 of the preferred identifier (display/sort) |
| primary_email | T | denormalised |
| phone_masked | I NN default 0 | number withheld/masked by caller or carrier |
| language | T | fr, en, other (nullable) |
| address | T | |
| sms_ok | I NN default 1 | |
| recording_objection | I NN default 0 | |
| owner_user_id | T | FK→users (accountable member); WF `owner_user_id` |
| customer_since | I | set when a lead is won (WF) |
| source | T NN default 'unknown' | chat, form, phone, staff, import, legacy |
| legacy_contact_raw | T | pre-migration free text that did not parse; dropped in 0900 |
| last_interaction_at | I | |
| created, updated | I NN | |
| version | I NN default 1 | |
UNIQUE(workspace_id, id); INDEX(workspace_id, last_interaction_at DESC); INDEX(workspace_id, name COLLATE NOCASE); INDEX(workspace_id, owner_user_id).

**contact_identifiers** (M 0012)
| id T PK `cid_` · workspace_id NN · contact_id NN · kind NN CHECK IN (phone, email) · value NN (E.164 / normalised email) · is_primary NN default 0 · verified NN default 0 · created NN |
UNIQUE(workspace_id, kind, value); FK (workspace_id, contact_id) → contacts(workspace_id, id) ON DELETE CASCADE; INDEX(workspace_id, contact_id). This unique index is the dedupe backstop.

**interactions** (M 0013)
| Column | Type | Notes |
|---|---|---|
| id | T PK `ix_` | |
| workspace_id | T NN | |
| contact_id | T | composite FK; NULL only for test/ spam with no identity |
| channel | T NN | CHECK IN (phone, chat, form, sms, email, note) |
| direction | T NN default 'inbound' | inbound, outbound |
| provider | T | simulator, retell, vapi, twilio, local, … |
| provider_call_id | T | |
| started | I NN | |
| ended | I | |
| duration_s | I | |
| state | T NN | CHECK IN (needs_action, done, snoozed, info) |
| snoozed_until | I | |
| assignee_user_id | T | FK→users |
| outcome | T | CHECK IN (lead_captured, visit_booked, callback_requested, transferred, transfer_failed, question_answered, unanswered_question, voicemail, hung_up, spam, failed) or NULL while open |
| reason | T | template taxonomy key |
| summary | T | AI/staff summary |
| next_step | T | |
| extracted_json | T NN default '{}' | AI-owned schema |
| lead_id | T | composite FK→leads |
| appointment_id | T | composite FK→appointments (the booking made in this interaction) |
| receptionist_version_id | T | FK→receptionist_versions |
| config_hash | T | |
| is_test | I NN default 0 | hidden from Inbox/Reports, purged after 7 days |
| is_spam | I NN default 0 | |
| recording_ref | T | provider id/path; B |
| recording_expires | I | |
| metrics_json | T NN default '{}' | first_text_ms, total_ms, turns, latency p50 (replaces `public_reply_timings`) |
| cost_micros | I NN default 0 | |
| failure_code | T | |
| trace_id | T | |
| reply_lock_until | I NN default 0 | replaces `conversations.busy` (one reply at a time per chat) |
| public_link | T | `intake_links.slug` used for public chat/form (replaces `public_chats.slug`) |
| created, updated | I NN | |
| version | I NN default 1 | |
UNIQUE(workspace_id, provider, provider_call_id) WHERE provider_call_id IS NOT NULL (idempotent webhooks; workspace-prefixed because resolution happens before the call is ours); INDEX(workspace_id, state, created DESC); INDEX(workspace_id, contact_id, created DESC); INDEX(workspace_id, assignee_user_id, state); INDEX(workspace_id, is_test, created); UNIQUE(workspace_id, id).

**transcript_segments** · interaction_id NN (FK CASCADE) · workspace_id NN (denormalised for scoping and retention) · seq NN · speaker NN CHECK IN (caller, receptionist, staff, system) · text NN · start_ms · end_ms · event_json (tool call / rule hit) · PK(interaction_id, seq) · INDEX(workspace_id, interaction_id). Composite FK (workspace_id, interaction_id).

**demo_conversations / demo_messages** (renamed from `conversations`/`messages` with `business IS NULL`; landing-page demo only, not tenant data) · same columns as before, TTL 1 h, purged by job `demo.purge`.

**leads** (evolves in place, M 0014; id preserved)
| Column | Type | Notes |
|---|---|---|
| id | T PK `ld_` | |
| workspace_id | T NN | renamed from `business` |
| contact_id | T NN | composite FK→contacts |
| service_key | T | template service key; NULL = unspecified |
| service | T | free text label (renamed from old `service`) |
| stage | T NN default 'new' | CHECK IN (new, contacted, visit_planned, quote_sent, won, lost) — transitions owned by WF |
| qualification_status | T NN default 'incomplete' | CHECK IN (incomplete, qualified, disqualified) |
| missing_keys_json | T NN default '[]' | |
| score | I | 0–100 or NULL |
| band | T | hot, warm, cold |
| priority | T NN default 'normal' | CHECK IN (low, normal, high, urgent) |
| priority_source | T NN default 'auto' | auto, staff |
| answers_json | T NN default '{}' | qualification answers |
| value_cents | I | |
| quote_cents | I | |
| quote_valid_until | I | |
| lost_reason, lost_note, won_reason | T | |
| owner_user_id | T | FK→users |
| source_interaction_id | T | composite FK |
| notes_legacy | T | former `notes` free text; migrated into `notes` rows and dropped in 0900 |
| next_step_at | I | |
| created, updated, closed_at | I | |
| version | I NN default 1 | |
**Partial UNIQUE (workspace_id, contact_id, COALESCE(service_key,'')) WHERE stage NOT IN ('won','lost')** (replaces `lead_contact`); INDEX(workspace_id, stage, updated DESC); INDEX(workspace_id, owner_user_id, stage); UNIQUE(workspace_id, id). Dropped: `contact` column (moved to contacts), `status`.

**appointments** (evolves in place; engine preserved)
| Column | Type | Notes |
|---|---|---|
| id | T PK `ap_` | |
| workspace_id | T NN | |
| contact_id | T | composite FK; NULL only for staff-only blocks and legacy rows with no link |
| lead_id | T | composite FK |
| interaction_id | T | composite FK (where it was booked) |
| name | T NN | customer display name snapshot (kept; legacy column) |
| service | T NN | label snapshot (kept) |
| type_key | T | policy type |
| starts, ends | I NN | UTC epoch; CHECK (ends > starts) |
| blocks_from, blocks_until | I NN | = starts−buffer_before, ends+buffer_after (equal to starts/ends when no buffer); **overlap check uses these** |
| capacity_group | T NN default 'default' | `default`, `assignee:<id>`, `unassigned`, `pool:<type_key>` |
| max_concurrent | I NN default 1 | frozen from policy |
| assignee_user_id | T | FK→users |
| location | T | |
| notes | T | |
| status | T NN | CHECK IN (requested, confirmed, completed, no_show, cancelled); **only `confirmed` holds capacity** |
| cancel_reason, cancelled_by | T | cancelled_by: staff, customer, system |
| cancelled_at | I | |
| reschedule_count | I NN default 0 | |
| created_by | T NN default 'user' | CHECK IN (user, receptionist, customer_link, import) |
| created_by_user_id | T | |
| created, updated | I NN | |
| version | I NN default 1 | |
INDEX(workspace_id, status, blocks_from, blocks_until) (the overlap/range index, replaces `appointment_lookup`); INDEX(workspace_id, capacity_group, status, blocks_from); INDEX(workspace_id, starts); INDEX(workspace_id, assignee_user_id, starts); INDEX(workspace_id, contact_id, starts DESC); UNIQUE(workspace_id, id).

**booking_management** (kept) · appointment_id PK FK CASCADE · workspace_id NN · digest NN UNIQUE · interaction_id (was `request_id`) · expires NN (new: `ends + 86400`, backfilled for existing rows with `ends + 86400`; **already-expired rows stay expired**) · created NN · last_used_at · revoked_at.

**tasks** (M 0016)
| id T PK `tk_` · workspace_id NN · kind NN (callback, follow_up, answer_question, review, confirm_request, record_outcome, first_contact, quote_follow_up, other — extensible, **no CHECK**, WF owns the list) · title NN · detail · due_at · priority NN default 'normal' · assignee_user_id FK · lead_id/interaction_id/contact_id/appointment_id (composite FKs) · status NN CHECK IN (open, done, cancelled) · created_by NN (user id or `system`/`receptionist`) · completed_at · completed_by · dedupe_key · attempts NN default 0 · result_json · created, updated · version |
UNIQUE(workspace_id, dedupe_key) WHERE dedupe_key IS NOT NULL AND status='open'; INDEX(workspace_id, status, due_at); INDEX(workspace_id, assignee_user_id, status, due_at); INDEX(workspace_id, lead_id).

**notes** · id PK `nt_` · workspace_id NN · contact_id NN (composite FK CASCADE) · interaction_id · lead_id · appointment_id · author_user_id (NULL = system) · body NN (≤ 5000) · mentions_json NN default '[]' · pinned NN default 0 · created NN · updated · INDEX(workspace_id, contact_id, created DESC).

**intake_links** (kept; PK `workspace_id` renamed from `business`) · slug UNIQUE (global, unguessable) · enabled NN default 1 · booking_enabled NN default 0 · chat_enabled NN default 0 · created · rotated_at. (Channel toggles move out of the profile JSON; ONB reads these.)

### Configuration (M 0015, ONB-owned logic)

**receptionist_versions** (DDL here, exact columns from ONB 09 §5.12)
| id PK `rv_` · workspace_id NN · number I (NULL while draft) · status NN CHECK IN (draft, published, archived) · schema_version NN · config_json NN · config_hash NN · revision NN default 1 (draft concurrency) · base_version_id · restored_from_version_id · change_summary_json NN default '[]' · last_tested_hash · last_tested_at · created_by · created NN · updated NN · published_by · published_at |
Partial UNIQUE (workspace_id) WHERE status='draft'; partial UNIQUE (workspace_id) WHERE status='published'; UNIQUE (workspace_id, number); INDEX(workspace_id, number DESC). Published rows immutable (trigger rejects UPDATE of `config_json` when status='published').
Knowledge, onboarding and import tables (`knowledge_sources`, `knowledge_imports`, `knowledge_import_items`, `knowledge_source_texts`, `onboarding_progress`) are ONB migrations in range 0100–0199 through the BE framework.

### Platform: events, jobs, audit, notifications, retention (M 0017–0020)

**events** (outbox) · seq INTEGER PK AUTOINCREMENT (global cursor) · id T NN UNIQUE `ev_` · workspace_id (NULL = platform) · type NN (`entity.verb_past`) · entity_type · entity_id · actor_type NN CHECK IN (user, receptionist, system, operator, customer) · actor_id · data_json NN default '{}' (ids and changed field names, **no PII**) · schema NN default 1 · trace_id · created NN · dispatched_at · INDEX(dispatched_at) WHERE dispatched_at IS NULL; INDEX(workspace_id, seq). Pruned 90 days after dispatch.

**jobs** · id T PK `jb_` · kind NN · workspace_id (NULL = platform) · pool NN default 'default' · payload_json NN · status NN CHECK IN (queued, running, succeeded, failed, cancelled) · priority NN default 5 (lower first) · run_after NN · attempts NN default 0 · max_attempts NN default 6 · locked_by · locked_until · dedupe_key · last_error · result_json · created NN · started_at · finished_at · UNIQUE(dedupe_key) WHERE dedupe_key IS NOT NULL AND status IN ('queued','running'); INDEX(status, pool, run_after, priority); INDEX(workspace_id, kind, status). Succeeded rows pruned after 14 days, failed after 90.

**worker_heartbeats** · worker_id PK · mode · started · beat_at NN · version. `/readyz` requires a beat < 30 s old unless `LUNEX_WORKER=off`.

**idempotency_keys** · scope NN (`w:<id>` or `public:<slug>` or `auth`) · key NN · request_hash NN · status_code · response_json · created NN · PK(scope, key); pruned after 24 h. Reuse with a different `request_hash` → 422 `idempotency_mismatch`; in-flight duplicate → 409 `request_in_progress`.

**audit_log** · id PK `aud_` · workspace_id (NULL for platform) · actor_type NN CHECK IN (user, receptionist, system, operator) · actor_id · action NN (`resource.verb`) · target_type · target_id · diff_json NN default '{}' (allowlisted) · reason · ip_hash · request_id · created NN. INDEX(workspace_id, created DESC), INDEX(workspace_id, target_type, target_id). Triggers: BEFORE UPDATE → ABORT; BEFORE DELETE WHEN `OLD.created > strftime('%s','now') − 365*86400` → ABORT.

**notification_rules** · id PK · workspace_id NN · event_type NN · target NN (`owner`,`admins`,`assignee`,`everyone`,`user:<id>`) · channels_json NN (`["in_app","email","sms"]`) · enabled NN default 1 · conditions_json NN default '{}' · created, updated · UNIQUE(workspace_id, event_type, target). Defaults seeded from WF §5.8 when a workspace is created.

**notifications** (in-app inbox) · id PK `ntf_` · workspace_id NN · user_id NN (composite FK→memberships) · event_id · kind NN (template key) · params_json NN · link T · priority NN default 'normal' · read_at · created NN · INDEX(workspace_id, user_id, read_at, created DESC).

**notifications_sent** (delivery log) · id PK `nts_` · workspace_id NN · event_id · channel NN CHECK IN (email, sms, push, in_app) · recipient NN (email, E.164, or user id) · recipient_user_id · contact_id · template NN · locale NN · status NN CHECK IN (queued, sent, failed, skipped) · provider · provider_message_id · error · attempts NN default 0 · created NN · sent_at · UNIQUE(workspace_id, event_id, channel, recipient, template). Recipient fields nulled after 90 days (SEC).

**retention_policies** · workspace_id NN · data_type NN CHECK IN (transcript, recording, chat, test_interaction, audit_log, events) · days NN · PK(workspace_id, data_type). Migrated from `transcript_retention` (`days` → `transcript` and `chat`). Defaults: transcript 180, recording 30, chat 180, test_interaction 7 (not editable).

**deletion_requests** · id PK `dr_` · workspace_id NN · contact_id (nulled after erasure) · requested_via CHECK IN (phone, email, owner, operator) · received_at NN · completed_at · completed_by · items_json NN default '{}' (counts only). Kept 5 years, no PII.

**usage_events** · id PK `ug_` · workspace_id NN · kind NN (llm_call, call_minutes, call_handled, sms_sent, email_sent) · provider · unit · quantity NN · cost_micros NN default 0 · currency NN default 'EUR' · interaction_id · source_event_id · occurred NN · UNIQUE(workspace_id, kind, interaction_id) WHERE interaction_id IS NOT NULL AND kind IN ('call_handled','call_minutes'). `usage_periods`/`subscriptions` are billing (B, owner TBD, not scheduled in BE).

## Legacy tables: what happens to each

| Legacy table | Fate | When |
|---|---|---|
| `businesses` | renamed `workspaces`, columns added; `profile` kept | 0011; `profile` dropped 0900 |
| `owners` | rebuilt as `users` (business column removed) | 0011 |
| `team_roles` | folded into `memberships.role/disabled`; table renamed `legacy_team_roles` | 0011 → 0900 |
| `team_invites` | → `invitations` (+`invited_by`, `accepted_*`); old table renamed `legacy_` | 0011 → 0900 |
| `sessions` | rebuilt (digest column renamed, metadata added) | 0011 |
| `password_resets` | `account`→`user_id`, `created` added | 0011 |
| `leads`, `appointments`, `intake_links`, `transcript_retention`, `booking_management` | evolve in place | 0011/0014/0020 |
| `customer_requests` | → `interactions(channel='form')` | 0013 → 0900 |
| `conversations` + `public_chats` | with `public_chats` row → `interactions(channel='chat')`; without (owner playground) → `is_test=1`; `business IS NULL` demo rows → `demo_conversations` | 0013 → 0900 |
| `messages` | → `transcript_segments` (user→caller, assistant→receptionist) | 0013 → 0900 |
| `request_chats` | sets `interactions.lead_id`/links; table dropped | 0013 → 0900 |
| `public_reply_timings` | → `interactions.metrics_json` | 0013 → 0900 |
| `rate_limit_hits` | unchanged | — |

## Migration path from schema v10

Order is fixed; each step is one transaction, idempotent, tested against the v10 fixture (BE-005) and a copy of the real `logs/lunex.sqlite3` (1 business, 1 lead, 1 appointment, 3 conversations).

| # | Name | Owner | What it does |
|---|---|---|---|
| 0010 | baseline | BE | Creates the exact v10 schema on an empty DB. On an existing `user_version=10` DB it is only stamped. |
| 0011 | identity | BE | (1) `businesses→workspaces`; add slug (from name, 4-char suffix on collision), industry (free text → key map, else `other`), country 'FR', timezone (from profile), locale 'en' for existing rows, hours_json/closures_json (from `open_days`,`opens`,`closes`,`closed_dates`), status `live` for existing rows, created = migration time. (2) rebuild `owners→users`, grandfather `email_verified_at`. (3) `memberships` from `owners.business` + `team_roles` (no row ⇒ `owner`); if a workspace has >1 implicit owner keep the earliest, demote the rest to `admin` and write an `audit_log` row later (0018) via a stash table. (4) `invitations` from `team_invites`. (5) rebuild `sessions` copying digests, `workspace_id` from the membership. (6) `password_resets` rename + `created`. (7) `RENAME COLUMN business→workspace_id` on `leads, appointments, intake_links, customer_requests, conversations, transcript_retention` and recreate indexes with new names; composite-FK parents get `UNIQUE(workspace_id,id)`. (8) rewrite all SQL in the package in the same change (mechanical; tests prove it). |
| 0012 | contacts | BE | Create `contacts`, `contact_identifiers`. Backfill from `leads.contact`, `customer_requests.contact`: normalise (digits → E.164 using workspace country; email lower-case); dedupe by identifier; unparseable text goes to `legacy_contact_raw` and `name`. Appointments link only via `booking_management → customer_requests`; others stay `contact_id NULL`. |
| 0013 | interactions | BE | Create `interactions`, `transcript_segments`, `demo_*`. Backfill: `customer_requests → form interactions` (`state = handled ? done : needs_action`, summary = details); public chats → `chat` interactions (`reply_lock_until` from `busy`, `public_link` from `public_chats.slug`); playground chats → `is_test=1`; `messages → segments` (order by id); `public_reply_timings → metrics_json`; `request_chats` links; legacy tables renamed `legacy_*`. Switch of the intake/public chat code in BE-015 ships with this migration. |
| 0014 | leads + appointments | BE | Leads: add columns; `contact_id` from the 0012 identifier of `leads.contact`; stage map `New→new, Qualified→new (qualification_status='qualified'), Contacted→contacted, Booked→visit_planned, Converted→won, Lost→lost`, unknown→`new`; notes → `notes` rows; drop `lead_contact`, create the partial unique; if two open leads collide on (contact, service_key) keep the newest and append the other's text to a note. Appointments: add columns; `blocks_from=starts`, `blocks_until=ends`, `capacity_group='default'`, `created_by='customer_link'` where a `booking_management` row exists, else `'user'`; `status` unchanged (`confirmed`/`cancelled`); `booking_management.expires = ends+86400`. |
| 0015 | receptionist_versions | BE (DDL) | Table + indexes + immutability trigger. Backfill of v1 from the old profile is ONB-003 as migration **0100** (frozen mapping code inside the migration). |
| 0016 | tasks + notes | BE | Tables and indexes. |
| 0017 | events + jobs | BE | `events`, `jobs`, `worker_heartbeats`, `idempotency_keys`. |
| 0018 | audit_log | BE | Table, triggers; writes the stashed 0011 role-demotion rows. |
| 0019 | notifications + verification | BE | `notification_rules` (seeded per workspace), `notifications`, `notifications_sent`, `email_verifications`. |
| 0020 | retention + usage | BE | `retention_policies` from `transcript_retention`, `deletion_requests`, `usage_events`. |
| 0021 | operators | BE | `operators`, `operator_sessions`, `support_access_grants`. |
| 0100–0599 | other workstreams | ONB/WF/VOX/SEC/INT | Their own tables (knowledge, phone_numbers, voice_agents, workflow tables, webhook endpoints…) in their ranges. |
| 0900 | drop legacy | BE | Drops `legacy_*`, `workspaces.profile`, `leads.notes_legacy`, `contacts.legacy_contact_raw`. Only after a verified backup and one release. |

Rollback policy: no down migrations. Recovery is the automatic pre-migration snapshot (`python -m lunex.ops.backup restore`). Each migration is written expand-first so the previous app version keeps working until 0900 except 0011 (renames), which is why 0011 ships together with the code change.

## Index and query notes

- Inbox: `(workspace_id, state, created DESC)` plus `snoozed_until` handled in the query (`state='needs_action' OR (state='snoozed' AND snoozed_until<=now)`).
- Calendar range: `(workspace_id, status, blocks_from, blocks_until)` for overlap; `(workspace_id, starts)` for list.
- Overlap check (engine): `SELECT COUNT(*) FROM appointments WHERE workspace_id=? AND status='confirmed' AND capacity_group=? AND id<>? AND blocks_from<? AND blocks_until>?` then compare to `max_concurrent`.
- Cursor pagination keys: `(created, id)` for interactions/contacts/notes, `(due_at, id)` for tasks, `(starts, id)` for appointments, `(updated, id)` for leads.
