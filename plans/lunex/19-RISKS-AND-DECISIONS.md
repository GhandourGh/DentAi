# 19 · Risks and decisions

The authoritative record of architecture decisions, resolved conflicts, decisions still waiting for the product owner, risks, and items needing professional legal review. Sources: the twelve workstream plans, their notes files (`_work/notes-*.md`) and the lead's consolidation (`_work/digest.md`, `_work/LEAD-DECISIONS.md`).

## 1. Major architecture decisions (lead-confirmed)

| # | Decision | Why |
|---|---|---|
| ADR-1 | **One FastAPI monolith, one React app, one SQLite database (WAL), multi-tenant by `workspace_id`.** New code lives in the `lunex/` package (routers → services → scoped repositories); `api/lunex.py` is strangled through thin adapters, never rewritten in one go. | Solo developer; the current backend works and has tests. Postgres only when a trigger in 05 fires. |
| ADR-2 | **Unified record model:** contact (deduped by normalized phone, then email, via `contact_identifiers`) → interactions → leads (one open lead per contact and service) → appointments → tasks, notes, timeline. | Blueprint decision 1; avoids five parallel stores. |
| ADR-3 | **Booking engine preserved and generalised.** The existing atomic overlap check moves to `lunex/booking/engine.reserve`, gains capacity groups and buffers stored on the appointment row, and is the only write path for appointments — staff UI, AI tools, manage link and voice all call it. | Most reliable existing code; single source of truth for availability. |
| ADR-4 | **One live conversational agent + deterministic rules + one post-conversation extraction.** Nine canonical tools in one `ToolRegistry`; the model can only book slot ids the code issued in the same conversation; guards enforce "never invent availability / never confirm a failed booking / never fabricate business info" in code. DentAi router, evaluator and semantic cache are not carried over. | Blueprint decision 4; latency and reliability. |
| ADR-5 | **Local mode = Ollama `qwen2.5:7b` + text-simulated calls + Mailpit-style local mail sink; production = managed voice (Retell first, Vapi/ElevenLabs fallback, decided at the VOX-001 gate) + hosted LLM.** Same tool layer and business logic in both modes. | No paid services for local work; blueprint decision 3. |
| ADR-6 | **Transactional outbox (`events`) + DB-backed `jobs` table + one worker** for extraction, reminders, notifications and webhook delivery. | No external queue; restart-safe; testable. |
| ADR-7 | **Integrations extend, never carry, core logic.** Native signed outbound webhooks (Standard Webhooks), scoped API keys, ICS feed; n8n is never embedded or offered to customers (licence). | Lunex must work with no automation platform. |
| ADR-8 | **Capability-based RBAC** (PRD-001 catalogue) read by both backend `require()` and frontend guards via `/me`; roles owner / admin / staff + separate operator identity. | One permission source; testable as a generated matrix. |
| ADR-9 | **Frontend:** React Router v7 data router, TanStack Query, hybrid TypeScript (API client, app, lib), React Hook Form + zod, SSE invalidation-only, design tokens from 15. No separate apps per role. | Pending user approval of new dependencies (U4). |
| ADR-10 | **Industries are configuration templates** (one JSON template schema in 08); no per-industry code paths. | Brief rule; WF template schema. |
| ADR-11 | **Milestone A is split into A1 (core showcase) and A2 (complete showcase)** — see 00 §4. | A as planned exceeded 500 dev-days. |

## 2. Lead resolutions of cross-workstream conflicts

### 2.1 Settled during planning (binding for all plans)

| # | Conflict | Decision | Reason |
|---|---|---|---|
| L1 | Python package path: `lunex/` (AUD, BE) vs `api/lunex/` (WF, SEC, blueprint) | **`lunex/` at repo root**, imported by `api/lunex_server.py`. All plans' `api/lunex/...` paths read as `lunex/...`. | BE owns the layout; avoids a module/package name clash with `api/lunex.py` during the strangler migration. |
| L2 | Appointment statuses: `booked/done` (blueprint, PRD) vs `requested/confirmed/completed` (WF, engine) | **`requested`, `confirmed`, `cancelled`, `completed`, `no_show`.** UI labels may still say "Réservé" / "Terminé". | Matches the existing engine and WF state machine; labels are presentation. |
| L3 | Tasks page | **No Tasks nav item and no standalone page in A.** One `TasksList` component on Home ("Mes tâches"), the Inbox rail, lead drawer and contact page; deep link `?panel=tasks`. BE keeps `/tasks` endpoints. | Blueprint, PRD and UX agree; the brief was wrong. |
| L4 | Session cookie SameSite | **Lax** (+ CSRF token on unsafe methods, Origin check already in repo). | Strict breaks opening the app from notification email links. |
| L5 | Tool names | **AI plan's names are canonical**: `check_availability`, `book_appointment`, `find_booking`, `reschedule_appointment`, `cancel_appointment`, `capture_lead`, `request_callback`, `transfer_to_human`, `lookup_knowledge`. VOX/ONB names are aliases to be renamed. | One registry. |
| L6 | Tool idempotency table | **One `tool_invocations` table** (AI), used by voice webhooks too; VOX's `voice_tool_invocations` dropped. | No duplicate stores. |
| L7 | Extraction job | **`extract_interaction`** (one job for calls, chats, forms). | Channel-agnostic. |
| L8 | Event outbox | **BE's `events` table** (05 §5.5) is the outbox; INT owns webhook delivery consumers. Event names per INT 21 list plus `contact.erased`. | |
| L9 | Integrations nav | Settings → Integrations is visible in A (webhooks, API keys, ICS feed work in A). | INT puts these in A. |
| L10 | Handled-call threshold | **15 s**. | UX + PRD lean. |

### 2.2 Settled at consolidation

The lead accepts the "Recommended resolution" column for every row below. Plan text that still says otherwise is superseded.

| # | Conflict | Options / who holds which | Evidence | Recommended resolution |
|---|---|---|---|---|
| C1 | Source of truth for booking rules (appointment types, durations, buffers) for **staff manual booking** | (a) `policy_for` reads the **published** receptionist version, fallback default + admin `override_rules` (BE, ONB) ; (b) separate `appointment_types` table referenced by config so staff changes apply instantly (BE's own alternative) | notes-BE c4/d2; plan 05 s13.9; plan 09 | (b) is safer product-wise but costs a table; recommend (a) for A (already designed) and revisit if pilot owners complain. Needs user sign-off (see C.2). |
| C2 | Hours/closures: do they create a receptionist version? | Blueprint 03 s12.8: yes. ONB: no, hours stay on `workspaces`, shown in history as non-restorable lines | notes-ONB c1; plan 09 s13.1 | ONB: restoring a version must not resurrect old hours. Accept ONB. |
| C3 | Public chat conversation expiry | AUD S21 says 1 h; AI asks BE for 24 h expiry; SEC retention says demo chats 1 h, playground 7 days | notes-AUD (b) vs notes-AI (b) vs notes-SEC (a) | Two different things: landing demo = 1 h (SEC), embedded business chat = 24 h with 180-day transcript retention. Write both in plan 05/10 explicitly. |
| C4 | Permission/cross-tenant matrix test ownership | PRD-005, SEC-004, QA-004/005 all specify it | notes-QA c1; plan 11 s25 | QA-004/005 is the single implementation; SEC-004 owns only the importable route registry; close PRD-005 via QA-005. |
| C5 | Settings sub-pages with no owner: Canaux, Notifications, Confidentialite, Journal, Telephone/Facturation (B), in-app notification bell | FE built shell, Profil, Entreprise, Equipe, public pages only | notes-FE b (lead gap); plan 04 s12 | Add FE-035 (Canaux + Notifications + bell), assign Confidentialite/Journal/Recording pages to SEC tasks (SEC-013/009/029 already list them) with FE shell; Telephone/Facturation to VOX/PRD in B. |
| C6 | Operator console on same origin in A | PRD: accepted for A with separate cookie/table; blueprint 03 s16: separate origin + allow-list + TOTP; SEC wants TOTP in B | plan 02 s13.4; notes-PRD d7 | Accept for A only if A uses fictional data only; hard gate "separate origin + TOTP" before any real tenant (add as B gate task). User confirm. |
| C7 | Event names and payload coverage | WF consumes `appointment.marked_no_show`, `interaction.processed`; BE emits `appointment.no_show`, `interaction.*`; INT needs `lead.qualified/won/lost` (or `lead.stage_changed`), `call.completed/failed`, `human_handover.requested`, `callback.requested`, `task.overdue` (WF names it `task.overdue_detected`); SEC `webhook.signature_failed`, `compliance.disclosure_missing`; AI `interaction.extracted/escalated`, `knowledge_gap.recorded` (WF: `knowledge_gap.threshold_reached`) | notes-WF a, notes-BE a, notes-INT b R2, notes-AI a | One event catalogue file owned by BE (L8): see E.3. INT delivers only the INT-list names; WF/VOX rename to match. |
| C8 | Lead column for value | WF uses `value_cents` in stage endpoint/won guard; WF column list has `quote_cents`; BE schema | notes-WF b4, c5 | Keep both: `quote_cents` (quote amount) and `value_cents` (won value); BE adds `value_cents`. |
| C9 | Columns used by WF but missing from BE schema list | `is_test`, `is_spam`, `is_simulated`, `workspaces.is_demo`, `phone_masked`, `sms_ok`, timeline entries table, `knowledge_gaps`, `call_attempts`, `workflow_settings(_state)` | notes-WF c5, b6-7; draft-17 | BE adds all (WF migrations 0200-0299 per BE ranges); timeline table name = `timeline_entries`. |
| C10 | Requested appointments hold capacity? | WF: no in A, re-check at confirmation (double-book risk); BE: only `confirmed` holds capacity | notes-WF c8, notes-BE a | Agreed in effect; document it and show "peut etre indisponible" copy on requested items. Low risk. |
| C11 | Capability keys | PRD 28 catalogue keys; BE `require("lead.edit")`; SEC verbs `leads.read/write/export`, `receptionist.publish`, `team.manage` | notes-PRD a, notes-BE a, notes-SEC a | PRD-001 catalogue is canonical (FE reads it from `/me`); SEC and BE alias into it. See E.1. |
| C12 | Lead CSV export / interaction delete / erase rights | PRD: export owner+admin, delete interactions owner+admin; SEC Privacy page owner-only, erase owner with step-up in B; SEC open decision #2 | notes-PRD c, notes-SEC d2, c5 | Export owner+admin; erase/export-for-DSAR owner only; interaction delete owner+admin. Step-up B only. |
| C13 | Readiness | PRD: `/readyz` requires Ollama until B; AI-023: report model state without failing app; VOX wants readiness for voice/messaging | notes-PRD c10, notes-AI c11, notes-VOX b | Adopt AI-023 now: `/readyz` reports components; fail only on DB/migrations; Ollama required only in `local` mode. Add task note to VOX-002. |
| C14 | p50 vs p95 budget | BE-030 "p50 < 400 ms"; QA budget p95 < 400 ms | notes-QA c5 | Take QA (stricter) as the CI budget; keep BE-030 wording as a floor. |
| C15 | Mail transport guard | VOX-011 needs plain-SMTP Mailpit on loopback; `api/lunex_mail.py` refuses plain SMTP | notes-VOX c3 | Allow plain only when `LUNEX_ENV=local` and host is loopback; `tests/test_lunex_mail.py` must keep passing. |
| C16 | Settings module location | AUD-004 settings in `lunex/core/settings`; SEC names `api/settings.py` and `api/security/settings.py` | notes-SEC c9, notes-AUD a | `lunex/core/settings.py` (AUD-004) is the one; SEC-001 extends it. |
| C17 | Task-ID inconsistencies inside plans | SEC s0 vs s8 table IDs; SEC-021 phase; QA dependency strings ("test harness", "Playwright infrastructure", "frozen-clock utilities"); WF-035/037 numbering; INT cites SEC-022..025 differently | notes-SEC c1-3, notes-QA c2, notes-WF c2-3, notes-INT c1 | Merger uses tables as canonical (all agents did) and rewrites dependency strings per notes-QA c2 mapping. |
| C18 | AUD gaps | No task renames `api/lunex_server.py` to `app.py`; `dentai/` removal; AUD-001 commit gate; per-task complexity missing (AUD, ONB, VOX, PRD) | notes-AUD c, d | Keep `api/lunex_server.py` name (no rename task); lead assigns S/M/L defaults at merge. |
| C19 | HubSpot priority | UX/blueprint put HubSpot in first P1 set; INT puts it P3 | notes-INT c | INT: P3 (pilot demand). Update UX 6.10 and landing "planned" band. |
| C20 | Home chart colour for "transfere/a rappeler" | Blueprint: amber; design system 15 and UX: ink (colour-vision adjacency) | notes-UX c3 | 15 wins; PRD acknowledges. |
| C21 | Local model memory | AI needs `qwen2.5:7b`; repo default `qwen2.5:3b`; ONB/import assumes 3B slow | notes-AI c8, plan 09 s9 | Standardise on 7B for tool conversation, 3B allowed for non-tool; verify RAM on 16 GB first (AI-002). |
| C22 | Guards cannot read Retell-hosted LLM text | AI D3; QA/VOX must expect audit-based detection | notes-AI c9 | Accept; add voice parity eval (AI-035) as B gate with VOX-001. |
| C23 | Demo vs product records | PRD: simulated inbound call creates real, badged records; blueprint: test calls never create records. WF `is_simulated`, UX `simulated`, VOX "Appel simule" | notes-PRD c, notes-AI c10 | Two modes: Test console = dry-run (`is_test`), "Simulate a customer call" = real records with `is_simulated`. Keep distinct columns. |
| C24 | Public API key in URL vs header | FE wants key in header; blueprint `/m#key` fragment, `/b/:link` | notes-FE b8 | Keep `/b|/c/:link` link ids in path (revocable ids, not secrets); manage key stays in fragment + POST body/header, never in a server log URL. |
| C25 | Tasks must link to something | PRD requests BE rule: task links to at least one of lead/interaction/contact | plan 02 s9 | BE adds CHECK in `tasks` (draft-17) - confirm. |

### 2.3 Disagreements with the blueprint

Accepted unless the row says otherwise; the blueprint is superseded on these points.

| Ws | Blueprint says | Plan proposes | Recommendation |
|---|---|---|---|
| AUD | Session PK is raw token, to be hashed (04 s17.3) | Code already stores `sha256(token)`; rename column only | Accept; do not re-hash. |
| AUD | Manage-link expiry already implemented; invite 7 d; WAL on; lead status free text; script fonts used; SameSite Lax | Not implemented; invite 24 h; rollback journal; closed enum; fonts unused; Strict in code | Treat as repo facts. Fix per BE-017/020 (expiry = end + 24 h), WAL in BE, invite expiry open (D3). |
| PRD | Statuses `booked/done`; lead stages with `qualified` boolean | Resolved to blueprint stages; statuses overridden by L2 | Leads: blueprint stages + `qualification_status`; appointments: L2. |
| PRD | Staff deletion exception (own items within 24 h) | Cut | Accept. |
| PRD | Operator console separate origin | Same origin in A | See A.1 C6. |
| PRD | (silent) admin deletes interactions; Settings -> Channels page | Added | Accept both. |
| PRD | Phone-based showcase | Simulated inbound call in A | Accept (see C23). |
| UX | KPI "Appels traites" | `Conversations traitees` in A | Accept; revert in B if phone dominates. |
| UX | Chart amber; tokens `--color-bg/text`; sticky Save everywhere; drag-only Kanban | Ink series; `canvas/ink` tokens; autosave in Receptionist; keyboard/menu move alternatives | Accept all. |
| UX | Knowledge/Tasks as pages | Sections / panels | Accept. |
| FE | (blueprint silent on stack) | React Router v7, TanStack Query, hybrid TS infra, RHF+zod, openapi-typescript | Accept subject to user approval (C.4). Minimum fallback: router + TanStack Query. |
| BE | `contact_identifiers` P1 | Needed day one (dedupe by phone or email) | Accept. |
| BE | `booked/done` | `requested/confirmed/completed/no_show/cancelled` | Superseded by L2. |
| BE | Buffers/capacity computed from type table | Stored on appointment row (`blocks_from/until`, `capacity_group`) | Accept (one indexed overlap query). |
| BE | `events.processed_at` outbox | `dispatched_at` + per-consumer `jobs` | Accept (L8). |
| BE | Appointment types in config; SameSite Lax | Types stay in config (no table); Lax recommended | Accept; see C1. |
| AI | `qualified` set by extraction | Deterministic qualification (WF s5.5) | Accept. |
| AI | Lead created post-call only | Live `capture_lead` plus extraction reconcile | Accept; user confirm (C.9). |
| AI | Output guards on all channels | Cannot cover Retell-hosted LLM | Accept with audit-based detection. |
| AI | Ollama `qwen2.5:3b` | 7B for tool conversations | Accept, RAM check. |
| AI | Model-generated greeting; prompt < 2 500 tokens vs inline 12 000 chars | Code-rendered opening (AI-Act disclosure); 6 000-char inline budget | Accept. |
| VOX | Daily PSTN health-check calls, automated forwarding verification calls | Owner-initiated verification, synthetic web calls, inbound anomaly detection (Twilio forbids automated outbound on FR numbers) | Accept; counsel to confirm. |
| VOX | `/voice/webhooks`, `/voice/tools/:name` | `/api/v1/voice/{provider}/events|inbound|tools/{name}` | Accept. |
| VOX | Retell custom LLM implied | Platform-hosted LLM with Lunex tools for P0 | Accept; confirm at VOX-001 gate. |
| VOX | SMS alphanumeric one-way, no mention of replies | Reserve STOP/opt-out slot (AF2M 2026, [3P]) | Accept; counsel confirm. |
| VOX | EU residency check | Retell processes outside EU; pilot under SCCs | User/legal decision (C.12). |
| VOX | Overage 0,40 EUR per call | Modelled cost about 0.35 EUR | Flag to PRD; pricing open. |
| WF | `booked`; five escalation reasons; movers full templates only; round-robin P1; four task kinds | Keep `confirmed`; add `safety` reason; all six templates full in A; round-robin P2; add 4 task kinds; qualified also needs reachable contact; phone match never discloses without verification | Accept all except status naming (L2 covers). |
| ONB | Hours change creates version; 12 000 chars; crawl 30 pages; SIREN step 1 | Not versioned; 6 000; 20 pages; SIREN at go-live; notifications read-only in editor; voice "non connecte" in A | Accept all (see C2). |
| SEC | SameSite Lax | Keep Strict (plan 10) | Overridden by L4; SEC to revise. |
| SEC | Sessions revoked on role change | Not needed (live role lookup) | Accept; fix blueprint text. |
| SEC | Rate limits keep as-is; backups simple; hosting FR/DE | Fix IP trust + fail-closed bugs (P0 in A); `age`-encrypted off-site backups + restore drill; French provider preferred; retention table extended | Accept. |
| QA | Usability tests only | Automated gates, eval thresholds, budgets | Accept; user to confirm CI host (C.8). |
| INT | n8n as possible internal engine | Not a product dependency (licence); Slack P1(B), HubSpot/Zapier P3, WhatsApp out of INT scope | Accept; legal check of n8n licence. |

## 3. Decisions waiting for the product owner

Numbered U1–U28 (U-number = row #). **"Pre-P1" rows must be answered before Phase 1 starts.** The recommendation column is the lead's default if you approve without changes.

| # | Decision | Options | Recommendation | Blocks | Pre-P1 |
|---|---|---|---|---|---|
| 1 | Keep or remove legacy DentAi (AUD D1) | keep as 2nd product / tag `dentai-final` and remove | Tag and remove (426 tests, ~60 % of JS bundle) | AUD-005, 007, 008, 009, 010, FE-001 cleanup, PRD-002 catch-all | Yes |
| 2 | Approve AUD-001: commit whole untracked product to a branch + tag (repo change; needs explicit approval; branch name unset) | approve / refuse / different branch | Approve, name branch e.g. `lunex-baseline` | AUD-001 and every later task | Yes |
| 3 | Timestamp convention | epoch seconds in DB + RFC 3339 UTC in API (PRD, BE, AUD) / ISO everywhere (BRIEF) | Epoch storage, RFC 3339 API | BE-001..006, draft-16/17 | Yes |
| 4 | New frontend dependencies and TypeScript level (D-FE-1/2/3/4, D-UX-3) | Full list (react-router, TanStack Query/Table/Virtual, RHF, zod, openapi-typescript, TS hybrid, vitest, RTL, msw, Radix or Base UI, sonner, dnd-kit, libphonenumber-js) / minimum router + Query / none | Approve full list; hybrid TS; pick Radix (shadcn-style owned source); drop `framer-motion` only if landing is rebuilt | FE-001..012, UX-001..016, all pages | Yes |
| 5 | Dev dependencies and CI host (D-QA-1): Vitest, Testing Library, MSW, Playwright, axe, hypothesis, xdist; GitHub Actions or other; nightly runner (Mac / small VM / rented GPU) | as listed | Approve; GitHub Actions; nightly on dev Mac initially | QA-001..003, QA-020, QA-022, AUD-002 | Yes |
| 6 | Staff booking rules source (BE C4 / A.1 C1) | published config (+ override) / `appointment_types` table | Published config for A | BE-017, ONB-031, WF-020 | Yes |
| 7 | Cookie SameSite and sessions | L4 Lax + CSRF token + Origin check; SEC proposes Strict; lifetimes 7 d idle / 30 d absolute | Lax (L4); keep lifetimes | SEC-002, FE-002, BE auth | Yes (confirm L4 given SEC dissent) |
| 8 | Existing local accounts treated as verified (grandfathered); duplicate-email behaviour on signup (409 vs neutral) | yes/no; reveal/neutral | Grandfather; neutral message before public exposure | BE auth, ONB-019, SEC-007 | Yes |
| 9 | Live lead capture during conversation (AI D2) and chat booking default (direct vs request-only) | live+reconcile / post-call only; direct / request-only per industry | Live capture; request-only default except where owner enables direct booking | AI-017..020, WF lead processor | Before AI tool tasks |
| 10 | Cancel/reschedule verification strength (name + phone match) | allow reschedule, require manage link/second factor for cancel / allow both / link only | Reschedule by phone match + name; cancel needs link or email-on-file confirmation in production | AI cancel/reschedule tools, WF W9 | Before AI tool tasks |
| 11 | Production LLM provider (chat, extraction, EU region, DPA) | hosted EU option (e.g. Mistral) / US provider / stay local | Decide after AI-026/027 evidence; prefer EU for extraction | AI-026/027, SEC DPA, B launch | No (B) |
| 12 | Legal-entity and vendor accounts, voice vendor (VOX-001 gate: Retell / Vapi / ElevenLabs), US processing under SCCs vs EU-only, recording default (off) and whether to offer it, "Lunex calls you" preview, cold transfer | per note-VOX d | Run the gate first; recording off; no preview call until counsel; warm transfer only P0 | VOX-018..038, SEC-017/029/030 | No (B) |
| 13 | Tasks panel vs page (D-UX-1) | settled L3 | n/a | - | Settled |
| 14 | Conversations traitees KPI name (D-UX-2); light theme default (D-UX-4); script fonts keep/delete (AUD D5, D-UX-5); Receptionist mobile editing (D-UX-6); ops mobile pause in A (D-UX-7) | per notes-UX | `Conversations traitees`; follow system, light fallback; delete fonts (UX-029/AUD-011); basic mobile editing; yes mobile pause | UX-005, UX-029, AUD-011, UX ops screens | Fonts: yes; others no |
| 15 | Invite expiry (AUD D3) | 24 h (code) / 7 d (blueprint) | 7 d with single-use token | BE team tasks | No |
| 16 | Operator console same origin in A (A.1 C6) | accept A-only / separate origin from start | Accept A-only (fictional data) + B gate | PRD-010, SEC-026/027 | Yes |
| 17 | MFA for owners (SEC) | optional pilot, mandatory at GA or when recording enabled | As proposed | SEC-025 | No (B) |
| 18 | Hosting provider (OVHcloud / Scaleway / Hetzner fallback), scanner severity threshold | per SEC | French provider; high+critical fails CI | SEC-036/037 | No |
| 19 | SQLite vs Postgres for B pilot | SQLite+snapshots (RPO 15 min) / Postgres day one / Litestream | SQLite for pilot; decide at B gate with BE-037 evidence | BE-037, SEC-038 | No |
| 20 | Pricing unit, billing model, overage price, billing tables owner (BE c8), handled-call billing | not decided | Decide before B pricing page; assign billing tables to PRD/BE | PRD pricing, BE billing, VOX-032 | No |
| 21 | Staff Inbox scope default; round-robin keep/cut; quiet hours 20:30-08:00; holidays in A or B; signal re-weighting; who may apply template (owner only); stage labels for real estate/venue | per notes-WF d, notes-PRD d3 | Staff sees all in A (setting in B); keep round-robin P2; confirm quiet hours; holidays B; owner-only apply | WF-009, WF-017, WF-037 | No |
| 22 | Landing demo behaviour (24-turn demo with dry-run tools or info-only) and existing-customer greeting by name (off) | per notes-AI d6/d7 | Dry-run tools on fictional businesses; greeting off | AI landing demo task | No |
| 23 | Local demo model: accept `qwen2.5:7b` minimum with "modele local" label | yes/no | Yes after RAM check | AI-002, ONB-015 | No |
| 24 | Redirect window for `/receptionist/:slug` iframe alias; workspace switcher A vs B; ownership transfer operator-only in B; French labels for roles/stages/statuses | per notes-PRD d | Alias until a dated B milestone; switcher B; operator-only | PRD-011, PRD-013, PRD-003 | No |
| 25 | Integrations: staff personal calendar connections (owner/admin only?), default webhook data level `minimal`, start Google OAuth verification before pilot, WhatsApp channel (VOX/PRD), n8n never customer-facing | per notes-INT d | Owner/admin only; `minimal`; start early; defer WhatsApp; confirm n8n internal-only | INT-009+, INT OAuth tasks | No |
| 26 | Release gate strictness and legacy tests in CI | block merge on PR eval subset / warn; legacy in CI until removal or nightly | Block on PR subset; legacy to nightly after AUD-003 | QA-020, QA-022 | No |
| 27 | Reviewer for DoD item 14 in solo setup | self-checklist / external | Self-checklist + automation | QA DoD | No |
| 28 | WF-034 (six seeds, L ceiling) split; ONB-040/041 scope; ONB HTML library (trafilatura vs bs4+readability) ; ONB-038 config location; import hours one-click | per notes-ONB d, notes-WF d13 | Split WF-034 per business; trafilatura (licence check); store demo configs under `config/demo/` | WF-034, ONB-014/038/040 | No |

## 4. Risks (ranked by likelihood × impact)

| Rank | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| 1 | Uncommitted product lost before AUD-001 (everything untracked) | M | Total | AUD-001 first; user approval (C.2) | AUD |
| 2 | Cross-tenant leak during `lunex.py` package split and `business -> workspace_id` rename | M | High | SEC-003 static guard + QA-004/005 matrix are merge blockers from Phase 1; fixture migration tests | SEC / BE / QA |
| 3 | BE schema/outbox/jobs slip blocks WF, ONB, INT, AI consumers | M | High | Build pure modules first (WF, ONB, AI tool logic); thin adapters over `lunex.py`; MSW for FE | BE / lead |
| 4 | Legal exposure before first real caller (see list below) | H | High | Counsel before pilot; A is fictional data only | SEC / VOX / WF |
| 5 | Monkeypatch seams break silently in the package split, tests pass while hitting real Ollama | M | High | AUD-014 route inventory, attribute reads, conftest guard | AUD |
| 6 | Local 7B weak at French tool calls; RAM on 16 GB; Ollama streaming tool calls unverified | H | Med-High | Narrow tools, code-driven order, bake-off, AI-002 first, degraded mode | AI |
| 7 | Voice decision gate fails latency (p95 > 2 s) or guard parity gap on Retell | M | High | Tune endpointing, third vendor, tools-side guards, audit flags, AI-035 | VOX / AI |
| 8 | Voice platform US processing (Retell) / EU residency | H | Med | SCCs + TIA, delete provider data after ingestion, EU LLM for extraction, disclose | SEC / VOX |
| 9 | SQLite writer contention (worker + SSE + API + LLM jobs + webhook delivery) | M | Med-High | WAL, busy_timeout, short tx, LLM pool of 1, batched attempts; measure in BE-025 | BE |
| 10 | SSRF through website import and webhook endpoints | M | High | IP-pinned fetcher, private-range blocks, SEC review, redirect-to-127.0.0.1 tests | SEC / ONB / INT |
| 11 | Owners publish wrong imported prices; templates state wrong facts or legal claims | M | High | Review-before-use, evidence quotes, FAQs `suggested`, `price_type: quote` blocks prices, diff in publish | ONB / WF |
| 12 | Solo developer loses backup key or host access; SQLite single-host failure | M | High | Two copies of `age` key, monthly DR drill, 15-min RPO, Postgres triggers | SEC / BE |
| 13 | Migration corrupts the one local DB; SQLite ALTER limits; two agents numbering migrations | M | High | Auto snapshot, v10 fixture tests, number ranges per owner, checksum in CI | BE |
| 14 | Dependency growth blows bundle budgets (Radix, dnd-kit, table, query, router, recharts 115 kB gz) | M | Med | Route chunks, budgets in CI from FE-011, avoid recharts or lazy-load | FE / UX |
| 15 | Unresolved contract names (tools, events, capabilities, paths) cause integration churn | H | Med | Section E canonical names; one catalogue file each; OpenAPI snapshot test | Lead / BE |
| 16 | KYC and carrier delays; ARCEP status of Lunex as number holder; automated outbound call prohibition | M | High (B) | `pending_kyc`, owner-initiated verification, counsel; start KYC day 1 | VOX |
| 17 | Owner phishing without MFA; recording enabled without informing staff/callers | M | High / Med | Sign-in alerts, step-up, MFA prompts, locked notice and acknowledgement | SEC |
| 18 | Business-time bugs (DST, closures, `closes=24`) wrong due times | M | Med | Property tests, frozen clock | WF / QA |
| 19 | Notification spam; public widget abuse inflates LLM cost | M | Med | Dedupe, digest, quiet hours; per-slug quotas, spend caps (SEC-040) | WF / SEC |
| 20 | Unit economics: overage 0,40 EUR vs cost 0.35 EUR; mobile transfers 0.16 USD/min; Retell transfer billing unknown | M | Med | Transfer budget, measure at gate, PRD pricing decision | VOX / PRD |
| 21 | Misleading demo: A looks like phone product with no phone | M | Med | Showcase banner, Simulated pill, honesty pass (PRD-004/007) | PRD |
| 22 | Roles migration locks owners out; old iframe snippets break | L | High | Old-schema fixture test; keep alias through B | BE / PRD |
| 23 | Flaky E2E erodes trust; 94 % of tests are legacy so coverage number misleads | M | Med | Quarantine with expiry; ratchet on `lunex/` only | QA |
| 24 | Health-sector tenant signs up (dental heritage) | L | High | Terms exclude health data; signup industry list excludes healthcare | SEC |
| 25 | Vendor facts unverified (Google watch channel, Zapier, n8n Embed price, WhatsApp rates, HubSpot review, Telnyx KYC, Retell FR voices/numbers/timeouts/delete API/SIP Diversion) | M | Low-Med | Resolve before B; marked [VERIFY] | INT / VOX |

Added by the lead:

| Rank | Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|---|
| L1 | Plan size: even A1 is months of solo work; scope creep from A2 into A1 | H | High | A1 gate in 18; anything not in the A1 loop table (00 §4) waits; review the tracker weekly | Lead |
| L2 | Coding agents working in parallel collide on `api/lunex.py`, migrations and shared components | M | High | File-ownership lanes and the one-writer rule in 14; migration number ranges in 17 | Lead |
| L3 | Estimates come from twelve agents with different calibration; Haiku-extracted workstreams (AUD, ONB, VOX) had sizes assigned at consolidation | H | Med | Re-estimate each phase before starting it; track actuals in 20 | Lead |

## 5. Items needing professional legal review before any real caller

| Area | Question | Source |
|---|---|---|
| GDPR roles | Controller/processor split, DPA text (Art. 28), breach notice, sub-processor change notice | plan 10 list 1 |
| Lawful basis | Caller data via AI receptionist (6(1)(b)/(f)); always-on transcription | plan 10 list 2 |
| Recording | Consent vs legitimate interest, notice and objection wording, retention 30/90 d, staff information duties (CNIL) | plan 10 list 3, plan 07 s5.15 |
| AI disclosure | EU AI Act Art. 50(1) wording/timing on calls, chat, SMS; Art. 50(2) marking for synthetic voice and who is "provider"; the Digital Omnibus date (2 Dec 2026 vs 2027) is unresolved and today is 2026-12-08, so it may already apply | plan 10 list 4; notes-SEC c8 |
| Transfers | Retell/Twilio/LLM providers: DPF, SCCs, TIA | plan 10 list 5, plan 07 s5.16 |
| DPIA, retention, privacy notices, DSAR handling, AI-error liability clauses | contacts 24 months inactivity, 5-year deletion proofs, templates for callers/widget | plan 10 lists 6-8, 11, 12 |
| Telecom | ARCEP status as number holder; automated outbound calls on FR numbers; SMS transactional vs marketing (CPCE L34-5), AF2M STOP rule | plan 07 s5.7/5.13; plan 10 list 9 |
| Health data / HDS | exclusion in terms and signup list | plan 10 list 10 |
| Sector rules | Real estate (Hoguet, ALUR, decret 2015-1437, anti-discrimination); home services (2017 depannage price-information arrete, callout fee); gas/electrical emergency numbers and safety scripts; garage motorway script and warranty FAQ answer | notes-WF d1-2 |
| FR phone numbers / KYC | Number holding, K-bis-based KYC, forwarding verification rules | plan 07 s9 |
| n8n licence | Embed licence restricts distribution/hosting for others: keep internal only | plan 21 s13, notes-INT d1 |
| Licences of added libs | phonenumbers, jsonschema, trafilatura/bs4+lxml, pypdf, python-docx, libphonenumber-js, Radix/Base UI, sonner, dnd-kit | notes-ONB b, notes-UX b (AUD to check) |
