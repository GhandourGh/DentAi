# Lead overrides report

Source: `_work/lead-overrides.json` (145 dep_alias, 12 merge_into, 136 patch, 5 add, 5 drop_deps). Task count 395 -> 388 (-12 merged, +5 added).

## Merges (merge_into: OLD -> KEEP; deps redirected)
| Old | Kept | Why |
|---|---|---|
| PRD-005 | QA-005 | Permission matrix tests: QA implements; PRD-001 owns catalogue content. SEC-004 narrowed (patch) to route registry + lint only; QA-004 (cross-tenant) kept. |
| SEC-019 | BE-034 | Both owned usage_events/usage_daily; BE-034 is the single owner (LLM ledger, honest zero cost). |
| SEC-020 | BE-032 | Nightly snapshot + restore drill = scheduled snapshots. SEC-038 (offsite) builds on BE-032. |
| BE-039 | SEC-027 | Support-access grants table + enforcement/audit are one deliverable. |
| SEC-029 | VOX-026 | Recording consent/objection/storage controls = recording policy (SEC-029 depended on VOX-026 itself). |
| VOX-033 | SEC-030 | Provider-side deletion/minimisation duplicate. |
| ONB-040 | AI-033 | Pre-publish saved-scenario regression. |
| QA-010 | FE-012 | Same Vitest + Testing Library + MSW harness; FE owns. |
| BE-031 | SEC-013 | Retention engine; SEC-013 also takes retention_policies/deletion_requests DDL. Export stays SEC-015, usage DDL BE-034. |
| VOX-013 | BE-028 | One notification sender job (email + SMS via VOX-011 interface). |
| ONB-038 | WF-034 | Demo receptionist configs come from templates in the demo seed. |
| SEC-024 | INT-005 | Webhook signing belongs in the delivery worker; also removed a SEC-024 <-> INT-005 cycle and a B->A milestone violation. |

## Narrowed by patch (scope text appended to details)
- L6: VOX-004 title drops voice_tool_invocations; VOX-005 uses AI-004 `tool_invocations` and AI tool names (L5).
- VOX-011 now extends BE-028 (adds dep): SMS interface, Mailpit, mock SMS only.
- ONB-002 = repository only; DDL is BE-029 (dep added).
- QA-023 = CI gates only (OpenAPI snapshot file is BE-036). SEC-008 = metadata/idle timeout/change-password (list/revoke is BE-008). SEC-011 = lifecycle policy tests (links built in BE-020/BE-009). FE-034 = sign-off of QA-018/QA-019. SEC-037 layers on QA-020.
- Considered but kept separate (complementary): BE-023 vs INT-003 (L8), BE-026 vs SEC-009 (table vs event catalogue), UX-016/020/021/022 vs FE pages (presentational vs wiring), AUD-015 vs BE-002/003, SEC-022 vs INT-017, ONB/WF settings pages (no overlap found).

## Added (FE owns previously unowned Settings pages; all 19 keys, phase 2, Milestone A)
FE-101 Canaux, FE-102 Notifications settings, FE-103 notification bell + list, FE-104 Confidentialite, FE-105 Journal (audit). Telephone/Facturation (B) left to ONB-036/VOX; no Billing task exists (gap for Milestone B, not planned).

## Complexity patches (were "")
- AUD (24): S13 / M10 / L1 (L = AUD-018 booking move; M = 006,007,008,009,013,015,016,017,019,020).
- ONB (39 after merges): S9 (003,010,011,018,025,033,037,039,041) / L8 (005,007,009,013,015,023,024,026) / M22. (Doc totals S9/M24/L8 for 41; two M tasks were merged away.)
- VOX (36 after merges): L6 (005,006,007,018,019,023), S9 (002,012,014,016,017,034,035,036,038), M21.

## Gaps (no task delivers the symbolic dependency; closest mapped)
- `BE:knowledge_gaps tables` -> BE-001; WF-025 now owns its migration (note appended).
- `AI:rt-1 contract agreed` (ONB-005) and `AI:extraction schema` (WF-014) -> AI-001 (contract agreed by convention; mapping to AI-015/AI-021 would create cycles). WF-014 defines the Extraction contract, AI-021 implements.
- `AI:chat runtime owner agrees on writer interface` (BE-015) -> AI-001 (AI-017 is phase 3 > BE-015 phase 1).
- `UX:decision on marketing fonts` (AUD-011) -> UX-029; this is a user decision, not a task.
- `BE:memberships ... GET /me` (PRD-001) -> BE-006; PRD-002 guard dependency -> BE-007 (FE-004/FE-001 would cycle).
- `FE:pages migrated` (BE-035) -> FE-030; `ONB:phone UI` (VOX-022) -> ONB-035 (ONB-036 depends on VOX-024, cycle otherwise).
- `PRD:all Milestone A/B tasks` -> AUD-024 and QA-030, plus explicit deps added: PRD-009 += QA-015, ONB-039, WF-035, INT-027; PRD-012 += QA-029, SEC-042, VOX-038, BE-037.
- Cycles fixed by re-aliasing: PRD-001/BE-007, PRD-002/FE-001/FE-004, BE-035/FE-033, ONB-036/VOX-022.

## Ordering fixes (all PHASE-ORDER / MILESTONE-ORDER lines cleared)
- Dependency dropped (drop_deps): FE-002 -> BE-036 (client typed later), FE-009 -> UX-018, FE-033 -> PRD-011 (PRD-011 follows FE-033), QA-008 -> SEC-023/VOX-005/VOX-006 (inbound-provider suites go to QA-030, B), QA-020 -> SEC-037 (cycle).
- Dependent moved later: FE-007 ->2 (SSE client after BE-024), FE-032 ->3 (after AI-019), QA-012 ->3, QA-008 ->6 (after INT-005/008), SEC-017 ->4 (wired to publish ONB-009), AI-013 ->4 (after ONB-017), AI-030 ->4, QA-013/014/022/021 ->4 (E2E and eval CI after ONB UI/AI-033), WF-025/026/027 ->4, WF-033/034 ->4 (need WF-009).
- Dependency moved earlier: SEC-021 ->5 (secrets before hosted model AI-027/SEC-022), UX-030 ->6 (before QA-018).
- Milestone: SEC-024 merge into A task INT-005 removes the B->A dependency; QA-008 B-dependency dropped.

## Final script output
```
tasks 388
problems 0
unresolved deps 0
cycles []
{'AI': 35, 'AUD': 24, 'BE': 37, 'FE': 39, 'INT': 30, 'ONB': 39, 'PRD': 12, 'QA': 29, 'SEC': 38, 'UX': 30, 'VOX': 36, 'WF': 39}
milestone Counter({'A': 317, 'B': 71})
priority Counter({'P0': 240, 'P1': 116, 'P2': 26, 'P3': 6})
phase Counter({1: 91, 2: 90, 6: 55, 4: 48, 3: 44, 5: 27, 7: 24, 0: 9})
milestone<= A: 506.5 dev-days; critical 44.5d: AUD-001 > AUD-002 > AUD-003 > AUD-004 > AUD-015 > BE-001 > BE-005 > BE-006 > PRD-001 > BE-007 > PRD-002 > FE-001 > UX-005 > FE-006 > PRD-003 > BE-017 > BE-019 > BE-020 > AI-005 > AI-006 > AI-008 > AI-029 > AI-033 > QA-014 > QA-015 > PRD-009 > QA-027
milestone<= B: 612.5 dev-days; critical 44.5d: AUD-001 > AUD-002 > AUD-003 > AUD-004 > AUD-015 > BE-001 > BE-005 > BE-006 > PRD-001 > BE-007 > PRD-002 > FE-001 > UX-005 > FE-006 > PRD-003 > BE-017 > BE-019 > BE-020 > AI-005 > AI-006 > AI-008 > AI-029 > AI-033 > QA-014 > QA-015 > PRD-009 > QA-027
```
