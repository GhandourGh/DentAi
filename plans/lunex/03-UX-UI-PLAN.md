# 03 · UX and UI plan (UX)

Owner: UX workstream. Status: planning, v1, 8 Dec 2026. Authoritative companions: [15-DESIGN-SYSTEM.md](15-DESIGN-SYSTEM.md) (tokens, components, display rules; wins on visual detail), [02-PRODUCT-ARCHITECTURE.md](02-PRODUCT-ARCHITECTURE.md) (sitemap, roles, permission matrix), blueprint [02-pages-and-design-system.md](../../reports/lunex-blueprint/02-pages-and-design-system.md) (page specs; cited as **BP §x**). Evidence tags: **[REPO]** seen in this repo, **[REC]** recommendation. No web research was used.

How to read the page specs: where BP already specifies a page, this file gives the BP section and records **only changes** (marked **Δ**). Pages BP does not specify (Tasks, Knowledge, Integrations, Onboarding, Ops, Manage booking, Widget) are specified in full. Component names are those of 15 §6. Strings are FR first, EN in parentheses where it matters. Page-level implementation belongs to FE (Phase 2 pages, shell) and ONB (onboarding, receptionist editor, knowledge); UX tasks (`_work/tasks-UX.json`) build tokens, theme and components only.

---

## 1. Current implementation assessment

- **Two unrelated visual systems** [REPO]. The marketing landing (`landing.css`, `Landing.jsx`, `HeroEqualizer.jsx`) is a coherent warm-charcoal + ember `#f8520f` + DM Sans identity. The app shell (`index.css`) still carries the legacy DentAi porcelain/navy/teal tokens, and `LunexWorkspace.jsx` borrows landing classes (`service-landing lunex-workspace`) with top-level pill tabs. Details in 15 §0.1.
- **Workspace IA is wrong for the product** [REPO]. Tabs Overview / Activity / Requests / Conversations / Appointments / Leads / Playground / Business setup / Team / Privacy are one component with ~20-input forms; English only; no drawers, no detail views, no empty/error discipline.
- **Component layer is tiny** [REPO]: `components/ui.jsx` (legacy DentAi helpers), `Dialogs.jsx`, a `Segmented` pattern; Radix, TanStack Table, sonner, cmdk, react-hook-form are **not installed** (`web/package.json` has only react, framer-motion, lucide-react, recharts, tailwind 4, vite 8).
- **Brand leaks**: `Brand.jsx` and `public/favicon.svg` are the DentAi tooth mark; two script fonts in `public/` are unreferenced.
- **Public pages** exist (`LunexIntake`, `LunexBooking`, `LunexReceptionist`, `LunexChat`, `LunexCalendarDownload`) in two code paths for the chat; they do not share a shell or the design tokens.
- **Positive**: recharts is present (used by `LunexAnalytics.jsx`), lucide icons are in use, DM Sans is self-hosted, reduced-motion and coarse-pointer rules exist in `index.css`.

## 2. Relevant repository files

`web/src/index.css`, `web/src/components/{ui.jsx,Dialogs.jsx,Brand.jsx,Sidebar.jsx,LunexWorkspace.jsx,LunexChat.jsx,LunexIntake.jsx,LunexReceptionist.jsx,LunexBooking.jsx,LunexCalendarDownload.jsx,LunexAnalytics.jsx,LunexTeam.jsx,HeroEqualizer.jsx,landing.css}`, `web/public/{favicon.svg,lunex-script.ttf,lunex-vibes.ttf,dm-sans.woff2}`, `web/vite.config.js`, `web/package.json`. Audit reference: `01-REPOSITORY-AUDIT.md`.

## 3. Existing functionality to preserve

Booking, reschedule, cancel flows and their copy intent (`LunexBooking`, `LunexCalendarDownload` .ics download); the streaming chat behaviour (`LunexChat`); team invite acceptance and password recovery flows; the landing's text demo; DM Sans and the ember identity; reduced-motion and 44 px coarse-pointer rules; the landing's `HeroEqualizer` (marketing only, untouched).

## 4. Missing functionality (UX view)

Everything in 15 §6 except the few primitives that exist; the app shell and sidebar; the dark/light theme switch; empty/loading/error patterns; drawers; data tables; kanban; calendar grid; transcript and audio player; charts with accessible fallbacks; the "mocked / not connected" honesty kit; the public-page shell; the operator chrome; a component gallery; an automated contrast and lint gate.

---

## 5. Proposed architecture

### 5.1 Principles that drive every page [REC]

1. **Home answers "what needs me now?" in five seconds; Inbox is where work happens.** No page exists to display data nobody acts on.
2. **Every number links to the list that produced it** and reconciles with it (same API query).
3. **Detail opens in a URL-addressable Drawer** over the list, never a new page (Contact page is the one exception).
4. **Status is colour + icon + word.** Ember means "act here".
5. **A control either works or is absent** (15 §9). Milestone A shows `Simulé` / `Non connecté` labels, never dead buttons.
6. **Every list implements five states**: first-use empty, filtered empty, loading skeleton, per-block error, populated. Each page below names the specific copy.
7. **Mobile is a design target, not a fallback**: owners and staff use phones between jobs. Table → card list, drawer → full-screen sheet, board → one column per screen.

### 5.2 Shell and navigation per role

Desktop ≥1024: `Sidebar` 232 px (collapsible to 56). Mobile <768: `MobileTabBar`. 768–1023: sidebar collapsed to icons by default. Shared elements: workspace name header (switcher only with >1 membership), `ReceptionistStatusPill`, `DemoBanner` in Milestone A, skip link, `Aide` entry in the user menu on every page (WCAG 3.2.6).

| Item (icon) | Owner | Admin | Staff | Notes |
|---|---|---|---|---|
| Accueil `house` | ✓ | ✓ | ✓ (personal blocks scoped) | Replaced by setup checklist until live |
| Inbox `inbox` + count badge | ✓ | ✓ | ✓ (default view "Assignés à moi") | Badge = items needing action for the viewer (danger-tint pill) |
| Prospects `kanban-square` | ✓ | ✓ | ✓ | "Leads" in EN |
| Agenda `calendar` | ✓ | ✓ | ✓ | "Calendar" |
| Contacts `users` | ✓ | ✓ | ✓ | |
| Réceptionniste `audio-lines` (secondary group) | ✓ | ✓ | hidden | Status dot when a section has a problem or unpublished changes exist |
| Rapports `chart-no-axes-column` | later | later | hidden | Not in nav until built |
| Paramètres `settings` (secondary group) | ✓ | ✓ (no Billing, no Privacy, Team = staff only) | hidden; **Profile and Notifications from the user menu** | Left sub-nav inside the page |
| Footer | UsageMeter (B) + UserMenu | UserMenu | UserMenu | UserMenu: profile, language FR/EN, theme, help, sign out |

Mobile tab bar: `Accueil · Inbox · Prospects · Agenda · Plus`. `Plus` sheet: Contacts, Réceptionniste (owner/admin), Paramètres (owner/admin), Profile, language, theme, help, sign out. Staff `Plus`: Contacts, Profile, Notifications, language, theme, help, sign out.

Operator console `/ops` has its own chrome (15 §12): top bar, no sidebar; left list nav Tenants · Audit (A), + Failed interactions · Health · Support access · Usage (B).

**Δ vs blueprint:** the blueprint lists "Tasks page ✗" and 02 agrees; the brief's task-ownership table still mentions a Tasks page. See §6.6 and the disagreement in §13: Tasks are a Home-hosted view, not a nav item.

### 5.3 Sitemap per surface (from 02 §5.6, unchanged)

Marketing · Account entry (`/login /signup /forgot /reset /join`) · Onboarding `/onboarding/:step` · Workspace `/w/:ws/{,inbox,leads,calendar,contacts,receptionist,settings/*}` · Caller pages `/b/:link`, `/m#key`, `/c/:link` · Operator `/ops/*`.

---

## 6. Page specifications

Common template for each page: **Purpose · Primary action · Layout · Components · Data · States (empty / loading / error / success) · Mobile · Accessibility**. The 15-§10 rules (focus ring, roving tabindex, one `h1`, landmarks, no colour-only status, 44 px coarse targets, 320 px reflow) apply to every page and are not repeated; only page-specific points are listed.

### 6.1 Home (`/w/:ws`) — BP §8.1, wireframe BP §9.1, my wireframe in §9.1

- **Purpose:** "Is the receptionist working, what came in, what needs me?" **Primary action:** the inline action of the first needs-action row.
- **Layout:** as BP §8.1 (single column, max 1080). Order: banner (receptionist issue or DemoBanner) → header → `À traiter (n)` → KPI row → chart → two columns (Prochains rendez-vous | Pourquoi les gens écrivent/appellent) → **Mes tâches** card (**Δ**, new) → usage footer (owner, B).
- **Components:** `Banner`, `PageHeader` (greeting h1 + period `Select`), `NeedsActionRow`, `StatTile`, `ChartFrame` + `StackedBarChart`, `HBarList`, `ChecklistCard` (pre-live), tasks list rows (`KeyValue`-less simple rows, §6.6), `UsageMeter`.
- **Δ vs BP (all recorded in §7):**
  1. KPI labels are **channel-neutral** in Milestone A because phone is simulated: `Conversations traitées`, `Prospects qualifiés`, `Rendez-vous réservés`, `À rappeler`. When a real phone number is live (B) the first tile reads `Appels traités` only if phone is >80 % of volume; otherwise it stays `Conversations`. Chart title `Conversations par jour` (15 §8).
  2. Simulated interactions (`Simulé`) are **excluded from KPIs** by default; in demo workspaces the DemoBanner states that figures are fictional.
  3. `Mes tâches` card added (PRD decision: tasks live on Home): up to 5 open tasks due today or overdue, assignee filter for owner/admin (`Moi | Tous`), inline `✓`, `Tout voir` opens the Tasks panel (§6.6).
  4. Staff: needs-action, tasks and upcoming scoped to mine + unassigned (matrix row 1); KPIs workspace-wide; no usage card.
- **Data:** one call `GET /home?period=` (BP §8.1) returning blocks independently so one failure does not blank the page.
- **States:** pre-live → `ChecklistCard` only (5 items from ONB §5.9; primary `Tester ma réceptionniste`). Live, zero data → "Aucune conversation pour l'instant. Testez votre réceptionniste pour voir un exemple arriver ici." (A) / "Appelez le 04 •• •• 12 34…" (B). Loading → skeleton tiles + fixed-height chart. Error → per-block `ErrorState`. Success → inline action completes the row (150 ms collapse) and the count decrements without reload.
- **Mobile:** banner → needs action → KPIs 2×2 → upcoming → tasks → chart (7 days max) → reasons.
- **A11y:** KPI tiles are links with visible focus and the definition in a Tooltip (also exposed as `aria-describedby`). Count updates announced in a polite live region ("3 éléments à traiter").

### 6.2 Inbox and conversation detail (`/w/:ws/inbox?view=&item=`) — BP §8.2, wireframes BP §9.2–9.3, mine in §9.2

- **Purpose:** triage and act on every interaction. **Primary action:** contextual inline action by outcome (BP §8.2 list). No page-level primary button.
- **Layout:** ≥1280: list 400 px + detail; 1024–1279: list + 640 Drawer; <768: list → full-screen Sheet with sticky action bar (BP §9.3). Detail body = left column (summary, collected details, transcript, notes) + 320 right rail (contact, lead, appointment, tasks, "Pourquoi cette réponse ?").
- **Components:** `ViewTabs` (À traiter · Assignés à moi · Tous · Indésirables), `SearchInput`, filters `Popover`/`Sheet`, `InboxRow`, `DataTable` bulk bar, `Drawer`, `SummaryCard`, `FieldGrid`/`InlineEdit`, `TranscriptView`, `AudioPlayer`, `OutcomeChip`, `Avatar`, `DropdownMenu`, `Toast`, `EmptyState`.
- **Δ vs BP:**
  1. **Simulated badge**: rows and detail from the simulated call or test show `Simulé` (info). Test-console interactions never appear here (BP §14.4).
  2. **Channel icons** follow the fixed map (15 §6.10); phone appears only if the interaction channel is phone/simulated-phone.
  3. `⋯ Supprimer` is owner/admin only (matrix row 4), `ConfirmDialog` explains transcript deletion is permanent.
  4. Audio player shows `Enregistrement désactivé` when off; **simulated calls have no audio**: the player is replaced by "Appel simulé — pas d'enregistrement".
  5. Inbox is also the notification centre: system events that need a person (failed transfer, failed booking, unanswered question) are rows with an outcome chip, not a separate list.
- **States:** empty `À traiter` → `done` EmptyState ("Tout est traité 🎉"); empty `Tous` pre-launch → "Aucune conversation. Testez votre réceptionniste →"; filtered empty → `Effacer les filtres`; loading 8 skeleton rows / summary skeleton; item 404 → "Cette conversation est introuvable ou a été supprimée." + back link; success of `Marquer traité` → collapse 150 ms + toast `Marqué comme traité · Annuler` 5 s + auto-advance; realtime new row fades in with `1 nouveau` pill if scrolled. Transcript missing (failed call) → `ErrorState` "Transcription indisponible" with diagnostic link (admin).
- **Mobile:** sticky bottom action bar `Rappeler` (`tel:`) + `Traité`; accordions for Informations / Rendez-vous / Transcription / Notes; swipe gestures are **not** used (hidden-gesture risk); row actions via `⋯`.
- **A11y:** list is a `listbox`-style roving tabindex (↑/↓, Enter opens, Esc closes and returns focus to the row); unread conveyed by weight **and** `aria-label` "non lu"; needs-action dot has text label; transcript turns are a labelled list; audio keyboard: Space, ←/→ 5 s; click-to-seek has a keyboard "Aller à 0:47" button per turn (focusable on turn focus).

### 6.3 Leads: table and Kanban (`/w/:ws/leads?view=table|board&lead=`) — BP §8.3, wireframe BP §9.4

- **Primary action:** `+ Prospect`. **Components:** `SegmentedControl` (Tableau | Kanban), `DataTable`, `KanbanBoard`, `LeadCard`, `StageBadge`, `Drawer` with `Tabs` (Aperçu | Activité), lost-reason `Dialog`, `DropdownMenu` (Exporter CSV, owner/admin).
- **Δ vs BP:**
  1. Stage labels and template relabelling per WF (`visit_planned` shown as `Visite planifiée` / `Visite du lieu` / `RDV atelier`). `Qualifié` is a **badge** (`qualification_status`), not a stage (WF §5.3).
  2. Lost reasons list comes from the template (WF §5.3: 8 base keys), not the BP's 5.
  3. Won dialog: optional value and reason; if future appointments exist: "Conserver les rendez-vous ?" Lost dialog: reason required, note required for `Autre`, checkbox "Annuler les rendez-vous et prévenir le client" checked by default.
  4. **Stale suggestion** inline in table and card: `Sans activité depuis 31 j · Marquer perdu ?` (never automatic).
  5. Stage colours are neutral (15 `StageBadge`): Won = success, Lost = neutral. Board value sums are labelled "estimation".
  6. Kanban: Won/Lost columns do not exist; they leave the board after 24 h and live in the table with a stage filter.
- **States:** empty → "Les prospects apparaissent ici quand votre réceptionniste qualifie une conversation. Vous pouvez aussi en créer un." + `+ Prospect`. Filtered empty. Error per view. Drop rejected by server (invalid transition 409) → card snaps back + toast with the reason in words ("Un prospect gagné doit d'abord être rouvert").
- **Mobile:** table → card list (name, service, stage + 2 fields); board = one column per screen with snap scroll and a `SegmentedControl`-style column header; "Déplacer vers…" menu replaces drag.
- **A11y:** Kanban keyboard drag (Space, arrows, Space) with live announcements ("Claire Dubois déplacée vers Contacté, position 2 sur 3"); column headers are `h2`; `aria-grabbed` is **not** used (deprecated), use a described-by instruction; alternative "Déplacer vers…" menu on every card (WCAG 2.5.7).

### 6.4 Contacts and Contact page (`/w/:ws/contacts`, `/contacts/:id`) — BP §8.5

- **Primary action:** `+ Contact`. **Components:** `DataTable`, `SearchInput` (search-first, focused by `/`), `Breadcrumbs`, `FieldGrid`, `Timeline`, `ViewTabs`-style chips (Tout · Appels/Conversations · Notes · Rendez-vous · Messages), `ConfirmDialog` for GDPR erase.
- **Δ vs BP:** (1) `Appeler` uses `tel:` and logs a `call_attempt` only after the user returns (no assumption of dial success); (2) `Envoyer un SMS` is **absent** in A (not "disabled"); in B appears only if SMS is connected; (3) `Supprimer (RGPD)` is a `ConfirmDialog` explaining what is erased (owner/admin only, matrix row 11) and what is kept (audit pseudonymised); typing the contact's name is **not** required (reserved for workspace deletion); (4) simulated outbound messages show in the timeline with `Simulé` and the exact text (15 §9); (5) masked caller-ID contact flagged `Numéro masqué`.
- **States:** empty → "Les contacts sont créés automatiquement à chaque conversation. Vous pouvez aussi en ajouter un." Timeline empty → "Aucune interaction pour l'instant." 404 → "Ce contact est introuvable ou a été supprimé."
- **Mobile:** list → cards; Contact page stacks identity block above timeline, `À venir` pinned first.
- **A11y:** timeline is a list with day headings (`h3`); expandable transcripts use disclosure buttons with `aria-expanded`.

### 6.5 Calendar (`/w/:ws/calendar?view=week|day|list&date=&appt=`) — BP §8.4

- **Primary action:** `+ Rendez-vous`. **Components:** `SegmentedControl` (Semaine | Jour | Liste), date navigator (`IconButton`s + `DateInput`), team-member filter (`Select` multi), `WeekGrid`, `EventBlock`, appointment `Drawer`, `Dialog` for the "Prévenir le client ?" choice, `Popover` for new-slot creation.
- **Δ vs BP:** (1) appointment states use the **blueprint enum** `booked · done · no_show · cancelled`; cancelled events are struck through and ink-3; (2) the cancel dialog's "Prévenir le client" checkbox reads `Prévenir le client (message simulé)` in A, with the preview of the exact text, since SMS/email are not real; (3) drag-to-move **also** has a keyboard path: select event → `Reprogrammer` in drawer or Enter on a focused event, then arrow keys move by 30 min with a live announcement (2.5.7); (4) timezone label `(heure de Lyon)` whenever workspace tz ≠ browser tz; (5) `✦` marker for receptionist-booked events with Tooltip; (6) event type colours limited to the 3-colour set of 15 §6.6; (7) a `Disponibilités` link in the page header goes to Réceptionniste → Rendez-vous (the availability source).
- **States:** empty week "Aucun rendez-vous cette semaine." + `+ Rendez-vous`; conflict toast "Sam a déjà une visite de 10:00 à 11:00." (event snaps back); loading grid skeleton; error `ErrorState` with retry; success of reschedule → toast with Undo.
- **Mobile:** defaults to `Liste` grouped by day; week/day available; tap an empty slot not used (create via `+`).
- **A11y:** grid is `role="grid"` with day columns; each event is a button with a full text label ("Visite, Claire Dubois, mercredi 10 décembre 10:00–10:45, Sam, réservé par la réceptionniste"); closed-hour hatching has a text legend; current-time line `aria-hidden`.

### 6.6 Tasks — **Δ new; not a nav item** (decision, see §13 and `_work/notes-UX.md` D-UX-1)

- **Purpose:** show and complete follow-ups ("Rappeler Claire avant jeudi", "Confirmer monte-meuble"). The PRD/blueprint cut a standalone Tasks page because it would sit empty; the brief and the task list still expect a tasks surface. **Resolution [REC]:** one `TasksList` composite used in four places: (1) Home `Mes tâches` card (≤5 rows), (2) Inbox detail right rail, (3) Lead drawer, (4) Contact page `À venir`. Home's `Tout voir` opens a **Tasks panel**: a 640 px `Drawer` at `?panel=tasks` over Home with filters (`Moi | Tous` for owner/admin, `En retard | Aujourd'hui | À venir | Terminées`), grouped by due day, bulk `Marquer terminé`. **If the lead decides a full page is wanted, the same component mounts at `/w/:ws/tasks` with no redesign**, and a nav item `Tâches` (`list-checks`) is added after Calendar.
- **Primary action:** `+ Tâche` (Dialog ≤3 fields: titre, échéance, assigné ; optionally linked contact/lead preselected from context).
- **Row anatomy:** checkbox (`✓`) · title · linked contact/lead chip · due date (danger text + `triangle-alert` icon + word "en retard" if overdue, warning for today) · assignee `Avatar`. Types from WF: `first_contact`, `callback`, `follow_up`, manual.
- **Data:** tasks list endpoint with `assignee`, `status`, `due` filters (BE). **States:** empty → done EmptyState "Aucune tâche en retard." (first-use: "Les rappels créés par votre réceptionniste ou votre équipe apparaissent ici."); loading 5 skeleton rows; error per block; success: completing collapses the row, toast with Undo. Auto-cancelled tasks (lead won/lost) appear under `Terminées` with "annulée : prospect perdu".
- **Mobile:** panel = full-screen Sheet. **A11y:** checkbox label is the task title; completion announced; due-state conveyed by text, not colour.

### 6.7 Receptionist editor (`/w/:ws/receptionist`, `/test`, `/history`) — BP §8.6 + §14, wireframes BP §9.5–9.6; schema ONB 09 §5.10

- **Purpose:** configure the receptionist without writing prompts. **Primary action:** `Publier (n)` (disabled with tooltip "Aucune modification à publier" when no diff). Secondary `Tester`.
- **Layout:** page header (title, `ReceptionistStatusPill`, version meta `v7 publiée le 3 déc.`, Tester, Publier) + `SectionNav` (9 sections of BP §14.2, **Knowledge integrated as the "Questions fréquentes et sources" section**, see §6.8) + form column (max 720). `StickySaveBar` is **not** used here: edits **autosave to the draft** (ONB 09 §5.8) and the header shows `Modifications non publiées : n ●`. Test console and History are sub-routes with `Breadcrumbs` (Réceptionniste › Test).
- **Components:** `SectionNav` (status dots with text), `FormSection`, `Field`, `SortableList` (qualification questions, FAQ), `RuleRow` (transfers/urgences), voice selector as `RadioGroup` cards with preview `IconButton`, `DiffList` in publish `Dialog` (560 wide), `Stepper`-free; history uses `DataTable`-lite list with `Voir · Comparer · Restaurer`; test console uses `TranscriptView`-like chat + right panel `Ce que Lunex a compris` + scenario chips + `VoiceLevel` (voice).
- **Δ vs BP:**
  1. **Draft/published banner**: when a draft differs from published, an `info` Banner at top: "Vous modifiez un brouillon. Les conversations en cours utilisent la v7." with `Abandonner le brouillon` (ConfirmDialog).
  2. **Publish dialog** lists changes in words (`DiffList`); blocking validation errors jump to the section and focus the field; soft test gate "Testez d'abord" with secondary `Publier sans tester`.
  3. **Concurrency 409** (ONB §5.8): `Banner` "Quelqu'un d'autre a modifié ce brouillon · Recharger".
  4. **Test console in A**: chat is real; the voice button is **absent**, replaced by a `NotConnectedPanel`-style line "Test vocal : disponible avec la téléphonie (non connecté)" (15 §9). If VOX ships the local Web Speech preview, it carries `Aperçu local — ce n'est pas la voix réelle`. `VoiceLevel` appears only when real audio exists.
  5. Test results footer states "Ce test ne crée aucun prospect ni rendez-vous réel." and test conversations list "conservées 7 jours".
  6. Voice previews and greeting disclosure are locked-text patterns: the AI disclosure sentence is a read-only chip with `lock` icon and legal tooltip; only the wording around it is editable.
  7. "Mode avancé" is **absent** for tenants (cut list item 6).
- **States:** section incomplete → `◐` + text "incomplet"; problem → `⚠` + message with jump link. History empty (first publish pending) → "Aucune version publiée. Publiez pour mettre votre réceptionniste en ligne." Loading section skeleton. Error saving a section → inline `InlineAlert` on that section with `Réessayer`; the draft is never silently lost (dirty state kept locally).
- **Mobile:** `SectionNav` becomes a top `Select`/sheet list; publish button in a sticky bottom bar; test console single column with the "Ce que Lunex a compris" panel as a collapsible section under the chat. Editing the receptionist on mobile is supported but not optimised (long forms), tracked as an open question.
- **A11y:** section dots have text equivalents; `SortableList` keyboard reorder with live announcements; voice preview buttons labelled "Écouter Léo — calme"; test chat transcript polite live region.

### 6.8 Knowledge (section "Questions fréquentes et sources" of the Receptionist) — **Δ new spec**

BP and PRD fold knowledge into Receptionist (no standalone page); user request lists it separately; spec'd here as a **section with its own anchor and deep link** `/receptionist#knowledge` (and `?section=knowledge`). **Primary action:** `Ajouter une question`; secondary `Importer depuis mon site`, `Ajouter un document`.
- **Layout (single column in the editor):** (1) **Knowledge meter** `UsageMeter`-style: "Léo connaît par cœur 4 200 / 6 000 caractères ; le reste est consulté à la demande." (ONB §5.6) with Tooltip explaining; (2) **Questions sans réponse** card (from W13 loop; hidden when empty) listing questions callers asked that the receptionist could not answer, each with `Ajouter la réponse` (opens FAQ editor prefilled) and `Ignorer`; (3) **FAQ** `SortableList` rows (Q, A, source chip, enabled `Switch`), duplicate warning inline; (4) **Sources** table: type icon (website, PDF, DOCX, text), name/URL, size, status `ConnectionBadge`-style (`Prêt`, `Analyse en cours`, `Erreur`), last sync, `Resynchroniser`, `Supprimer`.
- **Import review** (shared with Onboarding step 2, built once): modal-less full-width review list of proposals grouped by type (services, FAQ, zone, horaires-suggestion), each item with checkbox, editable value, and an **evidence quote** ("Source : /tarifs — « Monte-meuble à partir de 180 € »") with link to the source page. Prices without a quoted amount arrive as `Sur devis`. Nothing reaches the draft until `Appliquer (n)`.
- **States:** empty → "Ajoutez les réponses aux questions que vos clients posent le plus. Importez-les depuis votre site en une minute." + `Importer depuis mon site`. Import running → progress with pages read count, cancel; import failed → `ErrorState` with reason in words ("Ce site est une application sans texte lisible. Collez le texte ou ajoutez un document.") ; scanned PDF → "Ce PDF est une image ; collez le texte." Budget exceeded → `warning` InlineAlert, not blocking.
- **Mobile:** FAQ rows stack Q above A; sources become cards. **A11y:** import review is a form with grouped checkboxes (`fieldset/legend`); evidence quotes are blockquotes with source links; progress is `role="progressbar"` with text.
- **Not reused:** the legacy `web/src/components/knowledge/*` visualiser (embedding map) is dev-only DentAi and must not appear (cut list 9).

### 6.9 Settings (`/w/:ws/settings/*`) — BP §8.7

- **Layout:** `SectionNav` left (≥1024) / `Select` top (mobile), one `FormSection`-based form per sub-page, `StickySaveBar` when dirty, max 1080. Sub-pages for A: Entreprise · Équipe · Canaux · Notifications · Confidentialité (owner) · Journal · Mon profil; B: Téléphone · Facturation; later: Intégrations (§6.10).
- **Δ vs BP / PRD:** (1) **Canaux** replaces BP "Téléphone" in A: request link, booking page toggle, chat widget snippet with `CopyButton` and live preview, QR code later; phone and forwarding appear in B and in A render as one `NotConnectedPanel` ("Le numéro de téléphone sera activé avec le pilote commercial.") with **no** buttons; (2) **Facturation** in A is a single `NotConnectedPanel`; hidden for admin; (3) **Notifications** in A: in-app only; email/SMS columns show `Simulé`/absent; "would send" previews are previews, not sends; (4) **Équipe**: admin sees staff only, role change and promote controls hidden for admin; invite dialog (email, role `Équipe`/`Responsable`) with copyable invite link when email is not connected (A); (5) **Journal**: filterable `DataTable` (acteur : user / réceptionniste / support Lunex; action; cible), receptionist entries use the `audio-lines` avatar; (6) **Confidentialité**: retention selects with consequence text, export, deletion log, support-access toggle (owner only).
- **States:** save success → toast "Enregistré"; validation errors inline with summary at top when ≥2; leave-with-unsaved → ConfirmDialog; forbidden sub-page by URL → 404-style "Vous n'avez pas accès à cette page." (never reveals existence of owner-only features to staff beyond that).
- **Mobile:** `Select` sub-nav; `StickySaveBar` becomes bottom sticky above the tab bar. **A11y:** `Switch` rows use label-left; destructive actions at page bottom in a "Zone sensible" `h2` section with `danger` buttons (outline), never in primary position.

### 6.10 Settings → Intégrations (later, INT) — **Δ new spec**

Absent from navigation until INT delivers at least one working integration (A: control absent, not "bientôt"). When present: **Layout:** card grid (2 columns) of integrations, each card = name, one-line value ("Recevoir chaque nouveau prospect dans Slack"), `ConnectionBadge`, `Connecter`/`Configurer`. First P1 set per PRD: Google/Outlook calendar, Slack, outbound webhook, HubSpot. **Detail:** `Drawer` with fields, `Tester l'envoi` (shows the exact payload sent and the response status, never secrets), event checklist (which events trigger: `lead.created`, `appointment.booked`…), delivery log table (time, event, status, `Renvoyer`). Secrets are masked after save (`••••` + `Remplacer`), webhook signing secret revealed once with `CopyButton`. **States:** none connected → EmptyState "Aucune intégration connectée. Lunex fonctionne sans elles ; elles envoient vos données vers vos outils." ; failing delivery → `danger` Banner on the card and a Home `needs-action` row for owner/admin ("Webhook Slack : 12 échecs"). **Roles:** owner/admin. **Mobile:** single column cards, drawer → sheet. **A11y:** delivery log is a table with text statuses.

### 6.11 Onboarding (`/signup`, `/onboarding/:step`) — ONB 09 §5.2–5.3 own the flow; UX rules here

- **Purpose:** from signup to a first working test conversation in under 5 minutes (ONB target p50 5:00). **Primary action:** one `primary` button per step (`Continuer`). Layout: **no sidebar**; centred column 720 max (forms), top bar with wordmark + `Enregistré` indicator + `Quitter` (saves, returns later) ; `Stepper` of 6 (Entreprise · Import · Réceptionniste · Questions et rendez-vous · Test · Mise en ligne), clickable backwards only. Step titles use `display` type.
- **Per step, UX rules (fields are ONB's):**
  1. **Entreprise:** industry as 6 selectable tiles (movers, garage, home services, venue, real estate, other) with icon + one-line description; city; optional website. Tiles are a `RadioGroup` (arrow keys), not links. Business name prefilled, editable.
  2. **Import:** progress list ("Page /tarifs lue…") with a visible escape `Continuer, on vous montrera les résultats` after 20 s; results use the **shared import review** (§6.8). Skippable with no website: step is bypassed, not shown empty.
  3. **Réceptionniste:** greeting preview card, name, 4 voice cards with preview buttons, languages. "Accept defaults" step: single primary button; every field editable inline.
  4. **Questions et rendez-vous:** pre-filled qualification list (`SortableList`, required `Switch`) and availability summary sentence "Visite de 45 min, du lundi au vendredi, 9 h–18 h" with `Modifier`.
  5. **Test:** the Test console in embedded form (chat + scenario chips + "Ce que Lunex a compris"); first reply received unlocks `Continuer` (milestone `first_test_ok`); `Passer à plus tard` secondary link.
  6. **Mise en ligne:** ONB §5.9 checklist as `ChecklistCard`; in A the activation is labelled **"Mise en ligne simulée"** with copy "Votre réceptionniste sera active sur votre lien de chat et votre page de réservation. Le téléphone sera connecté avec le pilote commercial." Success state: celebratory but quiet (check icon, `Aller à l'accueil`), no confetti.
- **States:** autosave failure → inline `warning` "Non enregistré · Réessayer"; crawl failure → `InlineAlert` + manual route; returning user resumes at last step with toast "Reprise là où vous vous étiez arrêté".
- **Mobile:** same single column; Stepper collapses to "Étape 3 sur 6" + progress bar; primary button sticky at the bottom.
- **A11y:** step title is the `h1` and receives focus on step change (announced); Stepper has `aria-current="step"`; redundant entry (3.3.7) forbidden: business name, city and language are never asked twice; password field allows paste, `autocomplete="new-password"`.

### 6.12 Platform admin / Ops console (`/ops/*`) — 02 §5.5, 15 §12

- **Chrome:** permanent top bar in `char-950` with `shield` + "Lunex Ops", environment tag (`local`/`staging`/`prod`, prod in danger tint), operator menu. Left list nav inside content: Tenants · Audit (A); + Failed interactions · Health · Support access · Usage (B). Support-access **warning banner** whenever tenant content is visible (15 §12).
- **A pages:**
  - **Tenants** (`DataTable`): name, plan/status `Badge` (`Actif`, `En essai`, `Suspendu`, `Pas en ligne`), created, last activity, setup checklist progress `3/5`, open failures count. Search, status filter. Row → tenant detail.
  - **Tenant detail:** header (status, owner email), cards: checklist, usage this period (numbers + `UsageMeter` in B), recent failures list (A: failed interactions summary only, **no content**), channels state, support-access grants list. **Actions:** `Suspendre` / `Reprendre` (`ConfirmDialog` with mandatory reason `Textarea`, logged; owner notified), `Demander un accès support` (B).
  - **Audit:** filterable operator audit table (when, operator, action, tenant, reason), append-only; no delete controls.
- **States:** empty tenants → "Aucun espace pour l'instant."; suspended workspace row shows `pause` icon + word; failure to load → per-block `ErrorState`. Content of a tenant is **never rendered** without an active grant: the detail shows "Contenu masqué — demandez un accès support" placeholders.
- **Mobile:** operator console is desktop-first; tables become scrollable cards; no operator emergency action requires desktop (pause must work on a phone).
- **A11y:** environment tag has text; banner `role="status"`; tables with captions.

### 6.13 Customer Manage-booking page (`/m#key`) — 15 §11, PRD §5.2

- **Purpose:** let a customer see, reschedule or cancel one booking, or reach a person, without an account. **Primary action:** `Choisir un autre créneau`; secondary `Annuler le rendez-vous`; tertiary `Appeler [entreprise]` (`tel:`).
- **Layout:** no app chrome; business name (logo P1) header; single column ≤480 px, `public-body` 16 px, 44 px controls; states on one screen: **Summary card** (type, date/time in the business timezone with explicit label "heure de Lyon", address with map link for on-site visits, who, business phone) → actions → footer "Propulsé par Lunex · Confidentialité".
- **Flows:** *Reschedule:* date `DateInput`-style list of available days → slot buttons (grid of 44 px time chips, grouped matin/après-midi) → confirm screen "Déplacer le rendez-vous au jeudi 11 déc. à 14:30 ?" → success screen with `Ajouter à mon calendrier` (.ics, existing `LunexCalendarDownload` [REPO]). *Cancel:* single `Dialog` "Annuler ce rendez-vous ? Vous pouvez aussi le déplacer." with optional reason select, confirm danger button, success screen offering rebooking. No account, no history, no other bookings.
- **States:** valid link → summary; **link invalid/expired/revoked** → "Ce lien n'est plus valide. Appelez [entreprise] au 04… ou écrivez-nous." (no hint whether it ever existed); booking already cancelled → "Ce rendez-vous est annulé." + `Prendre un nouveau rendez-vous` if booking page enabled; **too late to change** (lead-time rule) → "Ce rendez-vous est dans moins de 24 h. Appelez-nous pour le modifier." with the phone; no available slots → "Aucun créneau disponible dans les 14 prochains jours. Demandez à être rappelé." with `Demander un rappel` (creates a callback task); loading skeleton; network error → inline retry; success states are text + check icon (live region polite).
- **Mobile is the main target.** Time chips wrap 3 across; sticky confirm button; safe-area padding.
- **A11y/privacy:** key stays in the URL fragment (not sent to analytics); `<title>` generic ("Gérer mon rendez-vous"); `lang` follows link language (FR/EN switch in header); **no CAPTCHA**; rate limiting is server-side; page sets `noindex`.

### 6.14 Embeddable chat widget (`/c/:link`, iframe) and request page (`/b/:link`) — 15 §11

- **One shared chat component** (PRD §5.2). **Widget layout:** header with business name + `AI` disclosure ("Assistant virtuel de Déménagements Martin"), message list, composer (`Textarea` auto-grow, send `IconButton` labelled "Envoyer"), footer "Propulsé par Lunex · Confidentialité". Launcher (host-page snippet) is a 56 px circular button bottom-right with `message-circle`, label "Discuter avec nous", opens a panel 380×600 (full-screen on <480). The launcher script sets `title` on the iframe.
- **Request page `/b/:link`:** same business header; options **Discuter** (embedded chat), **Prendre rendez-vous** (if booking enabled: service → date → slot → contact details → confirm → success with manage link), **Laisser un message** (form: nom, téléphone/email, besoin; consent text). Success screen shows the manage link and, in A, the "Message de confirmation (simulé)" preview.
- **Messages:** assistant bubbles on `surface-2`, customer on `brand-tint`; **no ember fill bubbles**; tool results (booking confirmation) render as a `KeyValue` card inside the thread; typing indicator is a static "Léo écrit…" text with `aria-live` (no bouncing dots under reduced motion).
- **Handoff:** persistent link "Parler à une personne / Être rappelé" opens the callback form; business closed → "Nous sommes fermés. Laissez-nous vos coordonnées pour être rappelé."; paused receptionist → "Le chat est indisponible. Laissez un message." (request form still works).
- **States:** link revoked/unknown → "Ce lien n'est plus disponible." ; error mid-conversation → inline retry "Message non envoyé · Réessayer" and the text is kept; rate-limited → "Trop de messages. Réessayez dans une minute."; loading first greeting → skeleton bubble; disclosure always visible.
- **Mobile:** panel full-screen with safe-area; composer stays above the keyboard (`visualViewport`).
- **A11y:** message list `role="log"` with `aria-live="polite"`; focus moves to the composer on open and returns to the launcher on close; iframe has a descriptive `title`; Esc closes the panel; target sizes ≥44; contrast verified for the business accent (15 §11).

---

## 7. Metrics allowed on Home (and only these)

Rule: a metric is allowed if (a) it has one-sentence definition shown in a tooltip, (b) it links to the exact list that produced it, (c) a person can act on it, and (d) it reconciles with that list (same query). Everything else goes to Reports (later) or the Ops console.

| Metric | Definition (A) | Click target | Notes |
|---|---|---|---|
| **Conversations traitées** | Interactions answered by the receptionist in the period, excluding spam and tests (`Simulé` excluded unless demo workspace). Threshold: calls ≥15 s, chats ≥1 visitor message (PRD recommendation 15 s) | Inbox → Tous, period filter | Delta vs previous equal period; arrow + text, coloured only when direction is clearly good |
| **Prospects qualifiés** | Leads created in the period with qualification `qualified` (WF §5.5) | Leads, created filter | |
| **Rendez-vous réservés** | Appointments created by the receptionist in the period; sublabel "39 % des demandes réservables" only if bookable-request count ≥ 10 | Agenda, list view filtered | Percentage hidden below 10 to avoid noisy ratios |
| **À rappeler** | Open tasks due by today + untouched leads older than SLA (WF §5.9, default 2 h) | Home `À traiter` / Tasks panel | Warning tint above 0 if overdue (icon + word) |
| *Pipeline estimé* (optional) | Open qualified leads × average job value; hidden until average job value is set; always labelled "estimation" | Leads | Never shown as revenue |
| Chart `Conversations par jour` | Stacked ≤3 series: Prospect/RDV · Info donnée · À rappeler (15 §8.5 palette) | Inbox filtered to the clicked day | Footnote "n indésirables exclus" |
| `Pourquoi les gens écrivent/appellent` | Top 5 `reason` from the template taxonomy | Inbox filtered by reason | Hidden below 5 conversations total |
| Needs-action list, Prochains rendez-vous, Mes tâches | Lists, not metrics | respective drawers | ≤5 rows + "Tout voir" |
| Usage meter (owner, **B only**) | `312 / 500` conversations handled this cycle | Settings → Facturation | Neutral <80 %, warning ≥80, danger ≥100 |

**Not allowed on Home:** average duration, sentiment, "AI resolution rate", cost per interaction, tokens, latency, transfer rate, revenue, per-staff leaderboards, "calls today" vanity counters, any gauge or donut, any metric without a click target. **Mocked data rule:** in demo workspaces every figure is fictional and the DemoBanner says so; figures in a non-demo workspace are never padded.

---

## 8. Shared patterns (apply to all pages)

- **Empty/error copy formula:** one sentence of what will appear + how it gets there + one action. Errors: what failed + retry; never "Une erreur est survenue" alone.
- **Destructive actions:** `ConfirmDialog` with consequence sentence; reversible actions use toast Undo instead of a dialog.
- **Loading:** skeleton for pages, `Spinner` only inside buttons; > 8 s shows "C'est plus long que d'habitude" inline on long jobs (import, publish).
- **Realtime:** SSE-driven inserts never move content under the cursor: new rows enter at top with pill when the user has scrolled or has a row focused.
- **URL state:** view, filters, selected item and drawer are in the query string (FE); Back closes the drawer.
- **Language:** FR default, EN complete; every control label must fit +30 %.
- **Persistent honesty (A):** `DemoBanner`, `Simulé`/`Non connecté` badges, `NotConnectedPanel` per 15 §9.

---

## 9. Wireframes (the five most important screens)

Notation: `[x]` button, `( )` radio, `{ }` select, `●` unread/needs action, `✦` AI-created. Widths are conceptual.

### 9.1 Home, owner, desktop, Milestone A (live, demo workspace)

```
┌ SIDEBAR 232 ┐┌───────────────────────────────────────────────────────────────────────────┐
│ Déménagements││ ⓘ Espace de démonstration — données fictives. Téléphonie et SMS simulés. │
│ Martin       ││   Ce qui est simulé                                                       │
│ ● Active     ││ Bonjour Alex                                              { 7 derniers j }│
│              ││ Mardi 8 décembre · Réceptionniste active depuis 26 jours                  │
│ ⌂ Accueil    ││ ┌ À traiter (4) ───────────────────────────────────────────────────────┐ │
│ ▣ Inbox  (4) ││ │ ☎ Claire Dubois · Devis T3 Lyon 3e → Villeurbanne · il y a 12 min     │ │
│ ▦ Prospects  ││ │                                              [Rappeler]  [✓]          │ │
│ ▤ Agenda     ││ │ ↪ 06 •• •• 77 03 · Transfert échoué, urgence fuite · il y a 40 min    │ │
│ ☺ Contacts   ││ │                                              [Rappeler]  [✓]          │ │
│              ││ │ ? Marc Lefèvre · « Faites-vous le garde-meuble ? » · il y a 2 h       │ │
│ ─────────── ││ │                                  [Ajouter la réponse]    [✓]          │ │
│ ♪ Réception- ││ │                                       Tout voir dans l'Inbox →        │ │
│   niste      ││ └──────────────────────────────────────────────────────────────────────┘ │
│ ⚙ Paramètres ││ ┌Conversations ┐┌Prospects     ┐┌Rendez-vous    ┐┌À rappeler ────────┐ │
│              ││ │traitées      ││qualifiés     ││réservés       ││                   │ │
│ ─────────── ││ │ 86  ↑ 12 %   ││ 23  ↑ 4      ││ 9 · 39 %      ││ 4 · ⚠ 1 en retard │ │
│ (A) Forfait  ││ └──────────────┘└──────────────┘└───────────────┘└───────────────────┘ │
│  — (B only)  ││ ┌ Conversations par jour ───────────────────────────────────────────────┐│
│ Alex Martin ▾││ │ ▇   ▆   ▇   ▅   ▇   ▂   ▁     ■ Prospect/RDV ■ Info ■ À rappeler      ││
│              ││ │ lun mar mer jeu ven sam dim   12 indésirables exclus                  ││
│              ││ └───────────────────────────────────────────────────────────────────────┘│
│              ││ ┌ Prochains rendez-vous ───────┐┌ Pourquoi les gens écrivent ───────────┐ │
│              ││ │ mer. 10:00 Visite · C. Dubois││ Demande de devis   ███████ 41         │ │
│              ││ │ jeu. 14:30 Visite · R. Haddad││ Question tarif     ███ 18             │ │
│              ││ └──────────────────────────────┘└───────────────────────────────────────┘ │
│              ││ ┌ Mes tâches (3) ─────────────── { Moi | Tous } ───────── Tout voir → ──┐ │
│              ││ │ ☐ Confirmer monte-meuble · Claire D. · jeu.                  (SD)     │ │
│              ││ │ ☐ Rappeler Inès M. · ⚠ en retard · hier                      (AM)     │ │
│              ││ └──────────────────────────────────────────────────────────────────────┘ │
└──────────────┘└───────────────────────────────────────────────────────────────────────────┘
Pre-live: everything below the greeting is replaced by ChecklistCard "Mettre en ligne 3/5" + [Tester ma réceptionniste].
```

### 9.2 Inbox with conversation detail (≥1280), Milestone A

```
┌SIDEBAR┐┌ Inbox ───────────────────┐┌ Claire Dubois  06 12 34 42 18   {Assigné : Sam ▾} ───────┐
│       ││ [À traiter 4][À moi 2]   ││ Conversation simulée · aujourd'hui 14:32 · 3 min  [Reporter ▾][✓ Traité][⋯]│
│       ││ [Tous][Indésirables]     ││ ┌ Résumé ✦ IA ───────────────────┐ ┌ Contact ──────────────────┐ │
│       ││ 🔍 Rechercher…  [Filtres]││ │ Claire déménage un T3 du 4e sans│ │ Claire Dubois · 06 12 …   │ │
│       ││ ─────────────────────── ││ │ ascenseur vers Villeurbanne le  │ │ Français · 1ʳᵉ fois       │ │
│       ││ ● Claire Dubois     14:32││ │ 14 févr. Visite réservée mer.   │ ├ Prospect ─────────────────┤ │
│       ││   Devis T3 Lyon→Villeurb.││ │ 10 déc. 10:00.                  │ │ {Visite planifiée ▾}      │ │
│       ││   [Prospect][RDV réservé]││ │ Prochaine étape : confirmer le  │ │ Déménagement T3 · ≈1 800 €│ │
│       ││   [Simulé] ☎ 3 min  (SD) ││ │ monte-meuble avant la visite.   │ │ Ouvrir le prospect →      │ │
│       ││ ● 06 •• •• 77 03    13:52││ │ Signaler une erreur             │ ├ Rendez-vous ──────────────┤ │
│       ││   Transfert échoué       ││ └─────────────────────────────────┘ │ mer. 10 déc. 10:00 · Sam  │ │
│       ││   [À rappeler]           ││ ┌ Informations recueillies ───────┐ │ [Modifier] [Annuler]      │ │
│       ││ ● Marc Lefèvre      12:40││ │ Départ   Lyon 3e, 4e s. asc.  ✎ │ ├ Tâches ───────────────────┤ │
│       ││   « Garde-meuble ? »     ││ │ Arrivée  Villeurbanne         ✎ │ │ ☐ Confirmer monte-meuble  │ │
│       ││   [Question sans réponse]││ │ Budget   — non demandé          │ │ [+ Tâche]                 │ │
│       ││   Nadia B.          hier ││ └─────────────────────────────────┘ ├ Pourquoi cette réponse ? ▸┤ │
│       ││   [Formulaire]           ││ ┌ Transcription ──── 🔍 Rechercher ┐ └───────────────────────────┘ │
│       ││                          ││ │ Appel simulé — pas d'enregistrement│                              │
│       ││                          ││ │ Réceptionniste  Bonjour, Démé…  │                               │
│       ││                          ││ │ Claire  Je voudrais un devis…   │                               │
│       ││                          ││ │ 📅 Visite réservée mer. 10:00   │                               │
│       ││                          ││ ┌ Note interne… @mention [Ajouter]┐                               │
└───────┘└──────────────────────────┘└──────────────────────────────────────────────────────────┘
Primary inline action by outcome appears at the top of Résumé: [Rappeler] (lead / callback / transfer failed), [Répondre au client]+[Ajouter la réponse à la base] (unanswered).
Mobile: list → full-screen sheet; sticky bar [📞 Rappeler][✓ Traité]; sections as accordions.
```

### 9.3 Receptionist editor with Knowledge section and publish dialog

```
Réceptionniste  ● Active · v7 publiée le 3 déc.         [ Tester ]  [ Publier (3) ]
ⓘ Vous modifiez un brouillon. Les conversations en cours utilisent la v7.  [Abandonner le brouillon]
┌ Sections ───────────────┐┌─────────────────────────────────────────────────────────────┐
│ ● Identité et voix      ││ Questions fréquentes et sources            Enregistré ✓      │
│ ● Accueil               ││ Léo connaît par cœur  [██████░░░░] 4 200 / 6 000 caractères  │
│ ● Votre entreprise      ││ ┌ Questions sans réponse (2) ──────────────────────────────┐│
│ ● Services et tarifs    ││ │ « Faites-vous le garde-meuble ? » · 1×   [Ajouter la réponse] [Ignorer] ││
│ ◐ Questions fréquentes ◂││ └──────────────────────────────────────────────────────────┘│
│ ◐ Qualification   ⚠ 1   ││ FAQ (8)                              [Importer depuis mon site]│
│ ● Rendez-vous           ││ ⠿ Quels sont vos tarifs ?          ✓ actif  Source : /tarifs │
│ ● Transferts/urgences   ││ ⠿ Faites-vous les week-ends ?      ✓ actif                   │
│ ● Notifications         ││ [+ Ajouter une question]                                     │
│ ─────────────────────── ││ Sources                                                      │
│ Historique des versions ││ 🌐 demenagements-martin.fr   Prêt · 12 pages  [Resynchroniser]│
│                         ││ 📄 tarifs-2026.pdf           Prêt · 1,2 Mo     [Supprimer]    │
└─────────────────────────┘└─────────────────────────────────────────────────────────────┘
        ┌ Publier la version 8 ─────────────────────────────────────┐
        │ 3 changements                                              │
        │ Tarif « Monte-meuble » : ~~150 €~~ → 180 €                 │
        │ Nouvelle question : « Objets lourds ou fragiles ? »         │
        │ Règle supprimée : « Mot urgent → transférer à Alex »        │
        │ ⚠ Vous avez modifié les transferts : testez d'abord.        │
        │ [Tester maintenant]            Publier sans tester  [Publier]│
        └───────────────────────────────────────────────────────────┘
```

### 9.4 Manage booking, mobile 375 px (customer, no account)

```
┌─────────────────────────────┐
│ Déménagements Martin        │
│ FR | EN                     │
├─────────────────────────────┤
│ Votre rendez-vous           │
│ ┌─────────────────────────┐ │
│ │ ✔ Visite technique      │ │
│ │ mer. 10 déc. · 10:00    │ │
│ │ (heure de Lyon) · 45 min│ │
│ │ 12 rue Paul Bert, Lyon  │ │
│ │ Avec Sam · Plan ↗       │ │
│ └─────────────────────────┘ │
│ [ Choisir un autre créneau ]│  ← primary, 44 px
│ [ Annuler le rendez-vous   ]│  ← secondary
│ [ ☎ Appeler l'entreprise   ]│  ← link
│ [ Ajouter à mon calendrier ]│
├─────────────────────────────┤
│ Propulsé par Lunex ·        │
│ Confidentialité             │
└─────────────────────────────┘
 Reschedule screen: day list ▸ time chips [09:00][09:45][10:30] (3/row) ▸ sticky [Confirmer le jeudi 11 déc. 14:30]
 Invalid link: "Ce lien n'est plus valide. Appelez Déménagements Martin au 04 78 •• •• ••."
```

### 9.5 Onboarding step 2 → 5 (import review and first test), desktop

```
lunex.ai                         Enregistré ✓                                       [Quitter]
(1 Entreprise)─(2 Import)─(3 Réceptionniste)─(4 Questions et RDV)─(5 Test)─(6 Mise en ligne)

 Voici ce que nous avons trouvé sur demenagements-martin.fr                (display 28/34)
 12 pages lues · 9 informations proposées. Décochez ce qui est faux, modifiez ce qui doit l'être.
 ┌ Services et tarifs ──────────────────────────────────────────────────────────────────┐
 │ ☑ Monte-meuble — à partir de [ 180 ] €   Source : /tarifs « Monte-meuble à partir de 180 € »│
 │ ☑ Déménagement T1–T5 — sur devis          Source : /services                         │
 │ ☐ Garde-meuble — 40 €/mois                Source : /services « … » (ne s'applique pas)│
 ├ Questions fréquentes ─────────────────────────────────────────────────────────────────┤
 │ ☑ Faites-vous les week-ends ? → Oui, sur réservation.      Source : /faq             │
 ├ Horaires (suggestion) : Lun–Ven 8h–19h                          [Utiliser ces horaires]│
 └──────────────────────────────────────────────────────────────────────────────────────┘
                                                            [ Retour ]  [ Appliquer 7 et continuer ]

 … step 5 Test:
 ┌ Testez Léo ───────────────────────────────┬ Ce que Lunex a compris ─────────────────┐
 │ Scénarios : [Devis][Tarif][Urgence][Anglais]│ Raison : Demande de devis               │
 │ Léo : Bonjour, Déménagements Martin…       │ Départ ✓  Arrivée ✓  Date —              │
 │ Vous : [ Je voudrais un devis pour un T3… ]│ Outils : vérifier_dispo → 3 créneaux      │
 │ Test vocal : disponible avec la téléphonie │ Ce test ne crée aucun prospect réel.     │
 │ (non connecté)                             │                                          │
 └───────────────────────────────────────────┴──────────────────────────────────────────┘
                                         Passer à plus tard         [ Continuer ] (après 1re réponse)
```

---

## 10. Required changes

1. Replace legacy DentAi tokens in `index.css` with the 15 token set; keep landing CSS untouched (marketing keeps its own variables).
2. Add dependencies (decision D-UX-3, FE/lead to confirm): Radix primitives (or Base UI), `@tanstack/react-table`, `sonner`, `cmdk` (later), `react-hook-form` + resolver optional, `@dnd-kit/core` for Kanban/SortableList (keyboard sensor). Recharts stays for the stacked bar only.
3. Create `web/src/ui/{primitives,composites,charts}` and `web/src/styles/tokens.css`; retire `components/ui.jsx` after FE migrates pages.
4. Replace brand assets (wordmark, favicon, remove tooth mark).
5. Public pages adopt the `PublicShell` (light default).
6. A dev-only gallery `/__ui`.
7. Contrast tests and a lint rule against raw hex/arbitrary colour values.

## 11. Dependencies on other agents

| Needs | From | For |
|---|---|---|
| i18n infrastructure and locale/timezone providers | FE | Format helpers (UX-005), all strings |
| App shell, routing, URL-state, auth guards, API client | FE | Sidebar wiring, Drawer URL sync, role-based nav from `GET /me` capabilities |
| Capability catalogue | PRD / BE | Nav visibility, hidden actions |
| Home/Inbox/Leads/Calendar/Contacts/Tasks panel pages | FE | Consume UX components |
| Onboarding, Receptionist editor, Knowledge, publish/history, test console pages | ONB | Consume UX components; own flows and copy fields |
| Inbox/lead/appointment/task/outcome enums and label maps (template-driven stage names, lost reasons, outcome → chip) | WF / BE | `OutcomeChip`, `StageBadge` data contract |
| Real-time events (`interaction.created`) | FE / BE | `InboxRow` insertion pattern |
| Integrations screens and delivery log data | INT | §6.10 |
| Ops console pages and endpoints | SEC / BE / FE | §6.12 |
| Chat runtime component and streaming | AI / FE | Widget (§6.14) |
| Test harness for axe/visual snapshots on `/__ui` | QA | Gallery consumption |

## 12. Implementation tasks (summary)

30 tasks, all UX-owned, in `_work/tasks-UX.json`. Page-level work is FE/ONB/INT/SEC.

| ID | Title | Pri | Milestone | Deps |
|---|---|---|---|---|
| UX-001 | Colour tokens (primitives, semantic, light/dark) | P0 | A | — |
| UX-002 | Type, space, radius, elevation, motion tokens and base styles | P0 | A | UX-001 |
| UX-003 | Theme mechanism (no-flash, system default, setting) | P0 | A | UX-001 |
| UX-004 | Icon map module and lucide verification | P0 | A | — |
| UX-005 | Locale-aware format helpers | P0 | A | FE i18n |
| UX-006 | Button family, DropdownMenu, CopyButton | P0 | A | UX-002 |
| UX-007 | Field, Input, Textarea, Select, Combobox | P0 | A | UX-002 |
| UX-008 | Checkbox, Radio, Switch, SegmentedControl, SearchInput | P0 | A | UX-007 |
| UX-009 | PhoneInput, MoneyInput/NumberInput, Date/Time inputs, DateRangePicker | P1 | A | UX-007, UX-005 |
| UX-010 | Dialog, ConfirmDialog, Popover, Tooltip | P0 | A | UX-006 |
| UX-011 | Drawer and Sheet | P0 | A | UX-010 |
| UX-012 | Toast, Banner, InlineAlert, Spinner | P0 | A | UX-006 |
| UX-013 | EmptyState, Skeleton, ErrorState, ProgressBar/UsageMeter, honesty kit | P0 | A | UX-006 |
| UX-014 | Badge, OutcomeChip, StageBadge, Avatar, Kbd | P0 | A | UX-004 |
| UX-015 | Navigation parts: Tabs, Breadcrumbs, Pagination, Stepper, SectionNav, PageHeader | P0 | A | UX-006 |
| UX-016 | Sidebar, NavItem, MobileTabBar, shell pieces | P0 | A | UX-015, UX-014 |
| UX-017 | DataTable | P0 | A | UX-008, UX-013 |
| UX-018 | Form composites: FormSection, StickySaveBar, InlineEdit/FieldGrid, SortableList, RuleRow | P0 | A | UX-007, UX-011 |
| UX-019 | Data-display composites: StatTile, KeyValue, Timeline, SummaryCard, NeedsActionRow, ChecklistCard, DiffList, TasksList rows | P0 | A | UX-014 |
| UX-020 | InboxRow, LeadCard, KanbanBoard | P0 | A | UX-014, UX-028 |
| UX-021 | Calendar components (WeekGrid, EventBlock, day/list) | P0 | A | UX-014 |
| UX-022 | TranscriptView and AudioPlayer | P1 | A | UX-014 |
| UX-023 | Charts: ChartFrame, StackedBarChart, HBarList | P0 | A | UX-001 |
| UX-024 | VoiceLevel | P2 | A (B for real audio) | UX-001 |
| UX-025 | PublicShell and accent validator | P0 | A | UX-002 |
| UX-026 | Ops chrome | P1 | A | UX-016 |
| UX-027 | Component gallery `/__ui` | P1 | A | all components |
| UX-028 | A11y utilities (SkipLink, live region, roving tabindex, reduced motion, focus scroll-padding) | P0 | A | UX-002 |
| UX-029 | Brand assets: wordmark, favicon, remove DentAi mark | P1 | A | UX-001 |
| UX-030 | Contrast test and token lint rule | P1 | A | UX-001 |

## 13. Risks and blockers, disagreements

**Risks:** (1) dependency additions (Radix, TanStack, dnd-kit) need a lead decision (D-UX-3); (2) FR strings 20–30 % longer overflow dense rows (mitigated by +30 % rule and gallery EN/FR check); (3) Tailwind v4 `@theme` override of semantic colours under `[data-theme]` must be verified in the build (UX-001 spike); (4) lucide icon names may differ in v1.84 (UX-004); (5) recharts accessibility is weak, so charts are wrapped with hidden tables and focusable marks, HBarList is HTML; (6) `ink-3` on `surface-3` fails 4.5:1, enforced by UX-030; (7) mobile editing of the Receptionist is long-form-heavy.

**Disagreements / flags for the lead:**
1. **Tasks page.** The BRIEF assigns a Tasks page to FE; blueprint 02 §8.0 and PRD reject it. UX adopts the PRD: `TasksList` on Home (+ drawer panel `?panel=tasks`), Inbox rail, Lead drawer, Contact page. One component, mounts as a page if the lead overrules; no redesign. Needs a lead decision.
2. **Knowledge as a page.** The request lists Knowledge as a page; blueprint/PRD say a Receptionist section. UX spec'd it as a deep-linkable section, not a nav item.
3. **Home KPI "Appels traités".** Renamed channel-neutral `Conversations traitées` in A because phone is simulated; chart title likewise (already so in 15 §8). Blueprint KPI names return in B if phone dominates.
4. **KPI tooltips and threshold** use the PRD-recommended 15 s handled-call threshold (not 10 s).
5. **Palette.** Token names differ from blueprint §11.9 (15 §1) and `--chart-3` is ink not amber (15 §8.5); blueprint chart spec said amber for "à rappeler". Reason: ember/amber adjacency under colour-vision deficiency.
6. **Autosave vs StickySaveBar** in the Receptionist: autosave to draft (ONB) instead of the blueprint's dirty save bar; StickySaveBar used in Settings only.
7. **Kanban cards drag** gets mandatory keyboard and menu alternatives (blueprint only said "drag").

## 14. Acceptance criteria

- Every page in §6 renders at 375, 768, 1280, 1536 px without horizontal page scroll; FR and EN complete; no label clipped at +30 % text length.
- Every component in 15 §6 appears in `/__ui` in all states, both themes, both locales, and passes axe with no serious violations.
- All token pairs in 15 §2.2 meet their stated contrast ratio in the automated test; no raw hex or arbitrary colour in `web/src/` outside `tokens.css` and `landing.css` (lint passes).
- With `prefers-reduced-motion`, no transition or animation runs; state changes are instant.
- Keyboard-only walkthrough of Inbox (open, act, close, focus restored), Leads (move card), Calendar (reschedule) succeeds.
- A Milestone A workspace shows no control that does nothing; every simulated or unconnected feature is labelled.
- Manage-booking page: invalid, expired, cancelled, too-late and no-slot states all reachable and tested.

## 15. Estimated complexity

Design-system implementation (30 tasks): ≈ 3 S, 17 M, 10 L → about 35–40 engineer-days for one coding agent, parallelisable after UX-001/002. Page specs add no UX build effort (FE/ONB).

## 16. Recommended implementation order

1. UX-001, 002, 003, 004, 028 (foundations, parallel).
2. UX-006, 007, 008, 010, 012, 013, 014 (primitives FE needs first for the shell).
3. UX-011, 015, 016 (shell and navigation) → FE can build the app shell.
4. UX-017, 018, 019, 023 (tables, forms, display, charts) → FE Home/Inbox/Leads.
5. UX-020, 021, 022 (inbox/lead/kanban/calendar/transcript) → FE Phase 2 pages.
6. UX-005, 009 (formats and special inputs) — needed by step 4 in practice; start with 005 early.
7. UX-025, 026, 029, 024 (public, ops, brand, VoiceLevel).
8. UX-027, 030 continuously, final gate before milestone A demo.
