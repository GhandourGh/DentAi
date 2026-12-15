# 10 — Security, Privacy and Infrastructure (SEC)

Owner: Agent 9 (prefix `SEC`). Planning only; no application code was changed.
Evidence tags: **[REPO]** seen in this repository · **[DOC]** vendor or regulator documentation · **[3P]** third party · **[REC]** my recommendation.

Every requirement below is tagged **A** (Milestone A, local showcase) or **B** (Milestone B, commercial pilot). Section 0 gives the split in one place.

---

## 0. Milestone split at a glance

### Milestone A: local demo requirements (must hold on a laptop with fictional data)

| # | Requirement | Why it matters for a demo | Task |
|---|---|---|---|
| A1 | `LUNEX_ENV=local` mode. The server refuses to start in `staging`/`production` with unsafe settings. The legacy `api/main.py` can never serve Lunex outside local mode | Stops the demo config from becoming the production config by accident | SEC-001 |
| A2 | Every workspace route resolves the workspace from the session membership, never from the client alone. A table-driven cross-tenant test runs over **every** route | The demo has 6 fictional businesses in one DB. A leak would be visible in a demo | SEC-003, SEC-004 |
| A3 | Route permission registry (owner/admin/staff) matching the PRD permission matrix, with a test for each route × role | Staff workflows are part of the demo | SEC-004 |
| A4 | Rate limiter v2: per-route policy, per-account login throttling, no fail-closed global cap | Demo stability; same code ships to B | SEC-005 |
| A5 | argon2id hashing with transparent rehash; common-password blocklist | Cheap and in the same code path as B | SEC-006 |
| A6 | Sessions: list, revoke, change password (revokes other sessions), idle timeout | Profile → Sessions page is in the blueprint | SEC-008 |
| A7 | Security headers + CSRF defence in depth (Origin / `Sec-Fetch-Site`) in **all** modes, plus a request body cap | Same middleware in A and B | SEC-002 |
| A8 | Structured logs with PII redaction and request ids | Logs from demos get shared in screenshots and bug reports | SEC-012 |
| A9 | Retention engine per data type, contact erasure cascade, per-contact export, caller privacy-request intake | GDPR flows are part of the product and can be fully demonstrated locally | SEC-013..016 |
| A10 | AI disclosure validator: publish is blocked without the locked sentence, the chat widget shows an "AI assistant" label, transcripts are checked | Disclosure is a product rule, not only a B legal item | SEC-017 |
| A11 | Egress URL guard (SSRF) for website import and any user-supplied URL | Website import is a demo feature and fetches arbitrary URLs | SEC-018 |
| A12 | Usage ledger per workspace (LLM tokens and latency; €0 cost for Ollama, shown as such) | The operator cost view must work with real numbers, even if they are zero | SEC-019 |
| A13 | Local scheduled snapshot + one-command restore drill | Demo data is rebuilt often; the backup path must stay tested | SEC-021 |
| A14 | Audit events for security-relevant actions | Settings → Journal is in the blueprint | SEC-009 |

**Not required in A** (show as "not connected" where there is UI): MFA, operator console auth, webhook signature checks against real providers (verifier unit tests still run in A), secrets vault, offsite backups, Sentry, uptime monitoring, legal pages, call recording, provider-side deletion.

### Milestone B: production requirements (before the first real caller)

| # | Requirement | Task |
|---|---|---|
| B1 | EU hosting: one French VM, Docker Compose (Caddy + api + worker), hardened host, CI/CD with security gates | SEC-035..037 |
| B2 | Secrets from files/env only, never logged; field-level encryption for per-workspace integration secrets | SEC-022, SEC-023 |
| B3 | Inbound webhook verification (Retell/Vapi/Twilio/Stripe): raw-body HMAC, timestamp tolerance, replay store | SEC-024 |
| B4 | Outbound webhook signing (Standard Webhooks format) with rotation | SEC-025 |
| B5 | Optional TOTP MFA for owners/admins (prompted); **mandatory** for operators. Operator console on its own origin with an IP allow-list and audited support access | SEC-026..028 |
| B6 | Recording off by default, consent/objection controls, encrypted recording storage, short-lived URLs | SEC-030 |
| B7 | Provider-side deletion (voice/SMS) synced with retention and erasure | SEC-031 |
| B8 | Encrypted offsite backups, RPO ≤ 15 min, RTO ≤ 4 h, monthly restore drill | SEC-038 |
| B9 | Sentry (EU) with scrubbing, uptime checks, alert rules | SEC-039 |
| B10 | Provider cost tracking, per-workspace spend caps, anomaly alerts | SEC-040 |
| B11 | Legal pack (ROPA, DPA, sub-processors, privacy notices, DPIA screening, TIA) **reviewed by a lawyer**; versioned acceptance records | SEC-032, SEC-033 |
| B12 | Workspace closure and account deletion | SEC-034 |
| B13 | Incident response, breach notification and DR runbooks | SEC-041 |
| B14 | Pre-pilot security verification (ASVS L1 checklist, ZAP baseline) | SEC-042 |
| B15 | Security notifications (new sign-in, MFA changes) | SEC-029 |

---

## 1. Current implementation assessment

Overall, the Lunex code is careful work for a local product. Session tokens and reset/invite/management keys are stored only as SHA-256 digests. Keys travel in URL fragments or POST bodies, never in query strings. Writes use `BEGIN IMMEDIATE` and atomic SQL. Exports use an allowlist. CSV formula injection is escaped. Backups revoke bearer material on restore. The gaps are the ones you would expect before production: no MFA, no audit log, a rate limiter that trusts the socket IP and fails closed globally, no deployment or monitoring, retention covering public chats only, no contact erasure, and a legacy entry point that exposes more than it should. **[REPO]**

### 1.1 Security audit of the current code (file:line)

Severity is judged for Milestone B exposure (internet-facing). "OK" items are strengths to preserve.

| # | Sev | Location | Finding | Recommendation | Task |
|---|---|---|---|---|---|
| F1 | **High** | `api/lunex.py:216-217` | `rate_limit` keys on `request.client.host`. Behind Caddy every request has the proxy IP, so 6 logins/min apply **globally**: one attacker locks everyone out. uvicorn is not started with `--proxy-headers/--forwarded-allow-ips` (README:27) | Resolve the client IP from `X-Forwarded-For` only when the socket peer is the trusted proxy. Bucket IPv6 by /64 | SEC-005 |
| F2 | **High** | `api/lunex.py:229-232` | Once 1,024 distinct (scope, subject) buckets exist within 60 s, **every** new subject gets 429. A distributed client (IPv6 rotation is cheap) can deny login, booking and chat to all tenants | Remove the global fail-closed cap. Bound the table by pruning and per-scope caps, and use per-account and per-workspace limits | SEC-005 |
| F3 | **High** | `api/lunex.py:350-352` | Login is throttled per IP only. There is no per-account throttle or lockout, so credential stuffing across many IPs is unlimited | Add per-account throttling (e.g. 10 failures/15 min → progressive delay plus an email alert), in addition to per-IP | SEC-005, SEC-029 |
| F4 | **High** | `api/lunex.py:863-892` | Public booking has no bot protection beyond 5/min/IP. A script can fill every slot in a business's 14-day horizon (slot exhaustion) with fake names | Honeypot + minimum fill time; per-workspace public booking quota; max future bookings per contact; owner alert on burst; B: optional Friendly Captcha | SEC-010 |
| F5 | **High** | `api/main.py:31-37,51-62,93-112` | The legacy app enables `/docs` and `/openapi.json` and mounts the Lunex router at `/lunex` **without** the security-header/Origin middleware of `lunex_server`. It also serves an unauthenticated `/chat` with no rate limit and **unbounded in-memory sessions**, so any client can create sessions until memory runs out. The Vite dev proxy (`web/vite.config.js:7`) points at this app | Never deploy `api.main`. SEC-001 makes it refuse non-loopback binds and non-local `LUNEX_ENV`. AUD removes the Lunex router from it | SEC-001, AUD |
| F6 | Med | `api/knowledge.py:33-46,129` | The Knowledge Base write endpoint (`PUT /knowledge/{corpus}/document`) is protected only by a loopback heuristic on client IP, Host and X-Forwarded-For. Behind a same-host proxy the socket peer is loopback, so safety depends on how the proxy rewrites Host and XFF | Never mount it in staging/production (SEC-001 asserts this). In Lunex, knowledge editing goes through authenticated workspace routes | SEC-001 |
| F7 | Med | `api/lunex.py:187-188` | Password hashing is scrypt N=2^14, r=8, p=1 (16 MiB). This is below current OWASP guidance (scrypt N=2^17 or argon2id m=19 MiB, t=2, p=1) **[3P: OWASP Password Storage Cheat Sheet]** | Move to argon2id via `argon2-cffi`. Verify old scrypt hashes and rehash on successful login | SEC-006 |
| F8 | Med | `api/lunex.py:319-320`, `.env.example` | `LUNEX_PUBLIC_REGISTRATION` defaults to **open** and there is no email verification. Anyone can create workspaces, which can then trigger paid resources in B | B: email verification before go-live (BE/ONB), registration rate limits, and production fail-fast if registration is open without verification | SEC-001, BE |
| F9 | Med | `api/lunex.py:345-346, 463-464, 502-503` | Account enumeration: register returns 409 "already registered". Invite returns 409 "cannot be invited" when the email has an account **in any workspace**, which leaks across tenants. Join returns 409 | Use generic responses. Register always answers "check your email" once verification exists; the invite path does not reveal other tenants' accounts | SEC-007 |
| F10 | Med | `api/lunex.py:311-316` | Sessions have a fixed 7-day expiry with no idle timeout, no metadata, no user-visible list, and no way to change the password while signed in (only reset via SMTP) | Add session metadata, a 7-day idle and 30-day absolute expiry, a list/revoke UI, and change-password revoking other sessions | SEC-008 |
| F11 | Med | `api/lunex.py:213, 1316, 1355` | One process-wide `BoundedSemaphore(2)` for the model is shared by public chat, owner playground and lead drafts. Anonymous public chat traffic (12/min/IP) can starve every tenant | Per-workspace concurrency and daily quotas; owner traffic gets priority | SEC-005, SEC-010 |
| F12 | Med | `api/lunex_server.py:98-117` | Missing HSTS, `Permissions-Policy` (needed for `microphone=(self)` once browser test calls exist), COOP/CORP. There is no request body size limit, so pydantic `max_length` runs only **after** the whole body is read | Add the headers, a 256 KiB default body cap (larger only on import routes), and a Caddy `request_body max_size` | SEC-002, SEC-035 |
| F13 | Med | `api/lunex_server.py:103-106` | The Origin check runs only when `LUNEX_ORIGIN` is set. CSRF safety then rests on `SameSite=Strict` plus JSON-only bodies (FastAPI rejects `text/plain` bodies). That works today but is implicit | Always enforce: for unsafe methods with a session cookie, require `Sec-Fetch-Site` ∈ {same-origin, none} or Origin = the configured origin. Test it | SEC-002 |
| F14 | Med | `api/lunex.py:1190-1204` | Retention covers **public chat transcripts only**, and only when the owner opts in. Leads, requests, appointments, owner playground conversations, rate-limit rows (pruned lazily), expired sessions, invites and resets have no policy. There is no contact erasure | Retention engine with blueprint defaults; erasure cascade | SEC-013, SEC-014 |
| F15 | Low | `api/lunex.py:887, 904-913` | Booking management keys never expire. They remain view-capable after the appointment, and reschedule/cancel works until the start time | Expire 30 days after the appointment end; revoke on erasure | SEC-011 |
| F16 | Low | `api/lunex.py:455-471` | The invite key is returned to the owner to share by hand (not emailed). It is bound to the email, but the joiner never proves control of that email | B: email the invite; accepting it verifies the email | SEC-011, BE |
| F17 | Low | `api/lunex.py:1134-1160` | The workspace export builds the whole payload in memory | Stream as NDJSON/ZIP; cap and paginate | SEC-015 |
| F18 | Low | `api/lunex_server.py:123-128` | `/readyz` is public and reveals whether the model is installed | Keep the probe public but return only `status`; detailed checks only from loopback or operator | SEC-039 |
| F19 | Low | `api/lunex.py:152-172` | SQLite uses the default rollback journal (no WAL), with file permissions from the umask. Data lives in `logs/` next to legacy log files | WAL + `busy_timeout`; data dir `0700` under `/var/lib/lunex`; the DB file is never in `logs/` in production | SEC-001, SEC-036, BE |
| F20 | Low | `requirements.txt` | Dependencies are unpinned (`>=`), with no lock file, vulnerability audit or secret scanning, and no CI | Lock file + pip-audit + npm audit + gitleaks in CI | SEC-037 |
| F21 | Low | `api/lunex_backup.py:24-54` | Backups are manual, local and unencrypted (but `0600`, consistent and revoke tokens on restore, which is good) | Schedule, encrypt (age), offsite EU, freshness alert | SEC-021, SEC-038 |
| F22 | Info | `api/lunex_server.py:108-112` | `/receptionist/{slug}` can be framed by **any** site. This is intended for the widget, and it is low-risk because the session cookie is Strict and absent in third-party frames | B: optional per-workspace `frame-ancestors` allow-list | SEC-002 |
| F23 | Info | `api/lunex.py:528-540` | A role change does not revoke sessions. Safe, because the role is read on every request (`workspace_account`). The blueprint says sessions are revoked on role change; the code does not do that and does not need to | Keep the live role lookup; document it | — |
| OK | — | `lunex.py:183-184, 311-316, 386-437` | Token digests; httpOnly + Strict cookie; reset keys single-use, 30 min, with a 60 s cooldown, sessions revoked, recipient never logged; constant-time compare with a dummy hash on unknown email (`:358-359`) | Preserve | — |
| OK | — | `lunex.py:770-787, 1134-1148` | CSV formula escaping; export allowlist excluding credentials and bearer links | Preserve and extend | — |
| OK | — | `lunex_mail.py:43-59` | Reset mail only with an exact HTTPS origin and SMTP over implicit TLS | Preserve; generalise into the email provider adapter (VOX) | — |
| OK | — | `lunex_server.py:25-29` | CSP without `unsafe-eval`, `object-src 'none'`, `base-uri 'none'`, `frame-ancestors 'none'` except the embed | Preserve | — |
| OK | — | `dentai/llm/costs.py:1-6` | Cost logs contain no message text | Preserve the principle in the usage ledger | — |

**Tenant isolation today.** Every workspace query in `api/lunex.py` reads `business` from the session (`business_id()`, `:205-206`) and filters `WHERE business=?`. I checked every handler, including analytics (`:1043-1075`); none takes a tenant id from the client. The existing tests cover isolation for many routes (`tests/test_lunex.py:71,147,244`) but not table-driven over all of them. **[REPO]**

---

## 2. Relevant repository files

| File | Relevance |
|---|---|
| `api/lunex.py` | Auth, sessions, invites, reset, RBAC (`workspace_account`, `MANAGERS`, `OWNER_ONLY`), rate limiting, retention, export, public endpoints |
| `api/lunex_server.py` | Production entry point: headers, CSP, framing, Origin check, health/ready, retention loop |
| `api/lunex_mail.py` | TLS-only SMTP for reset |
| `api/lunex_backup.py` | Snapshot/restore |
| `api/main.py`, `api/knowledge.py` | Legacy dev API (exposure risk F5/F6) |
| `web/vite.config.js` | Dev proxy to the legacy API; frame policy in dev |
| `web/src/components/LunexPasswordRecovery.jsx:10`, `LunexTeam.jsx:50`, `LunexBooking.jsx` | Keys read from URL fragments, sent in POST bodies |
| `tests/test_lunex*.py` | Existing security tests (rate limit, isolation, reset, invites, backup, headers) |
| `.env.example`, `.gitignore`, `requirements.txt`, `README.md:27-30` | Config, secrets hygiene, deployment notes |
| `dentai/llm/costs.py`, `dentai/guardrails.py:51` (`mask_pii`) | Usage logging and PII masking to reuse |

## 3. Existing functionality to preserve

1. Digest-only storage of every bearer secret (sessions, invites, resets, manage links).
2. Keys in URL fragments and POST bodies only; `Referrer-Policy: no-referrer`.
3. `HttpOnly` + `SameSite=Strict` session cookie (see Disagreements).
4. Live role lookup on every request; member removal revokes sessions and pending resets.
5. Atomic booking overlap check inside `BEGIN IMMEDIATE`.
6. Export allowlist; CSV formula escaping.
7. CSP and framing policy with the receptionist embed as the only frameable route.
8. Backups via the SQLite backup API, `0600`, with bearer tables cleared on restore.
9. "Never log recipient addresses, SMTP payloads, or reset secrets" (`lunex.py:390`).
10. The model is told transcripts are data, never instructions; lead-draft contacts must appear in the customer's own words (`:1321`).

## 4. Missing functionality

- Trusted-proxy IP resolution; per-account and per-workspace limits; public-form bot protection.
- argon2id; session management UI; change password; MFA; new sign-in alerts.
- Audit log (table owned by BE) and the security event catalogue.
- Route permission registry plus exhaustive RBAC/isolation tests.
- Retention per data type; contact erasure; per-contact export; caller privacy-request path; workspace closure.
- Webhook verification (inbound) and signing (outbound); SSRF guard.
- Secrets management; field-level encryption for integration credentials.
- AI disclosure enforcement; recording consent controls.
- Structured logs with redaction; error monitoring; uptime; alerting; usage/cost ledger.
- Deployment artefacts (Dockerfile, compose, Caddyfile), host hardening, CI/CD, offsite encrypted backups, DR runbook.
- Legal pack: ROPA, DPA, sub-processor list, privacy notices, DPIA screening, transfer impact assessment.

---

## 5. Proposed architecture

### 5.1 Deployment (Milestone B)

```mermaid
flowchart LR
  subgraph Internet
    C[Caller phone] --> VP[Voice platform<br/>Retell / Vapi]
    TW[Twilio numbers / SMS] --- VP
    B[Owner/staff browser]
    W[Website widget visitor]
    ST[Stripe]
  end
  subgraph VM["EU VM (France) · Docker Compose"]
    CAD[Caddy<br/>TLS, HSTS, body cap,<br/>XFF, SSE unbuffered]
    API[api: uvicorn FastAPI<br/>1 process]
    WRK[worker: python -m api.worker]
    DB[(SQLite WAL<br/>/var/lib/lunex)]
    SEC[[/run/secrets/*]]
  end
  OPS[ops.lunex origin<br/>TOTP + IP allow-list] --> CAD
  B --> CAD
  W --> CAD
  VP -- signed webhooks/tools --> CAD
  ST -- signed webhooks --> CAD
  CAD --> API
  API --- DB
  WRK --- DB
  SEC -.-> API & WRK
  WRK -- every 15 min: snapshot + age encrypt --> OBJ[(EU object storage<br/>35-day lifecycle)]
  WRK -- recordings SSE --> OBJ2[(EU object storage<br/>recordings bucket)]
  API & WRK -- errors scrubbed --> SEN[Sentry EU]
  UP[External uptime monitor] --> CAD
```

### 5.2 Request pipeline (all milestones)

```mermaid
flowchart TB
  R[Request] --> M1[Body size cap]
  M1 --> M2[Client IP resolver<br/>trusted proxy only]
  M2 --> M3[Request id + structured log context]
  M3 --> M4{Unsafe method<br/>with session cookie?}
  M4 -- yes --> M5[CSRF: Sec-Fetch-Site / Origin check]
  M4 -- no --> M6
  M5 --> M6[Route dependency: rate-limit policy]
  M6 --> M7[Route dependency: require(permission)<br/>→ membership(workspace_id, role)]
  M7 --> H[Handler uses scoped repository<br/>ws-bound queries only]
  H --> M8[Security headers + Cache-Control]
```

### 5.3 Tenant isolation at the query layer

- **Single resolution point.** `require(permission)` (from the SEC-004 registry, built on BE's memberships) returns a `Ctx(user_id, workspace_id, role)`. Handlers never read a workspace id from the body or query. `/w/:ws` in the path selects the workspace, and the dependency verifies an active membership for that `ws`. A mismatch returns **404**, not 403, so existence is never revealed.
- **Scoped repository helper.** BE's repository layer exposes `repo = Scoped(conn, ctx.workspace_id)`. Every method on tenant tables appends `workspace_id = ?`. Raw `conn.execute` on tenant tables is allowed only in migrations, the worker (with an explicit `workspace_id`), and the operator module.
- **Static guard (SEC-003).** A pytest walks the `api/` sources, extracts SQL string literals that touch tenant tables (the list lives in one constant), and fails if a statement has neither `workspace_id` nor an allowlisted marker comment `-- tenant-safe: <reason>`. It is cheap, catches regressions, and needs no ORM.
- **Dynamic guard (SEC-004).** A table-driven test enumerates `app.routes`. Every route must be declared in the permission registry (public / authenticated / permission X) or the test fails. For each workspace route it creates workspaces W1 and W2, seeds one object of each kind in W2, and calls the route as W1 owner with W2 ids, asserting 404 and no data in the body. It also calls as each role and asserts the matrix.
- **Postgres later.** When BE migrates to Postgres (blueprint §17.9 triggers), add **row-level security** policies on `workspace_id` with `SET LOCAL app.workspace_id`, as a second wall. Not before. **[REC]**

### 5.4 RBAC model

Roles: `owner`, `admin`, `staff` (memberships, BE). Platform `operator` is a **separate account type** in a separate table, origin and cookie; never a tenant membership. Callers have no account; they use capability links (digest-stored, single-purpose, expiring).

Permissions are named verbs (`leads.read`, `leads.write`, `leads.export`, `receptionist.publish`, `privacy.erase`, `privacy.export`, `team.manage`, `billing.manage`, `phone.manage`, `recording.configure`, `audit.read`...). Mapping role → permissions is **one dict** in `api/security/permissions.py`, generated from the PRD permission matrix. The UI receives the caller's permission list from `GET /api/v1/w/:ws/me`, so FE hides controls but never enforces them.

Sensitive defaults **[REC]**: `privacy.erase`, `privacy.export` (workspace), `recording.configure`, `billing.manage` and `team.manage` are owner-only. Lead CSV export is owner + admin (today owner-only, `lunex.py:776`; PRD decides). Staff can read transcripts, as the blueprint says.

### 5.5 Authentication security

| Control | A | B |
|---|---|---|
| Password hashing | argon2id (m=19 MiB, t=2, p=1), rehash scrypt on login | same |
| Password policy | 12–128 chars (kept), blocklist of the 10k most common + workspace/email substrings; no composition rules **[3P: NIST SP 800-63B]** | + optional HIBP k-anonymity check (sends a 5-char hash prefix only; default off, owner-visible toggle) |
| Session | Opaque 192-bit token, digest stored, `HttpOnly; Secure (B); SameSite=Strict; Path=/`, `__Host-` prefix in B. Idle 7 days, absolute 30 days, rotated on login, password change, MFA enrolment | same |
| CSRF | SameSite=Strict + JSON-only bodies + `Sec-Fetch-Site`/Origin check | same |
| Login throttling | per IP (/64 for v6) 10/min; per account 10 failures / 15 min → 15-min cool-down, an email alert in B | same |
| MFA | not connected (label) | TOTP (RFC 6238) + 10 recovery codes, optional for owner/admin, **prompted** after go-live, required to re-enable after a reset. **Mandatory for operators** |
| Email verification | n/a | Required before a phone number goes live (BE/ONB) |
| Step-up re-auth | — | Password (and TOTP if enrolled) within the last 10 min for: workspace export, erasure, role change to admin, recording enable, MFA disable, workspace closure |

**MFA for owners in B?** My recommendation: optional, but prompted, for the pilot, because owners are non-technical and lockouts generate support load. In return, every new sign-in sends an email alert, and step-up re-auth covers the destructive actions above. Make MFA mandatory for owners at general availability, or as soon as any tenant enables call recording. **[REC]** This matches the blueprint's "2FA for owners and admins (P1)".

### 5.6 Secret management

- **A:** `.env` (gitignored, already) loaded by a single `api/settings.py` (pydantic-settings). Secrets are typed `SecretStr` so `repr` and logs never show them.
- **B:** secrets live as **files** under `/run/secrets/` (Docker Compose `secrets:`). The source of truth is an `age`-encrypted `secrets.env.age` kept **outside** the repo in a password manager, decrypted only on the host at deploy time. There is no vault server for a solo developer. **[REC]**
- **Per-workspace secrets** (OAuth tokens for Google/Outlook, outbound webhook secrets, integration API keys) are encrypted in the DB with AES-256-GCM. The data key is wrapped by `LUNEX_MASTER_KEY` (a 32-byte file secret) and has a `key_version` column for rotation. Plaintext never leaves the service layer, the export allowlist excludes these columns, and the operator console shows only "set / not set".
- **Rotation runbook:** voice provider key, Twilio auth token, Stripe webhook secret, SMTP/email API key, Sentry DSN, master key. For each: where it is used, how to rotate with zero downtime (dual-valid window), and how to verify.
- **gitleaks** runs in pre-commit and CI; `.env.example` lists names only.

### 5.7 Webhook security

```mermaid
sequenceDiagram
  participant P as Provider (Retell/Vapi/Twilio/Stripe)
  participant C as Caddy
  participant A as API /voice/webhooks
  participant D as DB
  P->>C: POST + signature header
  C->>A: raw body preserved (no re-encoding)
  A->>A: read raw bytes (cap 1 MiB)
  A->>A: verifier[provider].verify(raw, headers, url)
  alt invalid signature or |now - ts| > 300 s
    A-->>P: 401, count webhook.signature_failed (alert ≥ 5/10 min)
  else valid
    A->>D: INSERT webhook_receipts(provider, event_id) ON CONFLICT DO NOTHING
    alt duplicate
      A-->>P: 200 (idempotent)
    else new
      A->>D: write interaction + outbox event (same txn)
      A-->>P: 200 within 2.5 s
    end
  end
```

| Provider | Mechanism (verify at build time against current docs) |
|---|---|
| Retell | `X-Retell-Signature: v={ts_ms},d={hex}`, HMAC-SHA256 over raw body + timestamp, key = API key with webhook permission; SDK `verify` helper **[DOC: docs.retellai.com/features/secure-webhook; 3P: Hookdeck]**. Also allow-list Retell's published egress IPs if offered |
| Vapi | Server URL secret header and/or HMAC (configurable credential) **[DOC: Vapi server authentication; verify]** |
| Twilio | `X-Twilio-Signature`: HMAC-SHA1 over the full URL + sorted POST params with the auth token **[DOC: Twilio webhook security]**. URL reconstruction must use the public origin, not the internal one |
| Stripe | `Stripe-Signature: t=…,v1=…`, HMAC-SHA256 of `t.payload`, 300 s tolerance **[DOC: Stripe]** |
| Tool calls (`/voice/tools/*`) | Same provider signature **plus** a per-call binding: the tool call's `provider_call_id` must exist and be `in_progress` for the workspace resolved from the called number. A valid signature for call X cannot act on workspace Y |

**Outbound** (INT delivers, SEC signs): the [Standard Webhooks](https://www.standardwebhooks.com/) format, i.e. headers `webhook-id`, `webhook-timestamp`, `webhook-signature: v1,<base64 HMAC-SHA256(id.ts.body)>`. Each endpoint has its own secret (`whsec_…`), shown once. Rotation keeps two valid secrets for 24 h. The delivery client uses the SSRF guard (SEC-018): https only in B, no private/link-local/metadata IPs (checked **after** DNS resolution and on every redirect, max 3 redirects), 5 s timeout, 256 KiB response cap. **[REC]**

### 5.8 Rate limiting

One `RateLimit(policy)` FastAPI dependency backed by the existing SQLite table, with these changes: (1) the subject comes from the trusted-proxy resolver; (2) multiple keys per policy (ip, account, workspace, slug, contact); (3) **no** global fail-closed cap, with expired rows pruned by the retention job and a hard row ceiling that deletes the oldest rows instead of refusing service; (4) policies in one table:

| Policy | Keys | Limit |
|---|---|---|
| `auth.login` | ip, email | 10/min ip; 10 fails/15 min email |
| `auth.register` | ip | 5/h |
| `auth.reset` | ip, email | 5/h ip; 1/min email (existing cooldown) |
| `public.intake` | ip, slug | 5/min ip; 60/h slug |
| `public.booking` | ip, slug, contact | 5/min ip; 30/h slug; 3 future bookings per contact |
| `public.chat.start` | ip, slug | 12/min ip; 200/day slug (configurable by plan) |
| `public.chat.msg` | ip, conversation | 12/min ip; 24 turns/conversation (existing) |
| `manage.*` | ip, key-digest | as today |
| `voice.tools` | call_id | 30/min per call |
| `export.*` | account | 5/h |

Model concurrency becomes per-workspace (1 concurrent public reply per workspace, global cap kept) so one tenant's widget cannot starve others.

### 5.9 Data retention, deletion and exports

Defaults follow the blueprint table (§17.11). I add the items the blueprint does not cover **[REC]**:

| Data | Default | Configurable | Mechanism |
|---|---|---|---|
| Recordings | off; 30 days if on | 7–90 days | worker job + provider delete |
| Transcripts (calls and public chats) | 180 days | 7–365 | job deletes segments, keeps interaction summary |
| Owner playground / test interactions | 7 days | no | job |
| Landing-page demo chats (`business IS NULL`) | 1 h (today, lazy) | no | job (not only on `start_chat`) |
| Contacts, leads, appointments, notes, tasks | until deleted, or 24 months after last interaction | P1 | job flags then deletes after 30-day notice in the Inbox |
| Audit log | 12 months | no | job |
| `notifications_sent` recipient fields | 90 days, then nulled | no | job |
| Sessions/invites/resets/rate-limit rows | at expiry | no | job |
| Application logs | 30 days | no | Docker log rotation + Sentry 30 days |
| Backups | 35 days | no | bucket lifecycle |
| `deletion_requests` (no PII) | 5 years (proof of compliance) | no | — |

**Erasure cascade** (`POST /api/v1/w/:ws/privacy/erase-contact/:id`, owner, step-up):

```mermaid
flowchart LR
  E[Owner confirms erase] --> J[deletion_requests row<br/>status=pending]
  J --> K[Job: in one txn per batch]
  K --> K1[Cancel future appointments<br/>+ notify staff]
  K --> K2[Delete interactions, segments,<br/>notes, tasks, leads, contact]
  K --> K3[Delete manage links,<br/>null notification recipients]
  K --> K4[Anonymise kept rows:<br/>past appointment slots → 'Erased contact']
  K --> P[Provider delete jobs:<br/>voice recordings/transcripts, SMS logs]
  P --> F[deletion_requests completed<br/>counts only + audit_log]
```

**Callers who have no account (data subject rights).** The business is the controller, so requests go to the business. Lunex provides the tooling:
1. The **public page** for each business (existing `/request/{slug}`) gets a "Privacy request / Demande RGPD" option: type (access, erasure, rectification, objection), name, the phone/email used. This creates an Inbox item of type `privacy_request` with a 30-day due date (Art. 12(3) GDPR).
2. On a call, the AI never deletes. It says the request will be passed on and creates the same task (blueprint 03 §…, AI owns the wording).
3. **Identity check (B):** the owner clicks "Verify requester". Lunex sends a 6-digit code to the phone/email **on file for that contact** (not to a new address supplied by the requester), and the requester enters it on a Lunex page. In A, this is shown as "not connected" and the owner confirms manually.
4. Fulfilment: access/portability uses the per-contact JSON export (SEC-015); erasure uses the cascade above. Both are logged in `deletion_requests`/`audit_log` without PII.
5. When Lunex itself (as processor) receives a request directly, the procedure forwards it to the controller (the business) within 5 working days and does not act alone (DPA clause).

### 5.10 GDPR framework

| Topic | Position | Status |
|---|---|---|
| Roles | Business = **controller** for caller/customer data. Lunex = **processor** (Art. 28). Lunex = controller for account, billing, security logs, marketing site | blueprint agrees |
| Lawful basis (business, for callers) | Art. 6(1)(b) steps at the data subject's request prior to a contract (quote, booking) and 6(1)(f) legitimate interest (call handling, summaries, follow-up). Recording: legitimate interest with a right to object before the end of the call, per CNIL guidance **[DOC: CNIL "L'écoute et l'enregistrement des appels"]** | **legal review** |
| Lawful basis (Lunex as controller) | Contract (accounts), legal obligation (invoicing), legitimate interest (security logs, fraud prevention) | legal review |
| No secondary use | Lunex does not use customer content to train or tune models. Evals use synthetic or explicitly consented, anonymised data. Stated in the DPA | [REC] |
| DPA with businesses | Art. 28(3) clauses: instructions, confidentiality, security (annex of measures = this doc §5), sub-processors (prior general authorisation + 30-day notice of changes), assistance with DSARs and DPIA, breach notice **without undue delay, target 48 h**, deletion/return at end, audits | legal review |
| DPAs with sub-processors | Host (OVHcloud/Scaleway/Hetzner), voice platform (Retell/Vapi), telephony/SMS (Twilio), LLM provider(s), email provider, Stripe (independent controller for payment data), Sentry | sign before B |
| International transfers | Voice platforms are US-based; EU data residency is typically enterprise-gated (blueprint §17.11). Rely on the EU-US Data Privacy Framework where the vendor is certified, otherwise SCCs + a transfer impact assessment. Minimise by deleting provider-side data after ingestion (SEC-031). Prefer an EU LLM (e.g. Mistral) for the post-call extraction **[REC]** | legal review |
| ROPA (Art. 30) | Two registers: Lunex as controller (30(1)) and as processor (30(2)). Markdown in `docs/legal/`, versioned | SEC-032 |
| DPIA | Screening: new technology (AI voice) + systematic processing of communications. Likely needs a DPIA from the **controller** for recording-enabled tenants; Lunex provides a DPIA support template | **legal review** |
| Special categories | The product targets non-health service businesses. **Health businesses (e.g. the legacy dental use case) are out of scope**: hosting health data for French providers requires HDS-certified hosting (Code de la santé publique L.1111-8). Templates must not ask health questions; the extraction prompt drops special-category details (existing instruction at `lunex.py:1262`) | [REC], legal review |
| Breach | Art. 33: controller → CNIL within 72 h. Lunex as processor → controller without undue delay. Runbook SEC-041 | — |
| Cookies | Only the strictly necessary session cookie, so no consent banner is needed (ePrivacy art. 82 Loi Informatique et Libertés exemption). No third-party analytics; if analytics are added later, use a cookieless, CNIL-exempt configuration | [REC] |
| SMS to callers | Transactional (confirmation, reminder, manage link) only. No marketing without prior consent (CPCE L34-5) | legal review |

### 5.11 AI disclosure (EU AI Act Article 50)

- **What applies.** Art. 50(1): providers must design AI systems that interact directly with people so the people are informed they are interacting with an AI, unless this is obvious. The information must be given clearly at the latest at the first interaction (Art. 50(5)). It has applied since **2 August 2026**, and law-firm summaries agree the Digital Omnibus did not move 50(1) **[3P: CMS, Morgan Lewis, Ropes & Gray, 2026]**. Lunex is the **provider** of the receptionist system; each business is the **deployer**.
- **Art. 50(2)** (machine-readable marking of synthetic audio/text output) may apply to the synthetic voice. Most sources say the Omnibus set its deadline to **2 December 2026**; one law-firm alert says 2027 **[3P, conflicting]**. Whether a real-time phone voice built on a third-party TTS is in scope, and who the "provider" is (Lunex or the voice platform), is **an open legal question**.
- **Product rules (A and B):**
  1. The first assistant utterance on every channel contains the locked disclosure. FR: « Je suis l'assistant virtuel (IA) de {business} ». EN: "I'm {business}'s AI assistant". The owner can edit the wording around it, never remove it. Publish is blocked without it (server-side validator, SEC-017).
  2. The web chat widget shows a persistent "Assistant IA / AI assistant" label next to the name.
  3. A transcript check verifies the first assistant segment contains the disclosure. A failure raises `compliance.disclosure_missing` (operator alert, B).
  4. When a call is transferred, staff are told the caller spoke with the AI (whisper or SMS summary).
  5. The `/legal/ai` page explains the AI use in plain FR/EN.

### 5.12 Call recording (France/EU)

- **Off by default** (blueprint). Transcription is on, because it is needed to deliver the service; this goes in the privacy notice and DPA.
- When an owner enables recording: an owner-only setting with step-up re-auth and an acknowledgement checkbox ("I have informed my staff and updated my privacy notice"), stored with the version and timestamp.
- The greeting adds a notice with an objection path (blueprint text). An objection sets `contacts.recording_objection` and stops recording for that call (VOX). Future calls from that number are not recorded.
- Recordings are stored in an EU object storage bucket (SSE on, private), fetched only through 5-minute signed URLs issued after a permission check, and deleted by retention (30 days default, 90 maximum).
- The CNIL's historical guidance (former NS 57) capped recordings at 6 months, and practitioners still cite it **[DOC: CNIL; 3P]**. Our 90-day maximum stays well below that.
- Staff legs of transferred calls are employee communications: the business must inform staff (CNIL workplace rules). Lunex provides the template text.

### 5.13 Encryption

| Layer | A | B |
|---|---|---|
| In transit, public | localhost http | TLS 1.2+ via Caddy (automatic ACME), HSTS `max-age=31536000; includeSubDomains` (preload later) |
| In transit, egress | Ollama on localhost | HTTPS only to providers; SMTP implicit TLS (existing); certificate verification never disabled |
| At rest, DB | OS disk (FileVault on the dev Mac recommended) | Provider volume. **[REC]** Put `/var/lib/lunex` on a LUKS-encrypted volume with a keyfile in `/run/secrets` only if the provider lacks at-rest encryption; otherwise rely on the provider's disk encryption (verify per provider) plus the controls below |
| At rest, secrets in DB | n/a (no integrations) | AES-256-GCM field encryption (SEC-023) |
| Backups | local `0600` | `age`-encrypted before upload; the private key is held offline (password manager), not on the VM |
| Recordings | n/a | object storage SSE + private bucket + signed URLs |

### 5.14 Deployment for a solo developer (B)

**Recommendation [REC]:** one VM in **France**: OVHcloud VPS (Gravelines/Roubaix/Strasbourg) or Scaleway (Paris). A French region is a selling point for French SMBs and keeps the sub-processor story simple. Hetzner (DE/FI) is the fallback; its 2026 price rises and unavailable cost-optimised plans make it less predictable **[3P: heise, Tom's Hardware, 2026]**.

| Item | Choice | Est. monthly cost (verify at purchase) |
|---|---|---|
| VM | 4 vCPU / 8 GB / 75+ GB NVMe, Ubuntu LTS | ~€8–20 **[3P: OVHcloud VPS-2 ≈ €8.5 listed Nov 2026; Hetzner CX/CPX 2026 rises]** |
| Object storage (backups + recordings, EU) | Same provider, separate project/credentials | ~€1–5 |
| Domain + DNS | Registrar DNS | ~€1–2 |
| Transactional email (EU) | e.g. Brevo / Scaleway TEM / Mailjet (French) | €0–15 |
| Error monitoring | Sentry EU, Developer/Team plan | €0–26 |
| Uptime monitoring | Better Stack / UptimeRobot free tier, with SMS/phone alert | €0–10 |
| Off-host secret/key storage | Password manager (existing) | €0–3 |
| **Total infra (excluding voice, SMS, LLM)** | | **≈ €15–60 / month** |
| Milestone A | Developer laptop, Ollama | €0 |

The stack is Docker Compose (`caddy`, `api`, `worker`), with images built in CI and pushed to GHCR. Deploys run over SSH: `docker compose pull && docker compose up -d`. Migrations run as a one-shot container before `api` starts, after an automatic pre-migration snapshot. Rollback = previous image tag + restore snapshot if the schema changed. Kubernetes is not used (blueprint agrees).

**Host hardening:** SSH keys only, no root login, `ufw` allowing 22 (restricted to the developer's IP where possible), 80 and 443; unattended-upgrades; fail2ban on sshd; the Docker daemon not exposed; containers run as non-root with read-only root filesystems, `no-new-privileges` and dropped capabilities; `/var/lib/lunex` mode `0700`.

### 5.15 Monitoring, logging, cost tracking

- **Logs:** JSON lines to stdout with `ts, level, request_id, trace_id, workspace_id, route, status, duration_ms`. A redaction filter masks emails (`c•••@d•••.fr`), phones (`06••••4218`, reusing `dentai/guardrails.mask_pii`), bearer tokens, `key`/`password`/`token` fields and slugs/keys in paths. Request and response bodies are never logged. uvicorn access logs are replaced by this middleware. Docker `json-file` rotation (10 MB × 5) gives ≈ 30 days.
- **Errors:** Sentry EU with `send_default_pii=False`, a `before_send` scrubber built on the same redaction, frontend source maps uploaded but not served, and tracing at a 10% sample rate.
- **Uptime:** external checks on `/healthz` (1 min) and `/readyz` (5 min). Backup freshness exposed as the `last_backup_at` field in `/readyz` detail (operator-only).
- **Alerts (B):** webhook signature failures ≥ 5 in 10 min; job queue age > 2 min; extraction failure > 5%/h; any `call.failed`; backup older than 30 min; disk > 80%; 5xx rate > 2%/5 min; cost anomaly (workspace spend > 3× its 7-day average); `compliance.disclosure_missing`.
- **Cost tracking per workspace:** a `usage_events` ledger (blueprint table, extended with `provider`, `unit`, `quantity`, `cost_micros`, `currency`, `source_event_id`). LLM calls record model, input/output tokens, latency and cost (Ollama = 0). Voice minutes and SMS segments come from provider webhooks or reports. A daily rollup produces `usage_daily(workspace_id, day, kind, quantity, cost_micros)`. Owners see "calls used"; only operators see costs (blueprint). Per-workspace **spend caps**: at 100% of the plan the workspace switches to message mode (blueprint), and a hard cost ceiling (operator-set) pauses LLM-heavy features and alerts.

### 5.16 Backups and disaster recovery

| Objective | A | B |
|---|---|---|
| RPO | 24 h (nightly local snapshot) | **≤ 15 min** (snapshot every 15 min via the existing `lunex_backup` → `age` → object storage). Option: Litestream continuous replication (RPO ≈ seconds) once the snapshot pipeline is proven |
| RTO | 30 min | **≤ 4 h** (new VM from runbook + latest snapshot); target 1 h once rehearsed |
| Retention | 7 local copies | 96 × 15-min (24 h) + 35 daily copies, enforced by bucket lifecycle |
| Verification | `restore` into a temp path + `verify()` | Nightly automated restore-verify job + **monthly manual drill** recorded in `docs/ops/dr-drills.md` |
| Scope | DB | DB + compose files + Caddy config. Secrets are restored from the password manager; recordings are excluded from DB backups (bucket versioning off; they expire by retention) |

The existing restore already revokes sessions/invites/resets and clears `busy` (`lunex_backup.py:43-47`). Keep that. Add `webhook_receipts` replay-safety: a restore could re-accept provider events, and the idempotency keys handle that.

---

## 6. Required changes (summary)

1. `api/security/` package: `settings.py` (env modes, fail-fast), `ip.py` (trusted proxy), `ratelimit.py`, `csrf.py`, `headers.py`, `passwords.py`, `permissions.py` (registry), `webhooks.py` (verify + sign), `egress.py` (SSRF), `crypto.py` (field encryption), `redact.py`, `audit.py` (event helpers).
2. `api/privacy/`: retention job, erasure cascade, contact export, privacy requests.
3. `api/usage/`: ledger + rollup + caps.
4. `deploy/`: `Dockerfile`, `compose.yaml`, `Caddyfile`, `provision.md`, `backup.sh`, `restore-drill.md`.
5. `.github/workflows/ci.yml`, `deploy.yml`; `requirements.lock`; `.gitleaks.toml`; pre-commit config.
6. `docs/legal/` (drafts for lawyer review), `docs/ops/` (runbooks).
7. Tests: `tests/security/` (isolation matrix, RBAC matrix, SQL lint, headers/CSRF, rate limits, webhooks, SSRF, redaction, retention, erasure, crypto).

## 7. Dependencies on other agents

| Need | From | Used by |
|---|---|---|
| `users`, `memberships`, `sessions` (with metadata columns), `invitations`, `/w/:ws` routing, repository layer `Scoped` | BE | SEC-003/004/008 |
| `audit_log`, `events` outbox, `jobs` runner, `deletion_requests`, `retention_policies`, `usage_events` tables | BE | SEC-009/013/014/019 |
| `contacts`, `interactions`, `transcript_segments` schema | BE | SEC-013..016 |
| Permission matrix (role × capability) | PRD | SEC-004 |
| Pages: Settings → Privacy, Profile → Sessions/Security, Journal, privacy request form | FE/UX | SEC-008/013..016/026 |
| Receptionist config schema + publish endpoint + compiled prompt | ONB, AI | SEC-017 |
| Voice/SMS provider adapters (call ids, delete APIs, recording capture) | VOX | SEC-024/030/031 |
| Outbound webhook delivery, integrations storage | INT | SEC-023/025 |
| Website import fetcher | ONB/AI | SEC-018 |
| Remove the Lunex router from `api/main.py`; split legacy | AUD | SEC-001 |
| E2E harness, CI test stage | QA | SEC-037/042 |
| Email verification flow; email provider adapter | BE/VOX | SEC-029/026 |

## 8. Implementation tasks

| ID | Title | Pri | MS | Phase | Deps (main) | Cx |
|---|---|---|---|---|---|---|
| SEC-001 | Environment modes, fail-fast production config, legacy entry-point guard | P0 | A | 1 | AUD legacy split | M |
| SEC-002 | Security headers, always-on CSRF check, body size cap | P1 | A | 1 | SEC-001 | M |
| SEC-003 | Tenant-scoping static SQL guard | P0 | A | 1 | BE schema/repo | S |
| SEC-004 | Route permission registry + RBAC & cross-tenant matrix tests | P0 | A | 1 | BE memberships, PRD matrix | M |
| SEC-005 | Rate limiter v2 (trusted proxy, policies, per-account, no global fail-closed) | P0 | A | 1 | SEC-001 | M |
| SEC-006 | argon2id + rehash-on-login + common-password blocklist | P1 | A | 1 | BE users | S |
| SEC-007 | Remove account enumeration responses | P2 | A | 1 | SEC-006 | S |
| SEC-008 | Session hardening: metadata, idle timeout, list/revoke, change password | P1 | A | 1 | BE sessions | M |
| SEC-009 | Security audit event catalogue & emission | P1 | A | 1 | BE audit_log | S |
| SEC-010 | Public endpoint abuse protection (honeypot, quotas, slot-exhaustion guard) | P1 | A | 2 | SEC-005 | M |
| SEC-011 | Capability link lifecycle (manage links, invites) | P2 | A | 2 | BE appointments | S |
| SEC-012 | Structured logging with PII redaction | P1 | A | 1 | SEC-001 | M |
| SEC-013 | Retention engine per data type | P0 | A | 2 | BE jobs, interactions | M |
| SEC-014 | Contact erasure cascade | P0 | A | 2 | BE contacts, SEC-009 | M |
| SEC-015 | Per-contact export + streamed workspace export v2 | P1 | A | 2 | BE schema | M |
| SEC-016 | Caller privacy-request intake & deadline tracking | P1 | A | 2 | SEC-014, FE inbox | M |
| SEC-017 | AI disclosure compliance validator | P0 | A | 3 | ONB config, AI prompt | S |
| SEC-018 | Egress URL guard (SSRF) | P1 | A | 3 | — | S |
| SEC-019 | Usage ledger per workspace (LLM, A) | P1 | A | 6 | BE usage_events | M |
| SEC-020 | Local scheduled snapshot + restore drill script | P2 | A | 6 | — | S |
| SEC-021 | Secrets management (file secrets, SecretStr, gitleaks, rotation runbook) | P0 | B | 6 | SEC-001 | M |
| SEC-022 | Field-level encryption for workspace secrets | P1 | B | 5 | SEC-021 | M |
| SEC-023 | Inbound webhook verification framework + replay store | P0 | B | 5 | VOX adapters | M |
| SEC-024 | Outbound webhook signing + rotation | P1 | B | 5 | INT delivery, SEC-018 | S |
| SEC-025 | TOTP MFA for owners/admins + recovery codes + step-up | P1 | B | 6 | SEC-008 | M |
| SEC-026 | Operator authentication (separate origin, TOTP mandatory, IP allow-list) | P0 | B | 6 | SEC-025 | M |
| SEC-027 | Support access grants enforcement + audit | P1 | B | 6 | SEC-026, SEC-009 | M |
| SEC-028 | Security notification emails (new sign-in, MFA, password) | P2 | B | 6 | VOX email | S |
| SEC-029 | Call recording consent & storage controls | P1 | B | 5 | VOX recording | M |
| SEC-030 | Provider-side deletion & retention sync | P0 | B | 5 | VOX delete APIs, SEC-013/014 | M |
| SEC-031 | Legal compliance pack drafts (ROPA, DPA, sub-processors, notices, DPIA, TIA) | P0 | B | 7 | — | M |
| SEC-032 | Legal acceptance records & /legal pages wiring | P0 | B | 7 | SEC-031 | S |
| SEC-033 | Workspace closure & account deletion | P1 | B | 6 | SEC-014, SEC-030 | M |
| SEC-034 | Container images (non-root, read-only) | P0 | B | 6 | SEC-001 | S |
| SEC-035 | Compose + Caddy config (TLS, HSTS, XFF, body cap, SSE) | P0 | B | 6 | SEC-034 | M |
| SEC-036 | VM provisioning & hardening runbook + script | P0 | B | 6 | SEC-035 | M |
| SEC-037 | CI/CD with security gates + dependency locking | P0 | B | 6 | SEC-034, QA | M |
| SEC-038 | Encrypted offsite backups, freshness alert, restore drills | P0 | B | 6 | SEC-020, SEC-036 | M |
| SEC-039 | Sentry EU + uptime + alert rules | P0 | B | 6 | SEC-012 | M |
| SEC-040 | Provider cost tracking, spend caps, anomaly alerts | P1 | B | 6 | SEC-019, VOX | M |
| SEC-041 | Incident response, breach notification & DR runbooks | P0 | B | 7 | SEC-038 | S |
| SEC-042 | Pre-pilot security verification (ASVS L1, ZAP baseline) | P1 | B | 7 | SEC-035, SEC-037 | M |

Full details are in `_work/tasks-SEC.json` (42 tasks: 20 in A, 22 in B).

## 9. Risks and blockers

| Risk | L | I | Mitigation |
|---|---|---|---|
| Voice platform processes audio in the US; EU residency is enterprise-only | High | Med | DPF/SCCs + TIA; delete provider-side data after ingestion (SEC-030); EU LLM for extraction; disclose in sub-processor list |
| Art. 50(2) marking may apply to synthetic voice and is unclear | Med | Med | Legal review; ask the voice vendor for its compliance position; keep the disclosure sentence regardless |
| A cross-tenant leak introduced by the large refactor from `lunex.py` into packages | Med | High | SEC-003 static guard + SEC-004 dynamic matrix are **merge blockers** from Phase 1 |
| A solo developer loses the backup key or host access | Med | High | Two copies of the `age` key and secrets bundle (password manager + offline paper/USB); DR drill monthly |
| SQLite single-host failure | Low | High | 15-min RPO; documented VM rebuild; Postgres triggers (blueprint §17.9) |
| Hosting price volatility (Hetzner 2026) | Med | Low | Provider-neutral Compose; French provider first |
| Owners without MFA get phished | Med | High | Sign-in alerts, step-up for destructive actions, MFA prompts, mandatory MFA at GA |
| Business turns on recording without informing staff/callers | Med | Med | Locked notice, acknowledgement record, template texts |
| Public widget abuse inflates LLM cost | Med | Med | Per-slug quotas, spend caps (SEC-040) |
| A health-sector tenant signs up (legacy dental heritage) | Low | High | Terms exclude health data; signup industry list excludes healthcare until HDS hosting exists |

**Items requiring professional legal review (explicit list)**
1. Controller/processor split and the DPA text (Art. 28), including breach notice timing and sub-processor change notice.
2. Lawful basis for processing caller data via an AI receptionist (6(1)(b)/(f)), and for transcription being always on.
3. Call recording: legitimate interest vs consent, wording of the notice and objection path, retention (30/90 days), and staff information duties (CNIL workplace guidance).
4. EU AI Act Art. 50(1) disclosure wording and timing on calls, chat and SMS; whether Art. 50(2) marking applies to real-time synthetic voice, and who is "provider".
5. International transfers to the voice platform, Twilio and LLM providers: DPF status, SCCs, transfer impact assessment.
6. Whether a DPIA is required (controller side) and what Lunex must provide.
7. Retention periods, especially 24-month inactivity for contacts and the 5-year retention of deletion proofs.
8. Privacy notice templates businesses must publish (callers, website widget), and the Lunex privacy policy and terms.
9. Transactional vs marketing SMS classification (CPCE L34-5) and AF2M sender rules.
10. Exclusion of health data / HDS applicability if any tenant is in a health-adjacent sector.
11. Handling of DSARs received by Lunex directly and identity-verification method for callers.
12. Liability clauses for AI errors (wrong booking, wrong price) in the terms.

## 10. Acceptance criteria (workstream level)

- **A:** `pytest tests/security` passes. Every route is in the permission registry. The cross-tenant matrix gives 0 leaks across all routes and roles. The SQL lint finds 0 unscoped tenant queries. The server refuses `LUNEX_ENV=production` with insecure settings. Logs captured during the E2E run contain 0 raw emails/phones/tokens (grep test). Erasure removes 100% of seeded rows linked to a contact and writes counts-only proof. Publish without disclosure returns 422.
- **B:** A ZAP baseline scan has no High findings. All provider webhooks with bad or expired signatures return 401 (tested per provider). Backups are ≤ 15 min old (alert verified in a drill). A restore drill into a fresh VM completes in ≤ 4 h and is documented. Sentry events contain no PII (sampled check). MFA is enforced for 100% of operator accounts. The legal pack is signed off by counsel before the first real caller.

## 11. Estimated complexity

- Milestone A: 20 tasks ≈ 14 S/M-days (5 S, 15 M) → **~3.5 developer-weeks**.
- Milestone B: 22 tasks ≈ 7 S, 14 M, 1 L... (see JSON) → **~5 developer-weeks**, plus lawyer time (external, 2–4 weeks elapsed; budget ~€1.5–4k for a fixed-fee GDPR/AI Act review **[REC, estimate; get quotes]**).

## 12. Recommended implementation order

1. **Phase 1 (with BE foundation):** SEC-001 → SEC-002 → SEC-005 → SEC-012 → SEC-006 → SEC-004 + SEC-003 (as soon as memberships land; make them merge blockers) → SEC-008 → SEC-009 → SEC-007.
2. **Phase 2:** SEC-013 → SEC-014 → SEC-015 → SEC-016 → SEC-010 → SEC-011.
3. **Phase 3:** SEC-017, SEC-018 (before website import ships).
4. **Phase 6 (A wrap-up):** SEC-019, SEC-020.
5. **B, phase 5 (voice):** SEC-021 → SEC-023 → SEC-030 → SEC-029 → SEC-022 → SEC-024.
6. **B, phase 6 (ops):** SEC-034 → SEC-035 → SEC-036 → SEC-037 → SEC-038 → SEC-039 → SEC-025 → SEC-026 → SEC-027 → SEC-040 → SEC-033 → SEC-028.
7. **B, phase 7:** SEC-031 (start early in parallel; lawyer lead time) → SEC-032 → SEC-041 → SEC-042 (last gate before the pilot).

Start SEC-031 (legal drafts) **as soon as Milestone B is green-lit**: legal review is the longest-lead item.

## 13. Disagreements with the blueprint

1. **Cookie `SameSite=Lax` (04 §17.11) → keep `Strict`.** The repo uses `Strict` (`lunex.py:315`). The usual objection, that users arriving from an email link appear logged out, does not apply to this SPA: the top-level HTML navigation needs no cookie, and every API `fetch()` from the loaded page is same-site, so the Strict cookie is sent. `Strict` removes a class of CSRF and login-CSRF variants at no UX cost. The one exception would be a server-rendered page behind auth reached from an external link; none is planned.
2. **"Sessions revoked on role change" (04 §17.1 table).** The code does not revoke sessions on a role change (`lunex.py:528-540`). It does not need to, because the role is resolved on every request. I keep that behaviour; the blueprint description should be corrected.
3. **"Rate limits (existing table) — keep for P0" (04 §17.1).** I keep the table but not the current semantics: trusting the socket IP (F1) and the global fail-closed cap (F2) are denial-of-service bugs in any proxied deployment. Fixing them is P0 for A.
4. **2FA P1 for owners.** I agree it is optional for the pilot. I add step-up re-authentication and sign-in alerts as P1 compensating controls in B, and recommend mandatory owner MFA at GA or when recording is enabled.
5. **Backups "every 15 minutes with the existing snapshot command" (§17.9).** I agree, but the existing command refuses to overwrite and produces unencrypted files. The B pipeline adds `age` encryption, upload, lifecycle and automated restore-verification (SEC-038). Litestream is an upgrade, not the starting point.
6. **Hosting "one EU VM (FR or DE region)".** I agree, and prefer a French provider over Hetzner for cost predictability (2026 price changes) and sales positioning.
7. **Blueprint retention table omits** logs, notifications, landing demo chats and deletion proofs. I added them (§5.9). These are additions, not contradictions.

Sources consulted (web): [CMS — Digital Omnibus agreement](https://cms.law/en/esp/legal-updates/eu-ai-act-developments-key-political-agreement-on-the-digital-omnibus-on-ai-implementation-timeline-and-transparency-consultation), [Morgan Lewis — Art. 50 in effect](https://www.morganlewis.com/ru/blogs/sourcingatmorganlewis/2026/08/eu-ai-acts-transparency-rules-what-went-into-effect-on-2-august), [Ropes & Gray — operationalising Art. 50](https://www.ropesgray.com/en/insights/viewpoints/102nfqm/you-talkin-to-me-operationalising-the-eu-ai-acts-transparency-obligations), [Goodwin (conflicting date)](https://www.goodwinlaw.com/en/insights/publications/2026/08/alerts-technology-dpc-eu-ai-act-transparency-obligations-now-in-force), [Retell secure webhook](https://docs.retellai.com/features/secure-webhook), [Hookdeck — Retell webhooks](https://hookdeck.com/webhooks/platforms/how-to-secure-and-verify-retell-webhooks-with-hookdeck), [CNIL — écoute et enregistrement des appels](https://www.cnil.fr/fr/lecoute-et-lenregistrement-des-appels-sur-le-lieu-de-travail), [CNIL Direct — informer](https://www.cnil.fr/fr/cnil-direct/question/enregistrement-ou-ecoute-des-conversations-telephoniques-faut-il-informer-ses?visiteur=pro), [heise — Hetzner prices](https://heise.de/-11333037), [Tom's Hardware — Hetzner](https://www.tomshardware.com/tech-industry/hetzner-to-raise-prices-by-up-to-37-percent-from-april-1), [Valebyte — OVHcloud pricing](https://valebyte.com/en/providers/ovh/).
