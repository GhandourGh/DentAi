# 04 · Frontend plan (FE)

Author: Agent 3, Frontend Architect. Task IDs `FE-001` to `FE-034` (machine-readable in `_work/tasks-FE.json`, interfaces and requests in `_work/notes-FE.md`).
Evidence tags: **[REPO]** seen in this repository, **[REC]** recommendation, **[DEP]** depends on another workstream's plan.
Binding inputs: lead decisions L1–L10 (`_work/LEAD-DECISIONS.md`). In particular **L3: there is no Tasks page and no Tasks nav item**; tasks are one `TasksList` component (Home, Inbox rail, lead drawer, contact page) plus a Tasks panel at `?panel=tasks`. **L2: appointment statuses are `requested | confirmed | cancelled | completed | no_show`** (labels may say "Réservé" or "Terminé"). **L4: SameSite=Lax plus a CSRF token** on unsafe methods.

---

## 1. Current implementation assessment [REPO, from audit §1.4 and a short re-read of `web/`]

- `web/src/App.jsx` (28 lines) is a `pathname` `if` chain with `lazy()` pages. **Any unknown path falls through to `LegacyDentAi`.** No router library, no layouts, no guards, no 404.
- The signed-in product is one 433-line component, `LunexWorkspace.jsx`: auth forms, nine tab buttons, inline forms, styled by the dark marketing CSS (`landing.css`). English only, no design system.
- The only API client is `lunexRequest` exported from `LunexChat.jsx`: `fetch('/api/lunex' + path)`, `credentials: 'same-origin'`, errors read `data.detail`. No cache, no retry, no CSRF, no idempotency key, no typed contract, no pagination, no real-time. Every component fetches in `useEffect` with local state.
- i18n: Landing keeps FR/EN copy inline (a toggle in the component). `lib/i18n.js` is the **legacy dental** string table (`newChat`, `staffSummary`…) and must not be reused. Nothing is French-first in the workspace.
- Dependencies: `react 19`, `react-dom`, `framer-motion`, `lucide-react`, `recharts`; dev: Vite 8, Tailwind 4, `@vitejs/plugin-react`. No router, no data layer, no form lib, no test runner, no lint, no types. [REPO `web/package.json`]
- Build baseline (audit §1.3): entry chunk 224 kB (70.5 kB gz) because `main.jsx` wraps the app in framer-motion `MotionConfig`, although no Lunex component uses it. recharts (405 kB, 115 kB gz) is only used by the legacy inspector.
- `vite.config.js` proxies `/api` to `DENTAI_API` (port 8000) **stripping the `/api` prefix**, and sets a CSP `frame-ancestors 'none'` except for `/receptionist/<32 chars>` (the embeddable widget). The new API lives under `/api/v1` and the widget moves to `/c/:link`; both need updating (FE-001).
- No frontend tests, no lint, no CI (audit §1.2). `AUD-022` adds ESLint; `QA` owns E2E.

## 2. Relevant repository files

| File | Why it matters |
|---|---|
| `web/src/App.jsx`, `web/src/main.jsx` | Replaced by router and providers (FE-001, FE-011) |
| `web/src/components/LunexWorkspace.jsx` | Source of current behaviour for dashboard, leads, appointments, conversations, team, privacy. Logic mined, UI replaced (FE-033) |
| `web/src/components/LunexChat.jsx` | Streaming NDJSON chat reader and `lunexRequest`; stream reader is reused by the Test console (ONB-023) and widget (FE-032) |
| `web/src/components/LunexIntake.jsx`, `LunexBooking.jsx`, `LunexReceptionist.jsx`, `LunexCalendarDownload.jsx` | Public caller surfaces; become `/b`, `/m`, `/c` (FE-031, FE-032) |
| `web/src/components/LunexTeam.jsx`, `LunexRetention.jsx`, `LunexAnalytics.jsx`, `LunexJoinTeam.jsx`, `LunexPasswordRecovery.jsx` | Existing logic for settings and auth pages (FE-013, FE-030, FE-033) |
| `web/src/components/Landing.jsx`, `landing.css`, `HeroEqualizer.jsx` | Marketing; kept, moved to `marketing/` |
| `web/src/index.css`, `web/vite.config.js`, `web/package.json` | Tokens (UX-001/002), proxy and chunking (FE-011), dependencies |
| `plans/lunex/_work/draft-16-API-CONTRACTS.md` | Endpoint truth for every page task below |

## 3. Existing functionality to preserve

1. Session login with cookie, logout, password recovery, team invite acceptance (behaviour, not UI).
2. Streaming chat protocol (NDJSON, abort, dictation) used for demo, public widget and test console.
3. Public request form with self-booking, confirmation with manage link, `.ics` download; manage-booking page with the key in the URL fragment.
4. Landing page FR/EN with honest "planned" labels (kept as a separate bundle).
5. Staff appointment create/reschedule/cancel, lead status edit, conversation transcripts with delete, retention setting, team admin, activity numbers: re-expressed as the new pages. No behaviour is dropped before its replacement passes a parity checklist (FE-033).

## 4. Missing functionality

Router and nested layouts · capability-driven navigation · data layer with cache and optimistic updates · typed API client with CSRF, idempotency, `If-Match`, pagination and the new error envelope · SSE client · forms and validation · error boundaries and page states · real FR/EN catalogs for the workspace · URL-addressable drawers · code splitting with enforced budgets · frontend test harness · the Phase 2 pages (Home, Inbox, Leads, Contacts, Calendar, TasksList) · settings shell · public pages rewired to `/api/v1/public`.

---

## 5. Proposed architecture

### 5.1 Decisions at a glance

| Topic | Decision [REC] | Cost / size (gzip, approximate) |
|---|---|---|
| Router | **React Router v7 in "data router" mode** (`createBrowserRouter`, `lazy` route modules, `errorElement`, nested layouts, loaders only for guards) | ~14 kB |
| Data layer | **TanStack Query v5** (+ devtools in dev only). Server state only; URL holds view state; no Redux/Zustand | ~13 kB |
| API client | Own ~250-line `fetch` wrapper in `web/src/api/client.ts` (not axios, not a generated client) plus types generated from OpenAPI | ~2 kB |
| Types | **Hybrid**: `.ts` for `api/`, `app/`, `lib/` infrastructure and generated `schema.d.ts`; `.jsx` with JSDoc `@param {import(...)}` for components (matches UX 15 §6). Full migration deferred (see 5.5) | 0 runtime |
| Forms | **React Hook Form + zod** (zod only for form schemas, not for response validation) | ~9 kB + ~13 kB (zod v4 mini ~5) |
| Real-time | Native `EventSource` to `GET /w/{ws}/events`, **invalidation only** (stream carries no data) | ~1.5 kB |
| i18n | Own minimal provider + lazy JSON catalogs per feature, `Intl` for plural/format, parity check script. Not `react-i18next` | ~1.5 kB |
| Toasts / dnd / table / virtual | From UX D-UX-3: `sonner`, `@dnd-kit`, `@tanstack/react-table`, `@tanstack/react-virtual`. FE only wires them | UX-owned |
| Animation | **Remove framer-motion** from the entry (CSS-only motion per UX-002); delete the dependency if Landing does not need it (check in FE-011, coordinate AUD-010) | −~45 kB |
| Charts | Ask UX-023 to build `StackedBarChart`/`HBarList` as small SVG components; if recharts stays it must be a separate async chunk loaded after first paint | recharts alone is 115 kB gz |
| Tests | Vitest + Testing Library + MSW for unit/integration (FE-012); Playwright E2E and axe are QA's | dev only |

### 5.2 Router and nested layouts

```mermaid
flowchart TD
  Root["RootLayout: providers (Query, I18n, Theme, Toasts), root ErrorBoundary"] --> Mkt["/ Landing (marketing chunk)"]
  Root --> Auth["AuthLayout: /login /signup /forgot /reset /join"]
  Root --> Onb["OnboardingLayout: /onboarding/:step (ONB)"]
  Root --> WsGuard["RequireSession then WorkspaceLoader: /w/:ws"]
  WsGuard --> Shell["WorkspaceLayout: Sidebar / MobileTabBar / banners / SSE provider / DrawerHost"]
  Shell --> Home["index: Home (?panel=tasks)"]
  Shell --> Inbox["inbox (?view&item)"]
  Shell --> Leads["leads (?view&lead)"]
  Shell --> Cal["calendar (?view&date&appt)"]
  Shell --> Contacts["contacts, contacts/:id"]
  Shell --> Rec["receptionist/* (ONB)"]
  Shell --> Set["settings/* : SettingsLayout (FE-029); sub-pages by FE/ONB/INT/SEC"]
  Shell --> NF["* : NotFound"]
  Root --> Pub["PublicLayout: /b/:link /m /c/:link (UX PublicShell)"]
  Root --> Ops["OpsLayout: /ops/* (SEC/UX; lazy chunk, own origin in prod)"]
  Root --> Gal["/__ui (dev only)"]
```

Rules:
- Every route module is a lazy `import()` returning `{ Component, ErrorBoundary }`; no page is in the entry chunk.
- The route table is **generated from the navigation manifest** (`PRD-002`): one object per route with `path`, `capability`, `nav` (icon, label key, group, mobile slot), `surface`. The sidebar, mobile bar, route guards and 404 for forbidden settings sub-pages all read it. Role names never appear in FE code, only capability keys from `GET /me` [DEP BE-007, PRD-001].
- **Legacy redirects** (kept until PRD-011): `/workspace` → `/w/<last>`, `/join-team` → `/join`, `/forgot-password` → `/forgot`, `/reset-password` → `/reset`, `/manage-booking` → `/m` (fragment preserved), `/request/:slug` → `/b/:slug`, `/receptionist/:slug` → `/c/:slug`. **Unknown paths render NotFound, never the legacy app.**
- Drawer and panel state is URL state (`?item=`, `?lead=`, `?appt=`, `?panel=tasks`) through one `useUrlState` hook (FE-010). Opening replaces nothing in history for list filters and pushes one entry for a drawer; Esc/back closes. Deep links work cold (the drawer loads its entity by id, 404 shows the page-specific message from UX §6).
- **Promotion path for Tasks** (L3): the Tasks panel is a route-less component mounted on Home. If the user later wants a page, add one manifest entry mounting the same component; no redesign.

### 5.3 Data layer (TanStack Query)

- One `QueryClient` with `staleTime` 30 s, `gcTime` 5 min, `retry` 2 on network/5xx only (never on 4xx), `refetchOnWindowFocus: true` (cheap with `If-None-Match`/small payloads) and `networkMode: 'online'`.
- **Query key factory** `qk` in `api/keys.ts`: `qk.ws(slug).inbox.list(filters)`, `.inbox.item(id)`, `.leads.list(filters)`, `.leads.board(filters)`, `.leads.item(id)`, `.contacts.list/item/timeline`, `.appointments.range(from,to,assignee)`, `.tasks.list(filter)`, `.home(period)`, `.me`. A key always begins with the workspace slug so switching workspace cannot show stale cross-tenant data; the cache is cleared on workspace switch and on logout.
- **Domain modules** (`api/inbox.ts`, `leads.ts`, `contacts.ts`, `appointments.ts`, `tasks.ts`, `home.ts`) export `useXxxQuery` / `useXxxMutation` hooks only. Components never call `fetch` or build URLs.
- **Pagination:** `useInfiniteQuery` with the opaque `next_cursor`; the Inbox and contact timeline use `@tanstack/react-virtual` above ~100 rows [DEP UX D-UX-3].
- **Mutations:** a `useApiMutation` helper adds `Idempotency-Key` (UUID created once per user intent, reused on retry), `If-Match: <version>` from the cached entity, and standard handling: `409 version_conflict` → refetch and toast "Cet élément a changé. Rechargé." ; `409 duplicate` → returned to the caller (lead create offers "ouvrir l'existant" from `details.lead_id`); `409 slot_taken` → surfaces suggested slots; `422` → field errors (5.6).
- **Optimistic updates** only where UX specifies instant feedback and rollback is cheap: mark done (Inbox), complete task, Kanban stage move, calendar drag/keyboard move. Each stores a snapshot in `onMutate`, rolls back in `onError`, and always `invalidateQueries` in `onSettled`. Undo toasts (5 s) call the inverse mutation (`needs_action`, `reopen`, previous stage, previous start).
- **Counts are never derived client-side from partial lists.** The Inbox badge and Home KPIs come from their endpoints (UX §5.1 rule 2: every number reconciles with its list) and are refreshed by SSE invalidation.
- Persistence: none in A (no offline mode). `sessionStorage` keeps only list filters per page (restored when no query string).

### 5.4 Auth, guards and capability-based navigation

```mermaid
sequenceDiagram
  participant B as Browser
  participant G as RequireSession
  participant API as /api/v1
  B->>G: open /w/acme/inbox
  G->>API: GET /me (cookie)
  alt 401
    API-->>G: 401
    G-->>B: redirect /login?next=/w/acme/inbox
  else ok
    API-->>G: user + memberships[{workspace, role, capabilities}]
    G->>G: slug in memberships? else NotFound (404, not 403)
    G->>API: GET /w/acme (workspace, status, timezone, receptionist state)
    G-->>B: render WorkspaceLayout, open SSE
  end
```

- `SessionProvider` holds `/me` (React Query, `staleTime` 60 s) and exposes `useSession()`, `useWorkspace()`, `useCan(capability)`, `useCanAny([...])`. Capabilities come from the **selected membership**, never from a role name.
- Guards: `RequireSession` (redirect to `/login?next=`), `RequireCapability cap="…"` (renders the UX "Vous n'avez pas accès à cette page." state for settings sub-pages, NotFound elsewhere, never reveals what exists), `RequireWorkspaceStatus` (workspace `onboarding` → redirect to `/onboarding/<step>`; `suspended` → a full-page notice with only logout and help).
- **Client guards are convenience; the server is the authority.** Every mutation handles 403 by invalidating `/me` (capabilities may have changed) and showing a toast.
- Navigation: `NavItem[]` for UX's `Sidebar`/`MobileTabBar` is produced by `useNavItems()` from the manifest filtered by `useCan`. Badge counts: Inbox count from `GET /inbox?view=todo` header/summary field (BE to expose `count_needs_action` on `/w/{ws}/home` or `/inbox/count`; see notes). Staff default Inbox view = `mine`.
- Workspace switcher renders only when `memberships.length > 1` (PRD-013). Switching navigates to `/w/<other>/` and clears the query cache.
- Session expiry mid-use: any 401 from a workspace call triggers one `/me` re-check; if still 401, a modal "Session expirée, reconnectez-vous" keeps unsaved form state in memory and returns to the same URL after login.

### 5.5 Typed API client and TypeScript recommendation

Client contract (`api/client.ts`):

| Concern | Behaviour |
|---|---|
| Base | `/api/v1`; workspace calls via `wsApi(slug).get('/inbox', {query})` → `/api/v1/w/{slug}/inbox` |
| Credentials | `credentials: 'include'` (same-origin cookie `lunex_session`) |
| CSRF (L4) | On POST/PUT/PATCH/DELETE send `X-CSRF-Token` read from a non-httpOnly double-submit cookie. **Assumption; request to SEC/BE in notes** (name and delivery of the token) |
| Language | `Accept-Language` from the active i18n locale so API errors arrive in FR/EN |
| Errors | Parse `{error:{code,message,details,request_id}}` into `ApiError` (`status`, `code`, `message`, `details`, `requestId`); network failures become `ApiError{code:'network'}`; non-JSON 5xx becomes `code:'server'` |
| Idempotency | `Idempotency-Key` header option on creating POSTs; replayed responses (`Idempotent-Replay`) are treated as success |
| Concurrency | `ifMatch(version)` option sets `If-Match` |
| Cancellation | `AbortSignal` from React Query is passed through |
| Streaming | `postStream()` returns the response body for the NDJSON chat (moved from `lunexRequest`) |
| Timeouts | 15 s default, 60 s for export/CSV; no auto-retry on non-idempotent methods |
| Observability | `X-Request-Id` captured on error and shown in the error toast details ("Référence : …") for support |

**Types.** `openapi-typescript` generates `api/schema.d.ts` from `GET /api/v1/openapi.json` (BE-036 contract snapshot). A CI step regenerates and fails on drift. Domain modules type their hooks with the generated types.

**TypeScript recommendation [REC]: hybrid now, full TS later.**

| Option | One-off cost | Ongoing | Verdict |
|---|---|---|---|
| A. Stay JS + JSDoc everywhere | 0 | Contract drift found only at runtime; weak refactors across ~170 files | Reject for `api/` and `app/` |
| **B. Hybrid: `.ts` for `api/`, `app/`, `lib/`, hooks; `.jsx` + JSDoc `@ts-check` for components** | ~1 day (tsconfig, generation script, `tsc --noEmit` in CI; Vite compiles `.ts` natively, no Babel change) | +~5 % per task for typing hooks | **Recommended** |
| C. Full TypeScript (all `.tsx`) | ~4–6 days to convert ~45 existing files plus ~2 days for UX primitives; +10–15 % per component task | Best long-run safety | Defer to after Milestone A sign-off; B makes the move mechanical (rename + fix) |

Component props contracts that UX documents in `_work/notes-UX.md` are authored as JSDoc typedefs in the same file; moving to C later means renaming files.

### 5.6 Forms and validation

- `useAppForm(schema, options)` wraps React Hook Form with a zod resolver, `mode: 'onBlur'` (errors shown on blur and on submit, not per keystroke), `reValidateMode: 'onChange'`, focus-first-error, an error summary region when ≥2 errors (UX §6.9), and **server-error mapping**: `422` `details.fields[{path,code,message}]` → `setError`, other codes → form-level `InlineAlert`.
- Field components are UX's (`Field`, `Input`, `Select`…); FE supplies `<FormField name>` binding RHF to UX `Field` props (`error`, `describedBy`, `required`, `aria-invalid`).
- zod schemas are small and live beside the feature (`features/leads/schemas.ts`). **Server stays the authority**; client zod only gives fast feedback (required, lengths, E.164-ish phone via UX PhoneInput, email, future date).
- **Unsaved changes**: `useDirtyBlocker(isDirty)` uses the router blocker for navigation and `beforeunload`; UX `StickySaveBar` and `Drawer dirty` consume it (ConfirmDialog "Quitter sans enregistrer ?").
- Autosave forms (Receptionist, ONB) use their own `useAutosaveDraft`; not FE's.
- Dates and times are entered in workspace timezone and sent as UTC RFC 3339 via the format helpers (UX-005); never `new Date(string)` on user input outside those helpers.

### 5.7 SSE client (`api/sse.ts`, `SseProvider`)

```mermaid
flowchart LR
  ES["EventSource /api/v1/w/{ws}/events?since=lastSeq"] -->|"change {seq,type,entity}"| Q["event queue (250 ms batch)"]
  Q --> M["invalidation map type -> query keys"]
  M --> RQ["queryClient.invalidateQueries"]
  ES -->|"error x3"| Poll["fallback: poll /home + active lists every 30 s; banner 'Mises a jour en pause'"]
  ES -->|"open after gap"| Full["gap or 'reset' -> invalidate whole workspace"]
```

- One `EventSource` per tab, created in `WorkspaceLayout`, closed on unmount, logout and workspace switch. `Last-Event-ID` is automatic on browser reconnect; the provider also stores the last `seq` in memory and passes `?since=` on manual reopen (tab wake). BE allows ≤5 connections per user; a `BroadcastChannel` + Web Locks leader election (P2, FE-007 stretch) lets several tabs share one stream.
- **Mapping table** (data stays on REST; the stream only says what changed):

| Event type (INT-001 names) | Invalidates |
|---|---|
| `interaction.*`, `inbox.*` | `inbox.*`, `home`, contact timeline if `entity.contact_id` known (else all timelines), inbox badge |
| `lead.*` | `leads.*`, `home`, lead drawer if open and id matches |
| `appointment.*` | `appointments.*`, `home`, contact timeline, lead drawer |
| `task.*`, `note.*` | `tasks.*`, `home`, drawers that embed tasks/notes |
| `contact.*` | `contacts.*`, search; `contact.erased` also closes an open contact page with the 404 state |
| `receptionist.published`, `receptionist.paused/resumed`, `workspace.updated` | `workspace`, `home`, status pill |
| `notification.*` (if BE-027 emits in-app) | notification count |
| unknown type | invalidate `home` only (forward compatible) |

- Updates for what the user is looking at are **announced politely** ("1 nouvelle conversation") using the UX live region (UX-028); the Inbox shows a `1 nouveau` pill when scrolled instead of reflowing rows. Invalidations are batched at 250 ms and de-duplicated by key so a burst of 20 events triggers one refetch per key.
- Reconnect backoff 1 s → 30 s with jitter; pause when the tab is hidden for >5 min (close, reopen with `since` on visible); heartbeat comments (20 s) are ignored; 3 consecutive failures switch to polling and show a quiet banner. Status exposed as `useLiveStatus()`: `live | reconnecting | polling`.

### 5.8 Error boundaries and page states

Three levels: **root** (render crash → full-page "Une erreur est survenue" with reload and reference id; reports to Sentry once SEC-039 wires `captureException`), **route** (`errorElement`: loader failure, lazy chunk failure → retry button that reloads the chunk once, then full reload; offline detection), **block** (`<BlockBoundary>` around each Home block, drawer content, calendar grid, kanban: one block fails, the rest stays). A shared `QueryBoundary` renders UX `Skeleton`, `ErrorState` (with `Réessayer` calling `refetch`) and the first-use vs filtered empty variants, so every list implements the five states (UX §5.1 rule 6) through one pattern. Forbidden → UX forbidden state; 404 entity → page-specific copy passed as a prop. Mutation errors are toasts with the API `message` (already localised) and `request_id`.

### 5.9 i18n FR/EN

- Default locale **fr** (API default too). Resolution order: `user.locale` from `/me` → `localStorage['lunex.locale']` → `navigator.language` → `fr`. Switching in the user menu updates the provider immediately, `<html lang>`, and persists with `PATCH /me {locale}` when signed in. Public pages use `?lang=` and the link language; marketing keeps its own toggle until PRD-007 merges it.
- Catalogs: `web/src/locales/{fr,en}/{common,nav,home,inbox,leads,contacts,calendar,tasks,settings,errors,vocab}.json`, **lazy loaded per route** with the route chunk. `t('inbox.empty.todo')`, `{count}` interpolation, plurals via `Intl.PluralRules` (`one`/`other` keys), no HTML in strings; rich text via named slots (`<b>`) in a tiny `Trans` helper.
- Domain vocabulary (roles, stages, outcomes, statuses, reasons) comes from **PRD-003** as one `vocab` catalog, and industry-template relabelling (e.g. `visit_planned` → "Visite du lieu") comes from the workspace config at runtime, falling back to the catalog.
- Dates, numbers, currency, relative time, phone formats: only through UX-005 helpers (`Intl`, workspace timezone). Apostrophes and non-breaking spaces before `: ; ? !` in FR are handled by the catalog text, not by code.
- **CI script** `npm run i18n:check`: every key exists in both locales, no unused keys, no key missing in the source, placeholders identical. A pseudo-locale (`xx`, +30 % length with accents) is enabled with `?lang=xx` in dev for UX's text-expansion test.
- Content written by callers or the AI (transcripts, summaries) is never translated by FE.
- The legacy `lib/i18n.js` is deleted with the legacy UI (AUD-007).

### 5.10 Code splitting and bundle budgets

Measured today (audit §1.3): entry 70.5 kB gz, workspace 7.8 kB gz, recharts chunk 115.5 kB gz (legacy). Budgets below are **gzip, JavaScript, enforced** by `scripts/check-bundle.mjs` (reads `dist/assets`, fails CI above budget +5 %), plus a Lighthouse-style target on a mid phone: first load of Home on 4G ≤ 3 s TTI (QA measures).

| Chunk | Budget (gz) | Content |
|---|---:|---|
| Entry (shell) | ≤ 130 kB | react, react-dom, router, query, i18n core, `ui` core (Button, Field, Dialog base, Toast, Sidebar), tokens CSS |
| `vendor-ui-overlay` (Radix pieces, sonner) | ≤ 35 kB | shared by every authenticated route; loaded with the workspace layout |
| Home | ≤ 35 kB (+ chart ≤ 25 kB loaded after first paint) | |
| Inbox + detail | ≤ 45 kB (+ virtualised list) | |
| Leads (table + Kanban) | ≤ 55 kB (dnd-kit and table are in this chunk only) | |
| Contacts + contact page | ≤ 30 kB | |
| Calendar | ≤ 40 kB | |
| Settings shell + each sub-page | ≤ 20 kB each | |
| Public (`/b`, `/m`, `/c`) | ≤ 45 kB total, **no router-heavy shell, no Radix beyond Dialog** | widget must stay light (host pages load it) |
| Marketing (Landing) | ≤ 45 kB + CSS | unchanged |
| Ops | ≤ 60 kB | lazy, separate origin in prod |
| CSS (all) | ≤ 45 kB gz total, route CSS split | |

Rules: no route imports another route's chunk; `ui` is imported through named barrels so tree-shaking works (`sideEffects: false`); icons come from UX-004's icon map (a fixed set, not the lucide barrel); no `moment`/`lodash` (use `Intl`); chunk grouping via the Vite 8 (Rolldown) chunk-grouping option for `vendor-react`, `vendor-query`, `vendor-ui-overlay` (verify the option name at implementation); route chunks are **prefetched on link hover/focus and on idle** for the next likely page (Inbox from Home); `dist` analysis (`rollup-plugin-visualizer` or Vite's report) is a CI artifact. Budgets are revisited after the first full build; a failing budget is fixed or the budget is raised in a PR that says why.

---

## 6. Page plans (FE-owned)

All page specifications (layout, components, copy, states, a11y) are in `03-UX-UI-PLAN.md` §6; this section fixes data wiring, URL state and component composition only.

### 6.1 Home (`/w/:ws`) — FE-015
- Query: `GET /w/{ws}/home?period=` once; each block (`needs_action`, `kpis`, `chart`, `upcoming`, `tasks`, `reasons`, `setup`) is rendered by its own `BlockBoundary`, so a block-level `error` field from the API shows `ErrorState` only in that block [DEP BE-030 returning blocks independently].
- Pre-live (`setup.status !== 'live'`): only `ChecklistCard` (data from ONB-035). Banner area: `DemoBanner` (workspace `is_demo`), receptionist issue/paused banner, INT failure banner when present.
- `NeedsActionRow` inline actions call the same mutations as Inbox (`useMarkDone`, `useAssignToMe`, `useCompleteTask`), collapse 150 ms, announce the new count.
- KPI tiles are links to `inbox?view=all&period=…`, `leads?created=…`, `calendar?view=list&…` (same query params the target page reads, so numbers reconcile).
- `Mes tâches` mounts `TasksList` (FE-016). Period `Select` is URL state `?period=7d|30d`.
- Staff scoping is server-side (PRD-006); FE only hides the usage card (capability `billing.manage` absent) and the `Moi | Tous` toggle (needs `task.edit` plus owner/admin scope capability from `/me`).

### 6.2 Inbox and conversation detail (`/w/:ws/inbox`) — FE-017/018/019
- URL: `?view=todo|mine|all|spam&channel=&q=&item=<id>`; default view `todo`, staff `mine` (from capabilities/scope field).
- List: `useInfiniteQuery(GET /inbox)`, `InboxRow` roving tabindex (UX-028), selection checkboxes for bulk (`POST /interactions/bulk`, single transaction), search debounced 300 ms (min 2 chars), `1 nouveau` pill from SSE when `scrollTop > 0`.
- Detail: `GET /interactions/{id}` then `GET /interactions/{id}/segments?after_seq=` paged for long transcripts; layout ≥1280 two panes, 1024–1279 `Drawer`, <768 full-screen `Sheet` with a sticky action bar (`tel:` Rappeler + Traité). Right rail: contact, lead, appointment, `TasksList` (filtered by `interaction_id`), notes composer (`POST /notes`).
- Actions: `PATCH /interactions/{id}` with `If-Match` (state, assignee, snooze, spam, summary edit), optimistic mark-done with Undo toast and auto-advance to the next item, delete (owner/admin by `interaction.delete`, ConfirmDialog states permanence). Simulated interactions show `Simulé` and "Appel simulé — pas d'enregistrement"; test-console interactions never appear (API excludes them).
- Audio player only when `recording.available`; transcripts use `TranscriptView` with the keyboard "Aller à 0:47" control.

### 6.3 Leads (`/w/:ws/leads`) — FE-020/021/022
- URL: `?view=table|board&stage=&owner=&service=&q=&lead=<id>`. Table: `DataTable` server-sorted (fixed `updated DESC`), cursor load-more. Board: `GET /leads?view=board` returns per-stage pages (≤25 + `next_cursor`), "Charger plus" per column.
- Stage change: Kanban `onDropToColumn` and the card menu "Déplacer vers…" both call WF's `POST /leads/{id}/stage` [DEP WF stage endpoint]; Won and Lost open the specified dialogs (value/reason; keep or cancel future appointments with notice checkbox) and call once with the extra args. Invalid transition `409` snaps the card back with the server's message (localised, worded as UX §6.3).
- Lead drawer (`?lead=`): tabs Aperçu / Activité; fields via `InlineEdit` + `PATCH /leads/{id}` with `If-Match`; contact block, appointments, `TasksList` (by `lead_id`), notes, timeline. `+ Prospect` dialog uses `Idempotency-Key`; `409 duplicate` shows "Un prospect ouvert existe déjà pour ce contact et ce service. Ouvrir" using `details.lead_id`.
- Export CSV visible only with `data.export_csv`; downloaded via a blob with a toast (audited server-side). "Sans activité depuis 31 j · Marquer perdu ?" is driven by the API flag, never computed client-side.

### 6.4 Contacts (`/w/:ws/contacts`, `/contacts/:id`) — FE-023/024
- List: search-first (`/` focuses, URL `?q=`), `GET /contacts?q=&has=`; create dialog treats `200 + X-Dedupe: matched` as "Contact existant ouvert" (navigates) rather than an error.
- Page: `GET /contacts/{id}` + `GET /contacts/{id}/timeline` (infinite, day-grouped, type chips filter client-side on loaded pages and server-side later); `Appeler` = `tel:` link (no assumption of success), "Envoyer un SMS" absent in A; edit identity via `PATCH` with `If-Match`; `409 duplicate` on identifier offers merge (B, `POST /contacts/{id}/merge`, owner/admin). GDPR erase (`contact.erase`) ConfirmDialog → `DELETE /contacts/{id}` (202) then a pending state on the page and redirect to the list after `contact.erased` arrives by SSE. Export (`contact.export`).

### 6.5 Calendar (`/w/:ws/calendar`) — FE-025/026/027
- URL: `?view=week|day|list&date=YYYY-MM-DD&assignee=&appt=<id>`; mobile default `list`. `GET /appointments?from=&to=&assignee=` per visible range (week ±0; prefetch next and previous week), `GET /availability` only inside the create/reschedule dialogs.
- Status mapping (L2): `requested` (to confirm, shows `Confirmer`), `confirmed`, `cancelled` (struck through), `completed`, `no_show`; UI labels "Réservé" for `confirmed`, "Terminé" for `completed` come from the vocab catalog, not code. Mark completed/no-show via `POST /appointments/{id}/status` [DEP WF].
- Drag and the keyboard path both call `PATCH /appointments/{id}` (`starts_at`, `If-Match`); `409 slot_taken` snaps back and shows the server's suggestions; `override_rules` only offered with a ConfirmDialog to users with `appointment.edit` when the error code says the rule is overridable [DEP BE-019].
- Cancel dialog: `POST /appointments/{id}/cancel {reason, notify_customer}` with the "(message simulé)" label in A and the exact preview text from the API. `✦` marker when `created_by === 'receptionist'`. Workspace timezone label when it differs from the browser's.

### 6.6 TasksList integration — FE-016 (L3, no page)
- One `TasksList` composite (UX-019 provides rows) in `features/tasks/`: props `{scope: {assignee?, leadId?, contactId?, interactionId?}, limit, density, showAssigneeFilter}`; hooks `useTasks(filter)` → `GET /tasks?view=&status=&lead_id=&contact_id=`, `useCompleteTask` (optimistic, Undo → `POST /tasks/{id}/reopen`), `useCreateTask` (dialog: titre, échéance, assigné; context-preselected links).
- Mounted in four places (Home card, Inbox rail, Lead drawer, Contact page) and as the **Tasks panel**: a 640 px `Drawer` at `?panel=tasks` over Home with filters `Moi | Tous` and `En retard | Aujourd'hui | À venir | Terminées`, grouped by due day, bulk complete. No `/tasks` route, no nav item.

### 6.7 Not FE: onboarding, Receptionist editor and Test console (ONB), Settings → Integrations (INT). FE provides the shell, router entries, API client, form infra and i18n they use. FE adds the Settings layout and a few sub-pages (FE-029, FE-030); the others are requested from the lead in the notes.

---

## 7. Proposed directory tree

```
web/
  index.html
  vite.config.js               # proxy /api (no prefix strip), frame policy for /c/*, chunk groups
  tsconfig.json                # allowJs, checkJs on selected globs, noEmit
  eslint.config.js             # AUD-022
  scripts/check-bundle.mjs  scripts/i18n-check.mjs  scripts/gen-api-types.mjs
  src/
    main.jsx                   # createRoot, <AppProviders><RouterProvider/></AppProviders>
    app/
      router.tsx               # createBrowserRouter from manifest
      routes.manifest.ts       # PRD-002: path, capability, nav, surface, lazy()
      redirects.ts             # legacy path map (removed by FE-033)
      providers/ AppProviders.tsx QueryProvider.tsx SessionProvider.tsx I18nProvider.tsx ThemeProvider.tsx SseProvider.tsx
      layouts/ RootLayout.jsx AuthLayout.jsx WorkspaceLayout.jsx SettingsLayout.jsx PublicLayout.jsx (OnboardingLayout, OpsLayout owned by ONB/SEC)
      guards/ RequireSession.tsx RequireCapability.tsx RequireWorkspaceStatus.tsx
      nav/ useNavItems.ts
      pages-state/ NotFound.jsx Forbidden.jsx RouteError.jsx SessionExpiredDialog.jsx
    api/
      client.ts errors.ts keys.ts sse.ts schema.d.ts(generated) idempotency.ts pagination.ts
      me.ts home.ts inbox.ts interactions.ts leads.ts contacts.ts appointments.ts availability.ts tasks.ts notes.ts search.ts
      public.ts                # /public/* for caller pages
    features/
      auth/        LoginPage ForgotPage ResetPage JoinPage
      home/        HomePage blocks/(NeedsAction Kpis Chart Upcoming Reasons Checklist)
      inbox/       InboxPage InboxList InboxFilters InboxDetail DetailRail NoteComposer BulkBar useInboxActions
      leads/       LeadsPage LeadsTable LeadsBoard LeadDrawer LeadCreateDialog WonLostDialogs schemas.ts
      contacts/    ContactsPage ContactPage ContactCreateDialog ContactTimeline EraseDialog
      calendar/    CalendarPage CalendarViews AppointmentDrawer AppointmentDialog CancelDialog
      tasks/       TasksList TasksPanel TaskCreateDialog useTasks
      search/      GlobalSearch (cmdk later)
      settings/    SettingsNav ProfilePage BusinessPage TeamPage (others by ONB/INT/SEC/WF)
      public/      ManageBookingPage RequestPage ChatWidgetPage
      onboarding/  (ONB)   receptionist/ (ONB)   ops/ (SEC/UX)
    ui/                        # UX: primitives, composites, charts, a11y, theme, gallery
    lib/
      i18n/ index.ts format.ts(UX-005) Trans.jsx
      hooks/ useUrlState.ts useDirtyBlocker.ts useDebounce.ts useMediaQuery.ts useLiveStatus.ts useAppForm.ts
      stream.ts                # NDJSON chat reader (moved from LunexChat)
    locales/ fr/*.json en/*.json
    marketing/ Landing.jsx landing.css HeroEqualizer.jsx
    styles/ tokens.css base.css
    test/ setup.ts msw/ handlers fixtures
```

---

## 8. Component inventory: every existing `web/src` file

Verdict key: **reuse** (keep as is, move only), **refactor** (keep the logic, restructure or restyle), **remove**. Legacy removals are executed by `AUD-007` (frontend) after `AUD-006`; FE does not delete them earlier. FE-033 deletes the old Lunex workspace once parity is checked.

| File | Verdict | Target / reason |
|---|---|---|
| `main.jsx` | refactor | Drop global framer-motion `MotionConfig`; mount providers and router (FE-001, FE-011) |
| `App.jsx` | remove (replaced) | Replaced by `app/router.tsx`; unknown paths no longer fall to legacy (FE-001) |
| `index.css` | refactor | Becomes `styles/tokens.css` + `base.css` (UX-001/002); DM Sans `@font-face` kept |
| `components/Landing.jsx` | reuse | Move to `marketing/`; Landing keeps own FR/EN until PRD-007 |
| `components/landing.css` | refactor | Scope to marketing only; the app must not import it (AUD-011 prunes dead rules) |
| `components/HeroEqualizer.jsx` | reuse | Marketing hero; `VoiceLevel` (UX-024) may share its idea |
| `components/LunexWorkspace.jsx` | remove (after parity) | Replaced by routed pages; logic mined for Team/Retention/Analytics and appointment forms (FE-033) |
| `components/LunexChat.jsx` | refactor | Split: `lib/stream.ts` (NDJSON reader), `LunexChat` UI becomes the Test console text mode (ONB-023) and widget core (FE-032); `lunexRequest` deleted (FE-002/033) |
| `components/LunexIntake.jsx` | refactor | `features/public/RequestPage` at `/b/:link`, `/api/v1/public`, i18n, UX PublicShell (FE-032) |
| `components/LunexBooking.jsx` | refactor | `features/public/ManageBookingPage` at `/m` (FE-031); key stays in URL fragment |
| `components/LunexReceptionist.jsx` | refactor | `ChatWidgetPage` at `/c/:link` (FE-032), restyle |
| `components/LunexCalendarDownload.jsx` | reuse | `.ics` download reused on `/m` and `/b` success screens |
| `components/LunexTeam.jsx` | refactor | Logic into Settings → Équipe (FE-030); invite copy-link flow preserved |
| `components/LunexJoinTeam.jsx` | refactor | `/join` (FE-013) against `POST /invitations/accept` |
| `components/LunexPasswordRecovery.jsx` | refactor | `/forgot`, `/reset` (FE-013) |
| `components/LunexRetention.jsx` | refactor | Settings → Confidentialité (SEC-013 UI; request to lead for owner) |
| `components/LunexAnalytics.jsx` | refactor | Numbers move to Home KPIs (FE-015); component removed after parity |
| `components/LegacyDentAi.jsx` | remove | AUD-007 |
| `components/Conversation.jsx` | remove | AUD-007 (dental chat) |
| `components/Message.jsx` | remove | AUD-007 |
| `components/Sidebar.jsx` | remove | Dental sidebar; replaced by UX-016 `Sidebar` |
| `components/Dialogs.jsx` | remove | Replaced by UX-010 `Dialog`/`ConfirmDialog` |
| `components/BookingCard.jsx` | remove | Dental booking card; the widget booking card is new (AI-019 payload) |
| `components/TriageBlocks.jsx` | remove | Dental triage UI |
| `components/Brand.jsx` | remove | DentAi mark; UX-029 brings the Lunex wordmark |
| `components/ui.jsx` | remove | Legacy primitives; replaced by `ui/` (UX-006…) |
| `components/inspector/Inspector.jsx`, `AgentMap.jsx`, `PerformanceTab.jsx`, `RagTab.jsx`, `TraceTab.jsx`, `parts.jsx` | remove | Dental inspector; the only recharts user (drops ~115 kB gz) |
| `components/knowledge/KnowledgeBase.jsx`, `Embeddings.jsx`, `parts.jsx` | remove | Local dental KB editor; Knowledge is an ONB section |
| `lib/i18n.js` | remove | Legacy dental strings; new `lib/i18n/` |
| `lib/useDentAi.jsx`, `lib/context.js`, `lib/knowledge.js`, `lib/useWidth.js` | remove | Legacy state; `useMediaQuery` replaces `useWidth` |
| `api/store.js`, `api/clinic.js`, `api/models.js` | remove | Legacy dental client/state; replaced by `api/client.ts` + domain modules |

Net effect: all legacy dental files are removed, the Lunex-specific files are refactored into the new structure, and only the marketing files and the ICS download are reused as they are.

---

## 9. Required changes (summary)

1. Replace `App.jsx` with the router, providers and manifest; update `vite.config.js` (proxy without prefix stripping, widget framing path `/c/`).
2. Introduce `api/` client, query layer, SSE, i18n, forms and boundaries before any page work.
3. Build pages against UX components (`ui/`) and BE endpoints; no page ships with a control that does nothing (UX 15 §9); "mocked" and "not connected" come from the feature-status registry (PRD-004) via `useFeature('phone')`.
4. Add dependencies (all need the D-FE-1 approval): `react-router`, `@tanstack/react-query`, `react-hook-form`, `zod`, `@hookform/resolvers`, dev `typescript`, `openapi-typescript`, `vitest`, `@testing-library/react`, `@testing-library/user-event`, `msw`, `jsdom`. UX adds Radix, `sonner`, dnd-kit, table, virtual. Remove `framer-motion`, `recharts` (unless UX-023 keeps it lazily).
5. Remove legacy UI (AUD-007) and the old workspace (FE-033) once routes pass parity.

## 10. Dependencies on other agents

| Need | From | IDs |
|---|---|---|
| Tokens, primitives, composites, shell pieces, a11y utilities, formatters, icon map | UX | UX-001…UX-028 (specific per task) |
| `/me` with capabilities, `/w/{ws}`, `Idempotency-Key`, error envelope, cursor pagination, OpenAPI | BE | BE-004, BE-007, BE-036 |
| Auth endpoints | BE | BE-008, BE-010, BE-009 |
| Contacts, interactions/Inbox, leads, appointments, tasks, Home, search APIs | BE | BE-012, BE-016, BE-018, BE-021, BE-022, BE-030 |
| SSE stream | BE | BE-023, BE-024 |
| CSRF token delivery, `SameSite=Lax`, CSP for `/c/*` | SEC | SEC-002, SEC-008, SEC-004 |
| Capability catalogue, route manifest, vocabulary, feature-status registry, staff scoping | PRD | PRD-001, PRD-002, PRD-003, PRD-004, PRD-006, PRD-011, PRD-013 |
| Lead stage endpoint, appointment status endpoint, stale-lead flag, outcome set | WF | WF stage and status tasks (named in notes) |
| Eslint baseline, frontend deps hygiene, legacy removal, server entry | AUD | AUD-006, AUD-007, AUD-010, AUD-022 |
| Integration failure banner data, ICS feed link | INT | INT-011 |
| Setup checklist data, Test console, Receptionist pages | ONB | ONB-035, ONB-023, ONB-026 |
| Public chat and widget endpoints, tool-result payload for booking card | AI | AI-019 |
| E2E, axe, visual snapshots, seed data | QA | (QA tasks, requested in notes) |

## 11. Implementation tasks (summary)

| ID | Title | Pri | M | Phase | Deps | Cx |
|---|---|---|---|---:|---|---|
| FE-001 | Router, layouts, legacy redirects, 404 and Vite proxy | P0 | A | 1 | AUD-006, PRD-002 | M |
| FE-002 | Typed API client (envelope, CSRF, idempotency, If-Match, pagination) and generated types | P0 | A | 1 | BE-004, BE-036, SEC-002 | M |
| FE-003 | Query layer: client, key factory, mutation helper, optimistic and undo pattern | P0 | A | 1 | FE-002 | M |
| FE-004 | Session, `/me`, capabilities, guards, workspace loader | P0 | A | 1 | FE-001, FE-003, BE-007, BE-008 | M |
| FE-005 | Workspace shell wiring: nav from manifest, banners, user menu, workspace switcher | P0 | A | 1 | FE-004, UX-016, UX-015, PRD-004 | M |
| FE-006 | i18n infrastructure FR/EN, lazy catalogs, parity check | P0 | A | 1 | FE-001, UX-005 | M |
| FE-007 | SSE client, invalidation map, live status and polling fallback | P1 | A | 1 | FE-003, FE-004, BE-024, UX-028 | M |
| FE-008 | Error boundaries, QueryBoundary and shared page states | P0 | A | 1 | FE-003, UX-013 | S |
| FE-009 | Form infrastructure (RHF + zod, server error mapping, dirty blocker) | P0 | A | 1 | FE-002, UX-007, UX-018 | M |
| FE-010 | URL state hook and URL-synced drawers/panels | P0 | A | 1 | FE-001, UX-011 | S |
| FE-011 | Build config: chunk groups, bundle budgets, framer-motion removal, tsconfig | P1 | A | 1 | FE-001, AUD-010 | M |
| FE-012 | Frontend test harness (Vitest, Testing Library, MSW) and fixtures | P1 | A | 1 | FE-002, AUD-022 | M |
| FE-013 | Account pages: login, forgot, reset, join | P0 | A | 1 | FE-009, FE-004, BE-008, BE-010, BE-009 | M |
| FE-014 | Feature-status and honesty wiring (DemoBanner, Simulé, Non connecté) | P1 | A | 2 | FE-005, UX-013, PRD-004 | S |
| FE-015 | Home page | P0 | A | 2 | FE-005, FE-008, FE-016, BE-030, UX-019, UX-023 | L |
| FE-016 | TasksList component, Tasks panel at `?panel=tasks` | P0 | A | 2 | FE-003, FE-010, BE-022, UX-019 | M |
| FE-017 | Inbox list: views, filters, search, bulk, keyboard, realtime | P0 | A | 2 | FE-007, FE-010, BE-016, UX-020, UX-017 | L |
| FE-018 | Conversation detail: summary, fields, transcript, rail, mobile sheet | P0 | A | 2 | FE-017, FE-016, BE-014, UX-022, UX-019 | L |
| FE-019 | Inbox actions: done, assign, snooze, spam, delete, notes with undo | P0 | A | 2 | FE-018, BE-022 | M |
| FE-020 | Leads table and filters | P0 | A | 2 | FE-010, BE-018, UX-017, UX-014 | M |
| FE-021 | Kanban board and Won/Lost dialogs | P0 | A | 2 | FE-020, UX-020, WF stage endpoint | L |
| FE-022 | Lead drawer and create dialog | P0 | A | 2 | FE-020, FE-016, FE-009, UX-011 | M |
| FE-023 | Contacts list and create | P1 | A | 2 | FE-010, BE-012, UX-017 | M |
| FE-024 | Contact page: timeline, edit, erase, export | P1 | A | 2 | FE-023, FE-016, BE-012, SEC-014, UX-019 | L |
| FE-025 | Calendar views: week, day, list | P0 | A | 2 | FE-010, BE-021, UX-021 | L |
| FE-026 | Appointment drawer and actions (reschedule, cancel, confirm, status) | P0 | A | 2 | FE-025, BE-019, WF status endpoint | L |
| FE-027 | New appointment dialog with availability picker | P0 | A | 2 | FE-026, BE-020, UX-009 | M |
| FE-028 | Global search and keyboard shortcuts | P2 | A | 2 | FE-005, BE-030 | S |
| FE-029 | Settings layout and Mon profil (language, theme, sessions) | P1 | A | 2 | FE-005, FE-009, BE-008, SEC-008, UX-015 | M |
| FE-030 | Settings: Entreprise and Équipe | P1 | A | 2 | FE-029, BE-009, BE-030, UX-018 | L |
| FE-031 | Manage-booking page `/m` on public API | P0 | A | 2 | FE-006, BE-020, SEC-011, UX-025 | M |
| FE-032 | Request page `/b/:link` and chat widget `/c/:link` | P0 | A | 2 | FE-006, FE-031, AI-019, UX-025, SEC-010 | L |
| FE-033 | Retire legacy workspace and legacy API calls after parity | P1 | A | 2 | FE-015, FE-017, FE-020, FE-025, FE-030, PRD-011, BE-035 | M |
| FE-034 | Frontend performance and accessibility gate (budgets, axe on shell and pages) | P1 | A | 7 | FE-011, FE-033, QA harness | M |

## 12. Risks and blockers

| Risk | Mitigation |
|---|---|
| FE foundation (FE-001…FE-012) blocks every page, and UX primitives block pages | Build FE-001…FE-006 in parallel with UX-001…UX-016; pages start with UX stubs from the gallery; foundation order in §14 |
| BE endpoints land after FE needs them | Run FE against MSW fixtures generated from the draft contract (FE-012); contract snapshot (BE-036) detects drift; vertical slices pair BE and FE tasks |
| Bundle growth (Radix, dnd-kit, table, query, router) breaks budgets | Budgets enforced in CI from FE-011; heavy libs live only in route chunks; icons via fixed map |
| CSRF token contract and cookie names undefined | Request to SEC/BE (notes); FE-002 isolates it in one function |
| SSE connection cap (5 per user) with many tabs | One stream per tab; leader election P2; polling fallback |
| Optimistic updates fight with server rules (stage guards) | Optimistic only for reversible actions; Kanban waits visually "pending" and snaps back on 409 |
| Appointment enum mismatch between UX text (`booked/done`) and L2 | FE uses L2 enum, labels from vocab; UX text corrected via notes |
| Settings sub-pages and public pages had no owner | FE-029…FE-032 cover shell, profile, Entreprise, Équipe and public pages; others are requested from the lead |
| Hybrid TS adds friction for coders | Documented conventions; `.ts` only in infrastructure; decision D-FE-2 |
| No frontend tests today | FE-012 plus per-task unit tests; QA E2E |

## 13. Acceptance criteria (frontend as a whole)

1. `npm run build` passes; every chunk is within its budget; `framer-motion` and `recharts` are absent from the entry chunk.
2. Unknown URL shows NotFound; no path renders the legacy dental app; legacy URLs redirect as in §5.2.
3. A signed-out visit to `/w/x/inbox` redirects to `/login?next=…` and returns after login; a non-member slug shows NotFound.
4. A staff user sees no Receptionist, Settings (except profile and notifications via the user menu) or export controls; the same user hitting those URLs sees the forbidden or not-found state; the server returns 403/404 on direct API calls (SEC-004).
5. Creating a lead or task by double-clicking submits once (idempotency key); editing a stale record shows the conflict toast and the refreshed value.
6. An interaction created by another session appears in the open Inbox within 2 s without reload (SSE), announced politely; disabling the stream falls back to polling with a banner.
7. Every list page implements the five states; every API error shows a localised message and reference id; killing one Home block's API leaves the other blocks working.
8. Switching FR/EN changes all workspace UI text without reload; `npm run i18n:check` passes; no raw keys visible.
9. Drawers deep-link: pasting `?item=`, `?lead=`, `?appt=` or `?panel=tasks` into a fresh tab opens the right drawer; Esc and Back close it with focus restored.
10. No Tasks route or nav item exists; tasks are completable from Home, Inbox rail, lead drawer and contact page, and the panel opens at `?panel=tasks`.
11. Frontend unit/integration tests run in CI; axe reports zero serious violations on Home, Inbox, Leads, Contacts, Calendar (QA harness).

## 14. Estimated complexity and recommended order

Total ≈ 34 tasks: 4 S, 17 M, 13 L ≈ 52–62 developer days with one agent; parallelisable into three lanes after the foundation.

Order:
1. **Foundation (parallel with UX tokens/primitives and BE-004/007):** FE-001, FE-002, FE-003, FE-006, FE-008, FE-010, FE-011, FE-012 → FE-004 → FE-005, FE-009, FE-007, FE-013.
2. **Vertical slice 1 (proves the stack end to end):** FE-016 (TasksList) → FE-017/018/019 (Inbox) → FE-015 (Home). This is the "5-second Home plus Inbox" the blueprint calls the product.
3. **Slice 2:** FE-020 → FE-022 → FE-021 (Leads); FE-023 → FE-024 (Contacts).
4. **Slice 3:** FE-025 → FE-027 → FE-026 (Calendar).
5. **Caller and settings surfaces:** FE-031 → FE-032; FE-029 → FE-030; FE-014, FE-028.
6. **Cut-over and gate:** FE-033, then FE-034 (Phase 7).

## 15. Disagreements with the blueprint and other plans

1. **Tasks page:** the brief lists Tasks as an FE page; blueprint, PRD, UX and lead decision L3 say no page. Followed L3.
2. **Appointment states:** UX §6.5 says `booked · done · no_show · cancelled`; L2 supersedes. FE follows L2; UX text needs the one-line fix.
3. **Cookie:** the audit and current server use `SameSite=Strict`; L4 changes to Lax plus CSRF token. FE-002 assumes the token mechanism (`X-CSRF-Token`) pending SEC.
4. **JSX-only (UX 15 §6):** this plan proposes TypeScript for the infrastructure layer only, compatible with UX's JSDoc components (§5.5).
5. **Framework alternatives:** blueprint 04 does not fix a router or data layer; React Router v7 and TanStack Query are recommendations. If the user prefers fewer dependencies, TanStack Query is the one to keep (the cost of hand-rolling cache and optimistic updates exceeds its 13 kB).
6. **recharts:** UX-023 should avoid recharts for Home charts (115 kB gz) unless loaded lazily.
