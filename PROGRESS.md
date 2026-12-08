# Progress

- Audited the React entry points, FastAPI routes, local model provider, calendar schema, project dependencies, and installed Ollama models.
- Selected an additive migration. Existing dental code and databases stay intact as a legacy prototype, and Lunex receives a separate database and application routes.
- Implementation priorities and acceptance criteria are recorded in [PLAN.md](PLAN.md).
- Built an authenticated owner workspace, a separate Lunex SQLite schema, manual transactional scheduling, editable leads, and persisted transcripts. Replaced the scripted landing demo with actual Ollama streaming.
- Fixed contact validation bugs uncovered by the API tests. Verified tenant isolation and concurrent booking conflict handling. Added owner-reviewed lead drafts with Ollama's JSON schema output. [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- Full suite and production build passed. Live French pricing smoke test succeeded. See [TEST_REPORT.md](TEST_REPORT.md) and [PRODUCT_STATUS.md](PRODUCT_STATUS.md) for evidence and remaining work.
- Added opt-in customer request forms and the owner inbox. Verified link revocation, tenant isolation, and migration from the existing schema. Customer-facing live booking and embedded chat remain open.
- Added opt-in self-booking on the customer request page. Verified that simultaneous confirmations cannot double-book, that manual owner bookings share the same capacity, and that revocation turns off booking without deleting records. Assistant-triggered booking and embedded chat remain open.
- Added private appointment-management links for new online bookings. The key stays out of the HTTP URL and only its digest is stored. Verified owner–customer conflict protection, stale change rejection, repeated cancellation, and management after a public intake link is revoked.
- Added an opt-in embedded receptionist with a separate public FAQ, revoked-link enforcement, and staff transcript visibility. Verified the live Ollama public-chat flow and local framing headers. Split application routes so the widget does not load the dental workspace.
- Put booking and request forms inside the widget, with a customer confirmation step. Added a Lunex-only staging entry point and verified registration, headers, public booking, owner visibility, and cancellation over real HTTP on loopback.
- Added conversational booking and callback suggestions in English and French. The resulting submission can reference the public conversation, with server checks for the business and link. Staff can open the transcript from the request inbox. Model text cannot commit a booking.
- Added owner-managed, expiring team invitations and role-scoped admin/staff accounts. Role changes apply to existing sessions. Removing access invalidates sessions, and restoring access requires sign-in.
- Implemented optional TLS SMTP password recovery with rate limits, short-lived one-use tokens, and session revocation. Test doubles verify mail handoff, concurrent reset behavior, and session isolation. Live delivery remains disabled until SMTP is configured.
- Added owner-only workspace data export and transcript deletion. Verified tenant isolation, exclusion of bearer links, refusal during active replies, and preservation of linked booking and request records.
- Added owner-configured, opt-in public chat retention to the Lunex-only server. Verified that active, recent, private, and opted-out chats are preserved, and connected requests remain readable.
- Added operator-only snapshot and restore commands, with database validation, restricted file permissions, no-overwrite publication, and recovery-time token revocation. Verification uses temporary databases and fixtures only.
- Added a standalone readiness probe with separate frontend, SQLite, and Ollama checks. Existing liveness continues to report whether the process is responding.
