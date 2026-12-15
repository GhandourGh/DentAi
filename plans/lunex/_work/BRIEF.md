# Lunex planning — shared brief for every planning agent

Read this whole file before you start. It is the same for all 12 planning agents.

## What we are doing

Planning only. We are turning Lunex (repo `/Users/macos/DentAi`) into a complete, commercially credible AI receptionist platform for service businesses: (1) answering and managing customer conversations, (2) capturing, qualifying and managing leads, (3) booking, rescheduling, cancelling and managing appointments. The AI performs real business actions.

**Hard rules**
- Do NOT modify application code, config, tests, `.env*`, or anything outside `plans/lunex/`. Do not run migrations, do not start long-lived servers, do not buy or sign up for anything, never print secrets (do not cat `.env`; `.env.example` is fine).
- Read-only commands are fine (`ls`, `grep`, `git log`, reading files). The audit agent may run the existing test suite.
- Web research is allowed where your workstream needs it (vendor pricing, licensing, docs). Mark evidence: **[DOC]** vendor docs, **[3P]** third party, **[REPO]** seen in this repo, **[REC]** your recommendation. Do not invent completed functionality.
- Do not introduce microservices, separate apps per role, or separate codebases per industry without strong justification.
- Do not silently contradict the blueprint. If you disagree, say so explicitly in a "Disagreements with the blueprint" section with evidence.

## Sources of truth

1. Blueprint (intended product): `reports/lunex-blueprint/README.md`, `01-research-and-architecture.md`, `02-pages-and-design-system.md`, `03-journeys-and-experiences.md`, `04-technical-and-roadmap.md`. Read the parts relevant to you completely; skim the rest.
2. Repository (current implementation). Key areas: `api/lunex.py` (~1,450 lines, main Lunex backend, SQLite), `api/lunex_server.py`, `api/lunex_mail.py`, `api/lunex_backup.py`, `api/knowledge.py`, `api/main.py` (legacy dental API), `dentai/` (legacy DentAi multi-agent AI: orchestrator, router/triage/booking/info/evaluator agents, RAG, LLM providers/router, semantic cache), `web/src/` (React 19 + Vite 8 + Tailwind 4, framer-motion, lucide, recharts; `Landing.jsx`, `LunexWorkspace.jsx`, `LunexChat.jsx`, `LunexBooking.jsx`, `LunexIntake.jsx`, `api/store.js`, `lib/i18n.js`), `tests/`, `eval/`, `PRODUCT_STATUS.md`, `PROGRESS.md`, `TEST_REPORT.md`, `DEMO_GUIDE.md`, `docs/decisions/`, `research_notes/`.
   Inspect the files relevant to you yourself. Do not assume something works because a doc says so.

## Product decisions already made (blueprint, treat as defaults)

1. One unified record model: Contact → Interactions (call/chat/form/sms/email) → may open/update a Lead, create Appointments, create Tasks. Calls, conversations, leads, customers are views, not separate stores.
2. The Inbox is the product. Home answers "what needs me now?" in five seconds.
3. Buy the voice layer (Retell first, Vapi fallback), own the business logic. No self-built real-time telephony. No phone calls on a local 3B model.
4. One live conversational agent + deterministic business rules + one post-conversation extraction. Rules decide safety, availability, transfers; the model decides wording.
5. Callers never get an account: confirmations + signed "Manage booking" link.
- One FastAPI monolith, one React app, one database, multi-tenant workspaces. Industries are configuration templates.
- Lunex must be fully functional with no external automation platform; integrations extend it.

## Two milestones (tag every task)

- **A — Local showcase**: fully working end-to-end demo with fictional businesses, Ollama + local infra, real DB persistence, real booking/reschedule/cancel, leads, calendar, receptionist config, staff workflows, browser testing, demo data. Anything not connected is visibly labelled "mocked" or "not connected". No fake buttons.
- **B — Commercial pilot**: real phone calls, managed voice, forwarding, SMS/email, production security, monitoring, billing, privacy, deployment.

Phases (you may propose a different order with reasons): 0 audit & decisions · 1 core foundation · 2 business operations · 3 AI receptionist · 4 configuration & onboarding · 5 voice & communication · 6 platform operations · 7 quality & commercial readiness.

## Task ownership (to avoid duplicates)

| Prefix | Agent | Owns implementation tasks for |
|---|---|---|
| AUD | Repo auditor | Phase 0 baselines, cleanup of dead code/legacy separation, tech-debt items |
| PRD | Product architect | Few tasks: sitemap/permission matrix decisions, scope cuts. Mostly specification. |
| UX | UX/UI architect | Design tokens, theme, primitive + composite UI components (design system), page specs |
| FE | Frontend architect | App shell, routing, layouts, auth guards, API client, state, i18n infra, real-time client, and the **pages** of Phase 2 (Home, Inbox, Leads, Contacts, Calendar, Tasks) |
| BE | Backend/DB architect | Schema, migrations framework, core entities & their CRUD/API, auth/workspaces/RBAC backend, booking engine, tasks/notes, notifications store, audit log, event outbox table, background job runner |
| AI | AI receptionist architect | Conversation runtime, tool layer, extraction, summaries, knowledge retrieval, guardrails, AI evals |
| VOX | Voice/communication | Voice provider adapter, telephony, browser test calls, SMS/email providers, transcripts/recordings |
| WF | Business workflows | Workflow rules (assignment, follow-up, reminders, escalation, won/lost), industry template content |
| ONB | Onboarding/config | Signup→workspace→industry→import→receptionist editor→test→draft/publish→version history UI + backend for config versioning |
| SEC | Security/infra | RBAC hardening, secrets, webhooks signing, rate limits, GDPR/retention/deletion, deployment, monitoring, backups |
| QA | QA/testing | Test infrastructure, E2E, eval harness, cross-cutting test suites |
| INT | Integrations/automation | Event bus consumers, outbound webhooks, Settings→Integrations, n8n/Google/Outlook/Slack/HubSpot etc. |

If you need something another agent owns, do NOT write that task. Put it under "Requests to other workstreams" in your notes file.

## Shared provisional conventions (propose changes in notes, don't diverge silently)

- IDs: prefixed opaque strings or UUIDs; every tenant row has `workspace_id`. Timestamps UTC ISO-8601; appointments stored UTC + workspace IANA timezone.
- API: REST under `/api/v1/...`, JSON, cursor pagination, errors `{error:{code,message,details}}`. Auth via httpOnly session cookie (repo already has sessions — verify).
- Domain events named `entity.verb_past` (e.g. `lead.created`, `appointment.booked`), written to an outbox in the same DB transaction as the change.
- Roles (blueprint, verify): owner, admin/manager, staff, plus platform admin; callers have no account.
- Languages: French and English.

## Your outputs (all inside `plans/lunex/`)

1. **Your main document** (filename given in your prompt). It must contain these sections: Current implementation assessment · Relevant repository files · Existing functionality to preserve · Missing functionality · Proposed architecture (Mermaid diagrams where useful) · Required changes · Dependencies on other agents · Implementation tasks (summary table: ID, title, priority, milestone, deps) · Risks and blockers · Acceptance criteria · Estimated complexity · Recommended implementation order · Disagreements with the blueprint (if any).
2. **`_work/tasks-<PREFIX>.json`**: a JSON array with every one of your tasks, each object exactly these keys:
   `id` (e.g. `BE-007`), `title`, `workstream` (your prefix), `objective`, `priority` (P0–P3), `milestone` ("A" or "B"), `phase` (0–7), `dependencies` (array of task IDs, may reference other prefixes using IDs you expect, or `"<PREFIX>:<short description>"` when you don't know the ID), `existing_files` (array), `new_files` (array), `details`, `ui_behavior` (string or ""), `endpoints` (array of "METHOD /path"), `db_changes` (string or ""), `security` (string), `tests` (array of strings), `acceptance_criteria` (array of measurable strings), `complexity` ("S" ≤0.5 day, "M" ≤1.5 days, "L" ≤3 days — split anything bigger), `definition_of_done` (string).
   Tasks must be small enough for one coding agent to complete and verify independently. Prefer 15–45 tasks per workstream; quality over quantity. The JSON must parse.
3. **`_work/notes-<PREFIX>.md`**: (a) shared interfaces you propose or depend on: entities + fields, endpoints, events, components, names; (b) requests to other workstreams; (c) conflicts or contradictions you found (blueprint vs repo, blueprint vs itself); (d) open decisions needing the user.

Final reply to the lead: ≤300 words — the 5 most important decisions, the conflicts you want the lead to resolve, your task count, and anything blocking. Do not paste your documents into the reply.
