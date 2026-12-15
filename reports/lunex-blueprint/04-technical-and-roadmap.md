# 04 · Technical architecture and roadmap

[← Index](README.md)

Everything here is **[REC]** unless marked. Prices and provider facts come from the earlier research notes in this repo, which were checked in December 2026 and are not re-researched here:
- [telephony_voice.md](../../research_notes/DentAI%20product%20plan%20Europe%20UK/telephony_voice.md): platforms, latency, per-minute costs
- [telephony_france.md](../../research_notes/DentAI%20product%20plan%20France/telephony_france.md): French numbers, forwarding, MAN, SMS
- [generic_competition_costs.md](../../research_notes/AI%20receptionist%20sectors%20France/generic_competition_costs.md): French market prices and unit economics

## 17. Data model and technical recommendations

### 17.1 What to reuse and what to change [REPO → REC]

| Existing piece | File | Decision |
|---|---|---|
| FastAPI router `/api/lunex`, pydantic models, tenant-scoped queries via the session's `business` | `api/lunex.py` | **Keep the pattern.** Split the 1,446-line module into packages: `auth`, `workspace`, `inbox`, `leads`, `calendar`, `receptionist`, `voice`, `billing`, `privacy`, `ops`. Same process, no microservices |
| Roles `owner` (implicit) and `admin`/`staff` in `team_roles`, the `require(...roles)` check returning 403 | `lunex.py` ~L193–201 | **Keep the semantics.** Move to `memberships.role IN ('owner','admin','staff')` so owner is explicit and multi-workspace is possible |
| Sessions (random token, 7-day expiry, revocation on role change or removal) | `sessions` | Keep. Add `workspace_id` of the last-used workspace and `user_agent`/`created` for the Profile → Sessions list |
| Expiring single-use invite links with digest storage | `team_invites` | Keep. Add email delivery and email verification on join |
| Password reset over TLS SMTP, 30-minute single-use token | `lunex_mail.py`, `password_resets` | Keep. Replace raw SMTP with the transactional email provider used for all mail (§17.8) |
| Appointments with atomic overlap check in one transaction | `appointments`, `/appointments` | **Keep the engine as is.** It is the most valuable verified code. Add columns (§17.2) and per-assignee capacity |
| Signed manage-booking links (digest only, URL fragment key) | `booking_management`, `/booking-management/*` | Keep. Send them by SMS and email instead of showing them only on screen |
| Public intake link, self-booking, embedded chat | `intake_links`, `customer_requests`, `public_chats`, `request_chats` | Keep the features. Migrate records into `interactions` (§17.3) |
| Leads with `UNIQUE(business, contact)` | `leads` | **Change.** Link to `contacts`; replace the unique index with "one open lead per contact and service" |
| Conversations and messages | `conversations`, `messages` | Migrate into `interactions` + `transcript_segments` |
| Lead-draft extraction with Ollama JSON schema | `/conversations/{id}/lead-draft` | Keep the idea. Becomes the post-call extraction job (§17.6), running through a provider interface |
| Retention job (hourly), JSON export, transcript deletion | `transcript_retention`, `/privacy/*` | Keep. Generalise retention per data type, add contact erasure (§17.11) |
| SQLite rate limiting shared across processes | `rate_limit_hits` | Keep for P0 |
| Reply timing table | `public_reply_timings` | Fold into `interactions.metrics` |
| `/healthz`, `/readyz`, framing headers, Lunex-only server | `lunex_server.py` | Keep. Readiness also checks the worker heartbeat and voice-provider credentials. `/readyz` should stop requiring Ollama once Ollama is no longer on the call path |
| SQLite snapshot backup and restore with token revocation | `lunex_backup.py` | Keep. Schedule it and ship it offsite encrypted (§17.9) |
| Ollama streaming chat on `qwen2.5:3b` | `lunex.py` ~L1347–1446 | **Not on the live phone path.** Keep it for local development and as an offline fallback for extraction and chat |
| Single 433-line `LunexWorkspace.jsx` with tab buttons | `web/src/components` | Replace with routed pages (02 §8). Reuse `LunexTeam`, `LunexBooking`, `LunexRetention`, `LunexPasswordRecovery` and `LunexJoinTeam` logic behind the new design |
| Legacy DentAi agents (router, evaluator, semantic cache, triage) | `dentai/` | Leave it alone. Do not import it into Lunex. Reuse the eval-harness idea offline (§17.5) |

### 17.2 Entity relationships

```mermaid
erDiagram
  workspaces ||--o{ memberships : has
  users ||--o{ memberships : has
  workspaces ||--o{ invitations : issues
  users ||--o{ sessions : holds
  workspaces ||--o{ contacts : owns
  contacts ||--o{ interactions : has
  interactions ||--o{ transcript_segments : contains
  contacts ||--o{ leads : has
  interactions }o--o| leads : "opens or updates"
  leads ||--o{ appointments : schedules
  contacts ||--o{ appointments : attends
  appointments ||--o| booking_management : "manage link"
  workspaces ||--o{ tasks : has
  tasks }o--o| leads : about
  tasks }o--o| interactions : from
  contacts ||--o{ notes : has
  notes }o--o| interactions : "written on"
  workspaces ||--o{ receptionist_versions : has
  interactions }o--|| receptionist_versions : "handled by"
  workspaces ||--o{ knowledge_sources : has
  knowledge_sources ||--o{ knowledge_chunks : split_into
  workspaces ||--o{ phone_numbers : has
  workspaces ||--o{ notification_rules : has
  workspaces ||--o{ notifications_sent : sends
  workspaces ||--o{ usage_events : meters
  workspaces ||--o| subscriptions : pays
  workspaces ||--o{ audit_log : records
  workspaces ||--o{ events : emits
  contacts ||--o{ deletion_requests : subject_of
  workspaces ||--o{ support_access_grants : grants
```

### 17.3 Tables

Conventions:
- IDs are random text (`new_id()` as today; ULIDs preferred for sortable IDs).
- Times are UTC epoch seconds; display uses `workspaces.timezone`.
- Every tenant table has `workspace_id NOT NULL` and an index starting with it.
- JSON columns are TEXT in SQLite and JSONB after the Postgres move.
- Soft-deletion is not used except where noted. Erasure means real deletion.

| Table | Columns | Constraints and notes |
|---|---|---|
| `workspaces` | id, slug, name, legal_name, siren, industry (`moving`,`garage`,`home_services`,`venue`,`real_estate`,`other`), timezone, locale (`fr`,`en`), address, hours_json, closures_json, avg_job_value_cents, status (`onboarding`,`live`,`paused`,`suspended`,`closed`), live_since, created | slug unique. Replaces `businesses` (whose `profile` JSON is split into these columns and into `receptionist_versions`) |
| `users` | id, email, email_verified_at, password_hash, name, locale, theme, totp_secret_enc (P1), created, last_seen | email unique. Replaces `owners` without the `business` column |
| `memberships` | user_id, workspace_id, role (`owner`,`admin`,`staff`), disabled, created | PK (user_id, workspace_id). Exactly one non-disabled owner per workspace (checked in code + test) |
| `invitations` | id, workspace_id, email, role (`admin`,`staff`), digest, expires, invited_by, accepted_at | unique (workspace_id, email) while pending, as today |
| `sessions` | token_digest, user_id, workspace_id (last used), expires, created, user_agent | Store a digest, not the raw token (today the raw token is the PK) |
| `password_resets` | user_id, digest, expires | As today |
| `contacts` | id, workspace_id, name, phone_e164, phone_masked (bool: number withheld or masked), emails_json, language, address, sms_ok (bool), recording_objection (bool), owner_user_id, created, last_interaction_at | unique (workspace_id, phone_e164) where phone_e164 is not null. A contact with a masked number gets the callback number the caller says aloud |
| `contact_identifiers` | contact_id, kind (`phone`,`email`), value_normalised | unique (workspace_id, kind, value). Only needed once a contact can have several phones; add it in P1 together with merge |
| `interactions` | id, workspace_id, contact_id, channel (`phone`,`chat`,`form`,`sms`), direction (`inbound`,`outbound`), provider, provider_call_id, started, ended, duration_s, state (`needs_action`,`done`,`snoozed`,`info`), snoozed_until, assignee_user_id, outcome (enum below), reason (template taxonomy key), summary, next_step, extracted_json, lead_id, receptionist_version_id, is_test, is_spam, recording_ref, recording_expires, metrics_json (first-response ms, turns, latency p50), cost_micros, failure_code, trace_id, created | unique (provider, provider_call_id) → **idempotent webhooks**. Index (workspace_id, state, created), (workspace_id, contact_id, created) |
| `transcript_segments` | interaction_id, seq, speaker (`caller`,`receptionist`,`staff`,`system`), text, start_ms, end_ms, event_json (tool call or rule hit) | PK (interaction_id, seq). Cascade delete with the interaction |
| `leads` | id, workspace_id, contact_id, service, stage (`new`,`contacted`,`visit_planned`,`quote_sent`,`won`,`lost`), lost_reason, value_cents, owner_user_id, answers_json (qualification answers), qualified (bool), source_interaction_id, next_step_at, created, closed_at | **Partial unique index (workspace_id, contact_id, service) WHERE stage NOT IN ('won','lost')**. This replaces `UNIQUE(business, contact)` |
| `appointments` | existing id, workspace_id, name, service, starts, ends, status (`booked`,`done`,`no_show`,`cancelled`) **+** contact_id, lead_id, type_key, assignee_user_id, location, notes, created_by (`user`,`receptionist`,`customer_link`), created_by_user_id, interaction_id | Keep the existing index and overlap transaction. The capacity check becomes per assignee when an assignee is set |
| `booking_management` | appointment_id, digest, interaction_id | As today. `request_id` becomes `interaction_id` |
| `tasks` | id, workspace_id, kind (`callback`,`follow_up`,`answer_question`,`review`), title, due_at, assignee_user_id, lead_id, interaction_id, contact_id, status (`open`,`done`,`cancelled`), created_by, completed_at | Index (workspace_id, status, due_at) |
| `notes` | id, workspace_id, contact_id, interaction_id (nullable), lead_id (nullable), author_user_id, body, mentions_json, created | Notes belong to the contact (02 §8.2) |
| `receptionist_versions` | id, workspace_id, number, status (`draft`,`published`,`archived`), config_json, compiled_prompt_hash, created_by, created, published_at | At most one `draft` and one `published` per workspace. `config_json` holds identity, greeting, services, FAQ, questions, booking rules, transfer rules. The compiled prompt is derived, never edited |
| `knowledge_sources` | id, workspace_id, kind (`website`,`file`,`text`), url_or_name, status (`pending`,`ready`,`failed`), chars, last_synced, error | — |
| `knowledge_chunks` | id, source_id, workspace_id, text, embedding (nullable), hash | Only populated above the inline-size threshold (§17.6) |
| `phone_numbers` | id, workspace_id, e164, provider, provider_number_id, kind (`local`,`national_09`,`mobile`), status (`pending_kyc`,`active`,`released`), forwarding_verified_at, carrier_hint | e164 unique |
| `notification_rules` | workspace_id, event (`lead.qualified`,`appointment.booked`,`transfer.failed`,`call.failed`,`digest.daily`,`usage.threshold`,`payment.failed`), target (`owner`,`admins`,`assignee`,`user:{id}`,`everyone`), channels_json (`email`,`sms`,`push`) | Per-user overrides live in `users` preferences |
| `notifications_sent` | id, workspace_id, event_id, channel, recipient, template, status (`queued`,`sent`,`failed`), provider_message_id, error, created, sent_at | Outbox. Unique (event_id, channel, recipient) prevents duplicates on retry |
| `usage_events` | id, workspace_id, kind (`call_handled`,`call_minutes`,`sms_sent`), quantity, interaction_id, occurred | unique (kind, interaction_id) |
| `usage_periods` | workspace_id, period_start, period_end, calls_included, calls_used, minutes_used, sms_used, reported_to_stripe_at | PK (workspace_id, period_start) |
| `subscriptions` | workspace_id, stripe_customer_id, stripe_subscription_id, plan (`trial`,`starter`,`pro`,`business`), status (`trialing`,`active`,`past_due`,`canceled`), current_period_end, trial_ends_at | One per workspace |
| `audit_log` | id, workspace_id (nullable for platform events), actor_type (`user`,`receptionist`,`system`,`operator`), actor_id, action, target_type, target_id, diff_json, reason, ip, created | Append-only. Visible to owner and admin (Settings → Journal) except platform-only rows |
| `events` | id, workspace_id, type, payload_json, created, processed_at, attempts, last_error | Outbox for jobs, SSE fan-out, notifications and future webhooks |
| `jobs` | id, kind, payload_json, run_after, attempts, locked_by, locked_until, last_error, status | DB-backed queue (§17.5). Can share the `events` table, but keep it separate for clarity |
| `deletion_requests` | id, workspace_id, contact_id (nullable after erasure), requested_via (`phone`,`email`,`owner`), received_at, completed_at, completed_by, items_json (counts deleted per type) | Kept as proof of compliance without personal data |
| `support_access_grants` | id, workspace_id, operator_id, reason, scope (`read`,`config`), granted_by (`tenant_toggle`,`ticket`), starts, expires, revoked_at | An operator reading tenant content needs an active grant. Every read is written to `audit_log` |
| `rate_limit_hits`, `transcript_retention` | As today. `transcript_retention` is generalised into `retention_policies(workspace_id, data_type, days)` | Data types: `transcript`, `recording`, `chat`, `test_interaction` |

**`interactions.outcome` enum:** `lead_captured`, `visit_booked`, `callback_requested`, `transferred`, `transfer_failed`, `question_answered`, `unanswered_question`, `voicemail`, `hung_up`, `spam`, `failed`.
**State rule:** `needs_action` when the outcome is in {`lead_captured` without appointment, `callback_requested`, `transfer_failed`, `unanswered_question`, `failed`} or the channel is `form`. Otherwise the state is `info`. The Inbox "À traiter" view = `state = 'needs_action' OR (state = 'snoozed' AND snoozed_until <= now)`.

### 17.3.1 Migration from the current schema

Migrations stay version-numbered, as today (`SCHEMA_VERSION = 10`). Steps 11–15 run in one transaction each and are idempotent:

1. **11 Workspaces and users.** `businesses` → `workspaces` (split `profile` JSON). `owners` → `users`. `owners.business` + `team_roles` → `memberships` (no role row → `owner`). `team_invites` → `invitations`. Hash existing session tokens into `sessions.token_digest`.
2. **12 Contacts.** Create one contact per distinct normalised contact value found in `leads.contact`, `customer_requests.contact` and `appointments.name` (name only, no phone, so match only by exact name + linked request). Values that do not parse as phone or email go into `name`.
3. **13 Interactions.** `customer_requests` → `interactions(channel='form', state = handled ? 'done' : 'needs_action', summary = details)`. `conversations` with `public_chats` → `interactions(channel='chat')`. The owner playground (no `public_chats` row) → `is_test = 1`. `messages` → `transcript_segments`. `request_chats` → set `interactions.lead_id`/links. `public_reply_timings` → `metrics_json`.
4. **14 Leads and appointments.** Add `contact_id`. Map free-text `status` onto the stage enum (unknown → `new`). Drop `lead_contact` and create the partial unique index. If two open leads collide, keep the newest and append the other's notes. Add new appointment columns with `created_by='user'`; set `created_by='customer_link'` where a `booking_management` row exists.
5. **15 Receptionist.** Create `receptionist_versions` v1 (`published`) from the old profile fields `knowledge`, `public_faq`, `public_welcome`, `reply_tone`, `booking_service` and `booking_minutes`.

Take a snapshot with `lunex_backup` before migrating. The existing migration test pattern (an old-schema fixture upgraded and then queried) must cover every step.

### 17.4 Voice and telephony

**Decision: managed voice platform, Lunex owns the business logic.**

| Option | Verdict | Why |
|---|---|---|
| **Retell** (default) | Use for P0, subject to the gate below | No platform fee and no SIP charge, per-minute pricing about $0.07+; custom LLM and tool calls; post-call analysis; knowledge base; transfer support on its own or imported numbers ([telephony_voice.md](../../research_notes/DentAI%20product%20plan%20Europe%20UK/telephony_voice.md)). Modelled managed cost is about **€0.08/min** ([generic_competition_costs.md §B2](../../research_notes/AI%20receptionist%20sectors%20France/generic_competition_costs.md)) |
| **Vapi** (fallback) | Second candidate in the gate | $0.05/min platform + pass-through; browser "Talk to Assistant"; tool testing. EU region needs a premium plan |
| ElevenLabs Agents | Evaluate only if French voice quality wins clearly | $0.08/min plus LLM. EU residency is enterprise-only |
| LiveKit Agents / Pipecat (self-built) | **Not for P0 or P1** | Cheaper per minute (€0.04–0.06), but you would own turn detection, barge-in, SIP, transfers and scaling. Revisit when minutes pass a few thousand a month (prior note B5) |
| Local Ollama (`qwen2.5:3b`) on calls | **No** | No telephony, no streaming STT/TTS, and a 3B local model does not give reliable tool use or latency on a 16 GB machine under concurrent calls. Keep it for development and offline jobs |

**Decision gate (one week, before building the voice integration):**
- Run **20 scripted French calls** per candidate (Retell, Vapi) over a real French number and a forwarded mobile line.
- The script mix: 8 mover quote requests, 4 price questions, 3 urgent or transfer cases, 2 English callers, 2 masked numbers, 1 noisy street call.
- Measure caller-side turn latency (p50, p95), interruptions handled, French pronunciation of addresses and numbers, correct read-back of phone numbers in pairs, tool success and transfer success.
- **Pass:** p50 ≤ 1.2 s, p95 ≤ 2.0 s, at least 18/20 calls with correct details extracted, and no invented prices.
- Third-party benchmarks show managed platforms at 1.3–1.8 s median, with Retell among the slower ones ([telephony_voice.md](../../research_notes/DentAI%20product%20plan%20Europe%20UK/telephony_voice.md)). Pick the winner on your own numbers, not on vendor claims.

**Numbers and forwarding** ([telephony_france.md](../../research_notes/DentAI%20product%20plan%20France/telephony_france.md)):
- The business **keeps its existing number** and sets conditional forwarding (no answer `*61*`, busy `*67*`/`*69*` depending on carrier, unreachable `*62*`) to a Lunex-held French local (01–05) or 09 number at Twilio, imported into the voice platform via SIP.
- Twilio French local numbers need a French address and K-bis/SIREN **of the end business**. This is why onboarding asks for the SIREN, and why number provisioning can be `pending_kyc` for a while (§22).
- Inbound AI answering is allowed. **Automated outbound calling is prohibited on standard local and 09 numbers.** Lunex makes no automated outbound calls in P0–P1; staff call back from their own phones.
- Telecom adds about €0.01 per minute; speech and platform fees dominate.

**Call flow:**
```mermaid
sequenceDiagram
  participant Caller
  participant Carrier as Business line (Orange/SFR…)
  participant Tw as Twilio FR number
  participant VP as Voice platform
  participant API as Lunex API
  participant W as Worker
  Caller->>Carrier: calls 04 72 …
  Carrier-->>Tw: forward on no-answer (*61*)
  Tw->>VP: SIP INVITE
  VP->>API: call_started webhook (HMAC) → agent config for workspace
  API-->>VP: compiled prompt + tool list (published version)
  VP->>Caller: AI disclosure + greeting
  loop conversation
    VP->>API: tool call (check_availability / book_visit / …)
    API-->>VP: result ≤ 2.5 s, or a speakable fallback
  end
  VP->>API: call_ended webhook (transcript, recording ref)
  API->>W: enqueue extract_call(interaction)
  W->>W: structured extraction → contact, lead, tasks
  W->>API: events: interaction.updated, notifications queued
  API-->>Staff: SSE update + email/SMS
```

**Tools exposed to the agent** (all `POST /voice/tools/{name}`):

| Tool | Input | Output | Rule enforced in code |
|---|---|---|---|
| `lookup_contact` | caller phone (may be empty) | known name, open lead summary, next appointment | Never reveals data to a different number |
| `check_availability` | visit type, preferred date or range, postcode | up to 3 slots in plain language | Hours, closures, lead time, horizon, buffer, per-assignee capacity |
| `book_visit` | slot id, name, callback phone, address, answers | confirmation text + appointment id | Same atomic overlap check as today; the slot must have been offered in this call |
| `create_callback` | reason, urgency (`normal`,`urgent`), preferred time | spoken confirmation | Creates a `callback` task and triggers notifications |
| `transfer_call` | reason | `transferring` or `unavailable` | Only inside the transfer window and to configured numbers; on no answer → `transfer_failed` + urgent callback task |

**Tool endpoint requirements:**
- **HMAC signature** verification on every webhook and tool call (the provider's signing secret), with a 5-minute timestamp tolerance.
- **Idempotency** on `provider_call_id` + tool call id.
- A **2.5 s server timeout**. If it is exceeded or fails, return a pre-written speakable fallback: « Je n'arrive pas à consulter l'agenda, je note votre demande et quelqu'un vous rappelle aujourd'hui. » A `callback` task is created at the same time.
- Tool latency is logged into `metrics_json`.

### 17.5 Agent design: one live agent, deterministic rules, one post-call job

- **Live:** one agent per call with a **compiled prompt** built from the published `receptionist_versions.config_json`. It contains the identity and disclosure, business facts, services with price types ("on quote only" = never quote a price), the ordered qualification questions, what the business does not do, and when to use each tool. Target under 2,500 tokens so first-token latency stays low.
- **Deterministic rules run in Lunex, not in the model:** opening hours, after-hours greeting variant, availability, booking validation, urgent keywords per industry (02 §14.2) and transfer windows. The model can *ask* for a transfer; code decides whether it happens.
- **Post-call:** one worker job `extract_call` sends the full transcript plus the qualification schema to an LLM with **structured output** (as the current lead-draft endpoint does). It returns summary, next_step, reason, outcome, extracted answers, `qualified` and `is_spam`. Code then upserts the contact, the open lead, tasks and the interaction state. If extraction fails, the interaction is still saved with `outcome` from the call-end event and state `needs_action`.
- **Why drop the DentAi multi-agent pipeline for voice.** The router → rewrite → answer → evaluator → retry chain adds two to four model calls per turn. On the phone every extra call adds hundreds of milliseconds to a turn that must stay near 1 s. The semantic cache needs an entity guard to avoid wrong answers (README design decision 6) and saves little at SMB call volumes. Keep the README's principle instead: *rules decide safety, the LLM decides wording.*
- **Keep the evaluator offline:** a nightly or pre-publish eval job runs saved test scenarios against the draft and scores fixed criteria ("asked all required questions", "no invented price", "disclosure said", "correct tool used"). It is modelled on ElevenLabs success criteria (01 §2.1) and on the repo's `eval/` harness.
- **Model choice stays provider-neutral.** Use the fastest model the voice platform supports that passes the French gate for the live agent, and a stronger model for extraction. Keep both behind the existing provider-interface idea so they can be swapped without schema changes.

### 17.6 Knowledge

- **Most SMBs fit in the prompt.** Services, prices, FAQ, area and hours are usually under about 6,000 characters. Put them **inline in the compiled prompt** as structured lists. No retrieval, no embeddings and no extra latency.
- **Retrieval only above a threshold:** if published knowledge exceeds **12,000 characters**, chunk `knowledge_sources` into `knowledge_chunks`, embed with a multilingual model, and expose a `search_knowledge` tool. Show the owner a size meter in Receptionist → FAQ (02 §14.2).
- **Website import:** a worker job fetches up to 20 same-domain pages (sitemap first), strips boilerplate and asks the LLM to propose services, prices, FAQ and hours as a **draft for review**. Nothing is published without the owner seeing it.

### 17.7 Application architecture

```
┌──────────── one VM / container host (EU) ────────────┐
│ Caddy (TLS, HSTS, framing rules as today)             │
│   ├─ web: static Vite build (app, booking, widget)    │
│   └─ api: uvicorn FastAPI (1 process, async)          │
│        /api/v1/…  /voice/webhooks  /voice/tools/*     │
│        /stripe/webhooks  /w/:ws/events (SSE)          │
│ worker: python -m api.worker (same codebase)          │
│   jobs: extract_call, send_notification, import_site, │
│         daily_digest, retention, usage_report,        │
│         forwarding_check, provider_health             │
│ SQLite (WAL) on local disk → snapshot every 15 min    │
│   + nightly encrypted offsite copy                    │
└───────────────────────────────────────────────────────┘
External: voice platform · Twilio · email provider · SMS (Twilio alphanumeric) · Stripe · Sentry
```

- **Modular monolith.** One codebase, two processes (api, worker). There are no microservices and no Redis in P0.
- **Job queue in the database:** the `jobs` table. The worker claims work with `UPDATE … SET locked_by, locked_until WHERE status='queued' AND run_after <= now` inside an immediate transaction. Retries use exponential backoff up to 6 attempts, then the job goes to `failed`, which shows in the operator console.
- **Realtime:** **SSE** per workspace (`GET /w/:ws/events`). The API reads `events` rows newer than the client's last id (poll every 1 s server-side, or an in-process notifier). Clients invalidate TanStack Query caches. There are no WebSockets.
- **API surface (P0):**

| Area | Endpoints |
|---|---|
| Auth | `POST /auth/signup` `/auth/login` `/auth/logout` `/auth/verify` `/auth/password-reset/{request,complete}` `POST /invitations/{token}/accept` |
| Workspace | `GET /w/:ws/home` `GET/PATCH /w/:ws/settings/business` `GET /w/:ws/events` (SSE) `GET /w/:ws/audit` |
| Inbox | `GET /w/:ws/inbox` `GET/PATCH /w/:ws/interactions/:id` `POST /w/:ws/interactions/:id/feedback` `POST /w/:ws/interactions/bulk` |
| Contacts | `GET/POST /w/:ws/contacts` `GET/PATCH/DELETE /w/:ws/contacts/:id` `GET /w/:ws/contacts/:id/timeline` `GET /w/:ws/contacts/:id/export` |
| Leads | `GET/POST /w/:ws/leads` `PATCH /w/:ws/leads/:id` `GET /w/:ws/leads/export.csv` |
| Calendar | `GET/POST /w/:ws/appointments` `PATCH/DELETE /w/:ws/appointments/:id` `GET /w/:ws/availability` |
| Tasks and notes | `POST /w/:ws/tasks` `PATCH /w/:ws/tasks/:id` `POST /w/:ws/notes` |
| Receptionist | `GET /w/:ws/receptionist` (draft + published) `PUT /w/:ws/receptionist/draft` `POST /w/:ws/receptionist/publish` `GET /w/:ws/receptionist/versions` `POST /w/:ws/receptionist/versions/:id/restore` `POST /w/:ws/receptionist/test-session` (returns a web-call token) `POST /w/:ws/receptionist/pause` `/resume` `POST /w/:ws/knowledge/import` |
| Phone | `GET /w/:ws/phone` `POST /w/:ws/phone/provision` `POST /w/:ws/phone/verify-forwarding` |
| Team | existing `/team/*` under `/w/:ws` |
| Billing | `POST /w/:ws/billing/checkout` `POST /w/:ws/billing/portal` `GET /w/:ws/billing` |
| Privacy | `GET /w/:ws/privacy/export` `PUT /w/:ws/privacy/retention` `POST /w/:ws/privacy/erase-contact/:id` |
| Public | `GET/POST /public/b/:slug…` `POST /public/m/…` (existing booking and manage routes) `/public/c/:slug` (chat) |
| Provider | `POST /voice/webhooks` `POST /voice/tools/:name` `POST /stripe/webhooks` `POST /sms/status` |
| Ops | `/ops/*` on a separate origin (03 §16) |

### 17.8 Notifications

- **Email:** a transactional provider with EU sending and a signed DPA. Templates exist in FR and EN for: new lead, visit booked (staff), booking confirmation (caller), reschedule and cancel (caller), transfer failed, daily digest, invite, verify email, password reset, usage 80/100 %, payment failed. SPF, DKIM and DMARC go on the sending domain. Click tracking stays off for security mail.
- **SMS to callers (France):** use a **registered alphanumeric sender** per business (e.g. `DEMMARTIN`, max 11 characters). French operators block A2P from mobile numbers, and registration goes through AF2M with an LOA, which takes days ([telephony_france.md](../../research_notes/DentAI%20product%20plan%20France/telephony_france.md)).
  - Alphanumeric senders are **one-way**, so every SMS ends with a link, never "reply to this SMS".
  - Templates stay in GSM-7 where possible (accents can force UCS-2 at 70 characters per segment).
  - Cost is about €0.07 per segment.
  - Until a sender is approved, fall back to email only and show the status in Settings → Téléphone.
- **SMS to staff:** same sender. P1 adds web push and WhatsApp or Slack.
- **Delivery:** every notification is a `notifications_sent` row written in the same transaction as its event, sent by the worker and retried. Failures surface in the operator console.

### 17.9 Database and hosting

- **Keep SQLite for P0 and the pilot (≤ about 20 workspaces):** WAL mode, one API process + one worker, `busy_timeout` 5 s and immediate transactions for writes (the existing booking transaction already relies on this). Back up every 15 minutes with the existing snapshot command, plus an encrypted nightly offsite copy (or Litestream continuous replication to EU object storage). Run a restore drill monthly.
- **Move to managed EU Postgres when any of these is true:** more than 20 live workspaces; a second API process is needed; write-lock waits p95 > 50 ms; the database exceeds 5 GB; or a second engineer joins. The repository layer and plain-SQL migrations keep this a one-week job. Use partial unique indexes and JSONB where the SQLite schema uses TEXT JSON.
- **Hosting:** one EU VM (FR or DE region) with Docker Compose for Caddy + api + worker, deployed by `git pull && docker compose up -d` from CI after tests pass. Do not use Kubernetes.

### 17.10 Observability

- **Structured JSON logs** with `trace_id` (= interaction id for calls), `workspace_id` and route. Request bodies and phone numbers stay out of logs (mask them as `06••••4218`, as DentAi does).
- **Sentry** (EU region) for API, worker and front-end errors, with PII scrubbing on.
- **Uptime pings** every minute on `/healthz` and every 5 minutes on `/readyz` from an external monitor, with an SMS alert to you.
- **Per-call trace** stored on the interaction: webhook receipt times, tool latencies, extraction duration and provider cost. It is shown in the operator console.
- **Synthetic call:** every 6 hours the worker places one test web call through the voice provider against a canary workspace and alerts if it fails. Forwarding checks per workspace run daily (P1) and on demand.
- **Key alerts:** worker queue age > 2 min; extraction failure rate > 5 % in 1 h; any `call.failed`; provider webhook signature failures; Stripe webhook failures.

### 17.11 Security and GDPR

**Security**
- An automated **tenant isolation test** for every endpoint: two workspaces, assert 404 for cross-tenant ids. The current suite already does this for many routes; make it table-driven over the route list.
- HMAC on provider webhooks; Stripe signature verification.
- Secrets in environment variables on the host, never in the repo (`.env.example` only lists names).
- Rate limits (existing table) on auth, public booking, chat and tool endpoints.
- CSP and framing as today: only `/public/c/*` is frameable.
- Session cookies `Secure`, `HttpOnly`, `SameSite=Lax`.
- Argon2id or the current hashing for passwords.
- 2FA for owners and admins (P1); mandatory for the operator.

**GDPR**
- **Roles:** Lunex is the **processor** for callers' data and each business is the **controller**. Publish a DPA, a sub-processor list (voice platform, Twilio, email provider, Stripe, Sentry, host) and the hosting region.
- **Hosting:** host data in the EU. Check where the voice platform processes audio; EU residency is enterprise-gated at most vendors ([telephony_voice.md](../../research_notes/DentAI%20product%20plan%20Europe%20UK/telephony_voice.md)). Disclose transfers under SCCs where it is not EU, and record this as a risk (§22).
- **Retention defaults:**

| Data | Default | Configurable |
|---|---|---|
| Recordings | Off. If on, kept 30 days | 7–90 days |
| Transcripts | 180 days | 7–365 days |
| Test interactions | 7 days | No |
| Contacts, leads, appointments | Until deleted by the business, or 24 months after the last interaction | P1 |
| Audit log | 12 months | No |
| Backups | 35 days | No |

  Provider-side recordings and transcripts must be deleted through the provider API after ingestion, or within the same retention window.
- **Erasure cascade for "Supprimer (RGPD)" on a contact:**
  1. Delete the contact's interactions, segments, notes, tasks, leads and appointments (cancel future appointments first and notify staff).
  2. Delete manage links and `notifications_sent` recipients.
  3. Ask the voice platform API to delete those calls' recordings and transcripts.
  4. Record a `deletion_requests` row with counts only, plus an `audit_log` entry.
  5. Backups expire naturally within 35 days; the DPA documents this.
- **Export:** a per-contact JSON export (the Contact page) and a workspace export (existing, extended to new tables, still excluding secrets).
- **AI Act and CNIL:** the disclosure sentence is locked in the greeting (02 §14.2). Recording is off by default. When it is on, the greeting tells callers and offers an objection path ("dites « pas d'enregistrement »"), which sets `contacts.recording_objection` and stops the recording for that call. Get a lawyer to review both before launch (§22).

### 17.12 Complexity that stays invisible to users

Owners never see these words: prompt, model, token, temperature, embedding, retrieval, webhook, SIP, latency, agent version id, cost per call, tool call payload, extraction confidence. What they see instead:

| Hidden | Shown as |
|---|---|
| Compiled prompt + published version | « Réceptionniste v7, publiée le 3 déc. » |
| Tool calls and rule hits | Inline system rows in the transcript and « Pourquoi cette réponse ? » |
| Extraction schema | « Informations recueillies » with industry labels |
| Retrieval threshold | A knowledge size meter |
| Provider outage or forwarding broken | One banner with a « Diagnostiquer » action |
| Metered usage events | « 312 / 500 appels » |

## 18. MVP feature prioritisation

P0 = needed for the first three paying pilots. P1 = after 3 pilots run for a month. P2 = scaling past about 20 customers. P3 = optional or not worth it. Complexity: S ≤ 2 days, M ≤ 1 week, L > 1 week (solo developer).

| Feature | Priority | Complexity | Depends on |
|---|---|---|---|
| Memberships + explicit owner role + workspace routes `/w/:ws` | P0 | M | Migration 11 |
| Contacts + interactions + migration of requests and chats | P0 | L | Migrations 12–13 |
| Routed app shell, sidebar, mobile tab bar, design tokens | P0 | M | — |
| Home (KPIs, needs action, one chart, upcoming, reasons, usage) | P0 | M | Interactions |
| Inbox list + detail + states + SSE | P0 | L | Interactions, SSE |
| Leads table + board, one-open-lead rule, CSV | P0 | M | Contacts |
| Calendar week/day/list on the existing booking engine | P0 | M | Appointment columns |
| Contacts list + Contact timeline | P0 | M | Contacts |
| Tasks (callback, follow-up) inside Inbox, Home and Leads | P0 | S | Interactions |
| Internal notes with @mention (email notify) | P0 | S | Notes, email |
| Receptionist editor (sections, templates, draft/publish, history, restore) | P0 | L | `receptionist_versions` |
| Industry templates: movers (full), garage, home services, venue, real estate (basic) | P0 | M | Editor |
| Website import → draft facts | P0 | M | Worker |
| Browser test console (voice + text) | P0 | M | Voice provider web SDK |
| Voice provider integration (webhooks, 5 tools, transfer, fallback speech) | P0 | L | Decision gate |
| French number provisioning + forwarding guide + verify call | P0 | M | Twilio KYC |
| Post-call extraction job → contact, lead, tasks, state | P0 | M | Worker |
| AI disclosure locked + recording off by default + objection path | P0 | S | Editor |
| Email notifications (lead, booking, transfer failed, digest, invites, verify) | P0 | M | Email provider |
| SMS confirmations to callers with manage link | P0 | M | AF2M sender registration |
| SMS alerts to owner for urgent callbacks | P0 | S | SMS |
| Usage metering + meter on Home/Billing | P0 | S | Interactions |
| Stripe Checkout, Portal, trial, plan limits, payment-failed handling | P0 | M | Usage |
| Onboarding flow (6 steps, resumable) | P0 | L | Editor, test console, phone |
| Operator console: tenants, failed calls, health, usage and cost, audit, support access, kill switch | P0 | M | Audit log |
| Contact erasure cascade + per-contact export + retention per type | P0 | M | Provider delete API |
| Tenant isolation test over all routes | P0 | S | — |
| Synthetic canary call + alerts | P0 | S | Worker |
| Pause/resume receptionist | P0 | S | Provider config |
| Reports page (funnel, booking rate on bookable calls, escalation reasons, unanswered questions, heat-map) | P1 | M | 1 month of data |
| Google / Outlook calendar sync | P1 | L | OAuth verification |
| Command palette + keyboard shortcuts | P1 | S | — |
| Web push notifications | P1 | M | Service worker |
| Saved test scenarios re-run before publish | P1 | M | Eval job |
| Contact merge + `contact_identifiers` | P1 | M | Contacts |
| Renameable stages, saved views | P1 | S | — |
| 2FA for owners and admins | P1 | S | — |
| Slack / WhatsApp notifications | P1 | M | — |
| Zapier / outgoing webhooks | P1 | M | Events outbox |
| Magic-link and Google sign-in | P1 | S | — |
| Daily forwarding check | P1 | S | Provider |
| Round-robin lead assignment | P1 | S | — |
| Two-way SMS (long code or short code) | P2 | L | Number type with A2P |
| HubSpot / industry CRM sync (e.g. movers' CRMs) | P2 | L | Webhooks |
| Postgres migration | P2 | M | Trigger conditions §17.9 |
| Self-hosted voice stack (LiveKit or Pipecat) | P2 | L | Volume > a few thousand min/month |
| Multi-location workspaces | P2 | L | — |
| Agency or partner accounts managing several businesses | P2 | M | Memberships |
| Owner "advanced mode" custom instructions | P2 | S | — |
| Outbound AI follow-up calls | P3 | L | NPV numbers, consent rules |
| Visual flow builder | P3 | L | — |
| Custom voice cloning | P3 | M | — |
| Sentiment scores and "AI coaching" scores | P3 | M | — |
| Multi-agent dashboards (router, evaluator traces for owners) | P3 | M | — |
| Viewer/accountant role | P3 | S | — |
| Customer accounts or a caller portal | P3 | L | — |
| Native mobile apps | P3 | L | Responsive web + push first |
| Live call listening / barge-in for owners | P3 | L | — |

**Impressive but low value (do not build):**
- **Sentiment and emotion scores.** They are unreliable on short calls and an owner cannot act on "62 % positive".
- **Visual flow builders.** Owners do not think in graphs. Questions and rule rows cover the need.
- **Multi-agent dashboards and live agent traces for owners.** They show the AI working instead of the business result. They belong in the operator console only.
- **AI coaching or quality scores for owners.** Replace them with "Unanswered questions → add to FAQ", which leads to an action.
- **Custom voice cloning.** It is legally sensitive and the business gains nothing. Four curated voices are enough.
- **Live listen-in to calls.** Owners are busy with jobs, which is why they bought Lunex.
- **Average call duration as a KPI.** It is neither good nor bad.
- **A separate tasks page or notification centre.** It duplicates the Inbox.
- **Outbound AI calling.** It is prohibited on standard French numbers, has consent risk and is a different product.

## 19. Implementation roadmap

Estimates assume one developer working full time. Each phase ends with exit criteria checked against real use. Add 30 % to estimates for interruptions from selling.

| Phase | Weeks | Scope | Exit criteria |
|---|---|---|---|
| **0. Validate (build nothing)** | 1–2 | The plan in [AI receptionist sectors France.md](../AI%20receptionist%20sectors%20France.md): call about 40 movers at busy times, interview owners, offer a €149/month pilot. In week 2, take forwarded calls for 1–2 firms by hand with their written agreement | ≥ 10/40 miss a call, ≥ 5 owners say missed calls cost jobs, **≥ 3 commit to pay**. Otherwise switch to wedding venues or pool builders with the same product, or stop |
| **1. Voice decision gate + company setup** | 1 | 20 scripted French calls on Retell and Vapi (§17.4); open the Twilio account with your business documents; start AF2M sender registration for the pilot firms; pick email and hosting providers | Provider chosen on measured p50/p95 and extraction quality. Numbers obtainable for the 3 pilot businesses |
| **2. Foundation** | 2–3 | Migrations 11–15; memberships and `/w/:ws` routes; worker + jobs; events + SSE; app shell, tokens and shadcn components; tenant isolation test over all routes | Existing tests pass after migration; a restored old-schema backup upgrades cleanly; new shell renders the existing Team, Leads and Appointments data |
| **3. Phone path** | 3 | Provider webhooks, 5 tools with HMAC and fallback speech, transfer + failed-transfer task, number provisioning and forwarding verification, extraction job, interactions with transcripts, canary call | A real forwarded call to a test business produces an Inbox item with summary, collected details, a lead and (when asked) a booked visit within 60 s; a killed tool endpoint produces a spoken fallback and a callback task |
| **4. Work pages** | 3 | Home, Inbox (list, detail, states, bulk), Leads (table, board), Calendar, Contacts + timeline, tasks, notes | Acceptance criteria in 02 §20 for these pages pass, including mobile at 375 px |
| **5. Receptionist + onboarding** | 3 | Editor with sections and movers template (others basic), website import, draft/publish/history, browser test console, 6-step onboarding, setup checklist | In usability tests, 4 of 5 nontechnical participants reach a browser test call within 10 minutes without help |
| **6. Money, messages, compliance, ops** | 2 | Email + SMS notifications and confirmations with manage links, Stripe trial and plans, usage meter and limits, contact erasure and retention per type, operator console, monitoring and alerts, legal pages (DPA, sub-processors, AI disclosure) | A full trial → paid cycle works in Stripe test mode; the erasure cascade removes provider-side data; alerts fire in a drill |
| **7. Pilot** | 4 | Three paying businesses live. Weekly call review with each owner; fix the top issues weekly; measure leads captured, visits booked and owner minutes spent per lead | All 3 still paying after 4 weeks; ≥ 80 % of calls end with a correct summary per owner review; no lost lead caused by a Lunex failure |
| **8. P1 hardening** | 4–6 | Reports, calendar sync, command palette, push, saved test scenarios, merge, 2FA, Slack/WhatsApp, Zapier | 10 paying customers; support load ≤ 1 h per customer per month |

Total to a sellable pilot (phases 1–6): **about 14–15 weeks**, plus 1–2 weeks of validation first.

## 22. Open questions, risks and assumptions

### Open questions (need an answer from you)

1. **Billing unit.** 02 shows plan limits in *handled calls* (« 312 / 500 appels »), because owners understand calls. Costs scale with minutes. Recommendation: bill on handled calls (spam and calls under 15 s excluded) with a fair-use average of 4 min per call. Overage is charged per call; [03 §12](03-journeys-and-experiences.md#12-end-to-end-user-journeys) uses placeholders of 0.40 € per call, a default cap at 120 % of the plan, then message mode, and a trial of 50 calls or 14 days counted from go-live. Confirm these numbers with the billing unit. Prior research suggests tiers by minutes (€149 → 500 min), so decide before building Stripe products.
2. **Price points.** Pilot at €149/month excl. VAT, as the sector report recommends. Do you want a cheaper tier at launch? The research advises against competing at €79 (generic_competition_costs.md B5).
3. **Whose number?** Does Lunex hold the Twilio number under each business's KYC documents (cleaner legally, slower onboarding) or under a Lunex entity with sub-allocation (faster, but Twilio rules may not allow it for local numbers)? Confirm with Twilio before phase 3.
4. **Recording.** Should recording be offered at all in P0? Transcripts cover the use case. Recording adds CNIL information duties and storage.
5. **Who answers support** (your phone, an email address, a chat)? Owners will call when a call goes wrong.
6. **Markets.** France only, or also Belgium and Switzerland in French? This affects numbers, VAT and SMS rules (not researched).
7. **Pilot region.** The validation plan calls Île-de-France movers, while the example business in 02 is in Lyon. Pick one region for the first 10 pilots so that calls, references and word of mouth stay concentrated.

### Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| **French number KYC delays** (K-bis, address proof per business) block go-live | High | High | Ask for the SIREN at onboarding step 1; start provisioning immediately; let the browser test and website chat work while the number is `pending_kyc`; tell the owner the expected delay |
| **Caller ID masked** on forwarded calls (MAN) | Medium | Medium | Never rely on caller ID; the agent always confirms the callback number in pairs; contacts flagged `phone_masked` |
| **French voice quality or latency** below expectations | Medium | High | The phase 1 gate with measured thresholds; keep the provider behind an adapter; Vapi as fallback; tune endpointing |
| **Voice-provider lock-in** (pricing changes, outage, policy) | Medium | High | Lunex owns config, prompts, tools and records; the provider only gets compiled config; numbers stay at Twilio (portable over SIP); a documented switch runbook; an outage banner + forwarding-off advice |
| **Provider data outside the EU** | High | Medium | Disclose in the sub-processor list with SCCs; delete provider-side data after ingestion; revisit EU-region plans when revenue allows |
| **EU AI Act Art. 50 disclosure** missed or removed by an owner | Low (locked) | High (fines up to €15M / 3 %, per law-firm summaries) | The locked disclosure sentence; publish blocked without it; the test checks it is spoken |
| **CNIL recording rules** (not by default, inform and allow objection) | Medium | Medium | Off by default; disclosure + objection when on; short retention; legal review before launch |
| **SMS sender registration (AF2M)** takes days or is refused | High | Medium | Start in phase 1; email fallback; show status in Settings |
| **Wrong answer or invented price** harms a business | Medium | High | "On quote only" price type; "what we don't do" list; deterministic booking; the unanswered-question loop; a feedback button on every call |
| **Missed lead because of a Lunex failure** | Medium | High | Idempotent webhooks; extraction failure still creates a `needs_action` item; canary calls; alerts; failed calls in the operator console |
| **Solo-founder support load** | High | Medium | Strong defaults and templates; self-serve forwarding check; the per-call email as the main surface; cap pilots at 3 until support is ≤ 1 h per customer per month |
| **Unit economics at heavy usage** (managed stack loses money at €79–99 with 1,200 min, per B5) | Medium | Medium | Plan limits + overage; €149+ entry; move heavy users to a higher tier; self-host voice at volume (P2) |
| **Market is crowded** (30+ French offers at €29–149, per prior research) | High | Medium | Narrow vertical (movers: quote capture + estimate booking); sell face to face; depth on qualification for the vertical |
| **SQLite limits under concurrent webhooks** | Low (pilot) | Medium | WAL, short transactions, a single writer pattern in the worker; the Postgres trigger conditions in §17.9 |

### Assumptions

- Owners care about leads and booked visits, not AI metrics (from competitor dashboards and the sector research; to be confirmed in phase 0 interviews).
- Most calls to small movers are new-quote enquiries (Chariot limits its AI to these, 01 §2.2). Verify with pilot call data.
- Average AI-handled call lasts about 2 minutes (prior unit-economics model). Replace with pilot data.
- Owners will set conditional forwarding themselves with a carrier-specific guide (Fonio and Chariot rely on the same pattern). Some will need a phone call from you.
- Callers accept a disclosed AI receptionist when the alternative is voicemail. Measure the hang-up rate after the disclosure in the pilot.
- A business's knowledge fits in the prompt for most SMBs (under 12,000 characters).
- No caller needs an account (01 §5).
- One developer can sustain 3 pilots during phases 7–8 alongside development.
