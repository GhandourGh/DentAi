# Lunex planning digest (cross-workstream consolidation)

Sources: `_work/LEAD-DECISIONS.md` (L1-L10), `_work/notes-{AI,AUD,BE,FE,INT,ONB,PRD,QA,SEC,UX,VOX,WF}.md`, and the "Disagreements" and "Risks" sections of plans 01-11 and 21. Abbreviations: ws = workstream; "notes-X" = `_work/notes-X.md`; "plan NN" = `plans/lunex/NN-*.md`. Items already settled by L1-L10 are excluded from A and only listed in A.0 where a plan text still needs correcting.

## A. Conflicts between workstreams (not settled by LEAD-DECISIONS)

### A.0 Settled by L1-L10 but plan text still needs a one-line correction (merge-time edits)

| Plan text still saying | Fix | Source |
|---|---|---|
| `api/lunex/`, `api/security/`, `api/privacy/`, `api/usage/`, `api/voice/`, `api/telephony/`, `api/messaging/`, `api/receptionist/`, `api/knowledge_import/`, `python -m api.worker` | Read as `lunex/security/`, `lunex/privacy/`, etc. (L1 only names `api/lunex/`; the sibling `api/*` packages need the same rule) | notes-SEC (a), notes-VOX (a), notes-ONB (a), notes-WF (c1) |
| `booked/done` in UX 6.5 | `requested/confirmed/cancelled/completed/no_show` (L2) | notes-FE (c2), plan 03 |
| Plan 10 section 13.1 keeps SameSite=Strict | L4 says Lax + CSRF token + always-on Origin check; SEC must rewrite SEC-002 | plan 10 s13.1 vs L4 |
| VOX `book_visit/create_callback/transfer_call/lookup_contact`; ONB rt-1 `take_message/search_knowledge/transfer_call`; VOX `voice_tool_invocations`; VOX `extract_call` | Rename to L5/L6/L7 names; aliases kept in `ToolRegistry` | notes-AI c1-c3 |
| Brief "Tasks page" (FE) | `TasksList` panel only (L3) | notes-FE, notes-UX, notes-PRD |
| Handled-call 10 s | 15 s (L10) | notes-PRD d1, notes-UX c8 |

### A.1 Open conflicts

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

## B. Disagreements with the blueprint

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

## C. Open decisions for the user

"Pre-P1" = must be decided before Phase 1 starts.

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

## D. Top risks (likelihood x impact, ranked)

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

### D.1 Items needing professional legal review (compiled)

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

## E. Shared interfaces needing one canonical definition

### E.1 Names and fields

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

### E.2 Endpoints and streams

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

### E.3 Events (single catalogue in BE; L8)

| Group | Canonical names |
|---|---|
| BE | `workspace.*, member.*, contact.*, interaction.created|updated|processed, lead.*, appointment.requested|booked|rescheduled|cancelled|confirmed|completed|no_show, task.*, note.created, notification.requested|sent|failed, job.failed, retention.purged, contact.erased` |
| WF (rename to fit) | `appointment.no_show` (not `marked_no_show`), `lead.created|qualified|won|lost|reopened|assigned`, `task.overdue`, `knowledge_gap.threshold_reached` |
| INT-required additions | `call.completed`, `call.failed`, `human_handover.requested`, `callback.requested`, ids only; hydration at delivery |
| AI | `interaction.extracted`, `interaction.escalated`, `knowledge_gap.recorded`, `receptionist.guard_triggered` |
| ONB | `receptionist.draft_updated|published|restored|paused|resumed`, `knowledge_import.completed|failed`, `onboarding.step_completed`, `workspace.activated`, `test_session.started` |
| VOX/SEC | `phone.forwarding_verified`, `voice.unresolved_call`, `webhook.signature_failed`, `compliance.disclosure_missing` |
| Envelope | BE `{id, seq, type, workspace_id, occurred_at, actor, entity, data(no PII), schema, trace_id}`; INT webhook body `{id: evt_ULID, type, version, workspace_id, occurred_at, data:{object, changed[], links}}` |

### E.4 Components and hooks (FE/UX)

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

## F. New dependencies proposed

| Dependency | Kind | Purpose | Proposed by |
|---|---|---|---|
| react-router (v7) | npm | Router and manifest-driven routes | FE |
| @tanstack/react-query | npm | Server-state cache, optimistic updates | FE |
| react-hook-form, zod, @hookform/resolvers | npm | Forms and validation | FE |
| openapi-typescript, typescript | npm dev | Typed API client (hybrid TS) | FE |
| Radix UI primitives (or Base UI) | npm | Accessible primitives (shadcn-style owned source) | UX |
| @tanstack/react-table, @tanstack/react-virtual | npm | Tables and long lists | UX |
| sonner | npm | Toasts | UX |
| @dnd-kit/core + sortable | npm | Kanban and sortable lists (with keyboard) | UX |
| libphonenumber-js | npm (optional) | Phone formatting in UI | UX |
| cmdk | npm (later) | Command palette | UX |
| eslint-plugin-jsx-a11y, axe-core / @axe-core/playwright | npm dev | A11y lint and tests | UX / QA |
| vitest, @testing-library/*, msw, jsdom | npm dev | Unit and component tests, API mocks | FE / QA |
| Playwright | npm dev | E2E and visual tests | QA |
| recharts, framer-motion | existing | Remove or lazy-load (115 kB gz / ~45 kB gz) | FE / AUD |
| phonenumbers | pip (~5 MB) | E.164 normalisation, `phone_masked` | BE (pinned in AUD-009) |
| jsonschema | pip | Receptionist-config validation | ONB |
| trafilatura (or beautifulsoup4 + lxml / readability) | pip | Website import text extraction | ONB |
| pypdf, python-docx | pip | PDF/DOCX import | ONB |
| hypothesis, pytest-xdist | pip dev | Property tests (business time, availability), parallel runs | QA |
| ruff | pip dev | Python lint | AUD (AUD-020/022) |
| httpx | pip dev (AUD-009 only) | Test/dev client | AUD |
| pip-audit, npm audit, gitleaks, pre-commit, `requirements.lock` | tooling | Supply-chain checks in CI | SEC |
| cryptography (AES-GCM, `age` for backups) | pip / tool | Field encryption with AAD; encrypted off-site backups | SEC |
| Standard Webhooks signing helper | in-house | Outbound signatures (INT via SEC `sign_standard_webhook`) | INT / SEC |
| Retell (primary), Vapi / ElevenLabs Agents (candidates), Twilio (SIP trunk, SMS), Telnyx (evaluate) | service | Managed voice, telephony, SMS | VOX |
| Scaleway TEM / email provider, Mailpit (docker-compose.dev.yml) | service | Transactional email, local sink | VOX / AUD / SEC |
| EU-hosted LLM (e.g. Mistral) | service | Post-call extraction, chat (B) | SEC / AI |
| Ollama `qwen2.5:7b` | local model | Local tool-use conversation | AI |
| OVHcloud / Scaleway VPS (Hetzner fallback), Caddy, Docker Compose, Litestream (later) | service/infra | Production hosting, TLS, backups | SEC / BE |
| Google OAuth app + Calendar API, Slack app, (later) HubSpot, Zapier app | service | Integrations (Google verification started early) | INT |
| n8n | service | Internal tooling only, never customer-facing | INT |
| Optional: HIBP check, Friendly Captcha | service | Password/abuse controls (not tasked) | SEC |
| GitHub Actions (or other CI), self-hosted nightly runner | service | CI, nightly evals | QA |
