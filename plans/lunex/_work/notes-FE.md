# Notes FE (Agent 3)

Main doc: `04-FRONTEND-PLAN.md`. Tasks: `_work/tasks-FE.json` (34 tasks, FE-001..FE-034).

## (a) Shared interfaces proposed or depended on

- **Capabilities:** FE reads `GET /me` -> `memberships[].capabilities[]` (PRD-001 keys). No role names in FE code.
- **Route and nav manifest (PRD-002):** objects `{path, capability, surface, nav:{labelKey, icon, group, mobileSlot}, lazy}`; FE generates router and `NavItem[]` from it.
- **Hooks FE exports for others:** `useSession()`, `useWorkspace()`, `useCan(cap)`, `useT()`, `useFeature(key)`, `useUrlState()`, `useAppForm(schema)`, `useDirtyBlocker()`, `useLiveStatus()`, `wsApi(slug)`, `useApiMutation`, `QueryBoundary`, `BlockBoundary`, `RouteDrawer`. ONB/INT/SEC pages must use these, not raw fetch.
- **Query key factory** `qk.ws(slug).<domain>...`; every key starts with workspace slug.
- **SSE mapping** (plan 5.7): domain event type -> query keys. Event `entity` should carry `{type,id}` and, where cheap, `contact_id` so timelines can be targeted.
- **URL params owned by FE:** Inbox `?view=todo|mine|all|spam&channel=&q=&item=`, Leads `?view=table|board&stage=&owner=&service=&q=&lead=`, Calendar `?view=week|day|list&date=&assignee=&appt=`, Home `?period=7d|30d&panel=tasks`, Contacts `?q=&has=`.
- **Locales:** `web/src/locales/{fr,en}/<feature>.json`, lazy per route; vocab catalog from PRD-003.
- **Test fixtures:** `web/src/test/fixtures` factories matching the API objects (QA may reuse).

## (b) Requests to other workstreams

- **BE/SEC (CSRF, L4):** specify the CSRF mechanism. FE assumes a non-httpOnly cookie `lunex_csrf` echoed in header `X-CSRF-Token` on unsafe methods. Please confirm names and who sets it (login response and `/me`).
- **BE:** (1) `/me` and `/w/{ws}` must expose `workspace.is_demo`, receptionist `paused/published_version`, setup status, and an `inbox_needs_action_count` (or a cheap `GET /inbox/count`); (2) `/home` returns blocks independently with a per-block `error` field; (3) SSE event `entity` includes `contact_id` where relevant, and a `reset` event type when `since` is older than retained events; (4) `422` shape `details.fields[{path,code,message}]`; (5) `GET /availability` and `POST /appointments` errors return `details.suggestions[]` and `details.overridable`; (6) lead list flag `stale_suggestion` and `qualification_status`; (7) staff scope field in `/me` (`inbox_scope`) so default Inbox view is server-driven; (8) public API paths for bookings/links/chat/requests with the key in a header, not the URL (FE-031/032 list provisional paths).
- **WF:** confirm endpoints `POST /leads/{id}/stage` and `POST /appointments/{id}/status` request bodies (won value, lost reason, cancel-appointments flag, notify flag).
- **PRD:** deliver PRD-002 manifest early (FE-001), PRD-004 registry endpoint shape, PRD-003 vocabulary JSON.
- **UX:** (1) correct the appointment enum in `03-UX-UI-PLAN.md` 6.5 to L2 (`requested/confirmed/cancelled/completed/no_show`); (2) build Home charts without recharts or make it a lazy chunk (115 kB gz); (3) confirm the dependency list D-UX-3 is installed by UX tasks, not FE; (4) provide a `RouteDrawer` friendly `Drawer` API (`onRequestClose`, `dirty`); (5) icons only through UX-004 map.
- **AUD:** AUD-007 deletes legacy frontend after FE-001 lands; AUD-010 coordinates removing `framer-motion` and `recharts` with FE-011; AUD-022 ESLint before FE-012.
- **QA:** Playwright and axe harness reuse FE fixtures; E2E for Inbox, Leads drag, Calendar reschedule, SSE freshness, forbidden routes; bundle budget check wired in CI.
- **ONB/INT/SEC:** mount pages into `routes.manifest.ts` and `SettingsLayout`; use `useAppForm`, `wsApi`, `QueryBoundary`.
- **Lead (ownership gaps):** no workstream owns Settings sub-pages **Canaux, Notifications, Confidentialité, Journal, Téléphone/Facturation (B)**, nor the in-app notification bell/list. WF-032 covers only "Suivi et attribution". FE took shell, Profil, Entreprise, Équipe (FE-029/030) and the public pages (FE-031/032). Suggest: SEC owns Confidentialité, Journal, Recording; BE/FE-follow-up for Canaux and Notifications (propose adding FE-035/036 if the lead agrees).

## (c) Conflicts found

1. Brief lists Tasks as an FE page; L3 removes it. Followed L3 (TasksList plus panel).
2. UX 03 §6.5 uses `booked/done`; L2 uses `confirmed/completed`. FE follows L2.
3. UX 15 §6 says JSX with JSDoc only; FE proposes `.ts` for infrastructure (hybrid). Compatible, but UX should be aware.
4. Current server cookie is SameSite=Strict and CSRF is only an Origin check (audit 1.6); L4 requires Lax plus token; FE-002 depends on SEC-002.
5. `vite.config.js` rewrites `/api` by stripping the prefix; `/api/v1` paths require no stripping. Needs AUD-006 coordination.
6. Audit says `lunex_server` mounts the router at `/api/lunex`; draft-16 uses `/api/v1`. Legacy adapters (BE-035) must exist until FE-033.
7. Capability-gated vs role-gated copy in UX (e.g. "admin sees staff only") must be expressed as capabilities (`team.manage_staff` vs `team.manage_admins`).

## (d) Open decisions needing the user

- **D-FE-1** Approve new frontend dependencies: `react-router`, `@tanstack/react-query`, `react-hook-form`, `zod`, `@hookform/resolvers`, `openapi-typescript`, `typescript`, `vitest`, `@testing-library/*`, `msw`, `jsdom` (plus UX D-UX-3 list). Minimum acceptable set if the user wants fewer: react-router and TanStack Query.
- **D-FE-2** TypeScript: hybrid (recommended, ~1 day, `.ts` infra) vs staying JS/JSDoc vs full TS (4-8 days).
- **D-FE-3** Keep `framer-motion` for the marketing page, or drop it (saves ~45 kB gz in the shared chunk).
- **D-FE-4** Bundle budgets (plan 5.10) as hard CI failures from Milestone A, or warnings until Milestone B.
