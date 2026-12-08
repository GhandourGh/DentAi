# 13 · Dependency graph

Generated from the consolidated task data (`_work/merged-tasks.json`), then annotated by the lead. Dependencies are validated: 0 unresolved, 0 cycles, no task depends on a later phase or a later slice (A1 → A2 → B).

## 1. Phase order

The brief's phase order holds, with two changes the dependency analysis forced:

1. **Phase 0 and the start of Phase 1 are one sequential block.** The audit tasks (commit baseline, test baseline, split suites, own settings module) gate the `lunex/` package, which gates migrations, which gate everything else.
2. **Phases 2–4 overlap rather than run in sequence.** The AI tool layer (Phase 3) needs the booking engine and records from Phase 2, but not the Phase 2 pages; the receptionist editor (Phase 4) needs config versions from Phase 1. So pages, AI and configuration run as parallel streams once Phase 1 lands. Voice (Phase 5) and platform operations (Phase 6) stay mostly in Milestone B.

```mermaid
flowchart LR
  P0["Phase 0<br/>audit, baseline, decisions"] --> P1["Phase 1<br/>package split, migrations,<br/>workspaces, RBAC, tokens, shell"]
  P1 --> P2["Phase 2<br/>records, booking engine,<br/>Home · Inbox · Leads · Contacts · Calendar"]
  P1 --> P4["Phase 4<br/>receptionist config,<br/>draft/publish, templates"]
  P2 --> P3["Phase 3<br/>AI runtime, 9 tools,<br/>extraction, summaries"]
  P4 --> P3
  P3 --> P7A["Phase 7 (A1)<br/>A1 loop journey test,<br/>demo script, gate"]
  P2 --> P7A
  P7A -.A2.-> P5["Phase 5<br/>voice & comms"]
  P7A -.A2/B.-> P6["Phase 6<br/>platform ops, billing"]
  P5 --> P7B["Phase 7 (B)<br/>pilot readiness"]
  P6 --> P7B
```

## 2. Critical path

Computed as the longest dependency chain, weighting S = 0.5, M = 1.5, L = 3 days and assuming unlimited parallel hands. It is the floor on calendar time, not the effort.

**A1: 31.0 days, 23 tasks.** `AUD-001 → AUD-002 → AUD-003 → AUD-004 → AUD-015 → BE-001 → BE-005 → BE-006 → PRD-001 → BE-007 → PRD-002 → FE-001 → UX-005 → FE-006 → PRD-003 → BE-017 → BE-019 → BE-020 → AI-005 → AI-006 → AI-008 → AI-029 → QA-202`

```mermaid
flowchart LR
  AUD_001["AUD-001<br/>Commit the uncommitted Lunex baseline "] --> AUD_002["AUD-002<br/>Baseline check script and recorded bas"]
  AUD_002["AUD-002<br/>Baseline check script and recorded bas"] --> AUD_003["AUD-003<br/>Separate Lunex and legacy test suites "]
  AUD_003["AUD-003<br/>Separate Lunex and legacy test suites "] --> AUD_004["AUD-004<br/>Give Lunex its own settings module (dr"]
  AUD_004["AUD-004<br/>Give Lunex its own settings module (dr"] --> AUD_015["AUD-015<br/>Create lunex package with core (settin"]
  AUD_015["AUD-015<br/>Create lunex package with core (settin"] --> BE_001["BE-001<br/>Migration framework, baseline stamp, s"]
  BE_001["BE-001<br/>Migration framework, baseline stamp, s"] --> BE_005["BE-005<br/>Test harness: v10 fixture DB, factorie"]
  BE_005["BE-005<br/>Test harness: v10 fixture DB, factorie"] --> BE_006["BE-006<br/>Migration 0011: workspaces, users, mem"]
  BE_006["BE-006<br/>Migration 0011: workspaces, users, mem"] --> PRD_001["PRD-001<br/>Capability catalogue and role-to-capab"]
  PRD_001["PRD-001<br/>Capability catalogue and role-to-capab"] --> BE_007["BE-007<br/>RBAC: capability catalogue, Ctx depend"]
  BE_007["BE-007<br/>RBAC: capability catalogue, Ctx depend"] --> PRD_002["PRD-002<br/>Route and navigation manifest per surf"]
  PRD_002["PRD-002<br/>Route and navigation manifest per surf"] --> FE_001["FE-001<br/>Router, layouts, legacy redirects, 404"]
  FE_001["FE-001<br/>Router, layouts, legacy redirects, 404"] --> UX_005["UX-005<br/>Locale-aware format helpers (A1 slice)"]
  UX_005["UX-005<br/>Locale-aware format helpers (A1 slice)"] --> FE_006["FE-006<br/>i18n infrastructure FR/EN with lazy ca"]
  FE_006["FE-006<br/>i18n infrastructure FR/EN with lazy ca"] --> PRD_003["PRD-003<br/>Product vocabulary FR and EN: roles, s"]
  PRD_003["PRD-003<br/>Product vocabulary FR and EN: roles, s"] --> BE_017["BE-017<br/>Migration 0014: leads and appointments"]
  BE_017["BE-017<br/>Migration 0014: leads and appointments"] --> BE_019["BE-019<br/>Booking engine v2: capacity groups, bu"]
  BE_019["BE-019<br/>Booking engine v2: capacity groups, bu"] --> BE_020["BE-020<br/>Availability, public booking v1 and ma"]
  BE_020["BE-020<br/>Availability, public booking v1 and ma"] --> AI_005["AI-005<br/>check_availability tool and slot token"]
  AI_005["AI-005<br/>check_availability tool and slot token"] --> AI_006["AI-006<br/>book_appointment tool"]
  AI_006["AI-006<br/>book_appointment tool"] --> AI_008["AI-008<br/>reschedule_appointment tool"]
  AI_008["AI-008<br/>reschedule_appointment tool"] --> AI_029["AI-029<br/>Eval pack 1: booking, change and cance"]
  AI_029["AI-029<br/>Eval pack 1: booking, change and cance"] --> QA_202["QA-202<br/>API-level journey test of the A1 showc"]
```

**Whole plan (A1 + A2 + B): 37.5 days.** `AUD-001 → AUD-002 → AUD-003 → AUD-004 → AUD-015 → BE-001 → BE-005 → BE-006 → PRD-001 → BE-007 → PRD-002 → FE-001 → UX-005 → FE-006 → PRD-003 → BE-017 → BE-019 → BE-020 → AI-005 → AI-006 → AI-008 → AI-029 → AI-033 → QA-014 → QA-015 → QA-027`

What the A1 critical path says: the first two weeks are pure foundation (baseline, package, migrations, workspaces, capabilities) and nothing user-visible can merge before it. After that, the booking engine (BE-017 → BE-019 → BE-020) is the gate for the AI tools (AI-005 → AI-006 → AI-008) and the A1 evals (AI-029). Any slip there moves the A1 date one for one.

## 3. Cross-workstream dependencies

Arrow labels are the number of task-level dependency edges from one workstream to another.

```mermaid
flowchart LR
  AI -->|1| BE
  AI -->|1| FE
  AI -->|3| ONB
  AI -->|1| PRD
  AI -->|13| QA
  AI -->|1| SEC
  AI -->|4| VOX
  AI -->|2| WF
  AUD -->|1| AI
  AUD -->|2| BE
  AUD -->|2| FE
  AUD -->|2| QA
  AUD -->|1| SEC
  AUD -->|1| VOX
  BE -->|12| AI
  BE -->|26| FE
  BE -->|10| INT
  BE -->|9| ONB
  BE -->|6| PRD
  BE -->|24| QA
  BE -->|11| SEC
  BE -->|7| VOX
  BE -->|15| WF
  FE -->|1| AI
  FE -->|2| BE
  FE -->|1| INT
  FE -->|4| ONB
  FE -->|4| PRD
  FE -->|8| QA
  FE -->|1| SEC
  FE -->|1| UX
  FE -->|1| WF
  INT -->|2| QA
  ONB -->|6| AI
  ONB -->|1| BE
  ONB -->|5| QA
  ONB -->|1| SEC
  ONB -->|2| VOX
  ONB -->|2| WF
  PRD -->|2| BE
  PRD -->|4| FE
  PRD -->|4| QA
  PRD -->|1| SEC
  QA -->|1| FE
  QA -->|1| ONB
  QA -->|4| PRD
  QA -->|1| SEC
  QA -->|1| WF
  SEC -->|1| AI
  SEC -->|6| FE
  SEC -->|5| INT
  SEC -->|1| ONB
  SEC -->|1| PRD
  SEC -->|9| QA
  SEC -->|1| VOX
  UX -->|1| AUD
  UX -->|28| FE
  UX -->|3| ONB
  UX -->|4| QA
  UX -->|1| VOX
  UX -->|2| WF
  VOX -->|4| AI
  VOX -->|1| FE
  VOX -->|2| ONB
  VOX -->|1| PRD
  VOX -->|7| QA
  VOX -->|4| SEC
  VOX -->|3| WF
  WF -->|6| AI
  WF -->|2| FE
  WF -->|2| PRD
  WF -->|5| QA
  WF -->|2| VOX
```

## 4. Effort by workstream and slice

Tasks / dev-days (S 0.5 · M 1.5 · L 3).

| Workstream | A1 core showcase | A2 complete showcase | B commercial pilot | Total |
|---|---|---|---|---|
| AI | 25 / 32.5 | 11 / 15.0 | 2 / 3.0 | 38 / 50.5 |
| AUD | 8 / 6.0 | 16 / 18.5 | 0 / 0.0 | 24 / 24.5 |
| BE | 23 / 32.0 | 14 / 21.0 | 4 / 9.0 | 41 / 62.0 |
| FE | 28 / 30.0 | 14 / 19.5 | 0 / 0.0 | 42 / 49.5 |
| INT | 0 / 0.0 | 16 / 24.0 | 14 / 26.5 | 30 / 50.5 |
| ONB | 17 / 20.0 | 21 / 28.5 | 3 / 2.5 | 41 / 51.0 |
| PRD | 6 / 3.0 | 4 / 2.0 | 2 / 2.0 | 12 / 7.0 |
| QA | 10 / 14.0 | 19 / 41.5 | 2 / 3.0 | 31 / 58.5 |
| SEC | 8 / 5.0 | 10 / 11.0 | 20 / 26.0 | 38 / 42.0 |
| UX | 21 / 18.5 | 10 / 13.5 | 0 / 0.0 | 31 / 32.0 |
| VOX | 3 / 2.5 | 13 / 17.5 | 21 / 32.0 | 37 / 52.0 |
| WF | 20 / 18.5 | 17 / 22.0 | 4 / 5.0 | 41 / 45.5 |
| **Total** | **169 / 182.0** | **165 / 234.0** | **72 / 109.0** | **406 / 525.0** |

## 5. A1 schedule by earliest start (unlimited parallelism)

Each A1 task is placed in the week in which all its dependencies could be done at the earliest. This shows **what can run in parallel**. It does not account for a limited number of developers; with at most three coding agents (14 §4), expect each row to take two to three times longer.

| Week | Tasks that can start |
|---|---|
| Week 1 (day 0–5) | **AI** AI-001, AI-002, AI-003, AI-014, AI-016; **AUD** AUD-001, AUD-002, AUD-003, AUD-004, AUD-006, AUD-005, AUD-014, AUD-015; **BE** BE-001, BE-003; **ONB** ONB-001, ONB-005, ONB-007; **SEC** SEC-001, SEC-005, SEC-002; **UX** UX-001, UX-002, UX-006, UX-007, UX-010, UX-014, UX-016, UX-004, UX-008, UX-012, UX-013, UX-015, UX-028, UX-017, UX-020, UX-025; **VOX** VOX-002; **WF** WF-001, WF-002, WF-003, WF-004, WF-011, WF-008, WF-013, WF-024 |
| Week 2 (day 5–10) | **AI** AI-015; **BE** BE-002, BE-004, BE-005, BE-006, BE-011, BE-023, BE-025, BE-032; **FE** FE-002, FE-003, FE-009, FE-012; **PRD** PRD-001; **QA** QA-001, QA-002; **SEC** SEC-003, SEC-006, SEC-010; **UX** UX-011, UX-018; **WF** WF-010 |
| Week 3 (day 10–15) | **AI** AI-004, AI-017; **BE** BE-007, BE-008, BE-014, BE-029, BE-016, BE-022, BE-012; **FE** FE-001, FE-004, FE-006, FE-010, FE-008, FE-023; **ONB** ONB-002; **PRD** PRD-002, PRD-004; **QA** QA-003, QA-004, QA-005, QA-020, QA-023; **SEC** SEC-004, SEC-007; **UX** UX-005, UX-021, UX-019; **WF** WF-016, WF-015 |
| Week 4 (day 15–20) | **AI** AI-011, AI-012, AI-018, AI-021, AI-028, AI-031; **BE** BE-017, BE-018, BE-019; **FE** FE-005, FE-013, FE-016, FE-017, FE-018, FE-019, FE-020, FE-021, FE-022, FE-014, FE-024, FE-029; **ONB** ONB-006, ONB-009, ONB-023, ONB-024, ONB-026, ONB-027, ONB-028, ONB-029, ONB-030, ONB-032, ONB-034, ONB-010; **PRD** PRD-003, PRD-006; **QA** QA-012; **VOX** VOX-007, VOX-008; **WF** WF-012, WF-014, WF-009, WF-033, WF-034 |
| Week 5 (day 20–25) | **AI** AI-005, AI-006, AI-007, AI-010, AI-019, AI-022, AI-009, AI-020, AI-030; **BE** BE-020, BE-021, BE-030; **FE** FE-015, FE-025, FE-026, FE-031, FE-032; **ONB** ONB-031; **PRD** PRD-009; **QA** QA-006; **WF** WF-018, WF-020, WF-023, WF-035 |
| Week 6 (day 25–30) | **AI** AI-029, AI-008; **FE** FE-027; **QA** QA-202 |

## 6. Sequential versus parallel

**Must be sequential (one lane, one writer):** AUD-001 → AUD-002 → AUD-003 → AUD-004 → AUD-015 (baseline and package); BE-001 → BE-005 → BE-006 → BE-007 (migrations, workspaces, RBAC); BE-017 → BE-019 → BE-020 (booking engine); every change in `api/lunex.py` until the legacy routes are retired.

**Safe to parallelise from day 1** (no shared files, no dependencies on the backend): design tokens and primitives (UX-001…), template schema and content (WF-001…), receptionist config schema (ONB-001), AI package skeleton and tool contracts (AI-001…).

**Safe to parallelise once BE-007 is merged:** pages on MSW mocks (FE), test-world fixture and matrix suites (QA-003/004/005), records migrations (BE-011, BE-014) and receptionist versions (ONB-002), SEC hardening of auth.

Lane rules that keep parallel agents off the same files are in [14](14-AGENT-ASSIGNMENTS.md).
