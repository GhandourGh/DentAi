# Lead slicing criteria: Milestone A → A1 (core showcase) + A2 (complete showcase)

Reason: Milestone A as planned is 317 tasks / ~506 dev-days, with 211 "P0" tasks (~376 days). Not credible for a solo developer. A1 must be a complete, honest, end-to-end demo in roughly **150–180 dev-days**; everything else in A moves to A2. B is unchanged (A2 is not a prerequisite of B unless a B task depends on it).

## A1 must deliver (the one demo loop)
A fictional business (moving company template, fully populated) plus two lighter seeded businesses (garage, home services) where:
1. Owner signs in → Home shows what needs attention → Inbox lists real conversations.
2. A customer chats with the receptionist (web widget or test console) on local Ollama; the AI answers from business facts, checks real availability, books / reschedules / cancels a real appointment through the booking engine, captures a lead, requests a callback or hands over to a human.
3. A "simulate a customer call" text mode produces the same records (badged simulated).
4. After the conversation: extraction + summary update contact, lead, appointment, task; Inbox shows the summary.
5. Staff work the records: lead list + Kanban, contact page with timeline, calendar with manual create/reschedule/cancel, tasks panel, notes, assignment.
6. Owner edits receptionist basics (greeting/tone, hours, services & durations, qualification questions, FAQs, transfer rule) as draft → test → publish. Version list exists; diff/rollback UI can be A2.
7. Roles owner / admin / staff with server-enforced permissions; tenant isolation suite and permission matrix suite pass.
8. Customer manage-booking link works. Unconnected services (phone, SMS, email, integrations) are visibly labelled "non connecté / simulé".
9. Baseline safety: repo committed, tests green offline in CI, AI guardrail evals (critical scenarios) pass, SEC P0 bug fixes from the audit, backups/snapshot script.

## Move to A2 (unless an A1 task depends on it)
Website/document import; configuration diff and rollback UI; full six-template content (A1 needs 1 full + 2 light); industry template marketplace/apply flow beyond seeding; outbound webhooks, API keys, ICS feed and Integrations UI; local voice (STT/TTS in browser); knowledge-gap loop; round-robin and advanced assignment; reminders/follow-up automation beyond one reminder job; analytics beyond Home KPIs; platform operator console; notification bell/digests beyond in-app list; Settings sub-pages not needed for the loop (Confidentialité, Journal can be A2); bundle-budget tooling beyond a basic check; visual polish passes; mobile-specific layouts beyond responsive basics; nightly real-model eval automation (manual run is fine in A1).

## Rules
- Prefer narrowing a task (patch its title/details to the A1 slice and add an A2 follow-up task) over keeping a large task in A1.
- Every A1 task's dependencies must be A1. Re-run the merge script: no MILESTONE-ORDER lines (milestone strings compare A1 < A2 < B).
- Priorities: inside A1 use P0 (loop-critical) / P1 (needed for credibility). Re-grade honestly; not everything is P0.
- Add one B task for billing (owner BE, phase 6) — currently missing.
