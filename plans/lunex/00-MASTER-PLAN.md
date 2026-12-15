# 00 · Lunex master implementation plan

Version 1 · 8 December 2026 · **Planning only. No application code was changed.** Waiting for product-owner approval before implementation.

Lunex is an AI receptionist, lead-qualification and appointment platform for French service businesses. It has three equal pillars: answering conversations, capturing and qualifying leads, and booking, rescheduling and cancelling appointments. The AI performs real business actions through validated tools. This plan turns the research blueprint (`reports/lunex-blueprint/`) and the current repository into one executable sequence of tasks.

## How this plan was made

Twelve planning workstreams each inspected the repository and the blueprint and wrote a plan: a repository auditor plus the eleven specialists in the brief (product, UX/UI, frontend, backend/database, AI receptionist, voice/communication, business workflows, onboarding/configuration, security/infrastructure, QA, integrations). The lead then resolved the conflicts between them, merged duplicate tasks, linked every dependency, checked the order and cut Milestone A down to a credible first slice.

**Disclosure.** The first parallel run of twelve agents hit the account's usage limit after its research. Seven agents had finished their main documents; the remaining work was redone with cheaper models from those saved files, as the product owner asked. Task lists for the audit, product, voice, workflow, onboarding and security plans were extracted from finished documents by a lightweight model, and the lead assigned sizes where the documents gave only totals. Re-estimate each phase before starting it (risk L3 in [19](19-RISKS-AND-DECISIONS.md)).

## Document map

| File | Contents |
|---|---|
| [01-REPOSITORY-AUDIT.md](01-REPOSITORY-AUDIT.md) | What exists, what works (verified by running it), keep/refactor/remove verdicts, capability matrix |
| [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md) | Surfaces, roles and permission matrix, sitemap, navigation, scope cuts |
| [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md) · [15-DESIGN-SYSTEM.md](15-DESIGN-SYSTEM.md) | Page-by-page specs and wireframes · tokens, components, accessibility |
| [04-FRONTEND-PLAN.md](04-FRONTEND-PLAN.md) | Router, data layer, guards, real-time, i18n, directory tree, component inventory |
| [05-BACKEND-DATABASE-PLAN.md](05-BACKEND-DATABASE-PLAN.md) · [16](16-API-CONTRACTS.md) · [17](17-DATABASE-SCHEMA.md) | Package split, tenancy, record model, booking engine, outbox and jobs · API contracts · schema |
| [06-AI-RECEPTIONIST-PLAN.md](06-AI-RECEPTIONIST-PLAN.md) | Runtime, nine tools with schemas, guardrails, extraction, model strategy, evals |
| [07-VOICE-COMMUNICATION-PLAN.md](07-VOICE-COMMUNICATION-PLAN.md) | Retell/Vapi evaluation, French numbers, forwarding, SMS/email, local versus production modes, costs |
| [08-BUSINESS-WORKFLOWS.md](08-BUSINESS-WORKFLOWS.md) | Lead and appointment state machines, escalation, follow-ups, six industry templates |
| [09-ONBOARDING-CONFIGURATION.md](09-ONBOARDING-CONFIGURATION.md) | Signup to first test conversation, receptionist editor, draft/publish, versions |
| [10-SECURITY-INFRASTRUCTURE.md](10-SECURITY-INFRASTRUCTURE.md) | Tenant isolation, auth, GDPR, AI disclosure, recording, deployment, backups |
| [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md) · [18](18-ACCEPTANCE-CRITERIA.md) | Test pyramid, suites, CI, Definition of Done · milestone gates and journey criteria |
| [21-INTEGRATIONS-AUTOMATION.md](21-INTEGRATIONS-AUTOMATION.md) | Event contracts, signed webhooks, n8n licence analysis, calendar sync, Integrations UI |
| [12-IMPLEMENTATION-TASKS.md](12-IMPLEMENTATION-TASKS.md) | **All 406 tasks** in the required format, by phase |
| [13-DEPENDENCY-GRAPH.md](13-DEPENDENCY-GRAPH.md) | Phase order, critical paths, cross-workstream graph, parallel waves |
| [14-AGENT-ASSIGNMENTS.md](14-AGENT-ASSIGNMENTS.md) | File-ownership lanes, parallel-work rules, which model runs which work |
| [19-RISKS-AND-DECISIONS.md](19-RISKS-AND-DECISIONS.md) | Architecture decisions, resolved conflicts, **decisions waiting for you**, risks, legal review |
| [20-PROGRESS-TRACKER.md](20-PROGRESS-TRACKER.md) | Every task ID with workstream, dependencies, priority, size and status |
| `_work/` | Working files: brief, per-workstream task JSON and notes, lead overrides, digest. Regenerate 12, 13 and 20 from these. |

## 1. Executive summary

- **The repository is a working, well-tested prototype, not a product yet.** The Lunex backend (one 1,446-line FastAPI module on SQLite) is coherent and tenant-scoped, with real concurrency tests for double-booking. The AI cannot act: chat is one Ollama call that hands off to forms. The workspace UI is a single 433-line component with no router, design system or French. **All of Lunex is uncommitted in git.**
- **The plan keeps what works and builds around it:** one FastAPI monolith split into a `lunex/` package without a rewrite; one React app; one SQLite database; the existing atomic booking check generalised into the single write path for every appointment; one live AI agent using nine validated tools; deterministic workflow rules; one extraction pass after each conversation.
- **406 tasks in total.** About 525 developer-days, of which 182 are the A1 core showcase.
- **Milestone A is split.** As first planned it was 317 tasks and about 506 developer-days, far beyond a solo developer. **A1 (core showcase)** is one complete, honest demo loop: chat with the receptionist on local Ollama → real booking, rescheduling and cancellation → lead and tasks → staff work the records → the owner edits and publishes the receptionist. **A2** completes the showcase. **B** is the commercial pilot.
- **Before Phase 1 starts, you need to answer 12 decisions** ([19 §3](19-RISKS-AND-DECISIONS.md), marked Pre-P1). The most urgent is committing the uncommitted Lunex code (task AUD-001).

## 2. Current repository readiness

| Area | State | Evidence |
|---|---|---|
| Version control | **At risk**: every Lunex file is untracked or uncommitted | 01 §1.1 |
| Backend API | Working, tenant-scoped, 29 Lunex tests pass; old data model (no contacts, interactions, tasks, events, jobs) | 01 §1.1, §1.2 |
| Booking | **Strongest asset**: atomic overlap check, timezone handling, manage links | 01, 05 §preserve |
| Auth and team | Sessions (hashed), invites, password reset, roles owner/admin/staff | 01, 10 |
| AI receptionist | Answers from FAQs only; **no tools, no extraction, no voice** | 01 §1.1 item 5 |
| Frontend | Landing page with a strong identity; workspace is one component, English only, no router | 01, 04, 15 §0 |
| Tests and CI | 455 tests pass offline in 10 s, but 94 % test the legacy dental agent; no frontend tests, no E2E, **no CI** | 01 §1.2 |
| Legacy DentAi | Still imported by Lunex; 60 % of the JS bundle | 01 §1.1 item 7, §1.3 |
| Security | Good basics (headers, CSRF origin check, rate limits); audit found trusted-proxy and fail-open bugs to fix in A1 | 10 §1 |

**Readiness verdict:** a solid base for the booking engine and auth; the AI layer, the data model, the UI and the CI are mostly new work.

## 3. Major architectural decisions

Full table with reasons: [19 §1](19-RISKS-AND-DECISIONS.md). In short:

1. **Monolith, strangled, not rewritten.** New code goes in the `lunex/` package (routers → services → scoped repositories); `api/lunex.py` shrinks behind thin adapters.
2. **SQLite (WAL) through the pilot**, with a home-built migration runner, automatic snapshots and stated triggers for moving to Postgres.
3. **Unified record model.** Contacts are deduplicated by phone, then email. Interactions, leads (one open lead per contact and service), appointments, tasks and notes all hang off the contact.
4. **One booking engine** is the only way an appointment is written: by staff, the AI, the manage link or voice.
5. **One live AI agent plus code-enforced guardrails.** The model can only book slots the code offered in the same conversation, and cannot confirm a booking the engine refused. Extraction and summaries run as one job after the conversation. The DentAi router, evaluator and semantic cache are not carried over.
6. **Local mode uses Ollama `qwen2.5:7b` and text-simulated calls; production uses managed voice** (Retell first, decided at a measured gate). Both modes use the same tool layer.
7. **A transactional outbox plus a database job queue** handle extraction, reminders, notifications and webhooks, with no external queue.
8. **Integrations extend Lunex and never carry it.** Signed outbound webhooks and API keys are native. n8n's licence rules it out as an embedded product component.
9. **Capability-based permissions** from one catalogue are enforced on the server and read by the UI. The isolation and permission test matrices are generated from the route registry.
10. **Industries are configuration templates;** there is no per-industry code.

## 4. Milestones

### A1 · Core showcase — 169 tasks · 182 dev-days · critical path 31 days

The one loop A1 must deliver, end to end, on fictional data and local infrastructure:

| # | Capability | Key tasks |
|---|---|---|
| 1 | Owner signs in; Home answers "what needs me now?"; Inbox lists real conversations | BE-007, BE-008, FE-001, FE Home/Inbox pages |
| 2 | Customer chats on local Ollama: answers from business facts, checks real availability, books, reschedules and cancels, captures a lead, requests a callback, hands over to a person | AI-005…AI-017, BE-017…BE-020 |
| 3 | "Simulate a customer call" (text) produces the same records, labelled "simulated" | VOX-007 |
| 4 | After the conversation, extraction and a summary update the contact, lead, appointment and tasks | AI extraction tasks, BE-014, BE-023, BE-025 |
| 5 | Staff work the records: lead list and Kanban, contact timeline, calendar with manual changes, tasks panel, notes, assignment | FE page tasks, WF state machines |
| 6 | Owner edits the receptionist basics (draft → test → publish) | ONB-001, ONB-002 and editor tasks |
| 7 | Owner, admin and staff permissions enforced on the server; isolation and permission suites pass | BE-007, SEC-004, QA-004, QA-005 |
| 8 | The customer manage-booking link works; anything not connected is labelled honestly | BE-020, PRD-004 |
| 9 | Baseline committed, CI offline and green, critical AI guardrail evals pass, audit security bugs fixed, snapshots work | AUD-001…, QA-020, AI-029, SEC A1 tasks |

Exact task-to-capability mapping: `_work/slicing-report.md`. Gate: [18 §Milestone gates](18-ACCEPTANCE-CRITERIA.md).

### A2 · Complete showcase — 165 tasks · 234 dev-days

This adds the rest of the planned showcase:
- website and document import, the onboarding wizard and the version diff and rollback screens
- all six industry templates
- local browser voice
- webhooks, API keys, the calendar feed and the Integrations page
- the knowledge-gap loop, follow-up automation, the notification bell and the remaining Settings pages
- the operator console
- legacy DentAi removal
- the full Playwright, accessibility, visual and performance suites

### B · Commercial pilot — 72 tasks · 109 dev-days

This adds:
- the voice vendor gate and real calls on a French number, with forwarding and transfers
- SMS and email delivery
- production security (MFA, secrets, webhook signatures, the recording and AI-disclosure flows)
- GDPR operations, an EU-hosted deployment, monitoring and usage and cost tracking
- billing, Google Calendar and Slack integrations
- pilot load tests

**B also requires the legal reviews in [19 §5](19-RISKS-AND-DECISIONS.md)** before the first real caller.

## 5. Total implementation tasks

| | A1 | A2 | B | Total |
|---|---|---|---|---|
| Tasks | 169 | 165 | 72 | **406** |
| Dev-days (S 0.5 · M 1.5 · L 3) | 182 | 234 | 109 | **525** |

Per-workstream breakdown: [13 §4](13-DEPENDENCY-GRAPH.md). Twelve duplicate tasks were merged and 20 were added by the lead to cover gaps: the Settings pages and notification bell, billing, the A1 loop journey test and the A2 follow-ups of narrowed tasks.

## 6. Recommended parallel workstreams

Lanes and rules: [14](14-AGENT-ASSIGNMENTS.md). After the sequential foundation block, run **at most three coding agents at once**, each in its own lane and git worktree:

1. **Records and booking API** (Backend): contacts, interactions, leads, tasks, notes and the booking engine.
2. **Design system and app shell** (UX, then Frontend): tokens, primitives, router and layouts, with pages built against mocked responses (MSW) until stream 1 lands.
3. **AI runtime and tools** (AI) against the booking-engine interface, alongside **workflows and templates** (WF) and **receptionist configuration** (ONB) when capacity allows.

QA's matrix suites must exist before stream 1 merges new endpoints. Security hardening follows each backend module.

## 7. Critical path

**A1, 31 days at best (unlimited hands):** AUD-001 → AUD-002 → AUD-003 → AUD-004 → AUD-015 → BE-001 → BE-005 → BE-006 → PRD-001 → BE-007 → PRD-002 → FE-001 → UX-005 → FE-006 → PRD-003 → BE-017 → BE-019 → BE-020 → AI-005 → AI-006 → AI-008 → AI-029 → QA-202.

In words: commit and baseline → `lunex/` package → migrations and workspaces → capabilities and RBAC → app shell → booking engine → AI booking tools → guardrail evals → the A1 loop test. Diagram: [13 §2](13-DEPENDENCY-GRAPH.md).

## 8. Estimated implementation effort

The figures below are estimates. They assume task sizes in human developer-days (S ½, M 1½, L 3), coding agents doing the implementation and one developer reviewing and integrating.

| Slice | Effort | Calendar estimate, solo developer + up to 3 coding agents |
|---|---|---|
| A1 | 182 dev-days | **about 3–4 months** |
| A2 | +234 dev-days | about 4–5 more months |
| B | +109 dev-days, plus vendor onboarding, French-number identity checks (KYC) and legal review | about 2–3 more months, partly in parallel with A2 |

Calendar time is driven by review and integration capacity more than by typing. The A1 critical path (31 days) is the hard floor.

## 9. First ten tasks to execute

| # | Task | Why first |
|---|---|---|
| 1 | **AUD-001** Commit the uncommitted Lunex baseline on a branch and tag it | Everything else is at risk until this is done. **Needs your approval.** |
| 2 | **AUD-002** Baseline check script and recorded numbers | Every later change is measured against it |
| 3 | **AUD-003** Separate Lunex and legacy test suites with markers | Lets CI focus on Lunex |
| 4 | **AUD-004** Give Lunex its own settings module (drop the `dentai.config` import) | Removes the hidden legacy dependency |
| 5 | **AUD-015** Create the `lunex/` package core | Every backend lane writes here |
| 6 | **BE-001** Migration runner, baseline stamp, snapshot before migrating | Gates all schema work |
| 7 | **BE-005** Test harness: v10 fixture database, factories, migration tests | Protects the one real database |
| 8 | **BE-006** Migration 0011: workspaces, users, memberships, invitations, sessions | Multi-tenant foundation; keeps existing logins |
| 9 | **PRD-001** Capability catalogue and role matrix as one data file | Source for RBAC, navigation and the permission tests |
| 10 | **BE-007** RBAC: `Ctx`, `/w/{slug}` resolution, `GET /me` | Unblocks the app shell, QA matrices and every feature lane |

**In parallel from day 1, in separate lanes:**
- UX-001 and UX-002: design tokens
- WF-001: template schema
- ONB-001: receptionist config schema
- AI-001: receptionist package skeleton

## 10. Remaining risks and unresolved decisions

**Top risks** (full ranked list in [19 §4](19-RISKS-AND-DECISIONS.md)):
1. **Losing the uncommitted product.** Fix: AUD-001.
2. **A cross-tenant data leak during the package split and the `business` → `workspace_id` rename.** Mitigation: a static SQL guard plus generated isolation and permission matrices as merge blockers from Phase 1.
3. **The local 7B model may be weak at French tool calls,** or exceed the RAM on a 16 GB machine. Mitigation: narrow tools, tool order driven by code, a model comparison task and a degraded mode.
4. **Scope creep from A2 into A1.**
5. **Legal exposure before the first real caller:** GDPR roles, recording consent, the EU AI Act disclosure (Article 50 timing is unresolved and may already apply), French number holding and KYC, and sector rules.

**Decisions waiting for you** ([19 §3](19-RISKS-AND-DECISIONS.md); 28 in total, 12 before Phase 1). The most important:
- **U1:** remove the legacy DentAi code (tag it first)?
- **U2:** approve AUD-001 (commit the baseline) and choose the branch name.
- **U3:** timestamp convention.
- **U4/U5:** approve the new frontend and test dependencies and the CI host (GitHub Actions).
- **U6:** staff booking rules come from the published receptionist settings.
- **U7:** cookie `SameSite=Lax`. The security workstream preferred Strict and was overruled.
- **U9/U10:** create leads live during the conversation, and how strictly to verify a caller before a cancellation.
- **U16:** run the operator console on the same origin in A, with fictional data only.

**Known gaps:**
- A1 has no browser automation. Its gate uses an API-level journey test plus one scripted manual browser walkthrough; the Playwright journeys are A2.
- Several vendor facts are marked "to verify": Retell's French voices and numbers, Google watch-channel limits, the n8n Embed price and WhatsApp rates.
- Billing has one task; its pricing model is undecided (U20).

## 11. Recommendation

**The plan is ready for implementation of Phase 0 now, and ready for Phase 1 once you answer the 12 Pre-P1 decisions.**

The contracts ([16](16-API-CONTRACTS.md), [17](17-DATABASE-SCHEMA.md)), the dependency order and the A1 scope are consistent and validated. Every task has acceptance criteria and a place in the order. No task depends on paid infrastructure before Milestone B.

Two cautions:
- Treat the A2 and B estimates as provisional, and re-estimate each phase before starting it.
- Do not start Milestone B work involving real callers until the legal review items are signed off.

## Cross-agent review checklist (lead)

| Check | Result |
|---|---|
| Every essential user journey is covered | Yes: journeys J1–J14 in 11 and 18. A1 covers the core loop; the rest are A2 or B |
| Every page has a purpose | Yes: 03 gives each page a purpose and a primary action. Tasks and Knowledge are panels, not pages (L3) |
| Every UI action has backend functionality | Yes for A1. The FE page tasks depend on the BE endpoints in 16. Settings pages that had no owner were assigned (FE-101…105) |
| Every AI action has a validated tool or execution path | Yes: nine tools with schemas, validation and idempotency in 06. Voice uses the same registry |
| Every database entity has a purpose | Yes: 17. Tables that workflows needed but the draft lacked were added (17 amendment 4) |
| Every role has appropriate permissions | Yes: one capability catalogue (PRD-001), enforced on the server, with a generated matrix test |
| Every task has acceptance criteria | Yes: 406 of 406 have criteria in 12, and all inherit the Definition of Done |
| Dependencies are correctly ordered | Yes: 0 unresolved, 0 cycles, no task depends on a later phase or slice (validated by script) |
| Parallel workstreams do not conflict | Yes: 18 lanes, one writer per lane, migration number ranges, serialized hot files (14) |
| The local showcase needs no paid infrastructure | Yes: A1 and A2 use Ollama, SQLite, text-simulated calls and a local mail sink. The voice gate and providers are B only |
| The commercial pilot has explicit security and operations requirements | Yes: 10, the B gate in 18, and the legal-review list in 19 §5 |
