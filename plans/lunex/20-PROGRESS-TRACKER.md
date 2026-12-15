# 20 · Progress tracker

Status values: `todo` · `in_progress` · `blocked` · `review` · `done`. Update the Status and Owner columns as work moves; keep IDs stable.

| Milestone | Tasks | Dev-days (sum of estimates) |
|---|---|---|
| A1 | 169 | 182 |
| A2 | 165 | 234 |
| B | 72 | 109 |

| ID | Title | Workstream | Phase | Milestone | Priority | Size | Depends on | Status | Owner |
|---|---|---|---|---|---|---|---|---|---|
| AUD-001 ★ | Commit the uncommitted Lunex baseline on a branch and tag it | AUD | 0 | A1 | P0 | S | — | todo | |
| AUD-002 ★ | Baseline check script and recorded baseline numbers | AUD | 0 | A1 | P0 | S | AUD-001 | todo | |
| AUD-003 ★ | Separate Lunex and legacy test suites with markers | AUD | 0 | A1 | P0 | S | AUD-002 | todo | |
| AUD-004 ★ | Give Lunex its own settings module (drop dentai.config import) | AUD | 0 | A1 | P0 | S | AUD-003 | todo | |
| AUD-006 | Make lunex_server the development server; retire api/main.py from the Lunex path (A1 slice) | AUD | 0 | A1 | P0 | M | AUD-004 | todo | |
| AUD-005 | Tag and archive the legacy DentAi product | AUD | 0 | A1 | P1 | S | AUD-001 | todo | |
| AUD-014 | Route inventory characterisation test | AUD | 0 | A1 | P1 | S | AUD-003 | todo | |
| AUD-023 | Tech-debt register in docs/ linked to owners | AUD | 0 | A2 | P2 | S | AUD-002 | todo | |
| VOX-001 | Voice decision-gate kit (20 FR scenarios, scoring, measurement) | VOX | 0 | B | P0 | M | — | todo | |
| AI-001 | receptionist/ package skeleton, settings, no dentai imports (A1 slice) | AI | 1 | A1 | P0 | S | AUD-004 | todo | |
| AUD-015 ★ | Create lunex package with core (settings, db, clock, ids, security, rate limit) | AUD | 1 | A1 | P0 | M | AUD-004, AUD-014 | todo | |
| BE-001 ★ | Migration framework, baseline stamp, snapshot-before-migrate (A1 slice) | BE | 1 | A1 | P0 | M | AUD-015 | todo | |
| BE-002 | DB layer: WAL pragmas, Tx, Scoped repository base, layering lint | BE | 1 | A1 | P0 | M | BE-001 | todo | |
| BE-003 | Core primitives: prefixed ULIDs, clock, phone and email normalisation (A1 slice) | BE | 1 | A1 | P0 | S | AUD-015 | todo | |
| BE-004 | API conventions: error envelope FR/EN, cursor pagination, Idempotency-Key, /api/v1 skeleton | BE | 1 | A1 | P0 | M | BE-002, BE-003 | todo | |
| BE-005 ★ | Test harness: v10 fixture DB, factories, migration test pattern | BE | 1 | A1 | P0 | M | BE-001 | todo | |
| BE-006 ★ | Migration 0011: workspaces, users, memberships, invitations, sessions (data migration + SQL rewrite) | BE | 1 | A1 | P0 | L | BE-001, BE-005 | todo | |
| BE-007 ★ | RBAC: capability catalogue, Ctx dependency, /w/{ws} resolution, GET /me | BE | 1 | A1 | P0 | M | BE-006, BE-004, PRD-001 | todo | |
| BE-008 | Auth v1: signup, login, logout, sessions list/revoke, profile (A1 slice) | BE | 1 | A1 | P0 | S | BE-007 | todo | |
| BE-011 | Migration 0012: contacts, identifiers and resolve_or_create (A1 slice) | BE | 1 | A1 | P0 | M | BE-006, BE-003 | todo | |
| BE-014 | Migration 0013: interactions, transcript segments and ingest service | BE | 1 | A1 | P0 | L | BE-011 | todo | |
| BE-017 ★ | Migration 0014: leads and appointments evolution (A1 slice) | BE | 1 | A1 | P0 | M | BE-011, BE-014, PRD-003 | todo | |
| BE-023 | Event outbox: table, emit, dispatcher, consumer registry (A1 slice) | BE | 1 | A1 | P0 | S | BE-002, BE-025 | todo | |
| BE-025 | Job runner, scheduler, worker process, heartbeat (A1 slice) | BE | 1 | A1 | P0 | M | BE-002 | todo | |
| BE-029 | Migration 0015: receptionist_versions DDL and interaction links | BE | 1 | A1 | P0 | S | BE-014 | todo | |
| FE-001 ★ | Router, layouts, legacy redirects, 404 and Vite proxy | FE | 1 | A1 | P0 | M | AUD-006, PRD-002 | todo | |
| FE-002 | Typed API client with envelope, CSRF, idempotency, If-Match and pagination | FE | 1 | A1 | P0 | M | BE-004, SEC-002 | todo | |
| FE-003 | Query layer: client, key factory, mutation helper, optimistic and undo pattern | FE | 1 | A1 | P0 | M | FE-002 | todo | |
| FE-004 | Session, /me, capabilities, guards and workspace loader | FE | 1 | A1 | P0 | M | FE-001, FE-003, BE-007, BE-008 | todo | |
| FE-005 | Workspace shell wiring: nav from manifest, banners, user menu, workspace switcher | FE | 1 | A1 | P0 | M | FE-004, UX-016, UX-015, PRD-004 | todo | |
| FE-006 ★ | i18n infrastructure FR/EN with lazy catalogs and parity check | FE | 1 | A1 | P0 | M | FE-001, UX-005 | todo | |
| FE-010 | URL state hook and URL-synced drawers and panels | FE | 1 | A1 | P0 | S | FE-001, UX-011 | todo | |
| FE-013 | Account pages: login, forgot, reset, join (A1 slice) | FE | 1 | A1 | P0 | S | FE-009, FE-004, BE-008 | todo | |
| ONB-001 | Receptionist config JSON Schema 1.0 and pydantic models | ONB | 1 | A1 | P0 | M | — | todo | |
| ONB-002 | receptionist_versions table and versions repository | ONB | 1 | A1 | P0 | M | BE-029, BE-001, ONB-001 | todo | |
| PRD-001 ★ | Capability catalogue and role-to-capability matrix as one data file | PRD | 1 | A1 | P0 | S | BE-006 | todo | |
| PRD-002 ★ | Route and navigation manifest per surface and role, including legacy redirects | PRD | 1 | A1 | P0 | S | PRD-001, BE-007 | todo | |
| PRD-003 ★ | Product vocabulary FR and EN: roles, stages, outcomes, statuses, reasons | PRD | 1 | A1 | P0 | S | FE-006 | todo | |
| PRD-004 | Feature-status registry (connected, simulated, not connected) exposed through GET /me | PRD | 1 | A1 | P0 | S | PRD-001, BE-007 | todo | |
| QA-001 | Pytest foundation: Lunex-first layout, markers, offline guard, coverage config (A1 slice) | QA | 1 | A1 | P0 | S | AUD-002, BE-005 | todo | |
| QA-003 | Test world fixture: workspaces, roles, contacts, calendars | QA | 1 | A1 | P0 | M | BE-005, BE-007, QA-001 | todo | |
| QA-004 | Tenant-isolation suite: every endpoint x foreign workspace | QA | 1 | A1 | P0 | L | QA-003, SEC-004, BE-007, BE-004 | todo | |
| QA-005 | Permission-matrix suite generated from the PRD capability catalogue | QA | 1 | A1 | P0 | L | PRD-001, BE-007, QA-003, SEC-004 | todo | |
| QA-020 | PR CI pipeline: stages, caching, sharding, required checks (A1 slice) | QA | 1 | A1 | P0 | S | QA-001, FE-012 | todo | |
| SEC-001 | Environment modes, fail-fast production config, legacy entry-point guard (A1 slice) | SEC | 1 | A1 | P0 | S | AUD-006 | todo | |
| SEC-004 | Route permission registry and lint (matrix tests are QA-004/QA-005) (A1 slice) | SEC | 1 | A1 | P0 | S | BE-007, PRD-001 | todo | |
| SEC-005 | Rate limiter v2: trusted proxy, per-route policies, per-account throttling, no global fail-closed cap | SEC | 1 | A1 | P0 | M | SEC-001 | todo | |
| UX-001 | Colour tokens: primitives, semantic, light and dark | UX | 1 | A1 | P0 | M | — | todo | |
| UX-002 | Type, spacing, radius, elevation, motion tokens and base styles (A1 slice) | UX | 1 | A1 | P0 | S | UX-001 | todo | |
| UX-005 ★ | Locale-aware format helpers (A1 slice) | UX | 1 | A1 | P0 | S | FE-001 | todo | |
| UX-006 | Button family, DropdownMenu, CopyButton | UX | 1 | A1 | P0 | M | UX-002, UX-004 | todo | |
| UX-007 | Field, Input, Textarea, Select, Combobox | UX | 1 | A1 | P0 | M | UX-002 | todo | |
| UX-010 | Dialog, ConfirmDialog, Popover, Tooltip | UX | 1 | A1 | P0 | M | UX-006 | todo | |
| UX-011 | Drawer and Sheet (A1 slice) | UX | 1 | A1 | P0 | S | UX-010 | todo | |
| UX-014 | Badge, OutcomeChip, StageBadge, Avatar, Kbd | UX | 1 | A1 | P0 | S | UX-004, UX-002 | todo | |
| UX-016 | Sidebar, NavItem, MobileTabBar and shell pieces (A1 slice) | UX | 1 | A1 | P0 | M | UX-015, UX-014 | todo | |
| WF-001 | Template schema (pydantic + JSON Schema) and registry | WF | 1 | A1 | P0 | M | — | todo | |
| FE-008 | Error boundaries, QueryBoundary and shared page states | FE | 1 | A1 | P1 | S | FE-003, UX-013 | todo | |
| FE-009 | Form infrastructure: React Hook Form, zod, server error mapping, dirty blocker (A1 slice) | FE | 1 | A1 | P1 | S | FE-002, UX-007 | todo | |
| FE-012 | Frontend test harness: Vitest, Testing Library, MSW, fixtures (A1 slice) | FE | 1 | A1 | P1 | S | FE-002 | todo | |
| QA-002 | Deterministic time, ids and randomness helpers | QA | 1 | A1 | P1 | S | BE-003, QA-001 | todo | |
| QA-023 | Migration, OpenAPI snapshot and schema-drift gates (A1 slice) | QA | 1 | A1 | P1 | S | BE-005, BE-004, QA-020 | todo | |
| SEC-002 | Security headers, always-on CSRF check, body size cap (A1 slice) | SEC | 1 | A1 | P1 | S | SEC-001 | todo | |
| SEC-003 | Tenant-scoping static SQL guard | SEC | 1 | A1 | P1 | S | BE-002 | todo | |
| SEC-006 | argon2id hashing, rehash on login, common-password blocklist | SEC | 1 | A1 | P1 | S | BE-006 | todo | |
| SEC-007 | Remove account enumeration responses | SEC | 1 | A1 | P1 | S | SEC-006 | todo | |
| UX-004 | Icon map module and lucide verification | UX | 1 | A1 | P1 | S | — | todo | |
| UX-008 | Checkbox, Radio, Switch, SegmentedControl, SearchInput (A1 slice) | UX | 1 | A1 | P1 | S | UX-007 | todo | |
| UX-012 | Toast, Banner, InlineAlert, Spinner | UX | 1 | A1 | P1 | S | UX-006 | todo | |
| UX-013 | EmptyState, Skeleton, ErrorState, UsageMeter and the honesty kit (A1 slice) | UX | 1 | A1 | P1 | S | UX-006, UX-014 | todo | |
| UX-015 | Navigation parts: Tabs, Breadcrumbs, Pagination, Stepper, SectionNav, PageHeader (A1 slice) | UX | 1 | A1 | P1 | S | UX-006 | todo | |
| UX-028 | Accessibility utilities (A1 slice) | UX | 1 | A1 | P1 | S | UX-002 | todo | |
| VOX-002 | Comms mode config and capabilities endpoint | VOX | 1 | A1 | P1 | S | AUD-015 | todo | |
| AUD-007 | Remove the legacy DentAi frontend | AUD | 1 | A2 | P1 | M | AUD-006, AUD-005 | todo | |
| AUD-008 | Remove the legacy DentAi backend, data, eval, scripts and tests | AUD | 1 | A2 | P1 | M | AUD-006, AUD-005 | todo | |
| AUD-009 | Python dependency hygiene: runtime/dev split, pins, lock | AUD | 1 | A2 | P1 | M | AUD-008 | todo | |
| AUD-010 | Frontend dependency hygiene: package name, engines, audit, unused deps | AUD | 1 | A2 | P1 | S | AUD-007 | todo | |
| AUD-012 | Rename DENTAI_* and VITE_DENTAI_* env vars to LUNEX_*; clean .env.example | AUD | 1 | A2 | P1 | S | AUD-008 | todo | |
| AUD-016 | Move auth, team and recovery routes into modules | AUD | 1 | A2 | P1 | M | AUD-015 | todo | |
| AUD-017 | Move leads, intake inbox and public intake into modules | AUD | 1 | A2 | P1 | M | AUD-015 | todo | |
| AUD-018 | Move the booking engine into booking/ with a pure availability module | AUD | 1 | A2 | P1 | L | AUD-015 | todo | |
| AUD-019 | Move chat, provider and lead draft into receptionist/ | AUD | 1 | A2 | P1 | M | AUD-015 | todo | |
| AUD-020 | Move workspace, analytics, privacy; delete the api/lunex.py shim | AUD | 1 | A2 | P1 | M | AUD-016, AUD-017, AUD-018, AUD-019 | todo | |
| BE-009 | Team and invitations v1 (admin manages staff, explicit owner) | BE | 1 | A2 | P1 | M | BE-007, BE-026 | todo | |
| BE-010 | Password recovery v1 | BE | 1 | A2 | P1 | S | BE-008 | todo | |
| BE-015 | Backfill legacy requests and chats into interactions; switch intake and public chat storage | BE | 1 | A2 | P1 | L | BE-014, AI-001 | todo | |
| BE-026 | Audit log: immutable table, writer, endpoint, wiring | BE | 1 | A2 | P1 | M | BE-007 | todo | |
| FE-011 | Build config: chunk groups, bundle budgets, framer-motion removal | FE | 1 | A2 | P1 | M | FE-001, AUD-010 | todo | |
| ONB-003 | Profile to config v1 migration mapping | ONB | 1 | A2 | P1 | S | ONB-001, ONB-002, BE-006 | todo | |
| ONB-004 | Industry template format, loader and apply/merge | ONB | 1 | A2 | P1 | M | ONB-001 | todo | |
| QA-026 | Definition-of-Done enforcement: PR template, DoD checker, CODEOWNERS | QA | 1 | A2 | P1 | M | QA-020, AUD-002 | todo | |
| SEC-008 | Session hardening: metadata, idle timeout, list and revoke, change password | SEC | 1 | A2 | P1 | M | BE-006 | todo | |
| SEC-009 | Security audit event catalogue and emission | SEC | 1 | A2 | P1 | S | BE-026 | todo | |
| SEC-012 | Structured logging with PII redaction | SEC | 1 | A2 | P1 | M | SEC-001 | todo | |
| UX-003 | Theme mechanism | UX | 1 | A2 | P1 | S | UX-001 | todo | |
| UX-029 | Brand assets: wordmark, favicon, remove DentAi mark | UX | 1 | A2 | P1 | S | UX-001 | todo | |
| AUD-011 | Remove unused public assets and dead landing CSS | AUD | 1 | A2 | P2 | S | AUD-007, UX-029 | todo | |
| AUD-013 | Consolidate status docs and rewrite READMEs | AUD | 1 | A2 | P2 | M | AUD-008 | todo | |
| AUD-021 | Python lint/format baseline (ruff) | AUD | 1 | A2 | P2 | S | AUD-020 | todo | |
| AUD-022 | Frontend lint baseline (ESLint flat config, react-hooks) | AUD | 1 | A2 | P2 | S | AUD-007 | todo | |
| BE-016 | Inbox API: views, state, assign, snooze, spam, bulk, delete | BE | 2 | A1 | P0 | M | BE-014, BE-007 | todo | |
| BE-018 | Leads service and API | BE | 2 | A1 | P0 | M | BE-017 | todo | |
| BE-019 ★ | Booking engine v2: capacity groups, buffers, policy provider, requested status | BE | 2 | A1 | P0 | L | BE-017, ONB-001 | todo | |
| BE-020 ★ | Availability, public booking v1 and manage links (expiry, regenerate) (A1 slice) | BE | 2 | A1 | P0 | M | BE-019 | todo | |
| BE-021 | Staff appointments API, calendar range, ICS builder | BE | 2 | A1 | P0 | M | BE-019 | todo | |
| BE-022 | Tasks and notes (migration 0016, service, API) | BE | 2 | A1 | P0 | M | BE-011, BE-014 | todo | |
| BE-030 | Workspace settings, Home aggregate, global search, analytics port (A1 slice) | BE | 2 | A1 | P0 | S | BE-018, BE-021, BE-022 | todo | |
| FE-015 | Home page (A1 slice) | FE | 2 | A1 | P0 | M | FE-005, FE-008, FE-016, BE-030, UX-019, UX-013 | todo | |
| FE-016 | TasksList component and Tasks panel (no Tasks page) | FE | 2 | A1 | P0 | M | FE-003, FE-010, BE-022, UX-019, UX-011 | todo | |
| FE-017 | Inbox list: views, filters, search, bulk, keyboard, realtime (A1 slice) | FE | 2 | A1 | P0 | M | FE-010, BE-016, UX-020, UX-017, UX-028 | todo | |
| FE-018 | Conversation detail: summary, fields, transcript, rail, mobile sheet (A1 slice) | FE | 2 | A1 | P0 | M | FE-017, FE-016, BE-014, UX-019, UX-011 | todo | |
| FE-019 | Inbox actions: done, assign, snooze, spam, delete, notes with undo (A1 slice) | FE | 2 | A1 | P0 | S | FE-018, BE-022, BE-016 | todo | |
| FE-020 | Leads table and filters (A1 slice) | FE | 2 | A1 | P0 | S | FE-010, BE-018, UX-017, UX-014 | todo | |
| FE-021 | Kanban board and Won/Lost dialogs (A1 slice) | FE | 2 | A1 | P0 | M | FE-020, UX-020, WF-012 | todo | |
| FE-022 | Lead drawer and create dialog | FE | 2 | A1 | P0 | M | FE-020, FE-016, FE-009, UX-011 | todo | |
| FE-025 | Calendar views: week, day, list (A1 slice) | FE | 2 | A1 | P0 | M | FE-010, BE-021, UX-021 | todo | |
| FE-026 | Appointment drawer and actions (A1 slice) | FE | 2 | A1 | P0 | M | FE-025, BE-019, WF-018 | todo | |
| FE-027 | New appointment dialog with availability picker | FE | 2 | A1 | P0 | M | FE-026, BE-020 | todo | |
| FE-031 | Manage-booking page /m (A1 slice) | FE | 2 | A1 | P0 | S | FE-006, BE-020, UX-025 | todo | |
| QA-006 | Booking concurrency and double-booking tests (A1 slice) | QA | 2 | A1 | P0 | M | BE-019, BE-020, QA-003, QA-002 | todo | |
| UX-017 | DataTable (A1 slice) | UX | 2 | A1 | P0 | M | UX-008, UX-013 | todo | |
| UX-020 | InboxRow, LeadCard, KanbanBoard (A1 slice) | UX | 2 | A1 | P0 | M | UX-014, UX-028 | todo | |
| UX-021 | Calendar components (A1 slice) | UX | 2 | A1 | P0 | M | UX-014, UX-005 | todo | |
| UX-025 | PublicShell and accent validator (A1 slice) | UX | 2 | A1 | P0 | S | UX-002 | todo | |
| WF-002 | Moving template (reference, FR/EN) | WF | 2 | A1 | P0 | M | WF-001 | todo | |
| WF-003 | Garage template (A1 slice) | WF | 2 | A1 | P0 | S | WF-001 | todo | |
| WF-004 | Home services template with safety scripts (A1 slice) | WF | 2 | A1 | P0 | S | WF-001 | todo | |
| WF-011 | Business-time and callback-promise helper (A1 slice) | WF | 2 | A1 | P0 | S | — | todo | |
| WF-012 | Lead stage machine and stage endpoint (A1 slice) | WF | 2 | A1 | P0 | S | BE-018 | todo | |
| WF-014 | Post-interaction outcome processor | WF | 2 | A1 | P0 | L | WF-012, WF-013, WF-016, BE-023, AI-001 | todo | |
| WF-018 | Appointment status machine and endpoint (A1 slice) | WF | 2 | A1 | P0 | M | BE-019 | todo | |
| BE-012 | Contacts API: CRUD, search, timeline, export, lookup (A1 slice) | BE | 2 | A1 | P1 | S | BE-011, BE-007 | todo | |
| FE-014 | Feature-status and honesty wiring | FE | 2 | A1 | P1 | S | FE-005, UX-013, PRD-004 | todo | |
| FE-023 | Contacts list and create (A1 slice) | FE | 2 | A1 | P1 | S | FE-010, BE-012, UX-017 | todo | |
| FE-024 | Contact page: timeline, edit, erase, export (A1 slice) | FE | 2 | A1 | P1 | S | FE-023, FE-016, BE-012, UX-019 | todo | |
| FE-029 | Settings layout and Mon profil (A1 slice) | FE | 2 | A1 | P1 | S | FE-005, FE-009, BE-008, UX-015 | todo | |
| PRD-006 | Staff scoping rules for Home and Inbox (mine plus unassigned): specification and acceptance tests | PRD | 2 | A1 | P1 | S | PRD-001, FE-017 | todo | |
| SEC-010 | Public endpoint abuse protection (A1 slice) | SEC | 2 | A1 | P1 | S | SEC-005 | todo | |
| UX-018 | Form composites: FormSection, StickySaveBar, InlineEdit/FieldGrid, SortableList, RuleRow (A1 slice) | UX | 2 | A1 | P1 | S | UX-007, UX-011 | todo | |
| UX-019 | Data-display composites (A1 slice) | UX | 2 | A1 | P1 | S | UX-014, UX-005 | todo | |
| WF-008 | Template linter test suite (A1 slice) | WF | 2 | A1 | P1 | S | WF-001 | todo | |
| WF-010 | Workflow settings storage, validation, API (A1 slice) | WF | 2 | A1 | P1 | S | WF-001, BE-006 | todo | |
| WF-013 | Qualification, score, band, priority (A1 slice) | WF | 2 | A1 | P1 | M | WF-001 | todo | |
| WF-016 | Assignment rule engine (A1 slice) | WF | 2 | A1 | P1 | S | WF-010 | todo | |
| WF-020 | Appointment-type booking policy adapter (A1 slice) | WF | 2 | A1 | P1 | S | WF-001, BE-019 | todo | |
| WF-023 | Appointment reminder scheduler (A1 slice) | WF | 2 | A1 | P1 | S | WF-011, WF-018, BE-025 | todo | |
| BE-024 | SSE stream per workspace | BE | 2 | A2 | P1 | M | BE-023, BE-007 | todo | |
| BE-027 | Notifications core: rules, prefs, in-app, planner, notifications_sent | BE | 2 | A2 | P1 | L | BE-023, BE-025 | todo | |
| BE-028 | Notification delivery: sender job, provider interface, FR/EN templates, SMTP adapter | BE | 2 | A2 | P1 | M | BE-027 | todo | |
| BE-035 | Legacy /api/lunex adapters, route parity test, drop legacy tables | BE | 2 | A2 | P1 | M | BE-018, BE-021, BE-020, FE-030 | todo | |
| BE-036 | OpenAPI export and contract snapshot test | BE | 2 | A2 | P1 | S | BE-004 | todo | |
| BE-201 | Job scheduler, heartbeat and global search | BE | 2 | A2 | P1 | M | BE-025, BE-030 | todo | |
| BE-203 | Signup, session list and contacts export/erase hooks | BE | 2 | A2 | P1 | M | BE-008, BE-012 | todo | |
| FE-007 | SSE client, invalidation map, live status and polling fallback | FE | 2 | A2 | P1 | M | FE-003, FE-004, BE-024, UX-028 | todo | |
| FE-030 | Settings: Entreprise and Équipe | FE | 2 | A2 | P1 | L | FE-029, BE-009, BE-030, UX-018 | todo | |
| FE-033 | Retire legacy workspace and legacy API calls after parity | FE | 2 | A2 | P1 | M | FE-015, FE-017, FE-020, FE-025, FE-030, BE-035 | todo | |
| FE-101 | Settings: Canaux (channels) page | FE | 2 | A2 | P1 | S | FE-029, PRD-004, VOX-002 | todo | |
| FE-102 | Settings: Notifications page | FE | 2 | A2 | P1 | M | FE-029, BE-027, FE-009 | todo | |
| FE-103 | Notification bell and in-app notification list | FE | 2 | A2 | P1 | M | FE-005, BE-027, FE-007 | todo | |
| FE-104 | Settings: Confidentialite (privacy) page | FE | 2 | A2 | P1 | M | FE-029, SEC-013, SEC-014, SEC-015, SEC-016 | todo | |
| FE-105 | Settings: Journal (audit log) page | FE | 2 | A2 | P1 | S | FE-029, BE-026 | todo | |
| FE-201 | Inbox bulk, shortcuts, realtime and Home charts | FE | 2 | A2 | P1 | M | FE-015, FE-017, FE-019 | todo | |
| FE-202 | Calendar day view, drag-reschedule and appointment history | FE | 2 | A2 | P1 | M | FE-025, FE-026 | todo | |
| FE-203 | Account recovery pages and contact erase/export UI | FE | 2 | A2 | P1 | M | FE-013, FE-024, FE-023 | todo | |
| INT-001 | Integration event contract and JSON Schemas | INT | 2 | A2 | P1 | M | BE-023 | todo | |
| INT-002 | Integration tables migration | INT | 2 | A2 | P1 | M | BE-001, INT-001 | todo | |
| INT-003 | Webhook consumer and fan-out | INT | 2 | A2 | P1 | M | INT-002, BE-023 | todo | |
| INT-004 | Payload hydrator with data levels | INT | 2 | A2 | P1 | M | INT-001 | todo | |
| QA-007 | Contact and lead dedupe test suite | QA | 2 | A2 | P1 | M | BE-011, WF-012, WF-014, QA-003 | todo | |
| QA-011 | Playwright infrastructure: servers, auth states, projects, traces | QA | 2 | A2 | P1 | L | QA-003, QA-001, SEC-001, FE-001 | todo | |
| SEC-013 | Retention engine per data type | SEC | 2 | A2 | P1 | M | BE-025 | todo | |
| SEC-014 | Contact erasure cascade | SEC | 2 | A2 | P1 | M | BE-017, SEC-009 | todo | |
| SEC-015 | Per-contact export and streamed workspace export v2 | SEC | 2 | A2 | P1 | M | BE-017 | todo | |
| SEC-016 | Caller privacy-request intake and deadline tracking | SEC | 2 | A2 | P1 | M | SEC-014, FE-017 | todo | |
| UX-009 | PhoneInput, Money/Number inputs, Date and Time inputs, DateRangePicker | UX | 2 | A2 | P1 | M | UX-007, UX-005 | todo | |
| UX-022 | TranscriptView and AudioPlayer | UX | 2 | A2 | P1 | M | UX-014 | todo | |
| UX-023 | Charts: ChartFrame, StackedBarChart, HBarList | UX | 2 | A2 | P1 | M | UX-001 | todo | |
| UX-027 | Component gallery /__ui | UX | 2 | A2 | P1 | L | UX-006, UX-007, UX-010, UX-011, UX-012, UX-013, UX-014, UX-015, UX-016, UX-017, UX-018, UX-019, UX-020, UX-021, UX-022, UX-023, UX-025 | todo | |
| UX-201 | Component extras: bulk table, composites, month calendar | UX | 2 | A2 | P1 | M | UX-017, UX-018, UX-021, UX-016 | todo | |
| VOX-011 | Messaging provider interfaces, Mailpit email, mock SMS | VOX | 2 | A2 | P1 | M | BE-028, VOX-002 | todo | |
| VOX-012 | Caller-facing templates FR/EN + GSM-7 segment linter | VOX | 2 | A2 | P1 | S | VOX-011 | todo | |
| VOX-014 | SMS opt-out list and send guards | VOX | 2 | A2 | P1 | S | BE-028 | todo | |
| WF-005 | Wedding venue template | WF | 2 | A2 | P1 | S | WF-001 | todo | |
| WF-006 | Real estate template with fairness constraints | WF | 2 | A2 | P1 | M | WF-001 | todo | |
| WF-007 | General services template | WF | 2 | A2 | P1 | S | WF-001 | todo | |
| WF-019 | Requested-appointment confirmation flow | WF | 2 | A2 | P1 | M | WF-018, WF-021 | todo | |
| WF-021 | Follow-up rules F1 to F10 as tasks | WF | 2 | A2 | P1 | L | WF-011, BE-022 | todo | |
| WF-022 | SLA sweeper and overdue escalation | WF | 2 | A2 | P1 | M | WF-021, BE-025 | todo | |
| WF-028 | Won and lost reasons, conversion timestamps, reopen | WF | 2 | A2 | P1 | S | WF-012 | todo | |
| WF-029 | Mentions, claim, reassign and member-removal hand-off | WF | 2 | A2 | P1 | M | BE-022, BE-009 | todo | |
| WF-030 | Notification recipient routing | WF | 2 | A2 | P1 | M | BE-027 | todo | |
| WF-031 | Daily digest content | WF | 2 | A2 | P1 | M | WF-022, WF-030 | todo | |
| FE-028 | Global search and keyboard shortcuts | FE | 2 | A2 | P2 | S | FE-005, BE-030 | todo | |
| PRD-013 | Workspace switcher and multi-membership product rules | PRD | 2 | A2 | P2 | S | BE-006 | todo | |
| SEC-011 | Capability link lifecycle (manage links and invites) | SEC | 2 | A2 | P2 | S | BE-021 | todo | |
| WF-017 | Pool strategies round-robin and least-open | WF | 2 | A2 | P2 | S | WF-016 | todo | |
| AI-002 | LLMClient interface, Ollama tool-calling adapter, limiter and breaker (A1 slice) | AI | 3 | A1 | P0 | M | AI-001 | todo | |
| AI-003 | Tool framework: base classes, context, envelope, registry, schema export, aliases (A1 slice) | AI | 3 | A1 | P0 | M | AI-001 | todo | |
| AI-004 | Invocation, offered-slot and extraction tables; idempotency and dry-run | AI | 3 | A1 | P0 | M | AI-003, BE-001, BE-014 | todo | |
| AI-005 ★ | check_availability tool and slot tokens | AI | 3 | A1 | P0 | M | AI-004, BE-020 | todo | |
| AI-006 ★ | book_appointment tool | AI | 3 | A1 | P0 | L | AI-005, WF-014, BE-019 | todo | |
| AI-007 | find_booking tool and caller verification | AI | 3 | A1 | P0 | M | AI-004, WF-015, BE-021 | todo | |
| AI-010 | capture_lead live upsert tool (A1 slice) | AI | 3 | A1 | P0 | M | AI-004, WF-014, ONB-005 | todo | |
| AI-011 | request_callback tool (A1 slice) | AI | 3 | A1 | P0 | S | AI-004, BE-022, WF-011 | todo | |
| AI-012 | transfer_to_human tool and escalation integration (A1 slice) | AI | 3 | A1 | P0 | S | AI-004, WF-024 | todo | |
| AI-014 | FR/EN message catalogue: opening, speak templates, fallbacks, safety wrappers (A1 slice) | AI | 3 | A1 | P0 | S | AI-001 | todo | |
| AI-015 | Prompt compiler: compile_agent for chat and voice (A1 slice) | AI | 3 | A1 | P0 | M | AI-003, AI-014, ONB-005 | todo | |
| AI-017 | Conversation state and turn runtime with limits and event stream | AI | 3 | A1 | P0 | L | AI-002, AI-003, AI-015, AI-016, BE-014 | todo | |
| AI-018 | Output guard: grounding, confirmation and allowlist checks (A1 slice) | AI | 3 | A1 | P0 | M | AI-017 | todo | |
| AI-019 | Public chat and widget endpoints on the runtime; degraded-mode forms | AI | 3 | A1 | P0 | M | AI-017, FE-002, BE-020 | todo | |
| AI-021 | Extraction schema ex-1, prompts, evidence validation, reconcile | AI | 3 | A1 | P0 | M | AI-002, AI-004 | todo | |
| AI-022 | extract_interaction job: apply through WF processor, summary and flags (A1 slice) | AI | 3 | A1 | P0 | M | AI-021, BE-025, WF-014, BE-014 | todo | |
| AI-028 | Eval harness: scenario format, scripted caller, scorers, fixtures, CLI (A1 slice) | AI | 3 | A1 | P0 | M | AI-017 | todo | |
| AI-029 ★ | Eval pack 1: booking, change and cancel scenarios | AI | 3 | A1 | P0 | M | AI-028, AI-006, AI-008, AI-009 | todo | |
| AI-031 | Eval pack 3: security, injection, language, robustness scenarios (A1 slice) | AI | 3 | A1 | P0 | S | AI-028, AI-018 | todo | |
| FE-032 | Request page /b/:link and chat widget /c/:link (A1 slice) | FE | 3 | A1 | P0 | M | FE-006, FE-031, AI-019, UX-025, SEC-010 | todo | |
| ONB-005 | Deterministic compiler to RuntimeConfig rt-1 with hash | ONB | 3 | A1 | P0 | L | ONB-001, AI-001 | todo | |
| QA-012 | Deterministic LLM stub server (Ollama-compatible) for PR-time E2E | QA | 3 | A1 | P0 | M | AI-002, AI-017, QA-001 | todo | |
| VOX-007 | LocalVoiceProvider: simulated call sessions on Ollama (A1 slice) | VOX | 3 | A1 | P0 | M | AI-017 | todo | |
| WF-024 | Escalation decision and failed-transfer handling (A1 slice) | WF | 3 | A1 | P0 | M | WF-001, WF-011 | todo | |
| AI-008 ★ | reschedule_appointment tool | AI | 3 | A1 | P1 | M | AI-006, AI-007, BE-019 | todo | |
| AI-009 | cancel_appointment tool (two-phase) (A1 slice) | AI | 3 | A1 | P1 | S | AI-007, BE-019 | todo | |
| AI-016 | Pre-pass: language, keywords, injection flags, hours state, calendar hint (A1 slice) | AI | 3 | A1 | P1 | S | AI-014 | todo | |
| VOX-008 | VoiceTestCall widget (local text + browser speech) (A1 slice) | VOX | 3 | A1 | P1 | S | VOX-007, UX-007 | todo | |
| WF-015 | Existing-customer recognition policy (A1 slice) | WF | 3 | A1 | P1 | S | BE-011 | todo | |
| AI-023 | Failure recovery: timeouts, repairs, fallbacks, readiness and warm-up | AI | 3 | A2 | P1 | M | AI-017, AI-019 | todo | |
| AI-025 | Observability: turn metrics, usage events, trace storage, PII masking | AI | 3 | A2 | P1 | S | AI-017 | todo | |
| AI-026 | Model bake-off and selection record | AI | 3 | A2 | P1 | L | AI-028, AI-029 | todo | |
| AI-032 | Extraction gold set and scorers | AI | 3 | A2 | P1 | M | AI-022, AI-028 | todo | |
| AI-034 | Untrusted-content handling: fencing, sanitiser, imported-text flags | AI | 3 | A2 | P1 | S | AI-015 | todo | |
| AI-201 | LLM client resilience and runtime extras | AI | 3 | A2 | P1 | M | AI-002, AI-003, AI-015 | todo | |
| AI-202 | Output guard allowlist checks and eval harness extensions | AI | 3 | A2 | P1 | M | AI-018, AI-028, AI-031 | todo | |
| AI-203 | Capture-lead recovery and extraction review flags | AI | 3 | A2 | P1 | M | AI-010, AI-022 | todo | |
| BE-202 | Public request booking /b and link regeneration | BE | 3 | A2 | P1 | M | BE-020, FE-032 | todo | |
| QA-009 | Fault-injection harness and failure-recovery suite | QA | 3 | A2 | P1 | L | AI-023, BE-025, VOX-005, QA-001 | todo | |
| QA-016 | E2E public manage-booking page and caller-facing flows | QA | 3 | A2 | P1 | M | QA-011, BE-020, SEC-011, VOX-012 | todo | |
| SEC-018 | Egress URL guard (SSRF) | SEC | 3 | A2 | P1 | S | — | todo | |
| VOX-003 | Voice provider interface and normalised models | VOX | 3 | A2 | P1 | M | VOX-002 | todo | |
| VOX-004 | Voice/telephony schema (agents, numbers, receipts) | VOX | 3 | A2 | P1 | M | BE-001, BE-014 | todo | |
| VOX-005 | Tool gateway (auth, tenant resolution, idempotency, 2.5 s fallback) | VOX | 3 | A2 | P1 | L | VOX-003, VOX-004, AI-003 | todo | |
| VOX-006 | Call event ingestion and transcript normalisation | VOX | 3 | A2 | P1 | L | VOX-003, VOX-004, BE-025, AI-022 | todo | |
| VOX-010 | Scripted caller simulator CLI + scenario fixtures | VOX | 3 | A2 | P1 | M | VOX-007 | todo | |
| VOX-015 | Simulated transfer path in local mode | VOX | 3 | A2 | P1 | M | VOX-007, WF-024 | todo | |
| QA-024 | Flaky-test policy, quarantine and test reporting | QA | 3 | A2 | P2 | S | QA-020, QA-001 | todo | |
| AI-020 | Test-console runtime integration: dry-run, trace events, ai-trace endpoint | AI | 4 | A1 | P0 | M | AI-017, ONB-024, ONB-023 | todo | |
| ONB-006 | Draft API: read, section PATCH with revision, replace, discard | ONB | 4 | A1 | P0 | M | ONB-002 | todo | |
| ONB-007 | Validation engine (errors, warnings, section status) (A1 slice) | ONB | 4 | A1 | P0 | S | ONB-001 | todo | |
| ONB-009 | Publish endpoint (validate, test gate, event, cache invalidation) (A1 slice) | ONB | 4 | A1 | P0 | M | ONB-006, ONB-007 | todo | |
| ONB-023 | Test console UI (chat mode, scenarios, understanding panel) (A1 slice) | ONB | 4 | A1 | P0 | M | ONB-024 | todo | |
| ONB-024 | Test session backend (draft runtime, dry-run, is_test, feedback to FAQ) (A1 slice) | ONB | 4 | A1 | P0 | M | ONB-005, AI-017, BE-014 | todo | |
| ONB-026 | Receptionist editor shell (section nav, dots, autosave, publish count) (A1 slice) | ONB | 4 | A1 | P0 | M | ONB-006, ONB-007, UX-015, FE-001 | todo | |
| ONB-027 | Section: identity, voice and greeting (locked disclosure) (A1 slice) | ONB | 4 | A1 | P0 | S | ONB-026 | todo | |
| ONB-028 | Section: business description and services and prices | ONB | 4 | A1 | P0 | M | ONB-026 | todo | |
| ONB-029 | Section: FAQ and knowledge sources (A1 slice) | ONB | 4 | A1 | P0 | S | ONB-026 | todo | |
| ONB-030 | Section: qualification questions (A1 slice) | ONB | 4 | A1 | P0 | S | ONB-026 | todo | |
| ONB-031 | Section: appointments (types, durations, capacity, buffers) | ONB | 4 | A1 | P0 | M | ONB-026, BE-019 | todo | |
| ONB-032 | Section: transfers and urgent rules (A1 slice) | ONB | 4 | A1 | P0 | S | ONB-026 | todo | |
| ONB-034 | Publish dialog and History page (view, compare, restore) (A1 slice) | ONB | 4 | A1 | P0 | S | ONB-009, ONB-010 | todo | |
| WF-009 | apply_template and additive re-apply (A1 slice) | WF | 4 | A1 | P0 | S | WF-001, BE-006, ONB-006 | todo | |
| WF-033 | Demo seed loader (A1 slice) | WF | 4 | A1 | P0 | S | WF-009, BE-018 | todo | |
| WF-034 | Demo seed content for six businesses (A1 slice) | WF | 4 | A1 | P0 | M | WF-033, WF-002, WF-003, WF-004 | todo | |
| AI-030 | Eval pack 2: leads, knowledge, escalation, failure scenarios (A1 slice) | AI | 4 | A1 | P1 | S | AI-028, AI-010, AI-011, AI-012 | todo | |
| ONB-010 | Versions list, detail and restore; hours lines from audit | ONB | 4 | A1 | P1 | S | ONB-009 | todo | |
| AI-013 | lookup_knowledge tool (FTS5) and gap hook | AI | 4 | A2 | P1 | M | AI-004, ONB-017 | todo | |
| ONB-008 | Human-readable diff engine (FR and EN) | ONB | 4 | A2 | P1 | M | ONB-001 | todo | |
| ONB-011 | Config schema upgrade framework (upgrade on read) | ONB | 4 | A2 | P1 | S | ONB-001 | todo | |
| ONB-012 | SSRF-safe fetcher | ONB | 4 | A2 | P1 | M | SEC-018 | todo | |
| ONB-013 | Website crawl job | ONB | 4 | A2 | P1 | L | ONB-012, BE-025 | todo | |
| ONB-014 | HTML and document text extraction (PDF, DOCX, TXT, MD) | ONB | 4 | A2 | P1 | M | — | todo | |
| ONB-015 | LLM proposal extraction with evidence verification | ONB | 4 | A2 | P1 | L | ONB-014, AI-002 | todo | |
| ONB-016 | Import review and apply API | ONB | 4 | A2 | P1 | M | ONB-015, ONB-006 | todo | |
| ONB-017 | Knowledge sources API (upload, list, delete, resync, size meter) | ONB | 4 | A2 | P1 | M | ONB-013, ONB-014 | todo | |
| ONB-018 | Onboarding progress backend | ONB | 4 | A2 | P1 | S | BE-006 | todo | |
| ONB-019 | Signup and business step UI | ONB | 4 | A2 | P1 | M | BE-008, FE-001, ONB-018 | todo | |
| ONB-020 | Import step UI | ONB | 4 | A2 | P1 | M | ONB-016 | todo | |
| ONB-021 | Receptionist essentials step UI | ONB | 4 | A2 | P1 | M | ONB-006, UX-007, FE-001 | todo | |
| ONB-022 | Questions and availability step UI | ONB | 4 | A2 | P1 | M | ONB-006, UX-007, FE-001 | todo | |
| ONB-035 | Go-live checklist, activation (Milestone A channels) and Home checklist data | ONB | 4 | A2 | P1 | M | ONB-009, ONB-018 | todo | |
| ONB-037 | Pause and resume receptionist | ONB | 4 | A2 | P1 | S | ONB-005 | todo | |
| ONB-201 | Publish diff, compare/restore UI and knowledge sources in FAQ | ONB | 4 | A2 | P1 | M | ONB-009, ONB-029, ONB-034 | todo | |
| ONB-202 | Test console scenarios, understanding panel and FAQ feedback | ONB | 4 | A2 | P1 | M | ONB-023, ONB-024 | todo | |
| QA-013 | E2E journeys 1: onboarding, test console, activation, chat to lead to booking, staff follow-up | QA | 4 | A2 | P1 | L | QA-011, QA-012, ONB-019, ONB-023, ONB-035, AI-019, BE-016, BE-018, BE-020, FE-022 | todo | |
| QA-014 ★ | E2E journeys 2: unknown question, escalation, business-info update, publish | QA | 4 | A2 | P1 | L | QA-013, WF-026, WF-024, ONB-009, ONB-034, AI-033 | todo | |
| QA-021 | Nightly pipeline including Ollama-backed tests and full browser matrix | QA | 4 | A2 | P1 | M | QA-020, QA-012, QA-022, AI-026 | todo | |
| QA-022 | AI eval harness CI wiring, thresholds and trend tracking | QA | 4 | A2 | P1 | M | AI-028, AI-029, AI-030, AI-031, AI-033, QA-012 | todo | |
| QA-201 | Browser E2E of the A1 loop on the LLM stub | QA | 4 | A2 | P1 | L | QA-011, QA-012, FE-032, FE-017 | todo | |
| SEC-017 | AI disclosure compliance validator | SEC | 4 | A2 | P1 | S | ONB-009, AI-015 | todo | |
| VOX-016 | Forwarding instructions data + API | VOX | 4 | A2 | P1 | S | VOX-004 | todo | |
| VOX-017 | Voice catalogue (keys → provider/browser voices) | VOX | 4 | A2 | P1 | S | VOX-003 | todo | |
| WF-025 | Knowledge-gap capture and grouping | WF | 4 | A2 | P1 | M | BE-001, AI-013 | todo | |
| WF-026 | Knowledge-gap resolution loop | WF | 4 | A2 | P1 | M | WF-025, ONB-009 | todo | |
| WF-027 | Knowledge-gaps review UI | WF | 4 | A2 | P1 | S | WF-026, UX-019 | todo | |
| WF-032 | Settings: Suivi et attribution page | WF | 4 | A2 | P1 | M | WF-010, FE-029, UX-018 | todo | |
| WF-202 | Remaining three business templates and seeds | WF | 4 | A2 | P1 | M | WF-034, WF-003, WF-004 | todo | |
| AI-033 ★ | Pre-publish regression run and thresholds config | AI | 4 | A2 | P2 | S | AI-029, AI-030, AI-031, ONB-009 | todo | |
| ONB-033 | Section: notifications summary (read-only) | ONB | 4 | A2 | P2 | S | BE-027 | todo | |
| AI-024 | Voice integration surface: execute/export, voice prompt variant, local-voice runtime hook | AI | 5 | A2 | P1 | M | AI-003, AI-015, VOX-005, VOX-007 | todo | |
| VOX-201 | Browser speech in the simulate-a-call page | VOX | 5 | A2 | P1 | S | VOX-008 | todo | |
| UX-024 | VoiceLevel | UX | 5 | A2 | P2 | M | UX-001 | todo | |
| VOX-009 | Optional local speech server (whisper.cpp + Piper) | VOX | 5 | A2 | P3 | M | VOX-008 | todo | |
| ONB-025 | Browser voice test in console (Milestone B) | ONB | 5 | B | P0 | S | VOX-021 | todo | |
| ONB-036 | Go-live phone step UI (Milestone B) | ONB | 5 | B | P0 | M | VOX-024 | todo | |
| SEC-021 | Secrets management (file secrets, SecretStr, gitleaks, rotation runbook) | SEC | 5 | B | P0 | M | SEC-001 | todo | |
| SEC-023 | Inbound webhook verification framework and replay store | SEC | 5 | B | P0 | M | VOX-018 | todo | |
| SEC-030 | Provider-side deletion and retention sync | SEC | 5 | B | P0 | M | VOX-018, SEC-013, SEC-014 | todo | |
| VOX-018 | Retell adapter: signatures, event and tool parsing, contract tests | VOX | 5 | B | P0 | L | VOX-003, VOX-001 | todo | |
| VOX-019 | Retell agent sync (draft/live) on save and publish | VOX | 5 | B | P0 | L | VOX-018, AI-015, ONB-009 | todo | |
| VOX-021 | Browser test call via Retell web call | VOX | 5 | B | P0 | M | VOX-019, VOX-008 | todo | |
| VOX-022 | Twilio FR regulatory bundle (KYC) submission and status | VOX | 5 | B | P0 | M | VOX-004, ONB-035 | todo | |
| VOX-023 | Number purchase, SIP trunk link, Retell import, fallback URL | VOX | 5 | B | P0 | L | VOX-022, VOX-019 | todo | |
| VOX-024 | Forwarding verification (owner-initiated inbound window) | VOX | 5 | B | P0 | M | VOX-023, VOX-016 | todo | |
| VOX-025 | Retell warm transfer wiring and transfer-failure handling | VOX | 5 | B | P0 | M | VOX-015, VOX-019 | todo | |
| VOX-027 | Twilio SMS provider + signed status callbacks | VOX | 5 | B | P0 | M | BE-028 | todo | |
| VOX-028 | Alphanumeric sender registration workflow | VOX | 5 | B | P0 | M | VOX-027 | todo | |
| VOX-029 | Production email provider (Scaleway TEM) + bounce suppression | VOX | 5 | B | P0 | M | VOX-011 | todo | |
| WF-038 | Voice-provider transfer outcomes into W10 | WF | 5 | B | P0 | M | WF-024, VOX-025 | todo | |
| AI-027 | Hosted production model adapter, EU/DPA checklist, fallback chain | AI | 5 | B | P1 | M | AI-002, SEC-021 | todo | |
| AI-035 | Voice parity evaluation on the production model | AI | 5 | B | P1 | M | AI-029, AI-030, AI-031, VOX-010, VOX-019 | todo | |
| SEC-022 | Field-level encryption for workspace secrets | SEC | 5 | B | P1 | M | SEC-021 | todo | |
| VOX-020 | Retell inbound webhook (per-call variables, paused fallback) | VOX | 5 | B | P1 | M | VOX-018, VOX-019 | todo | |
| VOX-026 | Recording policy: opt-in, disclosure, objection, proxy playback | VOX | 5 | B | P1 | M | VOX-006, SEC-013 | todo | |
| WF-036 | Owner-triggered quote follow-up message | WF | 5 | B | P1 | S | VOX-027 | todo | |
| WF-037 | Real-channel reminders, delivery failures, French holidays | WF | 5 | B | P1 | M | WF-023, VOX-027 | todo | |
| BE-038 | Contact merge | BE | 5 | B | P2 | M | BE-012 | todo | |
| BE-032 | Backup tool evolution and scheduled snapshots (A1 slice) | BE | 6 | A1 | P1 | S | BE-025, BE-006 | todo | |
| BE-033 | Operator backend: operators, ops auth, tenants, failed jobs | BE | 6 | A2 | P1 | M | BE-025, BE-026 | todo | |
| INT-005 | Delivery worker with signing, retry and circuit breaker | INT | 6 | A2 | P1 | L | INT-003, INT-004, SEC-018 | todo | |
| INT-006 | Endpoint management API, rotation and test send | INT | 6 | A2 | P1 | M | INT-005 | todo | |
| INT-007 | Delivery log API, replay and retention | INT | 6 | A2 | P1 | M | INT-005 | todo | |
| INT-008 | Local webhook sink and dev docs | INT | 6 | A2 | P1 | S | INT-005 | todo | |
| INT-009 | Settings -> Integrations shell and cards | INT | 6 | A2 | P1 | M | INT-006, FE-029 | todo | |
| INT-010 | Webhook endpoint drawer UI | INT | 6 | A2 | P1 | L | INT-009, INT-007 | todo | |
| INT-011 | Integration failure surfacing | INT | 6 | A2 | P1 | S | INT-005, BE-027 | todo | |
| INT-012 | API keys backend | INT | 6 | A2 | P1 | M | INT-002, SEC-005 | todo | |
| INT-013 | Inbound actions: leads, notes, tasks | INT | 6 | A2 | P1 | M | INT-012, BE-018 | todo | |
| INT-015 | API keys UI | INT | 6 | A2 | P1 | S | INT-012, INT-009 | todo | |
| INT-016 | ICS subscription feed | INT | 6 | A2 | P1 | M | BE-021 | todo | |
| INT-027 | Integration test suite | INT | 6 | A2 | P1 | M | INT-005, INT-013 | todo | |
| PRD-010 | Operator console scope cut: minimal /ops page inventory and capability list | PRD | 6 | A2 | P1 | S | PRD-001, BE-033 | todo | |
| QA-008 | Webhook retry and idempotency suites (inbound and outbound) | QA | 6 | A2 | P1 | L | INT-005, INT-008, QA-002 | todo | |
| QA-015 ★ | E2E journeys 3: analytics review, invite, failure, usage limit, erasure | QA | 6 | A2 | P1 | L | QA-014, BE-030, BE-009, SEC-014, BE-034, AI-023 | todo | |
| QA-017 | Responsive viewport matrix and visual regression | QA | 6 | A2 | P1 | L | QA-011, UX-027, UX-016, FE-025 | todo | |
| QA-018 | Accessibility suite: axe, keyboard journeys, reduced motion, screen-reader names | QA | 6 | A2 | P1 | L | QA-011, UX-028, UX-030, FE-001 | todo | |
| QA-019 | Performance budgets and benchmark harness | QA | 6 | A2 | P1 | L | BE-030, BE-016, BE-020, QA-003, FE-011 | todo | |
| QA-025 | Privacy and logging verification: PII-in-logs scan and erasure completeness | QA | 6 | A2 | P1 | M | SEC-012, SEC-014, SEC-013, QA-003 | todo | |
| UX-026 | Ops chrome | UX | 6 | A2 | P1 | S | UX-016 | todo | |
| UX-030 | Contrast test and token lint rule | UX | 6 | A2 | P1 | M | UX-001 | todo | |
| BE-034 | Usage events ledger | BE | 6 | A2 | P2 | S | BE-025 | todo | |
| SEC-026 | Operator authentication (separate origin, TOTP mandatory, IP allow-list) | SEC | 6 | B | P0 | M | SEC-025 | todo | |
| SEC-034 | Container images (non-root, read-only) | SEC | 6 | B | P0 | S | SEC-001 | todo | |
| SEC-035 | Compose and Caddy config (TLS, HSTS, forwarded IP, body cap, SSE) | SEC | 6 | B | P0 | M | SEC-034 | todo | |
| SEC-036 | VM provisioning and hardening runbook and script | SEC | 6 | B | P0 | M | SEC-035 | todo | |
| SEC-037 | CI/CD with security gates and dependency locking | SEC | 6 | B | P0 | M | SEC-034, QA-020 | todo | |
| SEC-038 | Encrypted offsite backups, freshness alert, restore drills | SEC | 6 | B | P0 | M | BE-032, SEC-036 | todo | |
| SEC-039 | Sentry EU, uptime checks, and alert rules | SEC | 6 | B | P0 | M | SEC-012 | todo | |
| VOX-034 | Telephony kill switch / suspend → forward to business line | VOX | 6 | B | P0 | S | VOX-023 | todo | |
| BE-013 | Email verification (signup and invite) | BE | 6 | B | P1 | M | BE-028, BE-008 | todo | |
| BE-204 | Billing: plans, subscription and usage invoicing | BE | 6 | B | P1 | L | BE-006, BE-034 | todo | |
| INT-017 | Credential vault service | INT | 6 | B | P1 | M | INT-002, SEC-022 | todo | |
| INT-018 | OAuth framework | INT | 6 | B | P1 | L | INT-017, BE-025 | todo | |
| INT-019 | Busy-block store and engine hook | INT | 6 | B | P1 | M | INT-002, BE-019 | todo | |
| INT-020 | Google Calendar busy import | INT | 6 | B | P1 | L | INT-018, INT-019 | todo | |
| INT-021 | Calendar export and conflict tasks | INT | 6 | B | P1 | L | INT-020, BE-023 | todo | |
| INT-022 | Calendar connection UI | INT | 6 | B | P1 | M | INT-020, INT-009 | todo | |
| INT-023 | Slack connector | INT | 6 | B | P1 | M | INT-018, INT-004 | todo | |
| INT-025 | GDPR register and contact.erased | INT | 6 | B | P1 | M | INT-005, SEC-014 | todo | |
| SEC-025 | TOTP MFA for owners and admins, recovery codes, and step-up re-auth | SEC | 6 | B | P1 | M | SEC-008 | todo | |
| SEC-027 | Support access grants enforcement and audit | SEC | 6 | B | P1 | M | SEC-026, SEC-009 | todo | |
| SEC-033 | Workspace closure and account deletion | SEC | 6 | B | P1 | M | SEC-014, SEC-030 | todo | |
| SEC-040 | Provider cost tracking, spend caps and anomaly alerts | SEC | 6 | B | P1 | M | BE-034, VOX-032 | todo | |
| VOX-030 | Provider call reconciliation job (5-min poll) | VOX | 6 | B | P1 | M | VOX-018, VOX-006 | todo | |
| VOX-031 | Call failure taxonomy, failure events and owner alerts | VOX | 6 | B | P1 | M | VOX-006, WF-030 | todo | |
| VOX-032 | Usage and cost metering per call/SMS | VOX | 6 | B | P1 | M | VOX-006, BE-028 | todo | |
| VOX-036 | Latency and tool-timing instrumentation | VOX | 6 | B | P1 | S | VOX-005, VOX-006 | todo | |
| INT-014 | Events polling and availability read | INT | 6 | B | P2 | M | INT-012, BE-020 | todo | |
| INT-024 | Outlook / Microsoft Graph connector | INT | 6 | B | P2 | L | INT-020 | todo | |
| INT-026 | Integration observability and alerts | INT | 6 | B | P2 | S | INT-005, SEC-039 | todo | |
| SEC-028 | Security notification emails (new sign-in, MFA changes, password changes) | SEC | 6 | B | P2 | S | VOX-029 | todo | |
| VOX-035 | Synthetic web-call canary (every 6 h) | VOX | 6 | B | P2 | S | VOX-021 | todo | |
| ONB-041 | Website re-sync (manual and optional 24 h) | ONB | 6 | B | P3 | S | ONB-013 | todo | |
| QA-202 ★ | API-level journey test of the A1 showcase loop on the LLM stub | QA | 7 | A1 | P0 | M | QA-012, QA-003, AI-029, VOX-007, BE-020 | todo | |
| PRD-009 | Milestone A1 exit review against the demo-loop checklist | PRD | 7 | A1 | P1 | S | PRD-001, PRD-002, PRD-003, PRD-004, PRD-006, QA-004, QA-005, WF-035, AI-031 | todo | |
| WF-035 | Workflow scenario test suite (frozen clock) (A1 slice) | WF | 7 | A1 | P1 | S | WF-014, WF-015, WF-016, WF-018, WF-020, WF-023, WF-024, QA-002 | todo | |
| AUD-024 | Re-baseline after Phase 1 and before milestone A sign-off | AUD | 7 | A2 | P1 | S | AUD-020, AUD-008 | todo | |
| FE-034 | Frontend performance and accessibility gate | FE | 7 | A2 | P1 | M | FE-011, FE-033, QA-011 | todo | |
| ONB-039 | E2E onboarding time-to-first-test and step count test | ONB | 7 | A2 | P1 | S | QA-011 | todo | |
| PRD-007 | Landing honesty pass: copy aligned to Milestone A capabilities | PRD | 7 | A2 | P1 | S | PRD-004 | todo | |
| PRD-008 | Showcase scenario script replacing DEMO_GUIDE.md | PRD | 7 | A2 | P1 | S | FE-033, WF-034 | todo | |
| QA-027 ★ | Milestone A exit showcase smoke test | QA | 7 | A2 | P1 | M | QA-013, QA-014, QA-015, QA-018, QA-019, PRD-008, PRD-009 | todo | |
| WF-201 | Escalation failed-transfer, assignment pools and follow-up rules | WF | 7 | A2 | P1 | M | WF-016, WF-018, WF-024, WF-035 | todo | |
| QA-028 | Usability test kit and results protocol (blueprint section 21) | QA | 7 | A2 | P2 | S | WF-034, PRD-008 | todo | |
| PRD-012 | Milestone B pilot readiness review (scope, matrix, surfaces, cut list) | PRD | 7 | B | P0 | M | QA-030, QA-029, SEC-042, VOX-038, BE-037 | todo | |
| SEC-031 | Legal compliance pack drafts (ROPA, DPA, sub-processors, notices, DPIA, TIA) | SEC | 7 | B | P0 | M | — | todo | |
| SEC-032 | Legal acceptance records and /legal page wiring | SEC | 7 | B | P0 | S | SEC-031 | todo | |
| SEC-041 | Incident response, breach notification and DR runbooks | SEC | 7 | B | P0 | S | SEC-038 | todo | |
| SEC-042 | Pre-pilot security verification (ASVS L1 checklist, ZAP baseline) | SEC | 7 | B | P1 | M | SEC-035, SEC-037 | todo | |
| VOX-038 | Pilot telephony go-live runbook and checklist | VOX | 7 | B | P1 | S | VOX-023, VOX-024, VOX-025, VOX-026, VOX-027, VOX-028, VOX-029 | todo | |
| WF-039 | Workflow reports data | WF | 7 | B | P1 | M | WF-028 | todo | |
| INT-028 | n8n, Zapier and Make templates and docs | INT | 7 | B | P2 | S | INT-013, INT-008 | todo | |
| PRD-011 | Remove deprecated workspace tabs and old routes after the redirect window | PRD | 7 | B | P2 | S | PRD-002, FE-033 | todo | |
| QA-029 | Load and soak test for pilot readiness | QA | 7 | B | P2 | M | QA-019, SEC-035, VOX-036, QA-021 | todo | |
| QA-030 | Milestone B provider contract and canary test pack | QA | 7 | B | P2 | M | VOX-018, VOX-035, VOX-010, QA-008 | todo | |
| BE-037 | Postgres readiness rehearsal | BE | 7 | B | P3 | L | BE-035 | todo | |
| INT-029 | REST hooks for Zapier/Make public apps | INT | 7 | B | P3 | M | INT-014 | todo | |
| INT-030 | HubSpot one-way push | INT | 7 | B | P3 | L | INT-018 | todo | |
| VOX-037 | Vapi adapter (fallback provider) | VOX | 7 | B | P3 | M | VOX-018 | todo | |
