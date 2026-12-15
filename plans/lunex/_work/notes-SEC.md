# SEC notes (tasks extracted from 10-SECURITY-INFRASTRUCTURE.md)

Source: `plans/lunex/10-SECURITY-INFRASTRUCTURE.md`, section 8 table is canonical for IDs, priority, milestone, phase and complexity. Task objects are built from sections 1 to 9 of the same document. Where the document gives no endpoint, path or name, the field is empty.

## (a) Shared interfaces

**Modules proposed (plan section 6):** `api/security/` with `settings.py`, `ip.py`, `ratelimit.py`, `csrf.py`, `headers.py`, `passwords.py`, `permissions.py`, `webhooks.py`, `egress.py`, `crypto.py`, `redact.py`, `audit.py`; `api/privacy/` with `retention.py`, `erasure.py`, `export.py`; `api/usage/` with `ledger.py`; `deploy/` with `Dockerfile`, `compose.yaml`, `Caddyfile`, `provision.md`, `backup.sh`, `restore-drill.md`.

**Dependencies on BE (tables and helpers):**
- `users`, `memberships`, `sessions` (with metadata and idle/absolute expiry columns), `invitations`, `/w/:ws` routing.
- Repository helper `Scoped(conn, workspace_id)` (SEC-003 lints for its use).
- `audit_log`, `events` outbox, `jobs` runner, `deletion_requests`, `retention_policies`, `usage_events`, `usage_daily`, `webhook_receipts`, `legal_acceptances` (SEC-032 proposes this name; not in the document).
- `contacts`, `interactions`, `transcript_segments`, `appointments` schema.
- Manage-link (capability) rows with expiry (SEC-011).

**Dependencies on other workstreams:** PRD (permission matrix), VOX (provider adapters, recording capture, delete APIs, usage webhooks, email adapter), ONB (receptionist config and publish endpoint), AI (compiled prompt, first utterance, extraction), INT (outbound webhook delivery, integration secret storage), FE (Inbox, Profile → Sessions and Security, Settings → Privacy and Journal, /legal pages), AUD (legacy split of `api/main.py`), QA (test infrastructure, CI test stage).

**Entities and names defined here:**
- `Ctx(user_id, workspace_id, role)` returned by `require(permission)`; mismatch returns 404.
- Permission verbs: `leads.read`, `leads.write`, `leads.export`, `receptionist.publish`, `privacy.erase`, `privacy.export`, `team.manage`, `billing.manage`, `phone.manage`, `recording.configure`, `audit.read`.
- Routes: `GET /api/v1/w/:ws/me` (returns permission list), `POST /api/v1/w/:ws/privacy/erase-contact/:id`, `POST /voice/webhooks`, `GET /healthz`, `GET /readyz`.
- Events and alert names: `webhook.signature_failed`, `compliance.disclosure_missing`, `call.failed`.
- Inbox item type `privacy_request` with 30-day due date.
- Columns: `contacts.recording_objection`, `key_version` (encrypted secret columns), manage-key expiry timestamp.
- Config: `LUNEX_ENV` (local, staging, production), `LUNEX_MASTER_KEY` (32-byte file secret), `LUNEX_PUBLIC_REGISTRATION`, `LUNEX_ORIGIN`.
- Rate-limit policies (SEC-005 table): `auth.login`, `auth.register`, `auth.reset`, `public.intake`, `public.booking`, `public.chat.start`, `public.chat.msg`, `manage.*`, `voice.tools`, `export.*`.
- Retention defaults (SEC-013): transcripts 180 days, playground 7 days, demo chats 1 hour, contacts 24 months after last interaction with 30-day notice, audit 12 months, `notifications_sent` recipients 90 days, `deletion_requests` 5 years.
- Step-up re-auth window: 10 minutes (B).

## (b) Requests to other workstreams

- **BE:** `memberships` and `/w/:ws` routing (SEC-004); `sessions` metadata and expiry columns (SEC-008); `audit_log` (SEC-009); `jobs` runner, `interactions`, `retention_policies` (SEC-013); `contacts`, `appointments` schema (SEC-014, SEC-011); `usage_events`, `usage_daily` (SEC-019); `webhook_receipts` (SEC-023); `deletion_requests` (SEC-014); `users` table with password hash algorithm column (SEC-006); email-verification flow (SEC-007, B); invite-by-email (SEC-011, B).
- **PRD:** permission matrix (SEC-004); lead CSV export owner plus admin (section 5.4, currently owner only).
- **VOX:** provider adapters and webhook formats (SEC-023); delete APIs (SEC-030); recording capture (SEC-029); email adapter (SEC-028); usage webhooks and reports (SEC-040).
- **ONB:** receptionist config schema and publish endpoint returning 422 on missing disclosure (SEC-017).
- **AI:** compiled prompt and first utterance with the locked disclosure (SEC-017); transcript check (SEC-017).
- **INT:** outbound webhook delivery client (SEC-024); integration secret storage using `crypto.py` (SEC-022).
- **FE/UX:** Inbox privacy-request item (SEC-016); Profile → Sessions and Security (SEC-008, SEC-025); Settings → Privacy, Journal, Recording, Integrations (SEC-013, SEC-009, SEC-029, SEC-022, SEC-024); public `/request/{slug}` form (SEC-016); `/legal/ai` page (SEC-017, SEC-032); operator console (SEC-026, SEC-027).
- **AUD:** remove the Lunex router from `api/main.py` before SEC-001 closes.
- **QA:** test infrastructure and CI test stage (SEC-037); E2E harness (SEC-042).

## (c) Conflicts and contradictions found

1. **Task IDs in section 0 (milestone split) do not match the section 8 table.** Examples: A13 says SEC-021 (table: SEC-020). B2 says SEC-022, SEC-023 (table: SEC-021 secrets, SEC-022 encryption). B3 says SEC-024 (table: SEC-023). B4 says SEC-025 (table: SEC-024). B5 says SEC-026..028 (table: SEC-025..027). B6 says SEC-030 (table: SEC-029). B7 says SEC-031 (table: SEC-030). B11 says SEC-032, SEC-033 (table: SEC-031, SEC-032). B12 says SEC-034 (table: SEC-033). B15 says SEC-029 (table: SEC-028). **Used the section 8 table and the section 12 order (which agrees with the table).**
2. **Section 5.13 cites field encryption as SEC-023;** the table gives SEC-022. Table used.
3. **Phase conflict for SEC-021:** table says phase 6; section 12 puts it in "B, phase 5 (voice)". Table phase 6 used; the order in section 12 is kept in the plan text only.
4. **Complexity counts in section 11 do not match the table.** Section 11 says Milestone A is "5 S, 15 M"; the table gives 8 S and 12 M. Section 11 says Milestone B is "7 S, 14 M, 1 L"; the table gives 5 S, 17 M and no L. Table values used.
5. **Step-up re-auth:** section 5.10 and the SEC-014 endpoint text say "owner, step-up", but section 5.5 lists step-up as a B-only control. Task text follows 5.5 (B only). Confirm.
6. **Hosting provider:** section 5.14 prefers OVHcloud or Scaleway; section 13 item 6 says FR or DE region, and 5.14 says Hetzner is the fallback. Not a blocker; decide before SEC-036.
7. **Price figures:** section 5.14 cites 2026 prices (for example OVHcloud VPS-2 "≈ €8.5 listed Nov 2026") and marks them "verify at purchase". Not used in tasks.
8. **Article 50(2) date:** section 5.11 says the Digital Omnibus deadline is 2 December 2026, and one source says 2027. Today is 2026-12-08, so if 2 December 2026 is right this has already passed. Treat as an open legal question.
9. **Config module path:** section 5.6 names `api/settings.py`; section 6 names `api/security/settings.py`. SEC-001 uses `api/security/settings.py`.
10. **Session-role revocation:** section 13 item 2 says the blueprint's "sessions revoked on role change" should be corrected. Not a task conflict; the document decided to keep the live role lookup.

## (d) Open decisions for the user

1. MFA for owners: optional and prompted for the pilot, or mandatory at general availability or as soon as recording is enabled (section 5.5). Affects SEC-025.
2. Lead CSV export: owner only, or owner plus admin (section 5.4, PRD decides). Affects SEC-004.
3. Scanner severity threshold for CI failure (SEC-037).
4. Provider choice for VPS: OVHcloud or Scaleway, Hetzner as fallback (SEC-036).
5. Whether the optional HIBP check and Friendly Captcha are in scope for B (sections 5.5 and SEC-010). Both are listed as optional and are not included as tasks.
6. Legal decisions (section 9, 12 items): controller and processor split and DPA text; lawful basis for caller data and always-on transcription; recording consent versus legitimate interest, retention 30 or 90 days; AI Act Art. 50 wording and whether 50(2) applies to synthetic voice; international transfers (voice platform, Twilio, LLM); DPIA need; retention periods including 24-month contact inactivity; privacy notice templates; SMS classification (CPCE L34-5); health data exclusion; DSAR handling; liability clauses for AI errors. Counsel required before the first real caller.
7. Whether an EU LLM (for example Mistral) is used for post-call extraction (section 5.10).
8. Routing paths and request and response shapes for many routes are not in the document (for example session, invite, booking, public intake, operator console). Left empty in `endpoints` for tasks that do not name them.
9. Name of the operator module and of the provisioning script (SEC-026, SEC-036) are not given in the document.
