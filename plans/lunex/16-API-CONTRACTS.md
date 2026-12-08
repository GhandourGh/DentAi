# 16 · API contracts (authoritative)

Status: lead-approved draft from the Backend workstream (05), amended by the lead. Where this file and a workstream plan disagree, **this file wins**; change it here first.

## Lead amendments (apply on top of the contract tables below)

1. **Base path and tenancy.** All workspace APIs live under `/api/v1/w/{slug}/...`; account-level APIs under `/api/v1/` (`/me`, `/auth/*`). The legacy `/api/lunex/*` stays only through thin adapters until BE-035.
2. **Timestamps.** Stored as epoch seconds in SQLite; the API always returns RFC 3339 UTC strings (`2026-12-08T13:00:00Z`) plus the workspace IANA `timezone` on workspace payloads. (Pending user confirmation, decision U3 in 19.)
3. **Errors.** `{ "error": { "code": "snake_case", "message": "human text", "details": {} } }`. Validation → 422, permission → 403, foreign workspace or missing → 404 (never 403, so existence is not leaked), conflict (slot taken, version mismatch) → 409.
4. **Auth.** httpOnly session cookie, `SameSite=Lax`, `Secure` outside loopback; CSRF: `lunex_csrf` cookie echoed in `X-CSRF-Token` on unsafe methods, plus the existing Origin check (L4).
5. **Capabilities.** `GET /api/v1/me` returns the user, memberships and the capability keys from the PRD-001 catalogue. Frontend navigation and guards read capabilities, never role names. Backend `require("<capability>")` uses the same keys; SEC verb names are aliases only.
6. **Appointment statuses** `requested | confirmed | cancelled | completed | no_show` (L2). Only `confirmed` holds capacity; `requested` is re-checked at confirmation.
7. **AI tools** use the canonical names in 06 (L5); voice provider webhooks call `/api/v1/voice/{provider}/tools/{name}`, which dispatches to the same `ToolRegistry`. Idempotency via one `tool_invocations` table (L6).
8. **Events** are those of the single catalogue in 17 §events (owned by BE, L8). Outbound webhook payloads follow 21: envelope `{id, type, version, workspace_id, occurred_at, data}`, `minimal` data level by default.
9. **Real-time.** `GET /api/v1/w/{slug}/stream` (SSE) carries `{type, id}` invalidation messages only; clients refetch. Polling fallback every 30 s.
10. **Performance budget.** API p95 < 400 ms for list/detail endpoints on the seeded showcase dataset (QA budget, C14).
11. **Readiness.** `/readyz` fails only on DB/migrations; model and provider state are reported as components (C13).

## Canonical names (resolved cross-workstream clashes)

###  Shared interfaces needing one canonical definition

#### 1 Names and fields

| Concept | Variants found | Proposed canonical | Owner |
|---|---|---|---|
| Python package | `lunex/` vs `api/lunex/` (settled L1); sibling `api/security|privacy|usage|voice|telephony|messaging|receptionist|knowledge_import` | `lunex/<module>/` for all; e.g. `lunex/security/`, `lunex/voice/`, `lunex/receptionist/`; worker `python -m lunex.worker`; eval `python -m lunex.receptionist.evals` | BE |
| Tenant column | `business` (repo), `business_id`, `workspace_id` | `workspace_id` | BE |
| Tenant URL | `/api/lunex` (legacy), `/api/v1/w/{slug}/...` (BE), `/api/v1/leads/...` (WF), `/api/v1/w/:ws/me` (SEC), `/api/v1/me` (PRD) | `/api/v1/w/{slug}/...` for tenant routes, `/api/v1/me` global (returns memberships and capabilities), `/api/v1/public/b|m|c/{link}`, `/api/v1/ops/...`; WF and ONB paths re-prefixed | BE (draft-16) |
| Workspace identifier | `:ws`, `slug`, `workspace_id` | URL `{slug}`; internal `workspace_id` (`ws_<ULID>`) | BE |
| IDs | integer repo ids vs `<prefix>_<ULID>` | `<prefix>_<ULID>`, migrated rows keep old ids | BE |
| Timestamps | epoch / ISO | DB epoch seconds, API RFC 3339 UTC (user decision C.3) | BE |
| Appointment statuses | `booked/done` vs engine | `requested, confirmed, cancelled, completed, no_show` (L2); only `confirmed` holds capacity | BE |
| Lead stages | repo enum, blueprint | `new, contacted, visit_planned, quote_sent, won, lost` + `qualification_status` (incomplete, qualified, disqualified) | WF / BE |
| Owner/assignee columns | `assignee_user_id`, `owner_user_id` | `interactions.assignee_user_id`, `leads.owner_user_id`, `contacts.owner_user_id`, `tasks.assignee_user_id`, `appointments.assignee_user_id` | BE |
| Quote vs value | `quote_cents`, `value_cents` | both (C8) | BE/WF |
| Session column | `token` | `token_digest` (rename only) | BE |
| Capabilities | PRD 28 keys; `lead.edit`; `leads.write`; `team.manage` | PRD-001 catalogue key set, dotted `resource.action`; SEC verbs and BE `require()` mapped to it; FE uses `useCan(cap)` only | PRD |
| Handled threshold | 10 s / 15 s | 15 s (L10) config constant | WF |
| Tool names | see L5 | `check_availability, book_appointment, find_booking, reschedule_appointment, cancel_appointment, capture_lead, request_callback, transfer_to_human, lookup_knowledge`; aliases `book_visit`, `create_callback`/`take_message`, `transfer_call`, `search_knowledge` | AI |
| Tool result envelope | VOX `ToolResult{ok,speak,data,side_effects,fallback_used}`; AI `ToolResult{ok,code,data,speak,must_say,retryable,hint,side_effects,fallback_used,dry_run}` | AI envelope (superset); VOX maps provider rendering | AI |
| Idempotency tables | `tool_invocations`, `voice_tool_invocations`, `idempotency_keys` (BE HTTP), `provider_webhook_receipts` | `tool_invocations` (tools), `idempotency_keys` (HTTP POST), `provider_webhook_receipts` (webhooks) - three distinct, none duplicated | BE |
| Extraction | `extract_call`, `extract_interaction`; schema `ex-1`; table `extractions` | `extract_interaction`, schema `ex-1` (no `qualified`) | AI |
| Receptionist config | `receptionist-config` 1.0, `RuntimeConfig` rt-1 -> rt-2 | rt-2 adds `tools.manage_booking`, `tools.capture_lead`, `rules.callback_promise`, `rules.safety_scripts`, per-type `customer_change_cutoff_hours`; AI and ONB agree before ONB-005 | ONB / AI |
| Inline knowledge budget | 12 000 chars / 2 500 tokens / 6 000 chars | 6 000 chars (tuned by evals) | ONB |
| CSRF | FE assumes cookie `lunex_csrf` + header `X-CSRF-Token` | Same (SEC to confirm; set at login and `/me`) | SEC |
| Shared-link ids | `:slug`, `:link` | `link` = revocable random id from `intake_links`; business slug only for `:ws` | PRD |
| Outcome keys | UX `prospect|booked|to_call|transfer_failed|unanswered|info_given|spam|test|simulated`; WF outcome groups; VOX `transfer_failed` | UX list, with WF confirming; `is_test/is_spam/is_simulated` stay flags | WF / UX |
| Job kinds | BE `@job`, AI `extract_interaction`, ONB import/crawl, VOX `reconcile`, INT delivery | One registry `lunex/jobs/kinds.py`; pools `default`, `llm` (1 thread), `delivery` | BE |
| Migration ranges | BE 0010-0099, ONB 0100-0199, WF 0200-0299, VOX 0300-0399, SEC 0400-0499, INT 0500-0599, cleanup 0900+ | As BE proposes; AI adds via BE range (tables `tool_invocations`, `offered_slots`, `extractions`, FTS5 `knowledge_fts`) | BE |
| Env prefix | `LUNEX_*`; VOX uses unprefixed `RETELL_*`, `TWILIO_*`; QA `LUNEX_LLM_URL`, `LUNEX_WORKER=inline`, `LUNEX_ENV=test` | `LUNEX_*` for app settings; vendor keys keep vendor names inside the secrets loader | SEC |
| Feature status | `connected/simulated/not_connected` (PRD), `ConnectionBadge` states `connected/not_connected/simulated/error/pending` | PRD registry values + UX adds `error/pending` | PRD / UX |

#### 2 Endpoints and streams

| Item | Variants | Canonical |
|---|---|---|
| Chat streaming | AI NDJSON events `text,tool_start,tool_result,state,rule,escalation,done,error` (old clients ignore unknown) | AI definition; FE must render |
| Live updates | BE SSE payload-free, event `entity {type,id,contact_id?}`, `reset` when `since` too old | BE; FE query-key map |
| Errors | `{error:{code,message,details}}` (AUD/ONB) vs with `request_id` (BE); 422 `details.fields[{path,code,message}]`; `details.suggestions[]`, `details.overridable` | BE form, with `request_id`; QA codes: `forbidden, slot_taken, slot_not_offered, open_lead_exists, invalid_transition, outside_rules, too_late` |
| Missing lost reason | validation error vs `invalid_transition` | `422 reason_required` (propose) |
| Voice routes | `/voice/webhooks` (SEC) vs `/api/v1/voice/{provider}/events|inbound|tools/{name}`, `/telephony/twilio/status`, `/sms/twilio/*`, `/email/{provider}/events` | VOX versions under `/api/v1`; SEC rate-limit policies `voice.tools` keyed to them |
| Integrations | `/api/v1/w/{ws}/integrations/...`, `/api/v1/ext/*`, `/ics/{token}.ics` | INT (L9) |
| Test sessions | ONB creates, AI streams `.../receptionist/test-sessions/{sid}/messages` | As AI/ONB split |
| Home | per-block errors; `inbox_needs_action_count` or `GET /inbox/count`; `/me` carries `is_demo`, paused/published version, setup status, `inbox_scope` | BE adds to draft-16 |
| Legacy | `/api/lunex/*` adapters until FE-033 | BE-035 removes after FE migration |

#### 3 Events (single catalogue in BE; L8)

| Group | Canonical names |
|---|---|
| BE | `workspace.*, member.*, contact.*, interaction.created|updated|processed, lead.*, appointment.requested|booked|rescheduled|cancelled|confirmed|completed|no_show, task.*, note.created, notification.requested|sent|failed, job.failed, retention.purged, contact.erased` |
| WF (rename to fit) | `appointment.no_show` (not `marked_no_show`), `lead.created|qualified|won|lost|reopened|assigned`, `task.overdue`, `knowledge_gap.threshold_reached` |
| INT-required additions | `call.completed`, `call.failed`, `human_handover.requested`, `callback.requested`, ids only; hydration at delivery |
| AI | `interaction.extracted`, `interaction.escalated`, `knowledge_gap.recorded`, `receptionist.guard_triggered` |
| ONB | `receptionist.draft_updated|published|restored|paused|resumed`, `knowledge_import.completed|failed`, `onboarding.step_completed`, `workspace.activated`, `test_session.started` |
| VOX/SEC | `phone.forwarding_verified`, `voice.unresolved_call`, `webhook.signature_failed`, `compliance.disclosure_missing` |
| Envelope | BE `{id, seq, type, workspace_id, occurred_at, actor, entity, data(no PII), schema, trace_id}`; INT webhook body `{id: evt_ULID, type, version, workspace_id, occurred_at, data:{object, changed[], links}}` |

#### 4 Components and hooks (FE/UX)

| Item | Canonical |
|---|---|
| Component library | `web/src/ui/{primitives,composites,charts,a11y,theme,gallery}` with `index.js` (UX); FE retires `components/ui.jsx` |
| Drawer | `open, onRequestClose, dirty`; URL sync by FE (`?item= ?lead= ?appt= ?panel=tasks`) |
| Hooks | `useSession, useWorkspace, useCan, useT, useFeature, useUrlState, useAppForm, useDirtyBlocker, useLiveStatus, wsApi(slug)`; query keys `qk.ws(slug)...` (FE) |
| Nav | `NavItem {key,label,icon,href,count?,countTone?,visible}` (UX) built from PRD-002 route manifest `{path,capability,surface,nav,lazy}` |
| Import review | One shared composite for onboarding step 2 and Receptionist Knowledge (ONB/UX) |
| Gaps panel | `web/src/components/knowledge/GapsPanel.jsx` and `pages/settings/WorkflowSettings.jsx` need FE confirmation of location |
| Test seams | `DB`, `now`, `provider`, `reset_mailer`, `MODEL` read by attribute (`clock.now()`); `clock.freeze()` (QA wraps) |
| QA support | `tests/support/{clock,ids,world,factories,faults,fake_receiver,llm_stub,route_walker}`; markers `unit, api, e2e, slow, ollama, nightly, flaky, legacy` (AUD adds `lunex`, `legacy`) |


## Endpoint contracts


Base path `/api/v1`. JSON UTF-8. Author: BE. Endpoints owned by other workstreams are listed under "Owned elsewhere" with the contract BE requires from them. `{ws}` = workspace slug. Capability keys are PRD's (02 §5.4). Milestone tag A/B per row.

## 0. Conventions

| Topic | Rule |
|---|---|
| Auth | httpOnly cookie `lunex_session` (`Secure`, `SameSite=Lax` recommended, SEC decides). Workspace routes: `/w/{ws}/…`; the workspace comes from the slug and **must match a membership**, else 404. Public routes: `/public/…`. Operator routes: `/ops/…` with cookie `lunex_ops` on the ops origin |
| IDs | Opaque strings. Never sent by client for scoping |
| Time | Requests and responses use RFC 3339 UTC (`2026-12-09T09:00:00Z`). Date-only filters (`from=2026-12-09`) are interpreted in the **workspace timezone**. Appointment objects also carry `timezone` (IANA) |
| Resource base fields | `id`, `created_at`, `updated_at`, `version` (where mutable) |
| Pagination | `GET` lists: `?limit=` (1–100, default 25) `&cursor=`; response `{"data":[…],"next_cursor":"…"|null}`. Cursor is opaque. Sorting is fixed per endpoint (stated). Counts are separate endpoints, never `total` on lists |
| Errors | `{"error":{"code":"slot_taken","message":"Ce créneau vient d'être pris.","details":{…},"request_id":"…"}}`. `message` follows `Accept-Language` (`fr` default, `en`). Codes are stable; clients switch on `code` |
| Status codes | 200/201/202/204; 400 `bad_request`; 401 `unauthenticated`; 403 `forbidden` (role lacks capability **within a workspace you belong to**); 404 `not_found` (also cross-tenant); 409 `conflict` family (`slot_taken`, `version_conflict`, `duplicate`, `already_member`, `request_in_progress`); 410 `gone` (expired link); 412 `precondition_failed`; 422 `validation_error` (+`details.fields[{path,code}]`), `outside_hours`, `closed_day`, `too_soon`, `beyond_horizon`, `max_per_day`, `idempotency_mismatch`; 423 `workspace_suspended`; 429 `rate_limited` (+`Retry-After`); 5xx `internal` (never leaks detail) |
| Idempotency | Header `Idempotency-Key: <8–64 chars>` accepted on every creating `POST` (marked **Idem**). Same key + same body within 24 h returns the original status/body with header `Idempotent-Replay: true`; same key + different body → 422 `idempotency_mismatch`; concurrent duplicate → 409 `request_in_progress`. Natural keys (below) make some endpoints idempotent without the header |
| Concurrency | Mutable resources return `version`. `PATCH`/`POST …/status` accept `If-Match: "<version>"` or body `expected_version`; mismatch → 409 `version_conflict` with `details.current` (the fresh resource). Appointments also keep `expected_starts` for the customer link |
| Unknown fields | Rejected (422) so typos are not silent |
| Rate limits | Per-scope table (SEC owns numbers). Public and auth endpoints always limited |
| Events | Mutations emit events (list in §12) in the same transaction; responses never wait for consumers |
| i18n | Server messages FR/EN; stored user content untouched |

## 1. System

| Method / path | Auth | Request | Response | Errors / notes |
|---|---|---|---|---|
| `GET /healthz` | none | — | `{"ok":true}` | liveness only |
| `GET /readyz` | none (or internal) | — | `{"ok":true,"db":"ok","migrations":"0021","worker":"ok","ollama":"ok|skipped","build":"…"}` | 503 with failing part; Ollama required only in local mode (VOX/SEC decide) |
| `GET /api/v1/openapi.json` | none in A, ops only in B | — | OpenAPI 3.1 | contract snapshot test (BE-036) |

## 2. Auth and profile

| Method / path | Role | Request | Response | Errors | Idempotency |
|---|---|---|---|---|---|
| `GET /auth/capabilities` | public | — | `{"registration_open":true,"recovery_enabled":bool,"verification_required":bool,"locales":["fr","en"]}` | — | — |
| `POST /auth/signup` (A) | public | `{email, password(12–128), name?, business_name, locale?}` | 201 `{user, workspace:{id,slug,…}, membership}` + sets cookie | 422; 429; **no 409 enumeration**: existing email returns 202 `{"status":"check_email"}` when `verification_required`, else 409 only in A local mode behind flag `LUNEX_REVEAL_DUPLICATE_EMAIL` | Idem (header) |
| `POST /auth/login` | public | `{email, password}` | 200 `{user, memberships:[{workspace:{id,slug,name},role}], default_workspace}` + cookie | 401 `invalid_credentials` (same timing for unknown email); 429; 423 if user disabled | — |
| `POST /auth/logout` | any | — | 204, clears cookie | — | yes (natural) |
| `POST /auth/password-reset/request` | public | `{email}` | 202 always | 429 | 60 s cool-down per account |
| `POST /auth/password-reset/complete` | public | `{token, password}` | 204; revokes all sessions; sends change notice | 410 `gone` invalid/expired/used | single-use token |
| `POST /auth/verify/request` (B) | session | — | 202 | 429 | cool-down 60 s |
| `POST /auth/verify/complete` (B) | public | `{token}` | 204 | 410 | single-use |
| `GET /me` | session | — | `{user:{id,email,name,locale,theme,email_verified}, memberships:[{workspace:{id,slug,name,industry,status,timezone,locale},role,capabilities:[…]}], last_workspace}` | 401 | — |
| `PATCH /me` | self | `{name?, locale?, theme?}` | `{user}` | 422 | — |
| `POST /me/password` | self | `{current_password, new_password}` | 204; revokes **other** sessions | 401 `invalid_credentials`; 422 | — |
| `GET /me/sessions` | self | — | `{data:[{id,created_at,last_seen_at,user_agent,current}]}` | — | — |
| `DELETE /me/sessions/{id}` | self | — | 204 | 404 | yes |
| `POST /invitations/accept` | public (+session optional) | `{token, email, password?, name?}` | 201 `{user, workspace, role}` + cookie. Existing account in another workspace: `password` required, membership added (no enumeration of other workspaces) | 410; 422; 429 | single-use |
| `GET /me/notification-prefs` / `PUT` | self | `{workspace?, prefs:{event_type:{channels:[…]}}, quiet_hours?:{start,end}}` | prefs | 422 | PUT idempotent |

Legacy mapping: `/api/lunex/register→/auth/signup`, `/login`, `/logout`, `/auth/capabilities`, `/auth/password-reset/*`, `/profile → PATCH /me` + `PATCH /w/{ws}/settings/business`.

## 3. Workspace, settings, Home, search, audit

| Method / path | Cap / role | Request | Response | Errors |
|---|---|---|---|---|
| `GET /w/{ws}` | any member | — | `{workspace:{id,slug,name,industry,status,timezone,locale,country,hours,closures,receptionist:{paused,published_version}}, role, capabilities}` | 404 |
| `GET /w/{ws}/settings/business` | `settings.business` view = any member read | — | business fields | — |
| `PATCH /w/{ws}/settings/business` | `settings.business` (owner, admin) | `{name?, legal_name?, siren?, address?, timezone?, locale?, hours?, closures?, industry?, avg_job_value_cents?}` + `If-Match` | updated; writes `audit_log` (before/after), emits `workspace.updated` | 422 (`timezone` unknown, overlapping ranges) ; 409 `version_conflict` |
| `GET /w/{ws}/home` | `home.view` | `?scope=` ignored for staff (server forces mine+unassigned for personal blocks) | `{needs_action:{count,items[≤10]}, tasks:{due_today,overdue,items[≤10]}, upcoming:[appointments next 7d ≤10], kpis:{new_leads_7d, booked_7d, follow_ups_due, answered_rate?}, setup:{status,checklist[…]}}` — every block is a small fixed query, **no 100-row truncation** | — |
| `GET /w/{ws}/search?q=&types=contacts,leads` | any member | q ≥ 2 chars | `{contacts:[…≤8], leads:[…≤8]}` | 422 |
| `GET /w/{ws}/events` (SSE) | any member | `?since=<seq>` or `Last-Event-ID` | `text/event-stream`; `id: <seq>`, `event: change`, `data: {"seq":n,"type":"lead.created","entity":{"type":"lead","id":"…"},"at":"…"}`; comment heartbeat every 20 s; **no payload data** | 401/404; ≤5 connections per user (429) |
| `GET /w/{ws}/audit` | `audit.view` (owner, admin) | `?action=&target_type=&actor=&from=&to=&limit&cursor` newest first | `{data:[{id,at,actor:{type,id,name?},action,target:{type,id},diff,reason}],next_cursor}` | — |
| `GET /w/{ws}/analytics` | owner, admin | `?days=7|30` | ported from legacy `/analytics` (counts by day, outcomes) | — |

## 4. Team and invitations (`/w/{ws}/team`)

| Method / path | Cap | Request | Response | Errors / rules |
|---|---|---|---|---|
| `GET /team` | any member (staff sees names/roles only) | — | `{members:[{user_id,name,email?,role,disabled,last_seen_at}], invitations:[{id,email,role,expires_at}]}` (emails hidden from staff) | — |
| `POST /team/invitations` **Idem** | `team.manage_staff`; role=admin needs `team.manage_admins` | `{email, role:"admin"|"staff"}` | 201 `{invitation, key?}` (`key` returned only when email delivery is not configured, A) | 409 `already_member`/`duplicate` — **same neutral message** whether the email has an account elsewhere (no cross-tenant leak) ; 403; 422 |
| `DELETE /team/invitations/{id}` | `team.manage_staff` | — | 204 | 404 |
| `PATCH /team/members/{user_id}` | role change/admin ↔ staff: `team.manage_admins`; disable staff: `team.manage_staff` | `{role?, disabled?}` | member | 403 (cannot change owner; cannot change self); 409 last-owner guard; revokes that user's sessions on disable |
| `DELETE /team/members/{user_id}` | as above | — | 204; deletes membership + sessions for this workspace | 409 owner |
| `POST /team/members/{user_id}/restore` | as above | — | member | — |
| `POST /team/ownership-transfer` (B) | owner | `{to_user_id, password}` | 204 | 403 |

## 5. Contacts

| Method / path | Cap | Request | Response | Notes |
|---|---|---|---|---|
| `GET /contacts` | `contact.edit` read = any member | `?q=&owner=&has=lead|appointment&cursor` ordered by `last_interaction_at DESC, id` | `{data:[contact],next_cursor}` | `q` matches name, phone (normalised), email prefix |
| `POST /contacts` **Idem** | `contact.edit` | `{name?, phone?, email?, language?, address?, owner_user_id?, sms_ok?}` | 201 contact; **if phone/email already belongs to a contact: 200 with that contact and `X-Dedupe: matched`** (never an error) | 422 if neither name nor identifier |
| `GET /contacts/{id}` | any member | — | `{contact, identifiers[], stats:{interactions,leads_open,next_appointment}, open_lead_ids[]}` | 404 |
| `PATCH /contacts/{id}` | `contact.edit` | any of `{name,language,address,sms_ok,owner_user_id, add_identifier:{kind,value}, remove_identifier_id}` + `If-Match` | contact | 409 `duplicate` if the identifier belongs to another contact (details contain that contact id → UI offers merge) |
| `GET /contacts/{id}/timeline` | any member | `?cursor&limit` newest first | `{data:[{type:"interaction|lead_event|appointment|task|note|audit",at,ref:{type,id},summary}],next_cursor}` | merged read model, no new table |
| `GET /contacts/{id}/export` | `contact.export` | — | JSON attachment (contact, identifiers, interactions with segments, leads, appointments, notes, tasks, notifications_sent) | audited |
| `DELETE /contacts/{id}` (erase) | `contact.erase` | `{confirm:true, cancel_future_appointments:true}` | 202 `{deletion_request_id}`; work runs as job `contact.erase` (SEC owns cascade rules; BE exposes `privacy.erase_contact(tx, id)`) | audited, `deletion_requests` row |
| `POST /contacts/{id}/merge` (B) | `contact.edit` (owner, admin) | `{into_contact_id}` | 200 target contact; moves identifiers, interactions, leads, appointments, tasks, notes in one tx; emits `contact.merged` | 409 if both have an open lead for the same service (UI resolves) |
| `GET /contacts/lookup?phone=&email=` | internal service + `contact.edit` | — | `{contact|null, open_leads[], next_appointment|null, last_interaction_at}` | used by AI `recognise_caller` through the **service**, not HTTP; endpoint is for staff |

Contact object: `{id, name, name_source, phone, phone_masked, email, identifiers[{id,kind,value,is_primary}], language, address, sms_ok, recording_objection, owner_user_id, customer_since, last_interaction_at, created_at, updated_at, version}`.

## 6. Interactions and Inbox

Interaction object: `{id, channel, direction, contact:{id,name,phone,email}|null, state, snoozed_until, assignee_user_id, outcome, reason, summary, next_step, extracted, lead_id, appointment_id, is_test, is_spam, started_at, ended_at, duration_s, recording:{available,expires_at}|null, version}`.

| Method / path | Cap | Request | Response | Notes |
|---|---|---|---|---|
| `GET /inbox` | `inbox.view` | `?view=todo|mine|all|spam&channel=&q=&cursor` (todo = `needs_action OR snoozed_until<=now`; mine = assignee=me; tests always excluded; staff limited to mine+unassigned when workspace setting `inbox.staff_scope=mine` (B)) | `{data:[interaction],next_cursor}` ordered `created DESC` | counts: `GET /inbox/counts → {todo, mine, all, spam}` |
| `GET /interactions/{id}` | `inbox.view` | — | `{interaction, contact, lead, appointment, tasks[], notes[], timeline[]}` | 404 |
| `GET /interactions/{id}/segments` | `inbox.view` | `?after_seq&limit≤500` | `{data:[{seq,speaker,text,start_ms,end_ms,event?}]}` | large transcripts paged |
| `PATCH /interactions/{id}` | `inbox.act` | `{state?:"done|needs_action|snoozed|info", snoozed_until?, assignee_user_id?|null, is_spam?, summary?, next_step?}` + `If-Match` | interaction | 409 version; snooze requires future time; taking an item assigned to someone else requires `?force=true` (WF "Prendre") and notifies previous assignee |
| `POST /interactions/bulk` | `inbox.act` | `{ids[≤100], action:"done|snooze|assign|spam", args}` | `{updated:[ids], failed:[{id,code}]}` | per-item transaction? **single** transaction, all-or-nothing |
| `DELETE /interactions/{id}` | `interaction.delete` (owner, admin) | — | 204; segments cascade; linked appointments/leads remain (as legacy transcript delete) | audited |
| `POST /interactions` **Idem** | `inbox.act` | staff-logged interaction `{channel, contact:{name?,phone?,email?}, summary, outcome?, started_at?}` | 201 interaction (+ contact resolved/created) | 422 |
| `POST /interactions/{id}/feedback` | `inbox.act` | `{rating:"up|down", comment?}` | 204 | owned by AI for use; BE stores in `extracted_json.feedback` |

**Internal ingestion (service API, not public HTTP)** `interactions.ingest(tx, ctx, IngestPayload)`: natural key `(workspace_id, provider, provider_call_id)`; called by VOX webhooks, simulator and AI runtime. Re-delivery returns the existing row and merges new segments by `seq`. Returns `{interaction, created:bool}`.

## 7. Leads

Lead object: `{id, contact, service_key, service, stage, qualification:{status,missing_keys,score,band}, priority, answers, value_cents, quote_cents, owner_user_id, source_interaction_id, next_step_at, lost_reason, created_at, updated_at, closed_at, version}`.

| Method / path | Cap | Request | Response | Notes |
|---|---|---|---|---|
| `GET /leads` | any member | `?stage=&owner=&service_key=&q=&view=table|board&cursor` ordered `updated DESC, id`; board view returns per-stage `{stage, items[≤25], next_cursor}` | list | — |
| `POST /leads` **Idem** | `lead.edit` | `{contact_id | contact:{name?,phone?,email?}, service_key?, service?, answers?, value_cents?, note?}` | 201 lead | **409 `duplicate` with `details.lead_id`** if an open lead exists for (contact, service_key) — UI offers "open it"; AI/automation use `leads.open_or_update` (no error, returns the existing lead) |
| `GET /leads/{id}` | any member | — | `{lead, contact, interactions[], appointments[], tasks[], notes[], timeline[]}` | — |
| `PATCH /leads/{id}` | `lead.edit` | non-stage fields: `{service_key?, service?, answers?, value_cents?, quote_cents?, quote_valid_until?, owner_user_id?, priority?, next_step_at?}` + `If-Match` | lead | staff edits win over automation (`priority_source='staff'`) |
| `DELETE /leads/{id}` | `lead.delete` (owner, admin) | — | 204 | staff mark *Lost* instead |
| `GET /leads/export.csv` | `data.export_csv` (owner, admin) | `?stage=` | `text/csv`, formula-injection safe | audited |
| Stage change | **WF** `POST /leads/{id}/stage` | BE provides `leads.set_stage(tx, ctx, lead_id, to, **args)` and WF supplies the transition guard | | listed under §11 |

## 8. Appointments and availability

Appointment object: `{id, contact:{id,name}|null, lead_id, interaction_id, name, service, type_key, starts_at, ends_at, timezone, status, assignee_user_id, location, notes, cancel_reason, cancelled_by, reschedule_count, created_by, created_at, updated_at, version}`.

| Method / path | Cap | Request | Response | Errors |
|---|---|---|---|---|
| `GET /availability` | any member | `?type_key=&from=&to=&assignee_user_id=&limit=` (≤14 days default) | `{slots:[{starts_at,ends_at,assignee_user_id?}], policy:{duration_min,buffer_before,buffer_after,lead_time_min,horizon_days}}` | 422 range too wide |
| `GET /appointments` | any member (staff default `assignee=me`) | `?from=&to=&assignee=&status=&contact_id=&cursor` ordered `starts, id`; range max 62 days | `{data,next_cursor}` — no truncation | 422 |
| `POST /appointments` **Idem** | `appointment.edit` | `{contact_id | contact:{…}, lead_id?, type_key?, service?, starts_at, minutes?, assignee_user_id?, location?, notes?, status?:"confirmed"|"requested", override_rules?:false}` | 201 appointment; emits `appointment.booked` or `appointment.requested` | **409 `slot_taken`** (+`details.suggestions[3]`), 422 `outside_hours|closed_day|too_soon|beyond_horizon|max_per_day`, 403 `override_rules` needs admin |
| `GET /appointments/{id}` | any member | — | `{appointment, contact, lead, manage_link:{active,expires_at}}` | — |
| `PATCH /appointments/{id}` | `appointment.edit` | reschedule/edit `{starts_at?, minutes?, assignee_user_id?, location?, notes?, override_rules?}` + `If-Match` | appointment (`reschedule_count++`, event `appointment.rescheduled`) | same as create + 409 `version_conflict` |
| `POST /appointments/{id}/cancel` | `appointment.edit` | `{reason?, notify_customer?:true}` | appointment (status `cancelled`, `cancelled_by:'staff'`) | 409 already cancelled (idempotent: returns 200 with current state) |
| `POST /appointments/{id}/confirm` | `appointment.edit` | `{}` (requested→confirmed; re-checks capacity) | appointment | 409 `slot_taken` + suggestions |
| `POST /appointments/{id}/status` | **WF** | `{to: completed|no_show, reason?}` | via `booking.engine.set_status` | WF §6 |
| `POST /appointments/{id}/manage-link` | `appointment.edit` | `{send:"email|sms|none"}` | 201 `{url_template:"/m#<key>"` only when `send:none` (key shown once)`}` regenerates, revokes previous | 404 |
| `GET /appointments/{id}.ics` | any member | — | `text/calendar` | — |

Legacy `POST/PUT/DELETE /appointments` map to create/PATCH/cancel (DELETE = cancel, as today).

## 9. Tasks and notes

Task object: `{id, kind, title, detail, due_at, due_state:"upcoming|due_soon|overdue", priority, status, assignee_user_id, lead_id, interaction_id, contact_id, appointment_id, created_by, completed_at, version}`.

| Method / path | Cap | Request | Response |
|---|---|---|---|
| `GET /tasks` | any member | `?view=mine|all|unassigned&status=open|done&due_before=&lead_id=&contact_id&cursor` ordered `due_at NULLS LAST, id` | list |
| `POST /tasks` **Idem** | `task.edit` | `{kind?, title, detail?, due_at?, assignee_user_id?, lead_id?, interaction_id?, contact_id?, appointment_id?, priority?}` | 201; `dedupe_key` accepted from internal callers only |
| `PATCH /tasks/{id}` | `task.edit` | `{title?, detail?, due_at?, assignee_user_id?, priority?}` + `If-Match` | task |
| `POST /tasks/{id}/complete` | `task.edit` | `{result?:"reached|no_answer|voicemail|done", note?}` | task (idempotent) ; emits `task.completed` |
| `POST /tasks/{id}/reopen` | `task.edit` | — | task |
| `GET /contacts/{id}/notes` | any member | `?cursor` | list |
| `POST /notes` **Idem** | `inbox.act`/`lead.edit` | `{contact_id, body (≤5000), interaction_id?, lead_id?, appointment_id?, mentions?:[user_id]}` | 201; mentions create in-app notifications |
| `PATCH /notes/{id}` / `DELETE /notes/{id}` | author, or owner/admin | `{body}` | note / 204 |

## 10. Notifications

| Method / path | Cap | Request | Response |
|---|---|---|---|
| `GET /notifications` | self | `?unread=true&cursor` | `{data:[{id,kind,params,link,priority,read_at,created_at}],next_cursor,unread_count}` |
| `POST /notifications/read` | self | `{ids[]}` or `{all:true}` | 204 |
| `GET /notification-rules` | `notifications.workspace` (owner, admin) | — | rules |
| `PUT /notification-rules` | same | `{rules:[{event_type,target,channels[],enabled}]}` (full replace, validated against the event catalogue) | rules; audited |

## 11. Owned elsewhere (contract BE needs)

| Owner | Endpoints | BE provides |
|---|---|---|
| ONB | `/w/{ws}/receptionist*`, `/w/{ws}/knowledge/*`, `/auth/signup` flow pieces, onboarding progress | `Ctx`, `require()`, `receptionist_versions` table, `events.emit`, `jobs.enqueue`, `audit.record`, `booking.policy_for` reading published config |
| WF | `/leads/{id}/stage`, `/appointments/{id}/status`, `/call-attempts`, `/workflow-settings`, templates, knowledge gaps, digest preview | `leads.set_stage`, `booking.engine.set_status`, `tasks.create(dedupe_key)`, `jobs.enqueue(run_after, dedupe_key)`, `jobs.cancel_by_key`, `notifications.request(...)` |
| AI | `/public/c/{link}/…` chat, test console, `tools/*` dispatch | `contacts.resolve_or_create`, `interactions.ingest`, `leads.open_or_update`, `booking.engine.reserve`, `tasks.create`, `notes.add` |
| VOX | `/voice/webhooks`, `/voice/tools/*`, phone endpoints, SMS status | `interactions.ingest` (idempotent), `usage.record`, provider interface hooks in notifications sender |
| SEC | erasure endpoint behaviour, privacy settings UI APIs, session/security list, operator MFA | `privacy.erase_contact`, `retention_policies`, `audit.record`, `operators` |
| INT | `/w/{ws}/integrations/*`, outbound webhooks | outbox consumer registry (`@on_event`) |

## 12. Event catalogue emitted by BE services

Envelope (outbox row and consumer input): `{"id":"ev_…","seq":123,"type":"lead.created","workspace_id":"ws_…","occurred_at":"…Z","actor":{"type":"user|receptionist|system|operator|customer","id":"…"},"entity":{"type":"lead","id":"ld_…"},"data":{…ids and changed field names…},"schema":1,"trace_id":"…"}`.

`workspace.created|updated|activated` · `member.invited|joined|role_changed|disabled|removed` · `contact.created|updated|merge_suggested|merged|erased` · `interaction.created|updated|assigned|state_changed|deleted` (VOX/AI add `interaction.completed`) · `lead.created|updated|assigned|stage_changed|deleted` (stage_changed emitted by `set_stage`) · `appointment.requested|booked|rescheduled|cancelled|confirmed|completed|no_show` · `task.created|updated|completed|reopened` (WF adds `task.overdue_detected`) · `note.created` · `notification.requested|sent|failed` · `job.failed` (platform) · `retention.purged`.

## 13. Public (callers, no account)

All limited per IP and per link; tenant resolved from `intake_links.slug` (`{link}`); never reveals workspace ids; disabled links return 404.

| Method / path | Request | Response | Errors / idempotency |
|---|---|---|---|
| `GET /public/b/{link}` | — | `{business:{name,timezone,locale}, channels:{form,booking,chat}, booking:{types:[{key,label,duration_min}]}, notices:{…}}` | 404 |
| `POST /public/b/{link}/requests` **Idem** | `{name, contact (phone or email), details, locale?}` | 201 `{reference, interaction_id_hash?}` (no internal ids); creates contact + `form` interaction + task via WF; emits `interaction.created` | 422; 429 |
| `GET /public/b/{link}/slots` | `?type_key=&from=&to=` | `{slots:[…], timezone}` | 404 if booking off |
| `POST /public/b/{link}/bookings` **Idem** | `{name, contact, type_key?, starts_at, details?, consent:true}` | 201 `{appointment:{starts_at,ends_at,service}, manage:{key}}` — key returned **once**, also sent by email/SMS when available | **409 `slot_taken`** (+3 suggestions), 422 rules, 429 |
| `POST /public/m/view` | `{key}` | `{appointment, can_change:bool, business}` | 410 `gone` (expired/revoked), 404 |
| `POST /public/m/slots` | `{key, from?, to?}` | slots | 410 |
| `POST /public/m/change` | `{key, starts_at, expected_starts}` | appointment | 409 `version_conflict`/`slot_taken`; 422 `too_late` (cutoff) ; 410 |
| `POST /public/m/cancel` | `{key, expected_starts, reason?}` | appointment | 422 `too_late`; idempotent (already cancelled → 200) |

Chat endpoints `/public/c/{link}/…` are AI-owned. Legacy `/intake/public/{slug}*`, `/booking-management/*` map to these.

## 14. Operator (`/ops`, separate origin and cookie; SEC hardens)

| Method / path | Role | Notes |
|---|---|---|
| `POST /ops/auth/login` | operator | email, password, TOTP (B) |
| `GET /ops/tenants?q=&status=&cursor` | operator | metadata only, no tenant content |
| `GET /ops/tenants/{id}` | operator | counts, last activity, queue age, failed jobs, plan (B) |
| `POST /ops/tenants/{id}/suspend` / `resume` | operator | `{reason}`; sets `status`, writes `audit_log` actor `operator`; tenant API then 423 |
| `GET /ops/jobs?status=failed&kind=` | operator | failed/dead-letter list |
| `POST /ops/jobs/{id}/retry` / `cancel` | operator | audited |
| `GET /ops/audit` | operator | platform + all tenants metadata |
| `GET /ops/health` | operator | worker heartbeat, queue age, last backup, migration version |
| `POST /ops/support-access` (B) | operator | request/consume a grant (BE-039) |

## 15. Legacy surface (`/api/lunex/*`)

Unchanged URLs, shapes (including `{"detail":…}` errors) and cookie, served by adapters over the same services until BE-035. Route-parity test fails if a legacy route is removed before the FE no longer calls it. Mapping table is in the BE-035 task details.
