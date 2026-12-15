# 02 · Product architecture

Agent 1, Product Architect (prefix **PRD**). Planning only: no application code was changed.

This document fixes the product structure of Lunex: surfaces, roles and permissions, per-role experiences, sitemap and routes, navigation, milestone scope and the cut list. Other agents build against it. Where it departs from the blueprint (`reports/lunex-blueprint/`), the section "Disagreements with the blueprint" says so.

Evidence labels: **[REPO]** seen in this repository on 8 Dec 2026 · **[BP]** blueprint · **[REC]** my recommendation.

---

## 1. Current implementation assessment

### 1.1 Surfaces that exist today [REPO]

`web/src/App.jsx` routes on `window.location.pathname` with no router library:

| Path today | Component | What it is | Audience |
|---|---|---|---|
| `/` (no `#knowledge`) | `Landing.jsx` | Marketing page, FR/EN through `t(fr, en)`, a dialog demo chat across 6 fictional businesses, and a "Planned integrations" section (HubSpot, Slack, WhatsApp, Zapier, correctly labelled as planned) | Prospects |
| `/workspace` | `LunexWorkspace.jsx` (433 lines) | Sign-in/register form, then **one page with tab buttons**: Overview, Activity, Business setup*, Requests, Leads, Appointments, Conversations, Playground*, Team**, Privacy** (*owner and admin, **owner only) | Owner, admin, staff |
| `/join-team` | `LunexJoinTeam.jsx` | Accept an invite (token in the URL) | Invitee |
| `/forgot-password`, `/reset-password` | `LunexPasswordRecovery.jsx` | Password recovery | Account holders |
| `/request/:slug` | `LunexIntake.jsx` | Public request form, optional self-booking, optional chat | Customers |
| `/manage-booking#<key>` | `LunexBooking.jsx` | Reschedule or cancel with a key in the URL **fragment** (never sent to the server in the request line) | Customers |
| `/receptionist/:slug32` | `LunexReceptionist.jsx` | Iframe chat widget (the only frameable route) | Website visitors |
| **anything else** | `LegacyDentAi.jsx` | The legacy dental prototype is the catch-all fallback | Nobody (a defect) |

There is no platform administrator surface. Operator tasks (`lunex_backup.py` snapshot and restore) are CLI only.

### 1.2 Roles today [REPO]

- `api/lunex.py` L191–210: `workspace_account()` resolves the role as `COALESCE(team_roles.role, 'owner')`. **Owner is implicit**: an `owners` row with no `team_roles` row. `team_roles.role` is `CHECK IN ('admin','staff')`. Constants `MANAGERS = ("owner","admin")`, `OWNER_ONLY = ("owner",)`.
- One account belongs to exactly one business (`owners.business NOT NULL`). Multi-workspace membership is impossible.
- Sessions already store a SHA-256 digest of the token (`INSERT INTO sessions VALUES (token_hash(raw), …)`, L314).

Enforcement as built:

| Endpoint group | Role required [REPO] |
|---|---|
| `/team`, `/team/invites`, `/team/members/*` (list, invite, revoke, remove, role change, restore) | Owner only |
| `PUT /profile` (business setup), `PUT /intake` (request link, booking and chat toggles) | Owner, admin |
| `POST /conversations` without `example` (owner playground) | Owner, admin |
| `GET /leads/export` (CSV) | Owner only |
| `DELETE /conversations/:id`, `GET /privacy/export`, `GET/PUT /privacy/retention` | Owner only |
| Leads CRUD and search, appointments create/reschedule/cancel, requests list and "handled", analytics, conversations read | Any member, including staff |
| `GET /workspace` | Any member. Staff receive only `name` and `timezone` from the profile |

### 1.3 Assessment

What is good: a real tenant boundary (every query is keyed by the session's `business`), role checks on the server rather than only hidden buttons, revocable sessions, signed single-use invites, a manage-booking link that keeps the key out of server logs, an atomic overlap-checked booking engine, and honest "planned" labels on the landing page.

What blocks the product:
1. **Navigation is tabs, not destinations.** Settings (Business setup, Team, Privacy) sit beside daily work (Requests, Leads). No URL per page, so nothing can be deep-linked from an email or SMS.
2. **Three separate stores for one thing.** Requests (`customer_requests`), Conversations (`conversations`/`messages`) and Leads (`leads`) are different tables and different tabs. The blueprint's Contact → Interaction model is not there yet.
3. **No vocabulary for the AI's work.** No outcome, reason, summary or next step on a conversation. "Overview" metrics count rows (`Conversations`, `Leads`, `Confirmed appointments`, `Pending follow-ups`), not outcomes.
4. **Roles are close to right but not the blueprint's.** Admins cannot invite staff; owners cannot be explicit; one workspace per account.
5. **The app shell is English only** while the landing is FR/EN and the blueprint makes French the default.
6. **Legacy leakage.** Unknown paths render the dental prototype.

---

## 2. Relevant repository files

| File | Why it matters to product structure |
|---|---|
| `web/src/App.jsx` | Today's route table. It becomes the router entry |
| `web/src/components/LunexWorkspace.jsx` | Tab list and role gating (L138–142). It is split into routed pages |
| `web/src/components/LunexTeam.jsx` | Team UI. Role copy at L31 states owner-only team management |
| `web/src/components/LunexIntake.jsx`, `LunexBooking.jsx`, `LunexReceptionist.jsx` | The three caller-facing surfaces |
| `web/src/components/LunexChat.jsx`, `LunexAnalytics.jsx`, `LunexRetention.jsx`, `LunexJoinTeam.jsx`, `LunexPasswordRecovery.jsx`, `LunexCalendarDownload.jsx` | Reusable logic behind the new pages |
| `web/src/components/Landing.jsx` | Marketing surface and demo dialog |
| `web/src/components/LegacyDentAi.jsx`, `inspector/*`, `knowledge/*`, `api/knowledge.py`, `api/main.py`, `dentai/` | Legacy dental product. Not part of any Lunex surface |
| `api/lunex.py` L20–140 (schema), L191–210 (roles), L323–1446 (routes) | Roles and every current capability |
| `api/lunex_server.py` | Single-origin server, framing rules, `/healthz` `/readyz` |
| `PRODUCT_STATUS.md`, `DEMO_GUIDE.md`, `PLAN.md` | What is claimed to work. Verified against code where it touches roles and routes |

---

## 3. Existing functionality to preserve

Each item below must keep working through the rebuild (regression tests owned by QA):

1. Tenant isolation: a second workspace can never read or change the first's records.
2. Server-side role checks returning 403, and the staff-redacted workspace profile.
3. Sign-up, sign-in, sign-out, session revocation on removal or role change, password recovery (when SMTP is configured), 12-character password minimum.
4. Invites: single-use, expiring, digest-stored, role-bound.
5. Atomic overlap-checked booking, reschedule and cancel, in the workspace timezone.
6. Public request link (revocable), optional self-booking, optional chat on the link.
7. Manage-booking link with the key in the URL fragment, closing at the appointment start.
8. Embeddable chat widget as the only frameable route.
9. Lead CSV export (role gate changes, see §6), workspace JSON export, chat retention 7–365 days, transcript deletion.
10. Landing demo across fictional businesses with streaming replies and per-client limits.
11. Backup and restore CLI with session invalidation on restore.
12. Honest labelling: "Planned integrations", "demo is text chat, not a phone line".

---

## 4. Missing functionality (product view)

| Area | Missing | Milestone |
|---|---|---|
| Structure | Routed app with URLs per page, sidebar, mobile tab bar, workspace in the URL (`/w/:ws`) | A |
| Records | Contacts, interactions with outcome/reason/summary/next step, tasks, notes, one-open-lead-per-contact-and-service | A |
| Pages | Home, Inbox (list + detail), Leads table/board, Calendar week/day/list, Contacts + timeline | A |
| Receptionist | Sectioned editor, industry templates, draft → test → publish, history and restore, test console | A |
| Onboarding | Signup → industry → import → receptionist → questions → test → go-live (go-live is simulated in A) | A (go-live real in B) |
| Roles | Explicit owner, memberships, admin manages staff, multi-workspace switcher, platform operator accounts | A (switcher may slip to B) |
| Operator | Any platform admin UI | A minimal, B full |
| Channels | Phone, SMS, transactional email beyond reset | B |
| Money | Usage metering, plans, Stripe, trial | B |
| Compliance | Contact erasure cascade, per-type retention, support-access grants, DPA pages | A (erasure, retention) / B (rest) |
| Truthfulness | A per-feature "connected / simulated / not connected" status shown in the UI | A |

---

## 5. Proposed architecture

### 5.1 Surfaces

One React app, one FastAPI monolith, one database. Surfaces are **route namespaces**, not separate apps. In Milestone A all of them run on one origin; in Milestone B they move to subdomains without changing paths (marketing → `lunex.ai`, app → `app.lunex.ai`, caller pages → `book.lunex.ai`, operator → `ops.lunex.ai`). Path prefixes are chosen so they never collide, which makes that move a proxy-configuration change.

```mermaid
flowchart LR
  subgraph Public["Public, no account"]
    MK["Marketing site<br/>/ · /demo · /legal/*"]
    CB["Caller pages<br/>/b/:link · /m#key"]
    WG["Chat widget (iframe)<br/>/c/:link"]
  end
  subgraph Auth["Account entry"]
    AU["/login · /signup · /forgot · /reset · /join · /verify"]
    ON["/onboarding/:step"]
  end
  subgraph WS["Workspace app /w/:ws (owner, admin, staff)"]
    H[Home] --- I[Inbox] --- L[Leads] --- K[Calendar] --- C[Contacts]
    R["Receptionist (owner, admin)"]
    S["Settings"]
  end
  subgraph OPS["Operator console /ops (platform admin)"]
    T[Tenants] --- F[Calls & failures] --- HE[Health] --- AD[Audit] --- SA[Support access]
  end
  MK -->|Start| AU --> ON --> H
  Caller((Caller)) -->|phone, B| VP[Voice provider] --> API[(Lunex API + worker)]
  Caller -->|SMS/email link| CB
  Visitor((Website visitor)) --> WG
  WS <--> API
  CB <--> API
  WG <--> API
  OPS <--> API
```

### 5.2 What belongs on each surface

| Surface | Users | Belongs | Does **not** belong | Milestone |
|---|---|---|---|---|
| **Marketing site** `/`, `/demo`, `/legal/*` | Prospects | Value proposition, industries section, live text demo (existing), FR default + EN, legal pages (terms, privacy, AI disclosure), "Log in" and "Start" | Tenant data, pricing until billing unit is decided, logos of integrations that do not exist unless labelled "planned", industry sub-pages (B) | A (exists, copy pass); pricing + industry pages B |
| **Account entry** `/login` `/signup` `/forgot` `/reset` `/join` `/verify` | Anyone with an account | Email + password, recovery, invite acceptance, email verification (B: required before go-live) | Business setup (that is onboarding) | A (verify in B) |
| **Onboarding** `/onboarding/:step` | New owner until activated | 6 resumable steps. Step 6 in A is "Simulated go-live" and is labelled as such | Team, billing, integrations (they go to the Home checklist) | A |
| **Workspace app** `/w/:ws/*` | Owner, admin, staff | Home, Inbox, Leads, Calendar, Contacts, Receptionist (owner/admin), Settings | Prompts, model names, costs per call, latency, other tenants, operator data | A |
| **Caller pages** `/b/:link`, `/m#key` | Customers, no account | Request form, optional self-booking, manage one booking (reschedule, cancel, call the business) | Login, history, other bookings, any workspace chrome | A (exists, restyle + move) |
| **Chat widget** `/c/:link` | Website visitors | Text chat with the published receptionist, booking and callback handoff | Admin anything, the test console | A (exists, move) |
| **Operator console** `/ops/*` | Platform admin (separate accounts) | Tenants, suspend/resume, failed interactions, health, operator audit, support access | Day-to-day tenant work, tenant content without a grant | A minimal (tenants, suspend, audit); B full |

Decision on the chat widget: there is **one** public chat runtime. The request page `/b/:link` embeds the same component that `/c/:link` serves in an iframe. Today they are two code paths (`LunexIntake` with chat and `LunexReceptionist`); they share a component.

### 5.3 Roles

```mermaid
flowchart TB
  subgraph Platform
    OP["Platform admin (operator)<br/>separate account table, /ops only, TOTP in B"]
  end
  subgraph Workspace["Per workspace (memberships)"]
    OW["Owner<br/>exactly one active per workspace"]
    AD["Admin (UI: Manager / Responsable)"]
    ST["Staff (UI: Team member / Équipe)"]
  end
  subgraph System["System actors (no UI, appear in audit)"]
    RX["receptionist"]
    JB["system jobs"]
  end
  EXT["External caller / visitor<br/>no account, signed links only"]
  OW -->|invites, promotes, removes| AD
  OW -->|invites, removes| ST
  AD -->|invites, removes| ST
  OP -.->|"support access: reason + grant + time box"| Workspace
  EXT -->|phone, chat, form| RX
  RX -->|creates interactions, leads, appointments, tasks| Workspace
```

| Role | Who | Interface | Notes |
|---|---|---|---|
| **Owner** | The person who pays | Full workspace | Explicit `memberships.role='owner'`. One active owner per workspace. Ownership transfer is B |
| **Admin** (UI "Manager" / « Responsable ») | Office manager | Workspace without billing, ownership, workspace deletion, admin management | Internal key stays `admin` (repo and blueprint); only the label changes |
| **Staff** (UI "Team member" / « Équipe ») | Estimators, mechanics, coordinators, a front-desk person | Work pages only | "Receptionist employee" and "support employee" are the same role. No role per job title |
| **Platform admin** (operator) | Lunex founder, later support | `/ops` only | Separate `operators` table, never a tenant membership. Tenant content needs a support-access grant |
| **External caller / visitor** | Customers | Phone (B), chat, forms, SMS/email (B), signed links | Never authenticates |
| **receptionist**, **system** | AI and jobs | None | Audit `actor_type`. Every AI write is attributable and reversible by a person |
| Viewer / accountant | — | **Not built** | No evidence of need |

### 5.4 Permission matrix

✓ allowed · ◐ restricted (see note) · — not allowed and hidden in the UI · **(B)** arrives with Milestone B.

| # | Capability (key) | Owner | Admin | Staff | Platform admin | Caller |
|---|---|---|---|---|---|---|
| 1 | `home.view` Home | ✓ | ✓ | ◐ needs-action, tasks and upcoming scoped to *mine + unassigned*; KPIs workspace-wide; no usage card | — | — |
| 2 | `inbox.view` Inbox, transcripts | ✓ | ✓ | ✓ (B setting: limit to mine + unassigned) | ◐ metadata; content only with grant, logged | — |
| 3 | `inbox.act` assign, snooze, mark done, mark spam, add note | ✓ | ✓ | ✓ | — | — |
| 4 | `interaction.delete` delete an interaction / transcript | ✓ | ✓ | — | — | — |
| 5 | `lead.edit` create/edit leads, change stage, edit extracted fields | ✓ | ✓ | ✓ | — | — |
| 6 | `lead.delete` hard-delete a lead | ✓ | ✓ | — (mark *Lost* instead) | — | — |
| 7 | `appointment.edit` create, reschedule, cancel, mark done/no-show | ✓ | ✓ | ✓ | — | ◐ own booking via signed link |
| 8 | `task.edit` create, assign, complete tasks | ✓ | ✓ | ✓ | — | — |
| 9 | `contact.edit` create/edit contacts | ✓ | ✓ | ✓ | — | — |
| 10 | `data.export_csv` leads and contacts CSV | ✓ | ✓ | — | — | — |
| 11 | `contact.erase` GDPR erase one contact | ✓ | ✓ | — | ◐ on documented request, logged | — |
| 12 | `contact.export` per-contact data export | ✓ | ✓ | — | — | — |
| 13 | `receptionist.view` see the editor | ✓ | ✓ | — | ◐ with grant | — |
| 14 | `receptionist.edit` edit draft, run test console | ✓ | ✓ | — | ◐ with config-scope grant | — |
| 15 | `receptionist.publish` publish, restore a version | ✓ | ✓ | — | — | — |
| 16 | `receptionist.pause` pause / resume | ✓ | ✓ | — | ✓ emergency, logged, owner notified | — |
| 17 | `channels.manage` request link, widget, booking page toggles; phone and forwarding (B) | ✓ | ✓ | — | ✓ (phone, B) | — |
| 18 | `settings.business` name, address, timezone, hours, closures, industry | ✓ | ✓ | — | — | — |
| 19 | `notifications.workspace` routing rules | ✓ | ✓ | — | — | — |
| 20 | `notifications.self` own preferences, profile, password | ✓ | ✓ | ✓ | — | — |
| 21 | `team.manage_staff` invite, remove, restore staff | ✓ | ✓ | — | — | — |
| 22 | `team.manage_admins` invite/remove admins, change roles | ✓ | — | — | — | — |
| 23 | `billing.manage` plan, payment, invoices **(B)** | ✓ | — (meter read-only) | — | ◐ read | — |
| 24 | `privacy.manage` retention, full workspace export, deletion log, support-access toggle | ✓ | — | — | — | — |
| 25 | `audit.view` workspace audit log | ✓ | ✓ | — | ✓ | — |
| 26 | `workspace.delete` / ownership transfer **(B)** | ✓ | — | — | ✓ | — |
| 27 | `ops.*` tenants, suspend, health, failures, operator audit | — | — | — | ✓ | — |
| 28 | `ops.support_access` read tenant content | — | — | — | ◐ active grant only | — |

Rules that apply to every row:
- The server enforces the matrix; the UI hides what the server forbids. Hidden ≠ secure.
- One capability catalogue (`PRD-001`) is the source for both: FE reads the caller's capabilities from `GET /api/v1/me` and never hard-codes role names.
- Staff cancelling or rescheduling an appointment is a status change, not a deletion, and is allowed (as today).

### 5.5 Experiences per role

**Owner (Alex, mostly on a phone between jobs).** Lands on Home. In five seconds sees: receptionist status, what came in, what needs him. Acts from Home rows or the Inbox. Weekly: Receptionist (fix unanswered questions, publish). Rarely: Settings. Before go-live, Home is replaced by the setup checklist.

**Admin (Léa, office desk).** Same as owner, minus Billing and admin management. Primary loop: Inbox triage → assign → Leads board hygiene → Calendar. Runs the receptionist improvement loop (unanswered questions → FAQ draft → test → publish).

**Staff (Sam, estimator, mobile).** Lands on Inbox → "Assigned to me". Sidebar has five items only (Home, Inbox, Leads, Calendar, Contacts). Typical action: open item → call back (`tel:`) → note → move stage. Never sees Receptionist, Settings (except own Profile and Notifications), exports or audit.

**External caller (Claire).** Never logs in. Phone (B) or chat/form (A) → disclosed AI → answers from the business's facts → qualification → booking or callback → confirmation (on screen in A; SMS/email in B) with a manage link → manage page for reschedule/cancel. Can always reach a person or get a callback promise.

**Platform admin (founder).** `/ops`. Day one: tenants list, tenant detail (status, checklist, usage, failures), suspend/resume, failed-interactions feed, health, operator audit. Tenant content only through a support-access grant with a reason and a time box, which the owner sees in their audit log.

### 5.6 Sitemap and routes

```mermaid
flowchart TB
  ROOT["Single origin (A) / subdomains (B)"]
  ROOT --> MKT["Marketing"]
  MKT --> M1["/ (FR) · /en"]
  MKT --> M2["/demo"]
  MKT --> M3["/legal/terms · /legal/privacy · /legal/ai · /legal/dpa (B)"]
  MKT --> M4["/tarifs, industry pages (B)"]
  ROOT --> ACC["Account entry"]
  ACC --> A1["/login · /signup · /forgot · /reset · /join · /verify (B)"]
  ACC --> A2["/onboarding/business → import → receptionist → questions → test → go-live"]
  ROOT --> APP["/w/:ws"]
  APP --> P1["/ Home"]
  APP --> P2["/inbox ?view=todo|mine|all|spam &item=:id"]
  APP --> P3["/leads ?view=table|board &lead=:id"]
  APP --> P4["/calendar ?view=week|day|list &date= &appt=:id"]
  APP --> P5["/contacts · /contacts/:id"]
  APP --> P6["/receptionist · /receptionist/test · /receptionist/history"]
  APP --> P7["/settings/business · team · channels · notifications · privacy · audit · profile<br/>phone (B) · billing (B) · integrations (later)"]
  APP --> P8["/reports (later)"]
  ROOT --> CAL["Caller pages"]
  CAL --> C1["/b/:link request + booking"]
  CAL --> C2["/m#key manage booking"]
  CAL --> C3["/c/:link widget iframe"]
  ROOT --> OPS["/ops"]
  OPS --> O1["/ops/login · /ops/tenants · /ops/tenants/:id"]
  OPS --> O2["/ops/interactions?status=failed · /ops/health · /ops/audit · /ops/support-access (B)"]
```

Full route table:

| Route | Page | Roles | Milestone | Replaces [REPO] |
|---|---|---|---|---|
| `/` , `/en` | Landing | Public | A | `/` |
| `/demo` | Landing demo opened (deep link to the existing dialog) | Public | A | `#demo` |
| `/legal/terms`, `/legal/privacy`, `/legal/ai` | Legal pages (draft text, labelled draft in A) | Public | A draft / B final | — |
| `/login`, `/signup` | Auth | Public | A | `/workspace` (logged out) |
| `/forgot`, `/reset` | Recovery | Public | A | `/forgot-password`, `/reset-password` |
| `/join` (token in fragment or query, as today) | Invite acceptance | Invitee | A | `/join-team` |
| `/verify` | Email verification | Account | B | — |
| `/onboarding/:step` (`business`, `import`, `receptionist`, `questions`, `test`, `go-live`) | Onboarding | Owner of a not-yet-live workspace | A | — |
| `/w` | Redirect to last-used workspace, or a picker if several | Member | A | `/workspace` |
| `/w/:ws` | Home | All members | A | Overview, Activity |
| `/w/:ws/inbox` | Inbox + detail drawer | All members | A | Requests, Conversations |
| `/w/:ws/leads` | Leads table/board + drawer | All members | A | Leads |
| `/w/:ws/calendar` | Calendar + appointment drawer | All members | A | Appointments |
| `/w/:ws/contacts`, `/w/:ws/contacts/:id` | Contacts, Contact page | All members | A | — |
| `/w/:ws/receptionist` | Editor (sections as anchors) | Owner, admin | A | Business setup (AI part) |
| `/w/:ws/receptionist/test` | Test console | Owner, admin | A | Playground |
| `/w/:ws/receptionist/history` | Versions | Owner, admin | A | — |
| `/w/:ws/settings/business` | Business facts, hours, closures, industry | Owner, admin | A | Business setup (business part) |
| `/w/:ws/settings/team` | Team | Owner (all), admin (staff only) | A | Team |
| `/w/:ws/settings/channels` | Request link, booking page, chat widget snippet; phone number + forwarding in B | Owner, admin | A | Requests → link toggle, Business setup toggles |
| `/w/:ws/settings/notifications` | Own prefs (all); workspace rules (owner, admin) | All | A (in-app only) / B (email, SMS) | — |
| `/w/:ws/settings/privacy` | Retention, export, deletion log | Owner | A | Privacy |
| `/w/:ws/settings/audit` | Audit log | Owner, admin | A | — |
| `/w/:ws/settings/profile` | Name, language, password, sessions | Self | A | — |
| `/w/:ws/settings/billing` | Plan, meter, invoices | Owner | B | — |
| `/w/:ws/reports` | Reports | Owner, admin | Later (after pilot data) | Activity |
| `/b/:link` | Public request + booking + chat | Public | A | `/request/:slug` |
| `/m#key` | Manage booking | Holder of the link | A | `/manage-booking#key` |
| `/c/:link` | Chat widget (frameable) | Public | A | `/receptionist/:slug32` |
| `/ops/login`, `/ops/tenants`, `/ops/tenants/:id`, `/ops/audit` | Operator console | Platform admin | A | — |
| `/ops/interactions`, `/ops/health`, `/ops/support-access`, `/ops/usage` | Operator console | Platform admin | B | — |
| anything else | 404 page | — | A | `LegacyDentAi` catch-all |

Old URLs keep working through permanent client-side redirects for one milestone (`/workspace`, `/join-team`, `/forgot-password`, `/reset-password`, `/manage-booking`, `/request/:slug`, `/receptionist/:slug`). The fragment key is carried through the redirect. Existing iframe snippets pointing at `/receptionist/:slug` must keep working until B because owners may have pasted them.

`:link` stays the **random, revocable** link id from `intake_links` (today's `/request/:slug`), not a vanity business slug. A vanity slug can be added later as an alias.

`:ws` is the workspace slug (unique, URL-safe, derived from the business name at creation). The API resolves it **and** checks membership; it never trusts the slug alone.

### 5.7 Navigation

```mermaid
flowchart LR
  subgraph OwnerNav["Owner"]
    oh[Home] --> oi["Inbox (badge)"] --> ol[Leads] --> oc[Calendar] --> ok[Contacts]
    ok --> orx[Receptionist] --> os["Settings: Business · Team · Channels · Notifications · Privacy · Audit · Profile · Billing(B)"]
  end
  subgraph AdminNav["Admin"]
    ah[Home] --> ai["Inbox (badge)"] --> al[Leads] --> ac[Calendar] --> ak[Contacts]
    ak --> arx[Receptionist] --> as["Settings: Business · Team (staff) · Channels · Notifications · Audit · Profile"]
  end
  subgraph StaffNav["Staff"]
    sh[Home] --> si["Inbox (badge)"] --> sl[Leads] --> sc[Calendar] --> sk[Contacts]
    sk --> ss["User menu: Profile · Notifications · Language · Sign out"]
  end
  subgraph OpsNav["Platform admin"]
    t[Tenants] --> f["Failed interactions (B)"] --> h["Health (B)"] --> a[Audit] --> sa["Support access (B)"]
  end
```

Decisions (agree with blueprint §7 unless noted):
- **Desktop ≥1024 px:** left sidebar. Header: workspace name (switcher only when more than one membership), receptionist status pill (`Active`, `Paused`, `Not live`, `Issue`, plus `Simulated` in Milestone A). Pause/Resume in the pill popover for owner/admin; staff see the pill read-only.
- **Mobile <768 px:** bottom tabs Home · Inbox · Leads · Calendar · More. More = Contacts, Receptionist (owner/admin), Settings, user menu.
- **Inbox is the notification centre.** No bell, no notifications page.
- **No Tasks page.** Tasks appear on Home ("My tasks", with an assignee filter for owner/admin), in the Inbox detail, on the lead drawer and the Contact page. See "Disagreements" for why this overrides the BRIEF's mention of a Tasks page.
- **Tabs only inside a page** (Inbox views, lead table/board, Receptionist sections). Never as top-level navigation.
- **Settings** uses a left sub-nav; Staff reach only Profile and Notifications, from the user menu.
- **Breadcrumbs** only on nested pages (Contact page, Receptionist → Test/History, Settings sub-pages).
- **Command palette ⌘K and keyboard shortcuts:** later (after pilot). Each list has its own search in A.
- **Demo/mocked status:** a thin, persistent banner in Milestone A on the workspace: "Showcase mode: phone, SMS and email are simulated." Per-feature badges use the feature-status registry (`PRD-004`).

### 5.8 Feature prioritisation

Milestone A = local showcase (Ollama, real DB, fictional businesses). Milestone B = commercial pilot. "Later" = after 3 pilots run a month.

| Feature | Milestone | Business value / reason |
|---|---|---|
| Memberships, explicit owner, `/w/:ws` routes, capability catalogue | A | Every page and permission depends on it |
| Contacts + interactions + tasks + notes (unified record model) | A | The Inbox and Home cannot exist without it |
| App shell, sidebar, mobile tabs, FR/EN, design tokens | A | The product must look credible and work on a phone |
| Home (needs action, 4 KPIs, calls-per-day chart, upcoming, reasons) | A | The five-second answer is the core promise |
| Inbox list + detail + states + realtime | A | "The Inbox is the product" |
| Leads table + board + one-open-lead rule + CSV | A | The value metric owners pay for |
| Calendar week/day/list on the existing engine | A | Booking is one of the three jobs |
| Contacts + timeline | A | Repeat customers; GDPR erase entry point |
| Receptionist editor, templates (movers full, 4 basic), draft/publish/history/restore | A | Configuration without prompts is the differentiator |
| Test console (text; browser voice labelled "local preview") | A | Proves configuration changes behaviour |
| Chat widget + request/booking page + manage link, all on new routes | A | The only real external channels in A |
| **Simulated inbound call** (text-driven, runs the same post-call pipeline as a real call, marked `Simulated`) | A | Shows the phone flow end to end without telephony. Exercises the ingestion path Retell will use |
| Website import → draft facts | A | Fast setup story; uses local Ollama |
| Onboarding 6 steps with simulated go-live | A | Shows the full setup journey |
| In-app notifications (Inbox), email/SMS shown as "would send" previews | A | No fake sends; previews prove templates |
| Workspace audit log | A | Accountability for AI actions |
| Contact erasure + per-contact export + retention per type | A | Cheap now, expensive to retrofit |
| Operator console minimal (tenants, suspend, audit) | A | Demonstrates a multi-tenant platform; needed for B anyway |
| Showcase seed: 5 fictional workspaces with 30 days of data | A | The showcase is empty without it |
| Managed voice (Retell), French number, forwarding, transfers | B | Needs accounts, KYC and money |
| SMS/email confirmations, reminders, owner alerts | B | Needs providers, AF2M sender |
| Email verification before go-live | B | Only matters once real numbers are attached |
| Stripe, plans, trial, usage meter, message mode at cap | B | Billing unit not decided |
| Operator: failed calls, health, usage & cost, support access, incident mode | B | Only meaningful with real traffic |
| TOTP for operator | B | Mandatory before any real tenant data |
| Legal pages final, DPA, sub-processors | B | Needs legal review |
| Reports page, ⌘K, saved test scenarios, calendar sync, Slack/WhatsApp/Zapier/webhooks, 2FA for owners, round-robin, contact merge, renameable stages, magic link | Later | Valuable only with real usage data or customer demand |

### 5.9 Cut / defer list

**Cut (do not build; remove where present):**
1. Top-level tabs Overview, Activity, Requests, Conversations, Playground as destinations: merged into Home, Inbox and Receptionist → Test.
2. Separate Calls, Conversations, Requests, Notifications, Knowledge base, Phone numbers, Workflows and Tasks pages.
3. A notification bell / notification centre.
4. Role per job title (receptionist employee, support employee). Viewer/accountant role.
5. Customer accounts or a caller portal. A caller history page.
6. Exposing prompts, model names, temperatures, latency, per-call cost or tool payloads to tenants.
7. Sentiment scores, AI quality/coaching scores, average call duration as a KPI.
8. Flow/graph builders; a workflow builder page.
9. Multi-agent traces (router, evaluator, semantic cache) on any tenant screen. DentAi's `inspector/*` stays in the legacy app only.
10. Staff "delete within 24 h" exception (blueprint matrix row): staff mark Lost or cancel; deletion is owner/admin.
11. The legacy DentAi catch-all route on the Lunex app.
12. Live listen-in, barge-in, voice cloning, outbound AI calling, native mobile apps.

**Defer (later than B unless pilots ask):** Reports page, command palette, shortcuts, web push, calendar sync, contact merge, renameable stages and saved views, Slack/WhatsApp/Zapier/HubSpot, outbound webhooks UI, two-way SMS, multi-location, agency accounts, owner "advanced mode", owner 2FA, magic link and Google sign-in, ownership transfer UI (operator can do it in B), public vanity booking slugs, staff "mine only" restriction setting.

**Defer to B (explicitly not in A):** real phone, SMS, email beyond password reset, billing and usage meter, email verification, `ops` health/usage/support access/incident mode, subdomain split.

### 5.10 Inconsistencies found

**Within the blueprint**
1. Onboarding step 4 is labelled "Questions" (03 §13) but routed `/onboarding/availability` (01 §6, 03 §12.1). → Route `questions`; availability is part of that step.
2. Handled-call threshold: "calls under 10 s are excluded" (03 §12.12) vs "under 15 s" (04 §22). → Needs one number before billing (B). Recommend 15 s.
3. Home "Staff see their own work" (02 §8.1) vs matrix "Staff ✓ view Home" with an optional P1 restriction (01 §5). → Resolved in matrix row 1: personal blocks scoped, KPIs workspace-wide.
4. Settings → Privacy is "Owner" (02 §8.7) while the matrix lets admins erase a contact (01 §5). → Both true: erasure is on the Contact page (owner, admin); the Privacy settings page is owner only.
5. Inbox `⋯ Delete` on an interaction (02 §8.2) has no row in the permission matrix. → Owner, admin (row 4).
6. "Admin sees the same as Owner, except Billing" (01 §7) vs Team "Admin (staff only)" (02 §8.7). → Admin sees Team but can act on staff only.
7. 01 §4 places caller pages on `book.lunex.ai/b/:slug` with a business slug while the repo uses an unguessable revocable link id. → Keep the link id (§5.6).
8. 02 §8.0 says "Tasks page ✗" while 02 §8.1 KPI "À rappeler" needs somewhere to list all due tasks. → Home "My tasks" card with "show all" in place.
9. 01 §5 matrix lists "Phone numbers and forwarding" for the operator ✓, but 03 §16.3 says operator config changes need a config-scope grant. → Operator may change phone routing (an infrastructure action) without a content grant; it is logged and the owner is notified.

**Blueprint vs repository**
1. Sessions: blueprint 04 §17.3 says "today the raw token is the PK". The repo stores `token_hash(raw)` (L314). The column is named `token` but holds a digest. Only a rename is needed.
2. Team management: blueprint lets admins invite/remove staff; the repo is owner-only (L443–547) and `LunexTeam.jsx` L31 says so. → Adopt the blueprint (task for BE/SEC).
3. Lead CSV export: blueprint owner + admin; repo owner only (L776). → Adopt the blueprint.
4. Transcript deletion: repo owner only (L1122); blueprint is silent. → Owner + admin (row 4).
5. Appointment status: repo `'confirmed'`/`'cancelled'`; blueprint `booked`/`done`/`no_show`/`cancelled`. → Blueprint enum, migration maps `confirmed → booked`.
6. Lead statuses: repo `New, Qualified, Contacted, Booked, Converted, Lost` (`LunexWorkspace.jsx` L9); blueprint `new, contacted, visit_planned, quote_sent, won, lost` + `qualified` as a boolean. → Blueprint. Map `Qualified → new + qualified=true`, `Booked → visit_planned`, `Converted → won`.
7. Overview metric "Pending follow-ups" counts leads with status New/Qualified; blueprint "Follow-ups due" counts open due tasks + untouched leads older than 2 h. → Blueprint.
8. Workspace UI is English only; blueprint makes FR the default. → FR default, EN complete, in A.
9. Demo industries: repo has 6 sample businesses including "Studio Meridian" (generic consultation); blueprint has 5 industries + "other". → Keep 5 templates + "Other (generic)"; Studio Meridian becomes the "Other" demo.
10. `/readyz` requires Ollama today; blueprint wants that removed once Ollama is off the call path. In A Ollama *is* the path, so readiness keeps checking it until B.

**BRIEF vs blueprint**
1. BRIEF FE ownership lists a **Tasks** page; blueprint 02 §8.0 and 04 §18 explicitly reject a Tasks page. → I side with the blueprint (see Disagreements).
2. BRIEF: timestamps ISO-8601; blueprint 04 §17.3: UTC epoch seconds (and the repo uses epoch integers). → API JSON in ISO-8601, storage may stay epoch; BE to confirm.
3. BRIEF: API under `/api/v1/...`; blueprint `/w/:ws/...`; repo `/api/lunex/...`. → Proposal: `/api/v1/w/{ws}/...` for tenant routes, `/api/v1/public/...`, `/api/v1/ops/...`, `/api/v1/auth/...`, `/api/v1/me`.
4. BRIEF Milestone A wants real booking/reschedule/cancel and "staff workflows"; blueprint P0 assumes phone. → A uses chat, forms and the simulated call as inbound channels.

---

## 6. Required changes (product-level)

1. Replace the tab workspace with routed pages per §5.6 (FE).
2. Introduce memberships with explicit owner; admin manages staff; lead/contacts export for admin; interaction delete for admin (BE, SEC).
3. Introduce one capability catalogue and `GET /api/v1/me` returning `{user, memberships[], current_workspace, role, capabilities[]}` (PRD-001, BE).
4. Introduce `operators` (separate from users) and `/ops` (BE, SEC, FE).
5. Merge Requests and Conversations into the Inbox through the interaction model (BE, AI).
6. Move caller routes to `/b`, `/m`, `/c` with redirects (FE, SEC for framing).
7. Remove the legacy catch-all (AUD).
8. Add the feature-status registry and the showcase banner (PRD-004, FE).
9. Add the simulated inbound call path (VOX/AI).
10. FR default across the app (FE i18n, PRD-003 vocabulary).

---

## 7. Dependencies on other agents

| Need | Owner |
|---|---|
| `memberships`, explicit owner, `operators` table, RBAC enforcement reading the catalogue, `GET /api/v1/me` | BE |
| Router, layouts, guards that read capabilities, nav rendering from the nav manifest, redirects, 404 | FE |
| Sidebar, bottom tabs, status pill, badges for "Simulated / Not connected" | UX |
| Contact/interaction/lead/task data and APIs, workspace slug | BE |
| Simulated inbound call adapter (`provider = 'simulator'`) feeding the real ingestion pipeline | VOX (adapter) + AI (extraction) |
| Industry templates content and showcase seed data | WF (templates), ONB or QA (seed) |
| Framing rules for `/c/*`, session/operator isolation, 2FA for operators | SEC |
| Matrix conformance tests in CI | QA (with PRD-005 as spec) |
| Landing copy implementation for honesty pass | FE/UX (PRD-007 provides copy) |

---

## 8. Implementation tasks (summary)

Full detail in `_work/tasks-PRD.json`.

| ID | Title | Priority | Milestone | Phase | Deps |
|---|---|---|---|---|---|
| PRD-001 | Capability catalogue and role→capability matrix as one data file | P0 | A | 1 | BE: memberships |
| PRD-002 | Route and navigation manifest per surface and role (incl. legacy redirects) | P0 | A | 1 | PRD-001, FE: router |
| PRD-003 | Product vocabulary FR/EN: roles, stages, outcomes, statuses, reasons | P0 | A | 1 | FE: i18n infra |
| PRD-004 | Feature-status registry (connected / simulated / not connected) + `GET /me` exposure | P0 | A | 1 | PRD-001, BE |
| PRD-005 | Permission matrix conformance test (every endpoint × role) | P0 | A | 1 | PRD-001, BE RBAC, QA harness |
| PRD-006 | Staff scoping rules for Home and Inbox ("mine + unassigned") specification and acceptance tests | P1 | A | 2 | PRD-001, FE Home/Inbox |
| PRD-007 | Landing honesty pass: copy aligned to Milestone A capabilities | P1 | A | 7 | PRD-004 |
| PRD-008 | Showcase scenario script (Milestone A demo walkthrough) replacing `DEMO_GUIDE.md` | P1 | A | 7 | FE pages, seed |
| PRD-009 | Milestone A exit review against acceptance criteria | P0 | A | 7 | All A tasks |
| PRD-010 | Operator console scope cut: minimal `/ops` page inventory and capability list | P1 | A | 6 | PRD-001, BE operators |
| PRD-011 | Remove deprecated workspace tabs and old routes after redirect window | P2 | B | 7 | PRD-002, FE pages |
| PRD-012 | Milestone B pilot readiness review (scope, matrix, surfaces, cut list re-check) | P0 | B | 7 | All B tasks |
| PRD-013 | Workspace switcher and multi-membership product rules | P2 | A | 2 | BE memberships |

---

## 9. Risks and blockers

| Risk | Impact | Mitigation |
|---|---|---|
| Matrix drifts between server and UI | Staff see buttons that 403, or worse, endpoints that do not check | One catalogue (PRD-001) + conformance test (PRD-005) |
| Milestone A looks like a phone product with no phone | Misleading demo | Showcase banner, "Simulated" status pill, simulated-call badge, honesty pass (PRD-004, PRD-007) |
| Migration of existing roles breaks sign-in | Lockout | BE migration test with an old-schema fixture; owner explicit rows created for every `owners` row without `team_roles` |
| Old iframe snippets break when `/receptionist/:slug` moves | Owners' sites lose chat | Keep the old path as an alias through B |
| Scope creep from the blueprint's P0 into Milestone A (billing, SMS) | A never finishes | §5.8 table is the gate; anything B in A must be a labelled stub |
| Tasks with no home if a task is not linked to a lead/interaction/contact | Lost follow-ups | BE rule: a task must link to at least one of lead, interaction, contact (request to BE) |
| Same-origin operator console in A | Session confusion between operator and tenant | Separate cookie name and table; `/ops` refuses tenant sessions (request to SEC) |

Blockers: none for writing specs. Implementation of PRD-001/005 waits for BE memberships.

---

## 10. Acceptance criteria

1. Every route in §5.6 resolves, renders its page or a 404, and enforces the roles listed; old URLs redirect with the fragment preserved.
2. For each of owner, admin, staff, the sidebar shows exactly the items in §5.7 at 1280 px and 375 px.
3. A table-driven test proves each API endpoint returns 403 for every role lacking the capability and 2xx for every role holding it (PRD-005), and 404 for a member of another workspace.
4. `GET /api/v1/me` returns the capability list; the FE hides every control the list does not allow (spot-checked by E2E for staff: no Receptionist, no Settings except Profile/Notifications, no CSV export).
5. In Milestone A every external channel or provider in the UI shows its status from the registry; no button performs a fake send.
6. A staff member's Home needs-action list contains only items assigned to them or unassigned.
7. An operator account cannot sign in to `/w/*`, and a tenant session cannot open `/ops/*`.
8. The cut list items do not exist as pages or nav items (checked in the Milestone A exit review).
9. FR is the default UI language; all role names, stages, outcomes and statuses have FR and EN labels from PRD-003.

---

## 11. Estimated complexity

PRD work is mainly specification. Tasks: 13 (2 S data files, 1 M test, the rest S/M content and reviews). Roughly 6–8 developer-days including the two reviews. The page implementation work this document drives is estimated by FE/BE/UX.

## 12. Recommended implementation order

1. PRD-001 capability catalogue (with BE memberships), PRD-003 vocabulary, PRD-004 feature-status registry.
2. PRD-002 route/nav manifest (with FE router and shell).
3. PRD-005 conformance test as soon as RBAC lands; keep it in CI.
4. PRD-013 switcher rules, PRD-006 staff scoping (with Home/Inbox pages).
5. PRD-010 ops scope with BE operators.
6. PRD-007 landing pass, PRD-008 showcase script, PRD-009 Milestone A exit review.
7. In B: PRD-011 old route removal, PRD-012 pilot readiness review.

---

## 13. Disagreements with the blueprint

1. **Milestone A has no phone, so the "inbound call" in the showcase is simulated.** The blueprint's P0 assumes a live voice provider. Under the BRIEF's Milestone A, I add a *simulated inbound call* (typed caller turns through the same runtime and post-call pipeline, `channel='phone'`, `provider='simulator'`, visibly badged). Evidence: BRIEF Milestone A definition; blueprint 04 §18 lists the voice integration as P0. This keeps the Inbox, Home chart and lead flow demonstrable while staying honest.
2. **Test console records vs showcase records.** Blueprint 02 §14.4: test calls never create real records. I keep that. The simulated call is a *separate* action (owner/admin, Inbox or Receptionist → Test → "Simulate a customer call") that does create records, marked simulated. Reason: a showcase needs bookings to appear in Calendar from an AI conversation.
3. **Staff deletion exception removed.** Blueprint 01 §5 lets staff delete their own leads/appointments within 24 h. I cut it: it adds a time-window rule and an "own-created" tracking dependency for little value; staff can mark Lost or cancel.
4. **Operator console in Milestone A on the same origin.** Blueprint 03 §16 requires a separate origin with IP allow-list and TOTP. In A (local, fictional data) I put `/ops` on the same origin with a separate account table and cookie; the separate origin, TOTP and allow-list arrive in B before any real tenant data.
5. **Admin may delete interactions/transcripts** (repo: owner only; blueprint silent). Admins run the Inbox day to day.
6. **Settings → Channels** is a new sub-page not in the blueprint. In A the request link, booking page and chat widget need a home after "Business setup" disappears; in B the blueprint's Settings → Phone content joins it. One page for "how customers reach the receptionist" is simpler than Phone + a widget setting hidden in Receptionist.

**Disagreement with the BRIEF (not the blueprint):** the BRIEF lists a Tasks page among FE pages. The blueprint rejects it twice (02 §8.0, 04 §18 "A separate tasks page … duplicates the Inbox"). I keep the blueprint's decision and ask FE to build a Home "My tasks" card plus task panels in Inbox detail, lead drawer and Contact page instead. The lead should confirm.
