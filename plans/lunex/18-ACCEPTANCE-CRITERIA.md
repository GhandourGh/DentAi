# 18 · Acceptance criteria (authoritative)

Status: consolidated by the QA workstream from all plans, approved by the lead. Every task's own criteria are in 12; this file holds the journey- and feature-level criteria that milestones are accepted against, plus the standard Definition of Done (full text in 11 §19).

## Milestone gates

| Gate | Accepted when |
|---|---|
| **A1 · core showcase** | Every A1 task done; the A1 loop journey suite (QA-202) passes 10/10 offline on the LLM stub in PR CI; the PRD-008 demo script is walked through once in a browser on local Ollama (qwen2.5:7b) with no blocker (browser automation of these journeys is A2: QA-011/QA-201); tenant-isolation and permission-matrix suites pass with 0 failures; critical AI guardrail scenarios pass 3/3; no button performs a simulated action without a visible "simulé / non connecté" label. |
| **A2 · complete showcase** | All A2 tasks done; all Milestone A journeys pass; accessibility (axe: 0 serious/critical) on every page; bundle budgets met. |
| **B · commercial pilot** | Voice gate (VOX-001) passed; production security checklist in 10 complete; legal review items in 19 §legal signed off; backups restored in a drill within the RTO; monitoring and alerting live; Gate B AI eval thresholds in 06 met. |

## Standard Definition of Done (every task)

Code merged with tests; CI green (offline); acceptance criteria checked; tenant scoping and capability checks present on any new endpoint; FR and EN strings; empty/loading/error states for any new UI; no secrets in code or logs; docs/plan status updated in 20-PROGRESS-TRACKER.md. Full 14-point list: 11 §19.


Drafted by QA from the other workstreams' `tasks-*.json` and the blueprint. Each line cites the source task. "Test" names the QA suite that proves it (see 11-TESTING-STRATEGY section 13 for scenarios J1-J14). Criteria quoted from task files are abbreviated; the task file is authoritative. Gaps (no source criterion found) are marked **[GAP]** for the lead.

## A. Cross-cutting (apply to every journey)

| Criterion | Source | Test |
|---|---|---|
| Every route is in the permission registry; cross-tenant matrix gives 0 leaks across all routes and roles | SEC-004 | QA-004 |
| Every endpoint 403 for roles lacking the capability, 2xx for roles holding it, 404 for foreign-workspace members | PRD-005 | QA-005 |
| The capability catalogue is the only place role-to-capability mapping is defined in code | PRD-001 | QA-005 |
| Staff capability list excludes team.manage_staff, data.export_csv, receptionist.view, settings.business | PRD-001 | QA-005 |
| Every tenant table has `workspace_id`; static SQL guard passes | SEC-003, BE-002 | QA-004, DoD 4 |
| Migration runs on the v10 fixture; no SQL on appointments outside the booking package | BE-011, BE-019 | QA-023 |
| Legacy and v1 routes both pass during the strangler period; ported tests green | BE-008, BE-009, BE-018, BE-020, BE-035 | QA-023 |
| Error envelope `{error:{code,message,details}}` on every failure, FR/EN | BE-004 | QA-023 |
| No secret/PII in logs or error bodies | SEC-012 | QA-025 |
| Anything not connected or simulated is labelled; no dead buttons | Brief, PRD-004 | QA-027 |
| Zero serious axe violations; contrast pairs pass | UX-028, UX-030 | QA-018 |
| CI runs pip-audit, npm audit and gitleaks on every change | SEC-037 | QA-020 |

## B. J1 Owner signs up and activates (12.1)

- Signup to first test conversation within the scripted time and step budget (ONB-039; blueprint target 10 min for task 1) -> QA-013.
- Draft edits never affect the live receptionist until publish (ONB-009, ONB-006) -> QA-014.
- Publish without AI disclosure returns 422; chat widget shows the AI label in FR and EN (SEC-017).
- Go-live checklist labels unconnected channels honestly in Milestone A (ONB-035).
- Passwords hashed with argon2id, rehash on login; no account-enumeration responses (SEC-006, SEC-007).
- Session cookie SameSite=Lax with CSRF token on unsafe methods (decision L4, SEC-002).
- Email verification for signup and invite (BE-013) **[GAP: no measurable criterion extracted]**.

## C. J2 to J4 Customer conversation, lead, booking (12.2-12.4)

- Booking with an id the code never issued fails with `slot_not_offered` (AI-006).
- Replaying a booking returns the same confirmation_code and one appointment row (AI-006).
- Failure results never carry confirmation_code or appointment_id (AI-006).
- Cancellation never happens in the same turn as phase 1 (two-phase) (AI-009).
- Verification response identical for unknown and wrong-name callers; verified ids only grow on success; locked after 3 failures (AI-007).
- One open lead per contact and service after repeated calls (AI-010); next question key follows template order and skips answered keys (AI-010).
- `resolve_or_create` is the only creator of contacts (grep test); contact counts equal distinct normalised identifiers after migration (BE-011).
- Staff, public and manage-link paths all call `engine.reserve` (BE-019).
- A script cannot create more than 5 public bookings per minute per IP; per-contact future booking limit of 3 (SEC-010).
- Output guard blocks ungrounded prices and unconfirmed actions (AI-018) **[GAP: measurable text in AI-018 criteria not extracted; lead to confirm]**.
- Delimiter-breaking strings cannot close a data fence (AI-034).
- Model output cannot choose a transfer target (AI-012).
- Tests: QA-006 (races), QA-007 (dedupe), QA-013, eval packs AI-029 to AI-031.

## D. J5 Staff follow-up (12.5)

- A lead cannot reach lost without a reason; transitions outside the table return 409 `invalid_transition`; reopening with another open lead for same contact and service returns 409 `open_lead_exists` (WF-012).
- Requested to confirmed returns 409 with suggestions when the slot is taken; cancelling a confirmed appointment cancels its pending reminders (WF-018/019/023).
- Overdue escalation fires once per task; no lead auto-lost by the sweeper; sweeper runs within the job interval on the demo dataset (WF-022).
- All twelve WF acceptance criteria have a passing frozen-clock scenario test (WF-035).
- Calendar week data loads from one request (BE-021).
- Tests: QA-013, WF-035 (WF owns, QA provides clock QA-002).

## E. J6 Knowledge gap (12.6)

- Knowledge-gap capture and resolution loop (WF-025/026, WF-027 UI) **[GAP: criteria to be cited by number from WF plan]**.
- Imported or uploaded text is fenced as untrusted (AI-034); import review requires evidence verification (ONB-015/016).
- Pre-publish saved-scenario regression runs before publish and blocks on threshold (ONB-040, AI-033) with run completing within 3 minutes or reporting partial (AI-033).

## F. J7 Escalation (12.7)

- A safety keyword returns the safety script before any other action (WF-024).
- Urgent keyword in Milestone A produces a simulated transfer row, an urgent callback task due now and an owner notification (WF-024); transfer actions labelled not connected in A.
- Every transfer attempt ends in either a bridge event or an urgent task (AI-012).
- Decision deterministic for fixed inputs (WF-024).

## G. J8 Update business information (12.8)

- Versions list, detail, restore; human-readable diff FR/EN (ONB-008, ONB-010, ONB-034).
- Publish validates and runs the test gate; event and cache invalidation (ONB-009).
- Config compiled deterministically with hash (ONB-005); upgrade on read (ONB-011).

## H. J9 Manager reviews performance (12.9)

- Usage and analytics rollups match raw rows (SEC-019, BE-034, BE-030).
- Handled-call threshold 15 s (decision L10).
- Home aggregate and inbox list within budgets (BE-030 "p50 under 400 ms on seeded tenant"; QA budget p95 400 ms) -> QA-019.

## I. J10 Team invite (12.10)

- Audit rows exist for each mutation (BE-009, BE-026); each listed mutation has a test asserting its audit row (BE-026).
- Owner-only permissions denied to admin and staff (SEC-004).
- Invitation and manage-link capability links have lifecycle: manage keys expire 30 days after appointment end; expired link shows clear message and no data (SEC-011).
- Legacy team test passes against v1 (BE-009).

## J. J11 Technical failure (12.11)

- Killing Ollama during a conversation yields a degraded reply and a callback task within 15 s (AI-023).
- Model down shows the limited-assistant banner and creates a task (AI-019).
- Forced 3 s tool delay returns the speakable fallback within 2.6 s and creates exactly one callback task (VOX-005).
- Signature failures, webhook lag above 2 min and reconciliation gaps raise alerts (VOX-031; Milestone B).
- `python -m lunex.worker` heartbeat visible in /readyz; API alone with LUNEX_WORKER=inline processes jobs (BE-025).

## K. J12 Usage limit (12.12)

- Usage rows exist for each LLM call with latency and tokens; rollup matches raw rows (SEC-019).
- Limit behaviour at 80 and 100 percent **[GAP: the exact product behaviour is not fixed in any task; PRD to specify]**.

## L. J13 Data deletion (12.13)

- Erasure removes 100 percent of seeded rows linked to a contact and writes counts-only proof (SEC-014).
- Each retention data type has an enforced rule with a test; job logs counts only (SEC-013).
- Privacy request creates an Inbox item with a 30-day due date; public form rate limited (SEC-016).
- Workspace closure removes data through the cascade; step-up enforced (SEC-033).
- `contact.erased` emitted (decision L8, INT-025).

## M. J14 Manage booking (15.5)

- Manage keys expire 30 days after appointment end (SEC-011).
- Legacy public routes call the same services and keep passing tests (BE-020).
- Replaying the same tool request 3 times creates one interaction, one appointment and one task (VOX-005).

## N. Integrations and voice

- Webhook signature verifies with Standard Webhooks reference code; dead letter reached after schedule (INT-005).
- Subscribed ICS calendar shows a booked appointment (INT-016).
- Dashboard shows per-workspace failed counts (INT-026).
- With LUNEX_VOICE_MODE=local and no paid credentials a simulated call runs end to end through the same gateway as production (VOX-007).
- Within 10 s of a simulated call ending the Inbox shows a phone-channel, is_test interaction with transcript, summary, lead and appointment (VOX-006).
- Unsigned or wrongly signed voice requests return 401; local endpoints return 404 when mode is not local (VOX-005).
- Replaying the same event creates one interaction (VOX-006).

## O. Milestone gates

- Milestone A exit review against acceptance criteria (PRD-009); showcase script executable (PRD-008) -> QA-027.
- Pilot readiness: ASVS L1 checklist complete with evidence; ZAP baseline no High findings (SEC-042); live provider checklist (QA-030, PRD-012).
- Usability pass bar: tasks 1, 3, 4, 5 succeed for at least 5 of 6 participants without help; caller task success at least 85 percent; 100 percent of callers understand it is an AI (blueprint section 21) -> QA-028.

## P. Notes for the lead

Criteria written as "port the legacy test" (BE-008, BE-009, BE-010, BE-018) are not measurable on their own; QA suggests naming the specific legacy test functions in `tests/test_lunex.py` in those tasks.
