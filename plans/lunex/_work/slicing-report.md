# Slicing report: Milestone A split into A1 and A2

Source: `_work/lead-overrides.json` (patch, add, drop_deps), merged with `merge_tasks.py`. The merge is clean: 0 problems, 0 unresolved deps, no cycles, no PHASE-ORDER or MILESTONE-ORDER lines. Every A1 task depends only on A1 tasks.

## Counts and dev-days (S 0.5, M 1.5, L 3)

| Milestone | Tasks | Dev-days | Priorities |
|---|---|---|---|
| A1 | 167 | 179.0 | 124 P0, 43 P1 |
| A2 | 166 | 235.5 | 150 P1, 15 P2, 1 P3 |
| B | 72 | 109.0 | unchanged, plus the new billing task |
| Total | 405 | 523.5 | |

A1 sits at the top of the 150-180 band, with 1 day of headroom. A1 plus A2 is 414.5 days. The old Milestone A was 506.5 days.

A1 per workstream (days): AI 32.5, BE 32.0, FE 30.0, UX 18.5, WF 18.5, ONB 20.0, QA 11.0, AUD 6.0, SEC 5.0, PRD 3.0, VOX 2.5.

A1 critical path (29.5 days): AUD-001 > 002 > 003 > 004 > AUD-015 > BE-001 > BE-005 > BE-006 > PRD-001 > BE-007 > PRD-002 > FE-001 > UX-005 > FE-006 > PRD-003 > BE-017 > BE-019 > BE-020 > AI-005 > AI-006 > AI-008 > AI-029.

## How A1 was cut

- Pass 1 picked about 178 loop-critical tasks. They came to 308 days at the planned complexities.
- Pass 2 re-estimated about 100 tasks to the narrower A1 slice, moving L to M and M to S. Each patched task carries `[A1 SLICE]` and `[Deferred]` text in `details`, an extra line in `acceptance_criteria`, and an "(A1 slice)" title suffix.
- Pass 3 dropped dependencies on tasks that moved to A2 (`drop_deps`). The A2 tasks still exist.
- All other Milestone A tasks moved to A2. Their P0 priority was lowered to P1.
- FE-101 to FE-105, the Settings pages and notification bell added earlier, are all A2.

Main A2 moves, in the categories the criteria list:
- **Legacy and structure:** AUD-007 to AUD-013, AUD-016 and AUD-017 (legacy removal, hygiene, route moves), AUD-018 (booking-engine move), AUD-019 (chat move), AUD-020 to AUD-024.
- **Import and onboarding:** all website and document import (ONB-012 to ONB-017), the onboarding wizard (ONB-018 to ONB-022), go-live (ONB-035), pause (ONB-037), the template apply flow (ONB-004) and ONB-003.
- **Integrations and voice:** all INT, VOX-003 to VOX-006 (the tool gateway and call-event pipeline), VOX-009 to VOX-017, SEC-018.
- **Knowledge:** the knowledge-gap loop (WF-025 to WF-027), AI-013 (lookup_knowledge).
- **Workflow:** WF-005 to WF-007 (the other three templates), WF-017 (pool assignment), WF-019, WF-021 and WF-022 (follow-ups and SLA), WF-028 to WF-032.
- **Notifications and realtime:** BE-009 and BE-010 (team and recovery), BE-024 (SSE), BE-026 to BE-028, BE-035 and BE-036, FE-007, FE-102 and FE-103.
- **Privacy and sessions:** SEC-008 to SEC-016, SEC-017.
- **Frontend polish:** FE-011, FE-028, FE-030, FE-033 and FE-034, UX-023 and UX-024, UX-026, UX-027 and UX-030.
- **QA:** the nightly pipeline, E2E journeys and responsive, accessibility and performance suites (QA-007 to QA-009, QA-013 to QA-019, QA-021, QA-022, QA-024 to QA-028), AI-026, AI-032 and AI-033.

Dependency decisions:
- `VOX-007` runs a simulated call as a text session on the AI-017 runtime and no longer needs VOX-005 or VOX-006. Records are badged simulated.
- `AI-012` creates a flagged conversation plus an assigned task. It does not need BE-027 notifications.
- `ONB-009` publishes without the diff engine, so it no longer needs ONB-008.
- `FE-013` is login only. `FE-017` polls instead of using SSE.
- `BE-006` and `QA-020` no longer wait for AUD-020.
- `PRD-009` is now the A1 exit review. Its dependencies are replaced with PRD-001 to PRD-004, PRD-006, QA-004, QA-005, WF-035 and AI-031.

## A2 follow-up tasks added (all 19 keys)

The first 15 are A2 and carry the deferred parts of narrowed A1 tasks:
- **AI:** AI-201 (LLM breaker and tool schema export), AI-202 (guard allowlist and eval extensions), AI-203 (lead recovery and extraction flags).
- **FE:** FE-201 (inbox bulk, realtime and Home charts), FE-202 (calendar day view and drag), FE-203 (recovery pages and contact erase and export).
- **BE:** BE-201 (scheduler, search), BE-202 (public `/b` request booking), BE-203 (signup, sessions, contact hooks).
- **WF:** WF-201 (failed transfer, pools, follow-up tests), WF-202 (three more templates).
- **ONB:** ONB-201 (diff, compare and restore, knowledge sources), ONB-202 (test console scenarios).
- **UX and VOX:** UX-201 (component extras), VOX-201 (browser speech).

Two more tasks:
- **QA-201 (A2):** a browser E2E of the loop on the LLM stub.
- **BE-204 (B, phase 6, P1, L):** billing, owner-only, with a fake provider behind a feature flag.

## Loop capability to A1 tasks

| # | Loop item | A1 tasks |
|---|---|---|
| 1 | Sign in, Home, Inbox | BE-006 to BE-008, PRD-001, PRD-002, FE-001 to FE-006, FE-013 (login), FE-015, FE-016, FE-017, FE-018, FE-019, BE-016, BE-030 |
| 2 | Chat with the AI: facts, availability, book, reschedule, cancel, lead, callback, handover | AI-001 to AI-012, AI-014 to AI-019, BE-019 to BE-021, BE-017, WF-014, WF-015, WF-018, WF-020, WF-024, FE-032 (widget), SEC-010 |
| 3 | Simulated customer call | VOX-002, VOX-007, VOX-008, AI-017, AI-022 |
| 4 | Extraction and summary into records | AI-021, AI-022, BE-025, BE-023, BE-014, WF-014, WF-012, WF-013 |
| 5 | Staff work the records | FE-020 to FE-027, BE-011, BE-012, BE-018, BE-021, BE-022, WF-016, WF-023, FE-019 |
| 6 | Owner edits receptionist: draft, test, publish, version list | ONB-001, 002, 005, 006, 007, 009, 010, 023, 024, 026 to 032, 034, WF-001, WF-009 |
| 7 | Roles, server-enforced permissions, isolation and matrix suites | BE-007, SEC-003, SEC-004, PRD-001, PRD-006, QA-003, QA-004, QA-005 |
| 8 | Manage-booking link and "non connecté / simulé" labels | BE-020, FE-031, PRD-004, FE-014, UX-013 |
| 9 | Baseline safety | AUD-001 to AUD-006, AUD-014, AUD-015, SEC-001, SEC-002, SEC-005 to SEC-007, QA-001, QA-002, QA-020, QA-023, AI-028 to AI-031, QA-006, BE-032, PRD-009, WF-035 |

Seeded businesses: WF-002 (moving, full), WF-003 (garage, light), WF-004 (home services, light), WF-008, WF-033 and WF-034.

## What does not fit, or was weakened

- **No browser E2E in A1.** The CI tests run offline on pytest and Vitest only. Browser journeys (QA-011 to QA-015) are A2, and QA-201 holds the loop journey. An E2E would add about 6 to 8 days.
- **Eval run is manual.** The real-model eval is run by hand, and the nightly run is in A2. There is no model bake-off record (AI-026).
- **Unverified in A1:** sign-up, password recovery and invitations (staff and admin accounts come from the seed), notification delivery, and reminders beyond one job.
- **Handover is in-app only.** `transfer_to_human` produces a flag and a task; there is no email or push.
- **Version list only.** There is no diff, compare or restore UI.
- **Contacts:** no erase or export in A1. SEC-014 and SEC-016 are A2, so a privacy-erasure demo is not possible in A1.
- **Legacy removal.** The legacy DentAi product is archived by tag only (AUD-005). Removing it (AUD-007, AUD-008) is A2 and still depends on the open user decision.
- **Estimate risk.** About 100 tasks were narrowed by re-estimation, not by re-planning. If slices slip, A1 goes over 180 days. The first candidates to drop are the calendar day and list views, WF-035 (scenario suite), UX-021 and FE-032.
