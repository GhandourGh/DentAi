# PRD notes (extracted from 02-PRODUCT-ARCHITECTURE.md)

Source: `plans/lunex/02-PRODUCT-ARCHITECTURE.md`. Tasks: `_work/tasks-PRD.json` (13 tasks, PRD-001 to PRD-013). The document defines exactly 13 tasks, below the brief guideline of 15 to 45; no tasks were invented to reach that count.

Extraction notes: the document gives no per-task complexity, only totals in section 11 (2 S data files, 1 M test, rest S/M). Per-task complexity in the JSON is inferred from that: PRD-005 (test) and reviews PRD-009 and PRD-012 are M, the rest S. `existing_files` and `new_files` follow the document's own references. The document names no paths for the catalogue, nav manifest, registry, vocabulary or test files, so `new_files` is empty.

## (a) Shared interfaces

**Entities (proposed by PRD, for BE)**
- `memberships`: account, workspace, role in {owner, admin, staff}. One active owner per workspace. Explicit owner row for every legacy `owners` row without a `team_roles` row.
- `operators`: separate table from users and memberships. Separate cookie name.
- Capability catalogue: 28 keys from section 5.4 mapped to roles (PRD-001). Served through `GET /api/v1/me`.
- Feature-status registry: each feature or provider has status connected, simulated or not connected (PRD-004).
- Vocabulary: FR and EN labels for roles, lead stages, appointment statuses and reasons (PRD-003).
- Workspace slug `:ws`: unique, URL-safe, derived from business name, always checked against membership.
- Caller link `:link`: the random revocable id from `intake_links`, not a vanity slug.

**Endpoints named in the document**
- `GET /api/v1/me` returns `{user, memberships[], current_workspace, role, capabilities[]}`, plus the feature-status registry (PRD-001, PRD-004).
- Path convention (section 13): `/api/v1/w/{ws}/...` tenant routes, `/api/v1/public/...`, `/api/v1/ops/...`, `/api/v1/auth/...`, `/api/v1/me`. Exact endpoints are not listed in the document.

**Routes (section 5.6)**
- Marketing `/`, `/en`, `/demo`, `/legal/*`. Account `/login`, `/signup`, `/forgot`, `/reset`, `/join`, `/verify` (B). Onboarding `/onboarding/:step`.
- App `/w/:ws` with `/inbox`, `/leads`, `/calendar`, `/contacts`, `/receptionist`, `/receptionist/test`, `/receptionist/history`, `/settings/*`.
- Caller `/b/:link`, `/m#key`, `/c/:link` (iframe). Operator `/ops/*`.

**Components and names**
- Sidebar, bottom tabs, status pill, Simulated and Not connected badges, showcase banner (UX and FE).
- Simulated inbound call: `channel='phone'`, `provider='simulator'`, visibly badged, runs the same post-call pipeline as a real call. Records marked simulated.

**Events**
- None defined by this document. Naming convention `entity.verb_past` is inherited from the brief.

## (b) Requests to other workstreams

- **BE**: `memberships` with explicit owner and migration (PRD-001, PRD-013); `GET /api/v1/me` (PRD-001, PRD-004); RBAC enforcement reading the catalogue (PRD-005); `operators` table (PRD-010); membership check on every `/w/:ws` request (PRD-013).
- **BE**: a task must link to at least one of lead, interaction or contact (section 9 risk). Not owned by PRD.
- **FE**: router, layouts, guards reading capabilities, redirects, 404 (PRD-002); i18n infrastructure (PRD-003); Home and Inbox pages for staff scoping (PRD-006); routed pages for showcase script (PRD-008).
- **UX**: sidebar, bottom tabs, status pill, Simulated and Not connected badges (section 7).
- **AI and VOX**: simulated inbound call adapter feeding the real ingestion pipeline (section 7).
- **WF**: industry template content. **ONB or QA**: showcase seed of 5 fictional workspaces with 30 days of data (section 5.8, PRD-008).
- **SEC**: framing rules for `/c/*`; session isolation between operator and tenant; operator 2FA (section 7).
- **QA**: matrix conformance test in CI, using PRD-005 as spec.
- **AUD**: remove the LegacyDentAi catch-all (section 6 item 7; PRD-002 also states it).
- **INT**: none named in this document.

## (c) Conflicts and contradictions

Blueprint vs repository (document section 5.10; the document resolves each in favour of the blueprint):
1. Session token: blueprint says the raw token is the primary key; repo stores `token_hash(raw)` in a column named `token`. Only a rename is needed.
2. Team management: blueprint lets admins invite and remove staff; repo is owner-only (`LunexTeam.jsx` L31 says so). Resolved to blueprint.
3. Lead CSV export: blueprint owner and admin; repo owner only. Resolved to blueprint.
4. Transcript and interaction delete: repo owner only; blueprint silent. Resolved to owner and admin.
5. Appointment status: repo `confirmed` and `cancelled`; blueprint `booked`, `done`, `no_show`, `cancelled`. Resolved to blueprint with migration.
6. Lead status: repo New, Qualified, Contacted, Booked, Converted, Lost; blueprint new, contacted, visit_planned, quote_sent, won, lost, plus qualified boolean. Resolved to blueprint with mapping (PRD-003).
7. Overview metric "Pending follow-ups" replaced by blueprint "Follow-ups due".
8. Workspace UI is English only; blueprint makes French the default. Resolved to FR default with complete EN.
9. Demo industries: repo has 6 sample businesses including Studio Meridian; blueprint has 5 industries plus other. Resolved to 5 templates plus Other (generic), with Studio Meridian as the Other demo.
10. Readiness check: `/readyz` requires Ollama today. Kept until Milestone B.
11. Caller pages: blueprint uses `book.lunex.ai/b/:slug` with a business slug; repo uses an unguessable revocable link id. Resolved to the link id.
12. Blueprint is internally inconsistent on the operator's phone-routing rights (section 5.10 item 9); resolved as the operator may change routing without a content grant, logged, owner notified.

Within the blueprint (section 5.10): onboarding step name "Questions" vs route `availability`; handled-call threshold 10 s vs 15 s (open decision, see d); Settings Privacy owner-only vs admin erase (both kept, on different surfaces).

BRIEF vs blueprint/document:
- BRIEF lists a **Tasks page** for FE. Blueprint rejects it twice and the document sides with the blueprint: a Home "My tasks" card plus task panels in Inbox detail, lead drawer and Contact page. Needs lead confirmation.
- BRIEF says ISO-8601 timestamps; blueprint stores UTC epoch seconds. Document proposes ISO-8601 in API JSON with epoch storage allowed; BE to confirm.
- BRIEF says API under `/api/v1/...`; blueprint uses `/w/:ws/...`; repo uses `/api/lunex/...`. Proposal in document section 5.10 (BRIEF item 3).
- BRIEF Milestone A wants real booking and staff workflows; blueprint P0 assumes phone. Resolved by a simulated inbound call in A (document section 13 item 1).

Document-internal tensions to watch:
- **Redirect and iframe alias**: section 5.6 says old redirects last "one milestone", but `/receptionist/:slug` must keep working until B, and PRD-011 is in B. The end of that window is not defined. Open decision.
- **Operator console on the same origin in A** (section 13 item 4) conflicts with blueprint section 16, which requires a separate origin with allow-list and TOTP. Accepted for A only, with the risk recorded in section 9.
- **Admin may delete interactions** (section 13 item 5) departs from the repo (owner only) and the blueprint (silent).

## (d) Open decisions for the user or lead

1. **Handled-call threshold**: 10 s (blueprint 03 §12.12) or 15 s (blueprint 04 §22). Document recommends 15 s. Needed before billing in B.
2. **Tasks page**: confirm no Tasks page (document recommendation, against BRIEF FE ownership list).
3. **Staff Inbox scope**: whether staff are limited to mine plus unassigned in A or only in B (document lists it as a B setting and also as deferred).
4. **Redirect window for `/receptionist/:slug`**: when may the iframe alias be removed after B (PRD-011).
5. **French labels** for owner and platform admin, and for the other stages, statuses and reasons. The document gives only admin (Responsable) and staff (Equipe).
6. **Timestamp storage and API format**: ISO-8601 in JSON, epoch storage (BE to confirm).
7. **Operator console on the same origin in A**: accepted by the document, but the lead should confirm before any real tenant data.
8. **Pricing unit and billing model**: not decided; blocks pricing page and billing in B.
9. **Ownership transfer**: operator-only in B per the document; confirm.
10. **Workspace switcher**: may slip from A to B (PRD-013); confirm the milestone.
