# 21 · Integrations and automation plan (INT)

Evidence tags: [REPO] seen in this repo, [DOC] vendor docs, [3P] third party, [REC] my recommendation. Anything not confirmed is marked "to verify". Web access this session was limited to raw `curl` fetches (no search tool); five facts are therefore still "to verify" and listed in §10.

## 1. Current implementation assessment

- No integration code exists. No outbox, no webhooks, no OAuth, no API keys, no connectors [REPO audit §13: "Events outbox, SSE: absent"; "Calendar sync, Slack/WhatsApp/HubSpot/Zapier: absent"].
- The landing page shows a "Planned integrations" band (HubSpot, Slack, WhatsApp, Zapier logos) labelled "planned" [REPO `Landing.jsx`, `web/public/integration-*.svg`]. This honesty must stay until each one works.
- The only calendar feature is an ICS download of one appointment [REPO `LunexCalendarDownload.jsx`]. It is the seed of the read-only ICS feed (INT-016).
- Local environment: `which n8n` returns nothing and `~/.n8n` does not exist [checked]. No local n8n is available; nothing here depends on one.
- The BE plan (05 §5.5) already provides what delivery needs: a transactional `events` outbox with a global `seq`, a dispatcher that fans out to `jobs` per registered consumer (`dedupe_key = event:ID:consumer`), and job retry with dead-letter. BE explicitly leaves "webhook delivery consumer on the outbox, no table changes" to INT. `draft-17-DATABASE-SCHEMA.md` is not present, so I assume the BE shape described in 05 and flag it in the notes.
- SEC (10 §5.6–5.7) already fixes: AES-256-GCM per-workspace secret encryption, the Standard Webhooks signing format, the SSRF-guarded HTTP client, 5 s timeout, 256 KiB response cap, two valid secrets for 24 h at rotation.

## 2. Relevant repository files

| File | Why |
|---|---|
| `api/lunex.py` (booking engine, `customer_requests`, ICS) | Atomic booking path the calendar sync must not weaken |
| `api/lunex_server.py` (lifespan, retention task) | Worker/scheduler host until BE's worker process exists |
| `web/src/components/LunexCalendarDownload.jsx` | ICS seed |
| `web/src/components/Landing.jsx`, `web/public/integration-*.svg` | "Planned" band to keep honest |
| `web/src/components/LunexWorkspace.jsx` | Settings shell where Integrations will plug in (FE restructures it) |
| `plans/lunex/05`, `08`, `10`, `03 §6.10` | Contracts I build on |

## 3. Existing functionality to preserve

1. Lunex runs end to end with no integration connected. Integrations are additive consumers of events and callers of the public API; no core code path may call an integration synchronously. [blueprint rule]
2. The atomic booking engine (one immediate transaction: hours, closures, lead time, buffer, capacity, overlap) stays the only writer of appointments.
3. Honest labelling: the landing "planned" band changes per integration only when it passes its acceptance criteria.
4. Password-reset mail rules (no logging of payloads/recipients) apply to delivery logs too.

## 4. Missing functionality

Everything in the brief: event contract, outbound webhooks with delivery log/replay, inbound actions with API keys, Settings→Integrations, OAuth + credential vault, calendar sync, Slack, later Outlook, Zapier/Make, HubSpot, WhatsApp, n8n templates.

## 5. Proposed architecture

### 5.1 Decisions at a glance

| Decision | Choice | Why |
|---|---|---|
| Integration backbone | **Native code**: outbox consumer `webhooks` + public REST API with scoped API keys | Zero extra service, works offline, no licence exposure, one audit trail [REC] |
| n8n | **Not part of the product.** Customers may connect their own n8n/Zapier/Make through webhooks and the API. Lunex staff may use a private n8n for internal ops only | Sustainable Use Licence limits use to "internal business purposes" and forbids distributing/providing it to others except free non-commercial [DOC: github.com/n8n-io/n8n LICENSE.md]. Hosting n8n as a Lunex feature for paying customers needs an n8n commercial/Embed licence (price: to verify) |
| Event payload | Internal events stay PII-free (BE rule). The delivery worker **hydrates** payloads from current state at send time, per endpoint data level | Erasure stays true; no PII in outbox |
| Data levels | `minimal` (ids, enums, timestamps, deep link; default) · `standard` (adds contact name, phone, email, service, summary) | GDPR data minimisation; business opts in per endpoint |
| Native connectors | Calendar (Google first), Slack | Highest value, lowest dependency on third-party review |
| Calendar sync | Stage 1 ICS feed; Stage 2 **one-way busy import + one-way export of Lunex appointments**; two-way edit sync postponed | Never lets an external system mutate the booking truth |
| Ordering | No ordering guarantee; payload carries `seq`, `occurred_at`; receivers use `data.object.updated_at` | Matches BE 5.5 |

### 5.2 Flow

```mermaid
flowchart LR
  TX[Domain change tx] --> OB[(events outbox BE)]
  OB --> DSP[Dispatcher BE]
  DSP --> C1[consumer webhooks INT]
  DSP --> C2[consumer calendar_export INT]
  DSP --> C3[consumer slack INT]
  C1 --> DL[(webhook_deliveries)]
  DL --> W[Delivery worker: hydrate, sign, SSRF-guarded POST]
  W -->|2xx| OK[delivered]
  W -->|fail| RT[retry backoff] --> DLQ[failed = dead letter]
  DLQ --> UI[Settings > Integrations: replay]
  W --> R1[Customer endpoint / n8n / Zapier / Make]
  EXT[External tool] -->|API key| API[/api/v1/ext/*/] --> SVC[BE services + booking engine]
  GC[Google / Outlook] <-->|OAuth, busy import, export| CAL[calendar jobs] --> BB[(external_busy_blocks)] --> BK[booking engine overlap check]
```

### 5.3 Event envelope

```json
{
  "id": "evt_01J...",            // outbox event id, stable across retries and replays
  "type": "lead.created",
  "version": 1,                   // schema version of data; additive changes keep it
  "workspace_id": "ws_01J...",
  "occurred_at": "2026-12-08T09:14:22Z",
  "seq": 48213,                   // optional extension; global outbox order, not a guarantee
  "data": { "object": { ... }, "changed": ["stage"], "links": { "app": "https://app.../w/slug/leads/ld_..." } }
}
```

Rules: additive fields are non-breaking and do not bump `version`; removals or meaning changes add `version: 2` and endpoints pin a version (default newest at creation). Unknown event types must be ignored by receivers. Timestamps UTC ISO-8601; appointment `starts_at` UTC plus `timezone` (IANA). Enums are the WF/BE enums (stages, `confirmed` vs `booked`: payload `status` uses BE's final names, see notes C2).

### 5.4 Payload schema per event

`minimal` fields are always sent. `standard` adds the contact block `contact:{id,name,phone,email,language}` and the listed extras. All ids are opaque prefixed strings.

| Event | Trigger (internal source) | `data.object` minimal fields | Added at `standard` |
|---|---|---|---|
| `lead.created` | New lead row (AI, form, staff, import) | `id, contact_id, source, stage, service_key, priority, assignee_id, created_at` | contact, `answers` (qualification answers), `summary` |
| `lead.qualified` | Qualification status becomes qualified (WF rule) | `id, contact_id, qualification_status, score, band, missing_keys[], assignee_id` | contact, `answers` |
| `lead.updated` | Any lead field change other than the ones with their own event | `id, stage, assignee_id, priority, updated_at`, `changed[]` | contact, new values of changed fields |
| `lead.won` | Stage → won | `id, contact_id, stage, won_at, value_cents?, currency?` | contact, `service_key` |
| `lead.lost` | Stage → lost | `id, contact_id, lost_at, lost_reason` | contact, `note` (staff text excluded unless flagged) |
| `appointment.booked` | Engine commit of a new appointment | `id, contact_id, lead_id?, type_key, status, starts_at, ends_at, timezone, location_kind, staff_id?, source, manage_url_present` | contact, `service_label`, `notes` |
| `appointment.rescheduled` | Time change | `id, previous:{starts_at,ends_at}, starts_at, ends_at, timezone, rescheduled_by(role)` | contact |
| `appointment.cancelled` | Status → cancelled | `id, starts_at, cancelled_at, cancelled_by(role), reason_key?` | contact |
| `call.completed` | Interaction of kind call ends normally and is analysed | `id, interaction_id, contact_id?, direction, duration_s, outcome, lead_id?, appointment_id?, handled_by(ai\|human)` | contact, `summary`, `transcript_url` (login-gated app link, never the transcript) |
| `call.failed` | Provider error, dropped call, tool fatal | `id, interaction_id, direction, failure_reason, occurred_at, fallback_applied` | caller number masked to last 2 digits only |
| `human_handover.requested` | Transfer decision or escalation (WF) | `id, interaction_id, reason, urgency, target_membership_id?, outcome(transferred\|failed\|queued), contact_id?` | contact, `summary` |
| `callback.requested` | Callback task created from a call/chat | `id, task_id, contact_id?, due_at, preferred_window?, reason_key` | contact (phone), `summary` |
| `task.overdue` | WF sweeper marks a task overdue | `id, kind, subject_type, subject_id, assignee_id, due_at, overdue_since` | title text |

Extra event, recommended: `contact.erased {contact_id, erased_at}` (ids only), always sent to subscribed endpoints so downstream copies can be deleted (§8). Not in the brief's list; flagged as an addition.

`integration.failing` (internal only, not exported) drives the owner alert (§5.8).

### 5.5 Outbound webhooks

- **Endpoint**: `url` (https only in B; http://localhost allowed only when `LUNEX_ENV=local`), `description`, `events[]` (explicit subscription; `*` not default), `data_level`, `schema_version`, `status` (`active`/`paused`/`disabled`), secret `whsec_…` shown once.
- **Signing** [DOC standardwebhooks.com via SEC §5.7]: headers `webhook-id` (= `evt_…`, identical on every retry), `webhook-timestamp`, `webhook-signature: v1,<base64 HMAC-SHA256(id.timestamp.body)>`. Rotation: new secret, both valid 24 h, header carries both signatures. SEC owns the signer function; INT calls it.
- **Delivery**: one `webhook_deliveries` row per (event, endpoint), unique, so a job retry or redispatch never duplicates. Worker: build payload, sign, POST through the SSRF-guarded client (5 s timeout, 256 KiB response cap, no redirects to private IPs, max 3 redirects). 2xx = delivered. 410 = disable endpoint. 429 honours `Retry-After`. 3xx/4xx/5xx/timeouts = retry.
- **Backoff** (own schedule, not the generic job one, because webhooks need a longer tail): 10 s, 1 min, 5 min, 30 min, 2 h, 6 h, 12 h (7 retries, about 21 h total, jitter ±20 %). Then `failed` (dead letter). Per-endpoint concurrency 2, so one slow customer cannot starve the pool.
- **Circuit breaker**: after 20 consecutive failed attempts or 5 days failing, the endpoint becomes `disabled`, owner gets an in-app + email notification, Home needs-action row, deliveries are kept (not generated) for 24 h to allow replay after fixing. Deliveries generated while disabled are not created; replay by time range covers the gap.
- **Replay**: single delivery or range (event type, time window, max 500). Replay reuses the same `webhook-id` and adds header `lunex-replay: 1` and `lunex-attempt`; receivers that dedupe on `webhook-id` will drop it, which is documented, and an option "new delivery id" (`webhook-id = evt_… + ".r1"`) is offered for that case. Payload is re-hydrated from current state, so replay after erasure never leaks erased data.
- **Dedupe for receivers**: `webhook-id` plus `data.object.updated_at`. Lunex dedupes on its side with the unique key `(endpoint_id, event_id)`.
- **Delivery log** keeps: time, event, endpoint, attempt count, status, HTTP code, latency, response snippet (first 1 KiB, secrets/PII scrubbed), request body with `minimal` fields and masked PII. 30-day retention (configurable by SEC retention job).
- **Test send**: synthetic event `ping` with fictional data, shows exact body and headers (signature masked) and the response; never uses real contacts.

### 5.6 Inbound actions and triggers

Triggers (Lunex → tool) are the events above. Actions (tool → Lunex) use the public API with workspace-scoped API keys `lnx_live_…` (digest stored, shown once, prefix kept for identification, last-used timestamp, optional IP allowlist, expiry).

| Scope | Action | Endpoint | Notes |
|---|---|---|---|
| `leads:write` | Create or upsert a lead from an external form/CRM | `POST /api/v1/ext/leads` | Dedupe by contact (BE contact matching); source `api` |
| `leads:write` | Change stage / assignee | `PATCH /api/v1/ext/leads/{id}` | Goes through WF stage rules and writes the audit log with actor `api_key:<prefix>` |
| `notes:write` | Add a note | `POST /api/v1/ext/leads/{id}/notes` | |
| `tasks:write` | Create a task | `POST /api/v1/ext/tasks` | |
| `appointments:read` | Availability | `GET /api/v1/ext/availability` | Same engine, read only |
| `appointments:write` | Book / reschedule / cancel | `POST/PATCH /api/v1/ext/appointments…` | Postponed; always through the booking engine, never direct SQL |
| `events:read` | Poll recent events (for polling triggers) | `GET /api/v1/ext/events?after=seq` | Cursor, PII-free at `minimal` |

All require `Idempotency-Key` for POST, are rate limited per key through SEC's `RateLimit`, and are tenant-bound: the key resolves the workspace; client-supplied `workspace_id` is ignored. Roles: only owner/admin create or revoke keys.

### 5.7 n8n, Zapier, Make

- **Customer side [REC]**: a customer's n8n uses a Webhook trigger node (verify the Standard Webhooks signature with a Code node; we publish an importable template) and HTTP Request nodes with the API key. Zapier/Make: "Webhooks by Zapier" and Make's webhook/HTTP modules work immediately with no listing.
- **Public Zapier app**: needs a Zapier developer app and review before public listing; minimum-user or review requirements: to verify. Postponed until at least five paying customers ask. A "REST hook" subscribe/unsubscribe API (`POST/DELETE /api/v1/ext/hooks`) mapped onto `webhook_endpoints` (`source=rest_hook`) is the prerequisite; Make has the same need. Plan after pilots.
- **Internal n8n [REC]**: optional for Lunex staff ops (e.g. forward `/ops` failed-job alerts to a private Slack). It is not in any customer data path and holds no tenant credentials. Using it internally is within the Sustainable Use Licence "internal business purposes" [DOC]. Anything that makes n8n a feature customers use inside Lunex (embedded editor, hosted workflows per tenant) is not allowed without an Embed licence; not planned.
- **Tradeoff table**

| Aspect | Native code | n8n as engine |
|---|---|---|
| Works with nothing else installed | Yes | No |
| Multi-tenant isolation | Own tables, one auth model | Credentials per workflow, separate instance per tenant or shared risk |
| Licence | Ours | SUL internal-only; Embed licence for resale (to verify price) |
| Reliability / replay / audit | Same DB, same transaction semantics | Second system, second log |
| Flexibility for odd customer flows | Low | High |
| Cost | Engineering time only | VM + licence + ops |

### 5.8 Settings → Integrations (UI)

Extends UX §6.10 (card grid, drawer, delivery log). Absent from navigation until INT-009 ships, then visible to owner/admin only.

- **Cards**: Webhooks, API keys, Calendar (Google; Outlook later), Slack, then "Coming later" is **not shown**; unbuilt connectors do not appear (no fake buttons).
- **Webhook drawer**: URL, event checklist grouped (Leads, Appointments, Calls and hand-over, Tasks), data level selector with plain-language warning ("Les données personnelles seront envoyées à cette adresse"), secret (reveal once + `CopyButton`, `Remplacer`), `Tester l'envoi`, delivery log table (time, event, status text, attempts, `Renvoyer`), bulk replay by range, pause/delete.
- **Failure surfacing**: card Banner `danger` "12 échecs", Home needs-action row for owner/admin, one notification per transition to `disabled` (dedupe key `integration.failing:endpoint:day`).
- **API keys**: create with scope checkboxes and expiry, copy once, list with prefix and last used, revoke.
- **Calendar card**: `Connecter Google`, calendar picker, "Importer mes disponibilités" / "Envoyer mes rendez-vous" toggles, last sync time, errors, `Déconnecter`. Staff may connect their own personal calendar from their profile (requires PRD decision, notes D2).
- All strings FR default and EN. Empty state copy per UX §6.10.
- Milestone A: webhooks, API keys, ICS feed are real and demoable with the local receiver (INT-008). Google/Slack cards are absent in A (not "mocked": absent).

### 5.9 OAuth, credentials, tenant isolation

- Authorization-code with PKCE, `state` = signed blob (workspace, membership, nonce, expiry 10 min) stored server-side and bound to the session cookie; fixed redirect URI `/api/v1/integrations/{provider}/callback`; the callback re-checks that the signed-in membership may manage that integration.
- Tokens (access, refresh, webhook secrets, API keys for third parties) are stored in `integration_credentials` encrypted AES-256-GCM per SEC-022 (key id column for rotation, additional authenticated data = `workspace_id|connection_id`, so a ciphertext copied across tenants will not decrypt). Plaintext exists only inside the connector call; never logged; export allowlist excludes the table; operator console shows set / not set.
- Every query on integration tables is filtered by `workspace_id` through BE's tenant-scoped repository; delivery worker loads endpoint by `(workspace_id, endpoint_id)` taken from the delivery row.
- **Scope minimisation**: Google `calendar.freebusy` + `calendar.events` limited to chosen calendars (or `calendar.events.readonly` if export is off); no Gmail, no contacts. Microsoft: `Calendars.ReadWrite` only if export is on, else `Calendars.Read`; `offline_access`. Slack: `chat:write`, `chat:write.public` or `incoming-webhook`. Exact scope names: to verify at implementation.
- Disabling a member or disconnecting revokes the token at the provider, deletes ciphertext, cancels pending jobs by dedupe key.
- Google refresh tokens for apps left in "Testing" mode expire after 7 days [3P, to verify]; production use needs publishing and verification (calendar scopes are "sensitive", not "restricted": no third-party security assessment expected; to verify). Plan 2–6 weeks lead time for verification; start before the pilot. Microsoft multi-tenant app registration and publisher verification: to verify.

### 5.10 Calendar sync and the atomic booking engine

Principle: Lunex owns its appointments; external calendars are inputs for availability and outputs for visibility. The engine's all-or-nothing transaction is never made to wait on a network call [BE rule: no provider call while holding a write transaction].

```mermaid
sequenceDiagram
  participant G as Google/Outlook
  participant J as sync jobs (INT)
  participant B as external_busy_blocks
  participant E as booking engine (BE)
  participant X as export job (INT)
  G-->>J: push notification (B) or 5-min poll (A and fallback)
  J->>G: incremental fetch (syncToken / delta)
  J->>B: upsert/delete busy blocks (workspace, staff, start/end UTC, etag)
  E->>B: inside BEGIN IMMEDIATE, overlap check includes busy blocks of the resolved staff
  E-->>X: appointment.booked/rescheduled/cancelled event
  X->>G: create/update/delete event (extendedProperties.private.lunex_appointment_id)
```

| Option | Description | Verdict |
|---|---|---|
| ICS feed (read-only, signed URL per staff) | Any calendar app subscribes; refresh lag hours | **Stage 1, milestone A**: no OAuth |
| One-way busy import | Google/Outlook events (as opaque "Busy", no titles stored) block slots | **Stage 2, B** |
| One-way export | Lunex appointments appear in staff calendar | **Stage 2, B** |
| Two-way edit sync | Moving an event in Google moves the Lunex appointment | **Postponed**: invites races with the atomic engine, customer notification and policy; only revisit if pilots demand |

Rules:
1. Busy blocks store start/end/etag/provider id only; titles and attendees are never copied (GDPR minimisation, and Lunex does not need them).
2. Engine reads busy blocks inside its transaction (a local table read). BE must expose an `extra_busy(workspace, staff, window)` hook (request R1).
3. Staleness window: poll every 5 min; push (Google watch channel / Graph subscription) cuts it to seconds in B. A block created externally after the last sync can still be double-booked. Mitigation: optional pre-check of `freebusy` before the transaction with a 1.5 s timeout, fail-open (log + proceed); after commit, a conflict check on the next sync raises a staff Task "Conflit d'agenda", **never** auto-cancels.
4. Echo suppression: exported events carry `extendedProperties.private.lunex_appointment_id` (Graph: open extension); the importer skips them, so Lunex's own appointments do not become busy blocks twice.
5. Export failure never rolls back or delays a booking; job retries; after 6 failures the connection shows an error and a Task is created for the owner.
6. External-event deletions by the user only free the busy block; they never cancel Lunex appointments.
7. Channel renewal: Google watch channels expire and must be recreated (expiry value to verify); Microsoft Graph calendar-event subscriptions live under about 3 days (max about 4,230 minutes) [DOC learn.microsoft.com/graph/api/resources/subscription]. A scheduler job renews at 50 % of lifetime and falls back to polling on failure. Both need a public HTTPS callback, so A uses polling only.
8. Quotas: Google Calendar API default per-minute quotas are generous for pilot scale; use `syncToken` incremental sync, exponential backoff on 403/429 `rateLimitExceeded` (limit numbers: to verify).

### 5.11 GDPR and processors

- Roles: business = controller, Lunex = processor (SEC §5.11). Destinations that the **business** configures (its Slack, HubSpot, n8n, Zapier, Google) are the business's own processors/recipients; Lunex transmits on the controller's documented instruction (the configuration + DPA).
- Lunex must: (a) default data level to `minimal`; (b) show a warning when switching to `standard`; (c) record who enabled which destination and level in the audit log; (d) provide an exportable "destinations register" per workspace so the business can complete its ROPA; (e) do not block non-EEA destinations, but state in the drawer that the receiver is responsible and may be outside the EEA (Zapier and Slack are US-headquartered; transfers rely on their DPF/SCC status: to verify).
- Lunex sub-processors added by INT: **none for webhooks** (our own delivery from our VM). Google/Microsoft/Slack are not Lunex sub-processors when the business connects its own account, but Lunex stores OAuth tokens and busy blocks; list this in the sub-processor/ROPA inputs for SEC.
- Erasure: outbox events carry no PII; payloads are hydrated, so a replay after erasure returns `contact: null, erased: true`. `contact.erased` tells receivers to delete their copy. Delivery-log bodies mask PII and expire in 30 days. Busy blocks hold no personal data about third parties. Disconnect purges tokens and blocks.
- Marketing/consent: webhooks never send contacts that opted out of data sharing if BE adds such a flag (to verify with SEC).
- Recording/transcripts are never sent; only a login-gated link at `standard`.

### 5.12 Local development

- Because no local n8n exists (`which n8n` empty, no `~/.n8n`), INT-008 ships a ~60-line receiver script (`scripts/dev/webhook_sink.py`) that verifies the signature, prints events, and can return configurable errors (500, timeout, 410) to exercise retry and replay. Nobody needs n8n to test.
- Optional: `npx n8n` or a Docker container run by a developer on their own machine for trying the template; never required, never in CI, never reading its credentials.
- Local dev allows `http://localhost` endpoints behind `LUNEX_ENV=local`; the SSRF guard refuses them otherwise.

### 5.13 Costs

| Item | Cost | Notes |
|---|---|---|
| Native webhook delivery | Engineering time; CPU/DB negligible at pilot scale (13 event types × a few endpoints) | [REC] |
| Delivery-log storage | About 1–2 KB per attempt × 30 days; tens of MB per busy workspace | |
| Google Calendar API | No per-call fee [DOC, to verify quotas]; OAuth verification is free but needs a privacy policy, homepage, demo video, domain verification | Time, not money |
| Microsoft Graph | No fee for calendar; app registration free | |
| Slack | App free; workspace plan is the customer's | |
| n8n internal | Self-host on a small VM about €5–10/month plus ops time. n8n Cloud or Embed licence: to verify (not needed) | |
| Zapier/Make | Paid by the customer per task; Lunex's own developer app is free | |
| WhatsApp Business API | Per-message fees by category (marketing/utility/authentication/service) and country, plus a BSP margin such as Twilio's; France rates: to verify at Meta's pricing page. Needs verified Meta business, approved templates and opt-in. Treated as a **channel** (VOX/AI), not an integration; postponed | |
| HubSpot | Free private/OAuth app; customer's HubSpot plan; HubSpot Marketplace listing requires review (to verify) | Postponed |

## 6. Required changes (summary)

1. BE: confirm event types and payload sources in §5.4, expose busy-block hook, tenant-scoped repository for INT tables, migrations for INT tables.
2. SEC: signer function, SSRF client, field encryption, retention of delivery logs, rate-limit policy for `/ext/*`.
3. FE: Settings → Integrations pages (INT supplies API contract and screens spec; FE builds under UX components).
4. WF/VOX: emit `human_handover.requested`, `callback.requested`, `task.overdue`, `call.completed`, `call.failed` as outbox events with the minimal fields above.
5. PRD: decide which roles may connect personal calendars (D2) and the announced integration order.

## 7. Dependencies on other agents

| Needs | From |
|---|---|
| `events` outbox, dispatcher, consumer registry, jobs, audit | BE-023, BE-025, BE-026 |
| Migration framework | BE (migrations 0017+) |
| Encryption of workspace secrets, Standard Webhooks signer, SSRF guard, RateLimit | SEC (table IDs: SEC-022 encryption, SEC-024 outbound signing; SEC prose cites 023/025, inconsistency in notes) |
| Extra-busy hook in booking engine | BE booking engine v2 |
| Event emission for calls/handover/callbacks/tasks | VOX, WF |
| Page shells, `ConnectionBadge`, Drawer, Banner, CopyButton | UX/FE |
| Notification templates for integration failures | BE-027 |

## 8. Implementation tasks (summary)

| ID | Title | Pri | Ms | Deps |
|---|---|---|---|---|
| INT-001 | Integration event contract and JSON Schemas | P0 | A | BE-023 |
| INT-002 | Integration tables migration | P0 | A | BE migrations, INT-001 |
| INT-003 | `webhooks` outbox consumer and fan-out | P0 | A | INT-002, BE-023 |
| INT-004 | Payload hydrator with data levels and erasure safety | P0 | A | INT-001 |
| INT-005 | Delivery worker: sign, SSRF-safe POST, retry, circuit breaker | P0 | A | INT-003, INT-004, SEC signer |
| INT-006 | Endpoint management API, secret rotation, test send | P0 | A | INT-005 |
| INT-007 | Delivery log API, replay, retention | P1 | A | INT-005 |
| INT-008 | Local webhook sink and dev docs | P1 | A | INT-005 |
| INT-009 | Settings → Integrations shell and cards | P1 | A | INT-006, FE shell |
| INT-010 | Webhook endpoint drawer UI | P1 | A | INT-009, INT-007 |
| INT-011 | Failure surfacing (Home row, banner, notification) | P1 | A | INT-005, BE-027 |
| INT-012 | API keys backend | P1 | A | INT-002 |
| INT-013 | Inbound actions: leads, notes, tasks | P1 | A | INT-012 |
| INT-014 | Events polling endpoint and availability read | P2 | B | INT-012 |
| INT-015 | API keys UI | P1 | A | INT-012, INT-009 |
| INT-016 | ICS subscription feed | P1 | A | BE appointments |
| INT-017 | Credential vault service | P1 | B | SEC-022 |
| INT-018 | OAuth framework | P1 | B | INT-017 |
| INT-019 | Busy-block store and engine hook contract | P1 | B | BE booking v2 |
| INT-020 | Google Calendar busy import | P1 | B | INT-018, INT-019 |
| INT-021 | Calendar export and conflict tasks | P1 | B | INT-020 |
| INT-022 | Calendar connection UI | P1 | B | INT-020 |
| INT-023 | Slack connector | P1 | B | INT-018 |
| INT-024 | Outlook / Microsoft Graph connector | P2 | B | INT-020 |
| INT-025 | Integrations GDPR register and `contact.erased` | P1 | B | INT-005 |
| INT-026 | Observability and alerts for integrations | P2 | B | INT-005, SEC monitoring |
| INT-027 | Integration test suite (contract, chaos, isolation) | P0 | A | INT-005, INT-013 |
| INT-028 | n8n / Zapier / Make templates and docs | P2 | B | INT-013, INT-008 |
| INT-029 | REST hooks for Zapier/Make public apps | P3 | B | INT-014 |
| INT-030 | HubSpot one-way push | P3 | B | INT-018 |

Postponed with business value: two-way calendar edit sync (convenience, high risk, low pilot demand); WhatsApp (strong in some markets, per-message cost, Meta onboarding, belongs with VOX channels); HubSpot (useful to businesses with a CRM, but pilots mostly lack one); Zapier/Make public apps (distribution, not capability: webhooks already cover them); `appointments:write` inbound (rarely needed, risky).

## 9. Risks and blockers

| Risk | Mitigation |
|---|---|
| Webhook endpoint abused for SSRF | SEC guard after DNS, no private IPs, https only in B |
| PII leaks to third parties | `minimal` default, explicit opt-in, audit log, masked logs |
| Receiver sees duplicates or reordering | Stable `webhook-id`, `seq`, `updated_at`, documented |
| Double booking from stale calendar | Poll/push, optional freebusy pre-check, conflict task, never auto-cancel |
| Google verification delay | Start verification early; Stage 1 ICS covers A |
| Token theft | AES-GCM with AAD binding, scope minimisation, revoke on disable |
| Worker overload by one dead endpoint | Per-endpoint concurrency, circuit breaker |
| BE internal event gaps (handover, callback, overdue) | Requests R2; fallback derivation inside the consumer |
| SQLite writer contention with delivery attempts | Attempt rows are batched; delivery happens outside write transactions |

## 10. Acceptance criteria (workstream level)

1. With zero integrations configured, every Lunex flow works and no integration code runs on the request path.
2. Creating a lead, booking, rescheduling, cancelling, finishing a call each produce exactly one delivery per subscribed endpoint, with valid signature, within 10 s at p95 locally.
3. Killing the worker mid-delivery then restarting produces no lost and no duplicate (same `webhook-id`) deliveries.
4. A failing endpoint is retried on the schedule, ends in `failed`, is auto-disabled at the threshold, shows on Home and in the card, and replay after fixing delivers the missed events.
5. Cross-tenant tests: workspace A's key, endpoint, token, delivery log, busy blocks are unreachable from workspace B (404).
6. Erasing a contact removes PII from future payloads and replays; `contact.erased` is delivered.
7. Calendar: an external busy block makes the slot unbookable; a Lunex booking appears in the connected calendar within 60 s; failure of the Google API never blocks a booking.
8. Secrets never appear in logs, exports, API responses (after creation), or the delivery log.
9. Unverified facts in §5 are resolved before B: Google channel lifetime and quotas, Zapier public-app requirements, n8n Embed pricing, WhatsApp France pricing, HubSpot listing rules.

## 11. Estimated complexity

Overall about 38 working days, of which milestone A about 17 (INT-001..013, 015, 016, 027), B about 21. Largest: INT-005 (L), INT-018 (L), INT-020 (L), INT-021 (L).

## 12. Recommended implementation order

1. INT-001 → 002 → 004 → 003 → 005 (contract, tables, hydrator, consumer, worker).
2. INT-006, 007, 008, then INT-027 (tests) before any UI.
3. INT-009, 010, 011 UI; INT-012, 013, 015 inbound; INT-016 ICS.
4. B: INT-017 → 018 → 019 → 020 → 021 → 022; INT-023 in parallel after 018; INT-025, 026.
5. P2/P3 after pilots: INT-024, 028, 014, 029, 030.

## 13. Disagreements with the blueprint

- The blueprint (and my brief) lists n8n as a possible "internal engine". I recommend against it as a product dependency: the licence restricts distribution and hosting for others (§5.7), and Lunex must work without it. n8n is allowed only as private internal tooling.
- Blueprint-level "Slack, HubSpot, WhatsApp, Zapier" are all P1–P2. I put Slack P1 (B), HubSpot/Zapier-app P3, WhatsApp out of INT scope because they depend on pilot demand and Meta/Zapier approvals.
