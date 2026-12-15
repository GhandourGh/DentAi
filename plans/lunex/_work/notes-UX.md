# Notes UX (Agent 2)

Main doc: `03-UX-UI-PLAN.md`. Design system `15-DESIGN-SYSTEM.md` was not modified. Tasks: `_work/tasks-UX.json` (30 tasks, IDs UX-001..UX-030; UX-004, UX-029, UX-030 match references inside 15).

## (a) Shared interfaces proposed or depended on

**Component library location:** `web/src/ui/{primitives,composites,charts,a11y,theme,gallery}`, `web/src/ui/index.js` re-exports, `web/src/styles/tokens.css`. Legacy `components/ui.jsx` retired by FE after migration.

**Props contracts FE/ONB must satisfy (data in, no fetching inside UX components):**
- `NavItem` list: `{key, label, icon, href, count?, countTone?: 'neutral'|'action', visible}`. FE computes `visible` from `GET /me` capabilities; UX components contain no role names.
- `OutcomeChip`: `outcome` key from the fixed set `prospect | booked | to_call | transfer_failed | unanswered | info_given | spam | test | simulated` (maps WF outcome groups; WF/BE confirm names). `StageBadge`: `stage` key `new | contacted | visit_planned | quote_sent | won | lost` plus `label` supplied from the industry template.
- `InboxRow`: `{id, contactName|maskedPhone, summary, outcomes[], channel, durationSec?, assignee?, unread, needsAction, simulated, at}`.
- `StatTile`: `{label, definition, value, delta?:{value, direction:'up'|'down', good:boolean|null, vsLabel}, href}`.
- `StackedBarChart`: `{series:[{key,label,token}], data:[{date, values{}}], onBarClick(date)}` max 3 series.
- `KanbanBoard`: `onDropToColumn(cardId, columnKey) -> Promise<boolean>`; resolves false to snap back.
- `WeekGrid`: `{days, hours:{open,close}, closedRanges, events[], onMove(id,start)->Promise<boolean>, tz}`.
- `Drawer`: `open, onRequestClose, dirty`; URL sync (`?item=`, `?lead=`, `?appt=`, `?panel=tasks`) is FE's.
- `ConnectionBadge`: `state: connected | not_connected | simulated | error | pending`.
- `StickySaveBar`: exposes `dirty` and a router blocker contract (FE wires).
- `PublicShell`: `{businessName, logoUrl?, accent?, locale, onLocaleChange}`.

**Events consumed (UI only):** `interaction.created|updated` (Inbox insertion pattern), `receptionist.published` (status pill version label), `task.completed`.

**Theme:** `localStorage['lunex.theme']` = `light|dark|system`; `html[data-theme]`.

**New runtime dependencies proposed (decision D-UX-3):** Radix UI primitives (or Base UI, pick one), `@tanstack/react-table`, `@tanstack/react-virtual`, `sonner`, `@dnd-kit/core` + `sortable`, optional `libphonenumber-js` (licence to be checked by AUD), `cmdk` later. Dev: `eslint-plugin-jsx-a11y`, `axe-core`/`@axe-core/playwright` (QA).

## (b) Requests to other workstreams

- **FE:** (1) build the shell using UX-016 components; capabilities-driven nav from `GET /me`; (2) URL-synced drawers incl. `?panel=tasks` on Home; (3) own the Tasks-panel page wiring (§6.6) and leave a one-line route to promote it to `/w/:ws/tasks`; (4) i18n provider exposing locale + workspace tz for UX-005; (5) staff default Inbox view `Assignés à moi`; (6) FR strings for every empty/error state in the plan; (7) 404 page for forbidden settings sub-pages.
- **ONB:** use the shared **import review** composite for both onboarding step 2 and Receptionist Knowledge (same component, evidence quote per item); autosave header text `Modifications non publiées : n`; voice button absent in A (NotConnectedPanel line); publish dialog uses `DiffList` 560 px; Knowledge budget meter wording from 09 §5.6.
- **BE/WF:** home endpoint returning blocks independently with per-block error; handled-interaction definition and 15 s threshold; `qualification_status` badge; stale-lead suggestion flag on leads; task list endpoint with assignee/status/due filters; appointment enum `booked|done|no_show|cancelled`; counts for `UsageMeter` (B).
- **AI:** chat runtime streams must expose a "typing" signal usable as static text; tool-result payloads for the booking card in the widget; AI disclosure string available to the widget header.
- **VOX:** audio URL + word/turn timestamps for `TranscriptView` seek; flag `has_recording`; decision on local Web Speech preview label.
- **INT:** deliver §6.10 content, payload preview and delivery log API; control stays absent from nav until one integration works.
- **SEC/BE:** ops console API for tenants list/detail/suspend/audit (A); support-access grant model for the `SupportAccessBanner` (B); `noindex` + referrer policy on `/m` and `/b`.
- **QA:** point axe and visual snapshots at `/__ui`; add reduced-motion and +30 % text tests; run UX-030 scripts in CI.
- **AUD:** check licences of `libphonenumber-js`, Radix/Base UI, sonner, dnd-kit; remove unreferenced `lunex-script.ttf`/`lunex-vibes.ttf` or confirm to keep (UX-029 assumes removal).
- **PRD:** confirm Tasks decision (below) and the 15 s threshold.

## (c) Conflicts and contradictions found

1. **Tasks page:** BRIEF says FE owns pages "Home, Inbox, Leads, Contacts, Calendar, Tasks"; blueprint 02 §8.0 and PRD 02 §5.7 say no Tasks page. UX follows the PRD with a promotable `TasksList`/Tasks panel.
2. **Knowledge page:** requested as a page by the task prompt; blueprint/PRD/ONB say a Receptionist section. UX: section with deep link.
3. **Chart series colour:** blueprint 02 §8.1 says amber for "Transféré ou à rappeler"; 15 §8.5 uses ink (CVD adjacency of ember and amber). 15 wins. Needs PRD acknowledgement.
4. **Home KPI naming:** blueprint says "Appels traités"; phone is simulated in A. UX uses channel-neutral names in A.
5. **Token naming:** blueprint 02 §11.9 `--color-bg/--color-text`; 15 uses `canvas/ink`. 15 wins.
6. **Settings → Phone vs Canaux:** blueprint has Phone page in P0; PRD §5.6 has Channels in A, Phone in B. UX follows PRD.
7. **Receptionist save model:** blueprint 02 §8.7 says sticky "Enregistrer" on every settings form; ONB autosaves drafts with publish. UX: sticky bar in Settings, autosave in Receptionist.
8. **Handled-call threshold** 10 s (03 §12.12) vs 15 s (04 §22): UX copy uses 15 s pending PRD.
9. **Lucide naming:** 15 §6.10 flags renamed icons; UX-004 is the verification point.
10. **Inbox wireframe** in blueprint shows "Appel entrant"; for A the header must say "Conversation simulée" when simulated. Recorded in §9.2.

## (d) Open decisions needing the user

- **D-UX-1** Tasks: Home-hosted panel (recommended) or a real `/tasks` page with nav item.
- **D-UX-2** Is `Conversations traitées` acceptable as the A-milestone KPI name (vs "Appels traités" with simulated calls)?
- **D-UX-3** Primitive base: Radix via shadcn-style owned source (recommended) or Base UI; approve the dependency list above.
- **D-UX-4** Light theme as default for new users (current plan: follow system, light if no preference) vs dark to mirror the marketing site.
- **D-UX-5** Keep or delete the two unreferenced script fonts (`lunex-script.ttf`, `lunex-vibes.ttf`).
- **D-UX-6** Mobile editing of the Receptionist: supported-but-basic (plan) or explicitly desktop-first with a "continue on a computer" note.
- **D-UX-7** Whether the Ops console needs a mobile pause/resume path in A (plan assumes yes for emergency pause).

## (e) Contrast verification

The 15 §2.2 measurements were taken from the previous UX pass; UX-030 re-computes them in CI (WCAG 2.x relative luminance, 4.5:1 text, 3:1 non-text) and fails on regression. I did not re-run them in this pass.
