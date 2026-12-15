# 15 · Lunex design system (authoritative)

Owner: UX workstream (prefix `UX`). Status: planning, v1. Companion to [03-UX-UI-PLAN.md](03-UX-UI-PLAN.md).

This file is the single source for tokens, components and display rules. If a page spec, a task or the blueprint disagrees with this file, this file wins for visual and interaction details and the conflict is logged in `_work/notes-UX.md`. Based on blueprint `02-pages-and-design-system.md` §10–11 and the repository as of 8 Dec 2026. Evidence tags: **[REPO]** seen in this repo, **[DOC]** vendor docs, **[REC]** recommendation.

---

## 0. Identity: what Lunex looks like today, and what we keep

### 0.1 The current identity, exactly [REPO]

The strongest identity in the repo is the marketing landing (`web/src/components/Landing.jsx`, `landing.css`, `HeroEqualizer.jsx`):

| Element | Exact value | Where |
|---|---|---|
| Background ("paper") | `#100e0c` warm charcoal | `landing.css` `--paper` |
| Panel | `#1b1715` | `--panel` |
| Stroke | `#3a2b23` (landing), `#77503c` (outline buttons, inputs) | `--stroke`, `.service-outline` |
| Accent ("ember") | `#f8520f` | `--ember` |
| Text on ember | `#1d0d06` | `.service-primary` |
| Primary text | `#fff8f1` cream; `#fff1e8` for hero sub copy | `.service-landing`, hero `p` |
| Muted text | `#c4b8af` | `--muted` |
| Light ember text | `#ff955f` (kickers, demo labels) | `.service-demo-header` |
| Typeface | DM Sans variable 400–700, self-hosted `/dm-sans.woff2`, `font-display: swap` | `index.css` |
| Display type | 500 weight, `letter-spacing: -.035em`, `line-height 1.1`, hero `clamp(2.65rem, 5.6vw, 80px)`, `text-wrap: balance` | hero `h1`, section `h2` |
| Wordmark | the text `lunex.ai` in ember, DM Sans 500, `-.035em`, `clamp(1.7rem, 3vw, 2.4rem)` | `.service-brand` |
| Buttons | 44 px min height, radius 9 px (999 px pills in hero/nav), weight 650, ember fill with `#1d0d06` text; outline = `#77503c` border on `#1b1411da` | `.service-primary/.service-outline` |
| Signature motion 1 | **Orbiting conic border**: a registered `@property --service-border-angle` animates a conic-gradient ember highlight around pill borders, 7 s linear infinite, disabled with reduced motion | nav pill, hero kicker |
| Signature motion 2 | **Ember block equaliser**: a canvas of square blocks in 11 rows, colour ramps from 46 % to 100 % ember, speech-like sine motion, soft reflection below the baseline, paused off-screen and with reduced motion | `HeroEqualizer.jsx` |
| Ambient | Three radial ember glows (`#f8520f13`, `…11`, `…0d`) and two blurred, slowly drifting glow blobs (17 s / 21 s) | `.service-landing`, `.service-ambient-glow` |
| Details | 4 px cream "corner ticks" on capability cards; gradient ember hairline borders (`#f8520f9c → #3a2b23`) | `.service-capability` |
| Radii | 9 (buttons), 14–18 (panels), 22–28 (marketing cards, nav pill) | landing.css |

The app (`index.css`) carries a second, **legacy DentAi** token set: porcelain `#fcfbf9`, linen `#f5f3ef`, sand `#ece8e1`, line `#e3dfd8`, strong `#c9c4ba`, navy text `#10233b`, teal accent `#0a6b66`, red `#a8281f`, amber `#855000`, focus ring teal. The current Lunex workspace (`LunexWorkspace.jsx`) ignores it and reuses the dark landing panels (`service-landing lunex-workspace`), with top-level tabs rendered as buttons. The favicon (`public/favicon.svg`) and `Brand.jsx` are still the **DentAi tooth mark in navy/teal**. Two script fonts (`lunex-script.ttf`, `lunex-vibes.ttf`) are shipped in `public/` but **not referenced by any CSS** (dead assets).

### 0.2 What the app keeps (the Lunex signature)

1. **Ember `#f8520f` as the one brand accent**, used for action and identity only (primary button, active nav marker, focus ring, receptionist-live dot, first chart series, the brand wordmark).
2. **Warm charcoal dark theme** derived 1:1 from the landing (`#100e0c` / `#1b1715` / cream text `#fff8f1` / muted `#c4b8af`), so switching from marketing to the app in dark mode feels like the same product.
3. **Warm neutral light theme** (porcelain/linen/sand ramp, already in the repo) with warm near-black ink `#1c1916` instead of DentAi navy.
4. **DM Sans** with **tight negative tracking on large type** (−0.02 em at 20 px, −0.025 em at 28 px) — the landing's −0.035 em scaled down for UI sizes.
5. **Ember-on-dark text pairing** `#1d0d06` on ember (never white on ember: 3.21:1, fails).
6. **The block equaliser, made functional**: the `VoiceLevel` component (§6.9) reuses the square-block, ember-ramp language as a *real* audio-level meter in the Test console and the onboarding test call. It never animates without audio.
7. **The orbit border, used once**: an orbiting ember border on the `LiveCallPill` while a test call or a live call is connected (reduced motion: static ember border). Nowhere else in the app.

### 0.3 What the app drops

Teal as a second accent, navy text, ambient glows, gradient hairlines, corner ticks, radii above 12, uppercase letter-spaced kickers, script fonts, photos and illustrations, the decorative equaliser. These stay on marketing (`landing.css`) only. The DentAi tooth mark must not appear anywhere in Lunex (task UX-029).

---

## 1. Token architecture

Three layers [REC]:

1. **Primitives** — raw palette values (`--ember-500`, `--charcoal-900` …). Never used directly in components.
2. **Semantic tokens** — role-based, themed (`--color-canvas`, `--color-ink-2`, `--color-brand` …). Components use only these. Defined once for light and overridden under `[data-theme="dark"]`.
3. **Component tokens** — only where a component needs a value not covered (e.g. `--row-h-inbox`). Kept in the component's CSS block.

Implementation: Tailwind v4 `@theme` in `web/src/styles/tokens.css`. Tailwind v4 utilities reference CSS variables at runtime, so overriding `--color-*` under `[data-theme="dark"]` re-themes every utility without a `dark:` variant [DOC: Tailwind v4 theme variables].

**Naming change vs the blueprint (§11.9):** the blueprint names `--color-bg` and `--color-text`. In Tailwind v4 that yields `text-text`, `bg-bg` and collides conceptually with legacy names. We use `canvas`, `surface`, `ink`, `line`, giving `bg-canvas`, `text-ink-2`, `border-line`. Values are unchanged unless noted.

Theme selection: `<html data-theme="light|dark">`, set before first paint by an inline script reading `localStorage['lunex.theme']` (`light | dark | system`, default `system` → resolves via `prefers-color-scheme`; **light if no preference**). The user setting lives in Settings → Profile and in the user menu.

---

## 2. Colour

### 2.1 Primitives

```
ember-50  #fff0e8   ember-500 #f8520f   ember-600 #d64a0e   ember-700 #c43f0a   ember-950 #1d0d06
ember-300 #ff955f   ember-400 #ff7a3d   ember-900 #3a1d10
warm-0    #ffffff   warm-25 #fcfbf9 (porcelain)  warm-50 #f5f3ef (linen)  warm-100 #ece8e1 (sand)
warm-150  #e3dfd8   warm-200 #c9c4ba   warm-400 #8f857c   warm-450 #8a817a   warm-500 #736c64
warm-600  #5a544d   warm-900 #1c1916
char-950  #100e0c   char-900 #1b1715   char-850 #231e1b   char-800 #2e2724   char-700 #3a2f2a
char-600  #55463e   char-500 #7a6f66   char-400 #95887e   char-300 #c4b8af   cream #fff8f1
```

### 2.2 Semantic tokens

Contrast measured with the WCAG 2.x relative-luminance formula (script in `_work/notes-UX.md` §e). "Text" pairs need 4.5:1; "non-text" (borders that identify a control, focus rings, chart marks, icons that carry meaning) need 3:1.

| Token | Light | Dark | Use | Measured contrast |
|---|---|---|---|---|
| `--color-canvas` | `#fcfbf9` | `#100e0c` | App background | — |
| `--color-surface` | `#ffffff` | `#1b1715` | Cards, drawers, table body, popovers | — |
| `--color-surface-2` | `#f5f3ef` | `#231e1b` | Hover row, table header, input fill (dark), sidebar (light) | — |
| `--color-surface-3` | `#ece8e1` | `#2e2724` | Selected row, pressed, segmented control track | — |
| `--color-line` | `#e3dfd8` | `#3a2f2a` | Dividers, card borders (decorative) | decorative, exempt |
| `--color-line-strong` | `#c9c4ba` | `#55463e` | Table header bottom rule, kanban column outline | decorative, exempt |
| `--color-line-input` **(new)** | `#8f857c` | `#7a6f66` | Borders of inputs, selects, checkboxes, radios, switches (unchecked) | 3.61:1 on white · 3.64:1 on `#1b1715` ✓ |
| `--color-ink` | `#1c1916` | `#fff8f1` | Primary text | 17.5:1 · 18.3:1 |
| `--color-ink-2` | `#5a544d` | `#c4b8af` | Secondary text, labels | 7.47:1 · 9.17:1 |
| `--color-ink-3` | `#736c64` | `#95887e` | Meta, placeholder, timestamps | 5.17 white / 4.67 surface-2 / 4.24 surface-3 ✗ · 5.17 / 4.79 |
| `--color-brand` | `#f8520f` | `#f8520f` | Primary button fill, active nav bar, focus ring, live dot, chart series 1 | as non-text: 3.38 white, 3.27 canvas ✓ · 5.26 dark ✓ |
| `--color-brand-hover` | `#d64a0e` | `#ff6a2a` | Primary button hover | — |
| `--color-on-brand` | `#1d0d06` | `#1d0d06` | Text and icons on ember | 5.58:1 ✓ |
| `--color-brand-ink` | `#c43f0a` | `#ff7a3d` | Links and brand-coloured text on surfaces | 5.17 white, 4.65 on brand-tint · 6.87 / 5.94 ✓ |
| `--color-brand-tint` | `#fff0e8` | `#3a1d10` | Active nav background, "Prospect" chip | — |
| `--color-success` / `-tint` | `#1f7a4d` / `#e6f4ec` | `#4cc38a` / `#12301f` | Booked, won, verified, connected | 4.69 · 6.46 ✓ |
| `--color-warning` / `-tint` | `#855000` / `#fbf3e3` | `#f0b54a` / `#33250b` | Overdue, needs attention, 80 % usage, unanswered question | 6.05 · 8.09 ✓ |
| `--color-danger` / `-tint` | `#a8281f` / `#fbf0ee` | `#ff6b5e` / `#3a1412` | Failed, urgent, destructive, outage | 6.29 · 5.83 ✓ |
| `--color-info` / `-tint` | `#1d5fa8` / `#e8f0fa` | `#7cb4ff` / `#11233a` | System info, "not connected" notices, chat channel | 5.62 · 7.42 ✓ |
| `--color-scrim` | `rgb(28 25 22 / .40)` | `rgb(0 0 0 / .60)` | Dialog/drawer backdrop | — |

**Rule:** `--color-ink-3` must not be placed on `--color-surface-3` (4.24:1). Selected rows therefore render meta text in `--color-ink-2`.

### 2.3 Colour rules

1. **Ember means "act here" or "this is Lunex".** Never status, never decoration, never large fills (no ember cards, no ember headers). One ember (primary) button per view.
2. **Ember is never text on a light surface** (3.38:1). Brand-coloured text uses `--color-brand-ink`.
3. **Status = colour + icon + word.** Never colour alone (WCAG 1.4.1).
4. Status colours are reserved: success / warning / danger / info only mean what the table says. A "Won" lead is success; a "Lost" lead is **neutral**, not danger (losing a job is not an error).
5. Tints are backgrounds only; their strong colour is the text on them.
6. Dark mode is not inverted light mode: shadows weaken, so floating layers add a 1 px `--color-line-strong` border.

---

## 3. Typography

DM Sans variable (400–700), already self-hosted. App base 14 px; marketing remains ≥16 px. `font-feature-settings: "ss01" off` (default glyphs). Numbers that align or change (counts, money, times, durations, phone numbers, table numeric columns) use the existing `num` utility (`font-variant-numeric: tabular-nums`). **Fix:** `num` currently also sets `font-family: var(--font-mono)` which is DM Sans anyway; keep the utility, drop the mono indirection.

| Token | Size / line | Weight | Tracking | Use |
|---|---|---|---|---|
| `display` | 28/34 | 600 | −0.025 em | Onboarding step titles, empty-workspace hero only |
| `h1` | 20/28 | 600 | −0.02 em | Page titles (one per page) |
| `h2` | 16/24 | 600 | −0.01 em | Card, drawer and section titles |
| `h3` | 14/20 | 600 | 0 | Sub-sections, table group headers |
| `body` | 14/20 | 400 | 0 | Default |
| `body-strong` | 14/20 | 550 | 0 | Names in lists, unread rows |
| `small` | 13/18 | 400 | 0 | Meta lines, helper text |
| `caption` | 12/16 | 500 | 0 | Badges, table headers, chart axes |
| `stat` | 28/32 | 600 | −0.025 em, tabular | KPI values |
| `public-body` | 16/24 | 400 | 0 | Customer-facing pages (manage booking, widget) |

Rules: no uppercase labels, no letter-spaced caps, no italics for emphasis (use weight). Maximum line length 72 ch for prose (summaries, help). Sentence case everywhere ("Prochains rendez-vous", not "Prochains Rendez-Vous"). French typography: narrow no-break space before `: ; ? !` and inside `« »`, `€` after the amount with a no-break space (`1 800 €`). **Every label must fit when its text grows 30 %** (FR is ~20–30 % longer than EN).

---

## 4. Space, layout, radius, elevation, sizing

### 4.1 Spacing
Base 4 px (Tailwind default scale). Allowed steps: 2, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64.
- Card padding 16 (dense lists) or 20 (forms, summaries). Drawer padding 20 (24 ≥1280).
- Gap between sibling cards 16; between page header and content 20.
- Page gutter 24 desktop, 16 below 768.

### 4.2 Layout grid
- Breakpoints: `sm 640 · md 768 · lg 1024 · xl 1280 · 2xl 1536`.
- Max content width 1080 for Home, Settings, Receptionist, Onboarding (720 for onboarding forms). Inbox, Leads, Contacts, Calendar, Tasks are fluid.
- Sidebar 232 px (collapsed 56). Inbox list pane 400 px (≥1280). Right context rail 320 px. Drawer 640 px (min(640, 100vw − 48)).

### 4.3 Radius
`--radius-sm 6` (inputs, buttons, badges-square, menu items) · `--radius-md 10` (cards, drawer inner sections, kanban cards) · `--radius-lg 12` (dialogs, popovers, drawers' outer leading corners) · `--radius-full 999` (pills, avatars, status dots). **Never above 12 in the app.**

### 4.4 Elevation
Borders over shadows. Levels:

| Level | Light | Dark | Use |
|---|---|---|---|
| 0 | 1 px `--color-line`, no shadow | same | Cards, tables, panels |
| 1 `--shadow-pop` | `0 8px 24px rgb(28 25 22 / .12)` | `0 8px 24px rgb(0 0 0 / .5)` + 1 px `--color-line-strong` | Popovers, menus, tooltips, toasts |
| 2 `--shadow-drawer` | `0 12px 40px rgb(28 25 22 / .16)` | `0 12px 40px rgb(0 0 0 / .6)` + border | Drawers, sheets |
| 3 `--shadow-dialog` | `0 24px 64px rgb(28 25 22 / .24)` | `0 24px 64px rgb(0 0 0 / .7)` + border | Dialogs |
| drag | `0 6px 16px rgb(28 25 22 / .18)` + 1° rotation | same | Kanban card while dragging |

(The existing `--shadow-drawer/dialog` use navy `rgb(16 35 59)`; re-tint to warm ink.)

z-index scale: base 0 · sticky header 10 · sidebar 20 · drawer 40 · dialog 50 · popover/menu 60 · toast 70 · tooltip 80.

### 4.5 Sizing
Row heights: table 44 · inbox row 72 · nav item 32 (40 on coarse) · list row in cards 48. Controls: 28 (compact, toolbars only) · 36 (default) · 44 (touch, public pages, mobile). Coarse pointers: every interactive target ≥ 44×44 (the existing `.touch` rule; WCAG 2.5.8 minimum 24×24 is exceeded). Icon sizes: 16 UI, 20 nav and empty states (24 for empty states), stroke 1.75.

---

## 5. Motion

| Token | Value | Use |
|---|---|---|
| `--dur-fast` | 120 ms | Hover, press, checkbox, tab indicator |
| `--dur-base` | 180 ms | Popover, menu, tooltip, drawer in |
| `--dur-slow` | 240 ms | Page-level transitions, sheet on mobile |
| `--dur-exit` | 120 ms | All exits (exits are faster than entries) |
| `--ease-out` | `cubic-bezier(.2,.8,.2,1)` | Entries |
| `--ease-in` | `cubic-bezier(.4,0,1,1)` | Exits |

Rules:
1. Animate `opacity` and `transform` only (row collapse is the exception: `grid-template-rows 1fr→0fr`, 150 ms).
2. Motion explains a state change; nothing loops except loading skeletons (1.4 s `breathe`), the live-call orbit border, and spinners.
3. Specified motions: drawer slide-in from right (translateX 100 %→0, 180 ms); dialog fade+scale .98→1 (180 ms); toast slide from bottom-right (top on mobile); "mark done" row collapse 150 ms then auto-advance; new inbox item insert (fade + translateY −4 px, 180 ms) with a `1 nouveau` pill if scrolled; KPI count-up 300 ms on first load only; kanban drop settle 120 ms.
4. `prefers-reduced-motion: reduce` removes all transitions and animations (existing global rule kept) — state changes still happen instantly. Test this.
5. CSS transitions first; framer-motion only for layout animations (row removal, kanban) where CSS cannot do it.

---

## 6. Components

Location [REC]: `web/src/ui/` (new). `web/src/ui/primitives/*` (Radix-based), `web/src/ui/composites/*`, `web/src/ui/charts/*`, `web/src/ui/index.js` re-exports. Not `components/ui/` because `components/ui.jsx` (legacy DentAi) exists and would collide in imports. JSX with JSDoc prop types (the repo is JS; FE decides on TypeScript — see notes).

Primitive base: **Radix UI primitives through shadcn/ui-style owned source** (copied, restyled with our tokens) [REC]. Rationale: accessible focus management, typeahead, collision-aware positioning; owned source means no theme fight. Base UI is an acceptable alternative; pick one, not both (decision D-UX-3 in notes).

Each component spec lists **variants**, **sizes**, **states** and **a11y**. Every interactive component has these states unless stated: default · hover · focus-visible (2 px `--color-brand` ring, 2 px offset) · active/pressed · disabled (opacity .5 is **not** used; disabled = `--color-surface-3` fill + `--color-ink-3` text, `cursor: not-allowed`, with a reason in a tooltip when the reason is not obvious) · loading (where it triggers async work).

### 6.1 Actions

| Component | Variants | Sizes | Notes |
|---|---|---|---|
| `Button` | `primary` (brand fill, on-brand text) · `secondary` (surface + `line-input` border) · `ghost` (no border, hover surface-2) · `danger` (danger text + border; danger **fill** only inside ConfirmDialog) · `link` (brand-ink text, underline on hover) | 28 / 36 / 44 | Icon + label, icon 16 px left. Loading: spinner replaces icon, label stays, width fixed, `aria-busy`. One primary per view. |
| `IconButton` | ghost · secondary | 28 / 36 / 44 | Requires `label` → `aria-label` + Tooltip. Coarse pointer forces 44. |
| `ButtonGroup` / `SplitButton` | — | 36 | e.g. `Reporter ▾`. |
| `DropdownMenu` | items, checkbox items, radio items, separators, destructive item (danger text, last) | — | Type-ahead, roving focus, `⋯` trigger is IconButton labelled "Plus d'actions". |
| `CopyButton` | — | 28 | Copies phone/link, toast "Copié". |

### 6.2 Inputs and forms

| Component | Notes |
|---|---|
| `Field` | Label above (never placeholder as label), optional "(facultatif)" suffix instead of required asterisks (most fields required), helper text below in `small ink-3`; error replaces helper with `circle-alert` icon + danger text, linked by `aria-describedby`, input gets `aria-invalid`. |
| `Input`, `Textarea` | 36 high (44 coarse), radius 6, border `line-input`, fill `surface` (light) / `surface-2` (dark). Focus: border brand + ring. Textarea auto-grows to 8 rows, character counter when `maxLength` and ≥80 % used. |
| `PhoneInput` | Accepts any format, normalises to E.164 on blur, displays French grouping `06 12 34 42 18`; country defaults to workspace country; invalid → error "Numéro invalide". |
| `MoneyInput`, `NumberInput` | Right-aligned, tabular, unit suffix (`€`, `min`, `m³`). |
| `DateInput`, `TimeInput`, `DateRangePicker` | Locale format, workspace timezone; calendar popover; keyboard typing allowed. |
| `Select` | Radix Select, typeahead, checked current value. `Combobox` (searchable) for assignee, contact, service. |
| `Checkbox`, `RadioGroup`, `Switch` | Border `line-input`; checked = brand fill with on-brand check. Switch label on the left, state word optional. |
| `SegmentedControl` | ≤4 options, e.g. `Tableau | Kanban`, `Semaine | Jour | Liste`. `aria-pressed` buttons in a `group` (existing `Segmented` pattern [REPO], restyled). |
| `SearchInput` | Leading `search` icon, clear button, 250 ms debounce, `/` focuses (shown as `Kbd` hint), Esc clears. |
| `FormSection` | Title + one-sentence description left (≥1024, 280 px) or above, fields right. |
| `StickySaveBar` | Appears only when dirty: "Modifications non enregistrées" + `Annuler` + `Enregistrer` (primary). Blocks route change with a confirm. |
| `InlineEdit` / `FieldGrid` | Key–value grid; value click or Enter → editor; Enter saves, Esc cancels; saving spinner; success = brief check; shows `— non demandé` muted for missing; "modifié par Alex" meta on hover. |
| `SortableList` | Reorder with drag handle **and** keyboard (Space to lift, arrows to move, Space to drop, live-region announcements). Used by qualification questions, FAQ, stages (P1). |
| `RuleRow` | Fixed-template sentence: `Si [condition ▾] alors [action ▾] [target ▾]`. Selects only, no free logic. |

### 6.3 Navigation

| Component | Notes |
|---|---|
| `Sidebar` | 232 px, `surface-2` light / `char-900` dark, border-right `line`. Sections: workspace header (name + switcher if >1), `ReceptionistStatusPill`, primary nav, secondary nav (Receptionist, Reports P1, Settings), footer (UsageMeter owner-only, UserMenu). Collapse to 56 px (icons + tooltips), state in localStorage. |
| `NavItem` | 32 px (40 coarse), icon 20 + label + optional count (`num`, ink-2; danger-tint pill when it means "needs action"). Active: `brand-tint` background, 2 px ember bar on the left edge, ink text, `aria-current="page"`. |
| `MobileTabBar` | <768: `Accueil · Inbox · Prospects · Agenda · Plus`, 56 px + safe-area inset, icon 20 + 12 px label; badge on Inbox. |
| `PageHeader` | `h1`, optional subtitle, optional breadcrumbs (nested pages only), right-aligned actions (max one primary). Sticky on scroll in lists. |
| `Tabs` / `ViewTabs` | Underline, 2 px ember indicator, counts in ink-3 `num`. Peer views only. URL-synced by FE. |
| `Breadcrumbs` | `Contacts › Claire Dubois`. |
| `Pagination` | Cursor-based "Charger plus" + count text; tables show `1–50 sur 312` when count is known. |
| `Stepper` | Onboarding: numbered steps, completed = check, current = brand ring, future = ink-3; clickable backwards only. |
| `SectionNav` | Left list for Receptionist and Settings; each item may carry a status dot (● complete, ◐ incomplete optional, ⚠ problem) **plus** an accessible text ("incomplet"). |
| `CommandPalette` (P1) | cmdk. |

### 6.4 Overlays

| Component | Rules |
|---|---|
| `Drawer` | Right, 640 px, URL-addressable (FE syncs `?item=`), focus trapped, Esc closes, focus returns to the opener row, scrim click closes unless dirty (then confirm). Header (title, actions, close) and optional sticky footer. Below 768 it becomes a full-screen `Sheet` with a back arrow. |
| `Sheet` | Mobile full-screen or bottom sheet (filters, menus). Bottom sheet has a drag handle and a close button (never drag-only). |
| `Dialog` | Confirmation and short forms (≤3 fields). Max width 480 (560 for DiffDialog). Native `<dialog>` approach of the existing `Dialog` [REPO] is acceptable; Radix Dialog preferred for consistency. |
| `ConfirmDialog` | Title as a question, one sentence of consequence, destructive button in danger fill on the right, cancel left. Type-to-confirm only for workspace deletion. |
| `Popover` | 12 radius, pop shadow, ≤320 px. |
| `Tooltip` | 400 ms delay, keyboard focus shows it, never holds essential info or interactive content. Metric definitions live here. |
| `Toast` (sonner) | Bottom-right (top-center mobile), 5 s, Undo for reversible actions; errors persist until dismissed; `aria-live="polite"` (errors `assertive`). Max 3 stacked. |

### 6.5 Feedback and states

| Component | Rules |
|---|---|
| `Banner` | Full-width at top of content: `info` · `warning` · `danger` · `demo` (see §9). Icon + one sentence + one action. System state only, never marketing. Dismissible only if the condition is not ongoing. |
| `InlineAlert` | Inside a card or form. |
| `EmptyState` | 24 px lucide icon in ink-3, one sentence (ink-2), one action (secondary or primary if it is the page's only action). No illustrations. Variants: `first-use` (explains what will appear and how), `filtered` ("Aucun résultat pour ces filtres" + `Effacer les filtres`), `done` ("Tout est traité 🎉" — the only emoji in the product). |
| `Skeleton` | Same geometry as content, surface-2 blocks, `breathe` 1.4 s; reduced motion = static. Lists show 8 rows; detail shows the summary card. |
| `ErrorState` | Per block: `Impossible de charger les rendez-vous · Réessayer`. Never a full-page error when one block fails. 404/410 for items: "Cette conversation est introuvable ou a été supprimée." + back link. |
| `Spinner` | 16 px, only inside buttons and inline saves. Pages use skeletons. |
| `ProgressBar` / `UsageMeter` | Neutral fill < 80 %, warning 80–99 %, danger ≥ 100 %, always with numbers `312 / 500 appels`. |
| `ConnectionBadge` | `Connecté` (success) · `Non connecté` (neutral) · `Simulé` (info, milestone A) · `Erreur` (danger) · `En attente` (warning). |

### 6.6 Data display

| Component | Rules |
|---|---|
| `Badge` | 20 px pill, caption, tint background + strong text, optional 12 px icon. |
| `OutcomeChip` | Fixed map: Prospect → brand-tint/brand-ink, `sparkles`? no: `user-plus` · Visite/RDV réservé → success `calendar-check` · À rappeler → warning `phone-callback` (lucide `phone-outgoing`) · Transfert échoué → danger `phone-missed` · Question sans réponse → warning `circle-help` · Info donnée → neutral `info` · Indésirable → neutral muted `ban` · Test → info `flask-conical`. |
| `StageBadge` | Neutral ramp by stage (no rainbow): Nouveau (outline), Contacté / Visite planifiée / Devis envoyé (surface-3), Gagné (success), Perdu (neutral, strikethrough-free, `x` icon). |
| `Avatar` / `AvatarStack` | Initials, 24/32 px, background from 6 hashed warm-neutral tints (not brand), AI actor uses an `audio-lines` icon avatar labelled "Réceptionniste". |
| `StatTile` | Label (small ink-2, with tooltip definition), value `stat`, delta line (`↑ 12 % vs 7 j précédents`, coloured only when direction has a clear good/bad meaning, arrow + text always), optional link (whole tile is a link with visible focus). No sparkline, no icon decoration. |
| `KeyValue` / `FieldGrid` | Two columns ≥640 (label 140–180 px, ink-2), stacked below. |
| `DataTable` | See §7. |
| `Timeline` | Grouped by day headers (`Aujourd'hui`, `Hier`, `lun. 7 déc.`), items with type icon, actor, time, body; expandable transcripts. |
| `TranscriptView` | Turns labelled `Réceptionniste` / caller name; tool events as system rows (`calendar-check Visite réservée mer. 10 déc. 10:00 avec Sam`); search box with match count; click a turn to seek audio (±1 s). |
| `AudioPlayer` | Play/pause, 1× / 1.5× / 2×, scrubber with outcome markers, time `0:47 / 3:12`, keyboard: Space, ←/→ 5 s. Hidden when recording is off ("Enregistrement désactivé"). |
| `SummaryCard` | 2–4 sentence summary + `Prochaine étape :` line (body-strong) + "Généré par IA" meta + `Signaler une erreur` link. |
| `NeedsActionRow` | Type icon · name or masked number · one-line context · relative time · inline primary action · `✓` done IconButton. |
| `InboxRow` | 72 px: line 1 name (body-strong if unread) + time; line 2 summary (≤80 chars, truncated); line 3 OutcomeChips + duration + assignee avatar. Needs-action dot (brand) with `aria-label`. Selected = surface-3 + 2 px brand left bar. |
| `LeadCard` | Name, service, key detail, value, owner avatar, next-step date (warning if today, danger if overdue, with icon + text). |
| `EventBlock` | Calendar event: neutral fill (surface), 3 px left border in type colour (max 3 types from a fixed set: brand, `#8a817a`, info), time + customer + type; AI-created `✦` marker with tooltip "Réservé par la réceptionniste". Cancelled: struck-through, ink-3. |
| `ChecklistCard` | Items with check state, progress `3/5`, one primary next action. |
| `DiffList` | Human-readable diff rows: `Tarif « Monte-meuble » : 150 € → 180 €` with before (struck, ink-3) and after. |
| `Kbd` | Keyboard hint. |

### 6.7 Charts (`web/src/ui/charts/`)
See §8 for rules. Components: `StackedBarChart` (Recharts), `HBarList` (pure HTML/CSS bars — better a11y, no Recharts needed), `LineChart` (P1), `Heatmap` (P1, CSS grid), `Funnel` (P1, HTML), `ChartFrame` (title, definition tooltip, footnote, visually-hidden data table, empty/loading/error states).

### 6.8 Shell pieces
`ReceptionistStatusPill` (4 states: `● Active` brand dot · `◐ En pause` warning · `○ Pas en ligne` neutral · `⚠ Problème` danger; popover with Pause/Resume and "Appelez votre numéro pour tester"), `UsageMeter`, `UserMenu` (profile, language FR/EN, theme Light/Dark/System, help, sign out), `WorkspaceSwitcher` (hidden with one workspace), `LiveCallPill` (orbit border while a call is connected).

### 6.9 `VoiceLevel` (identity component)
A 5–9 column meter of square blocks (block = 4 px, gap 2 px), each column's height following the **real** RMS level of the microphone (caller side) or the agent audio (receptionist side), colour ramp from 46 % to 100 % ember as in `HeroEqualizer`. Two instances in the Test console labelled "Vous" and "Léo". Static (all columns at rest height 1) when silent or when reduced motion is on, with a text status "Léo parle… / Vous parlez…" in a polite live region. Never shown in lists or dashboards.

### 6.10 Iconography (lucide-react, already installed)
16 px in UI, 20 px in nav, 24 px in empty states, `strokeWidth 1.75`, `aria-hidden` when next to a label. One icon per concept, fixed map:

| Concept | Icon | Concept | Icon |
|---|---|---|---|
| Home | `house` | Phone call (inbound) | `phone-incoming` |
| Inbox | `inbox` | Transfer failed | `phone-forwarded` (danger) |
| Leads | `kanban-square` (name may be `square-kanban` in lucide ≥0.4) | Missed/failed call | `phone-missed` / `triangle-alert` |
| Calendar | `calendar` | Chat | `message-circle` |
| Contacts | `users` | Form | `file-text` |
| Tasks | `list-checks` | SMS | `message-square` |
| Receptionist | `audio-lines` | Email | `mail` |
| Knowledge | `book-open` | Unanswered question | `circle-help` |
| Reports (P1) | `chart-no-axes-column` | Booked | `calendar-check` |
| Settings | `settings` | AI-created marker | `sparkle` (✦) |
| Integrations | `plug` | Note | `sticky-note` |
| Ops console | `shield` | Assignee | `user-round` |
| Snooze | `alarm-clock` | Done | `check` |
| Spam | `ban` | Test | `flask-conical` |

Icon names must be verified against the installed lucide version during UX-004 (some were renamed between versions). Icons never carry meaning alone.

---

## 7. Data-display rules

### 7.1 Tables (`DataTable`, TanStack Table)
- Sticky header (surface-2, caption text, ink-2, sort arrow on sortable columns, `aria-sort`).
- Rows 44 px, 1 px `line` dividers, **no zebra**, hover surface-2, selected surface-3, whole-row click opens the drawer (the first cell is the real link/button for keyboard and screen readers).
- Numeric and money columns right-aligned and tabular. Text truncates with tooltip; empty cells show `—` (ink-3).
- Checkbox selection appears on hover/focus and when any row is selected; bulk bar replaces the header toolbar: `3 sélectionnés · Assigner · Marquer traité · Exporter`.
- Horizontal scroll inside the table container only, first column sticky. Below 768 the table renders as a card list (same data, primary + 2 secondary fields).
- Column set fixed per page in P0 (no column chooser).
- Virtualise above 200 rows.

### 7.2 Formatting (one helper module, locale from i18n, timezone from the workspace)
| Data | FR | EN | Rule |
|---|---|---|---|
| Phone (detail) | `06 12 34 42 18` / `+33 6 12 34 42 18` for foreign | `+33 6 12 34 42 18` | Stored E.164 |
| Phone (lists, unknown caller) | `06 •• •• 42 18` | same | Masked in lists, full in detail |
| Money | `1 800 €`, `≈ 1 800 €` for estimates | `€1,800` | No decimals unless non-zero |
| Date short | `mer. 10 déc.` | `Wed 10 Dec` | Year only if not current year |
| Time | `14:32` | `14:32` (24 h in EU locales; 12 h only for `en-US`) | — |
| Relative | `il y a 12 min`, `il y a 3 h`, then `hier 14:32`, then date | `12 min ago` | Relative up to 6 h, absolute after; full timestamp in tooltip |
| Duration | `3 min 12` | `3m 12s` | — |
| Counts | `1 234` | `1,234` | Integers; ICU plurals |
| Percent | `39 %` | `39%` | Integer unless < 10 % |
| Timezone | Labelled `(heure de Lyon)` when workspace tz ≠ browser tz | — | — |

### 7.3 Lists and cards
- **Cards only group a distinct object or block.** No card inside a card. Lists inside cards use dividers.
- No decorative icons in card headers. Card title `h2`, optional right-aligned link/action.
- Lists show at most 5 items on Home with a "Tout voir →" link.

### 7.4 Kanban
- Columns are `surface-2` with `line-strong` outline, 280 px wide, header `Stage (count)` + optional sum of values (`≈ 6 400 €`, "estimation" tooltip).
- Cards `surface`, 10 radius, no shadow until dragged. Drag by pointer or keyboard (focus card → Space → arrows across columns → Space). Drop on *Perdu* opens a reason dialog; cancelling returns the card. Won/Lost leave the board after 24 h (still in table).
- Mobile: one column per screen with horizontal snap scroll and a column-name segmented header; dragging replaced by a "Déplacer vers…" menu.

### 7.5 Calendar
- Week grid on CSS grid: workspace hours (padded to whole hours), 30-minute rows of 24 px (48 px/hour), closed hours hatched (`repeating-linear-gradient` in surface-2/line). Current-time line 2 px brand with a dot (decorative exception for "now" — it marks identity/position, not status).
- Overlapping events split the column width; ≥3 overlaps show `+2` overflow button.
- Day view: per-team-member columns. List view (mobile default): grouped by day.

---

## 8. Chart rules

1. **A chart must answer one named business question and lead to a click** (filter the Inbox/Leads/Calendar). Otherwise use a number or a list.
2. **Allowed in P0:** Home `Conversations par jour` stacked bar (max 3 series) and the `Pourquoi les gens appellent` horizontal bar list. **P1 (Reports):** booking-rate line, transfer reasons ranked bars, hour × weekday heatmap, funnel.
3. **Forbidden:** pies/donuts, gauges, 3D, radar, sparklines in P0, dual axes, area charts for counts, charts of AI-internal metrics (tokens, latency) outside the Ops console, "sentiment" charts.
4. Zero baseline, integer ticks for counts, ≤5 gridlines in `line`, axes text caption ink-3, no chart borders.
5. **Series palette (≤3), in order:** `--chart-1` ember `#f8520f` (the desired outcome: lead/booking) · `--chart-2` warm neutral `#b5ada4` light / `#5f5650` dark (information given) · `--chart-3` ink `#5a544d` light / `#c4b8af` dark (needs a callback). Stacks are separated by a 1 px surface-coloured gap so adjacent segments are distinguishable without hue. **Status amber is not used in charts** (ember and `#855000` are adjacent hues; risky for colour-vision deficiency — see notes).
6. Direct labels or a text legend that names every series; legend items are also filters (toggle).
7. Tooltip shows the full breakdown in words: `lun. 7 déc. · 14 conversations · 5 prospects/RDV · 7 infos · 2 à rappeler`; tooltips are reachable by keyboard (bars focusable, arrows move).
8. Every chart has a visually-hidden `<table>` with the same data and a footnote for exclusions (`12 appels indésirables exclus`).
9. Empty data: no empty axes. Show text "Pas encore de données pour cette période." Loading: fixed-height skeleton (no layout shift).
10. Numbers that must reconcile (KPI ↔ chart ↔ Inbox filter) come from the same API query (acceptance test owned by QA).

---

## 9. Milestone A honesty pattern ("mocked / not connected")

Milestone A must never show a fake control. Patterns:
- **`DemoBanner`** (info, top of the app, not dismissible in demo workspaces): "Espace de démonstration — données fictives. Téléphonie et SMS simulés." Link `Ce qui est simulé`.
- **`ConnectionBadge`** with `Simulé` or `Non connecté` next to any integration, phone number, SMS sender, billing.
- **`NotConnectedPanel`**: replaces a feature body that cannot work locally (e.g. Settings → Billing): icon, one sentence ("La facturation sera activée avec le pilote commercial."), no buttons that pretend.
- Simulated outbound messages (SMS/email in A) appear in the contact timeline with a `Simulé` badge and the exact text that would have been sent.
- A control is either working or absent. **Disabled-with-tooltip is allowed only for permission or prerequisite reasons** ("Publiez d'abord une version"), never for "not built yet".

---

## 10. Accessibility rules (WCAG 2.2 AA)

1. **Contrast:** text ≥4.5:1, large text ≥3:1, control boundaries/focus/meaningful icons/chart marks ≥3:1 (1.4.3, 1.4.11). Token pairs are tested automatically (UX-030).
2. **Focus:** visible 2 px brand ring + 2 px offset on every focusable element (`:focus-visible`); never removed. Focused elements are not hidden behind sticky headers/bars (2.4.11 Focus Not Obscured): sticky elements set `scroll-padding`.
3. **Keyboard:** everything operable; lists use roving tabindex with ↑/↓ (Inbox, tables), Enter opens, Esc closes and restores focus; drag-and-drop has keyboard and menu alternatives (2.5.7 Dragging Movements).
4. **Targets:** ≥24×24 everywhere (2.5.8), ≥44×44 on coarse pointers and on public pages.
5. **Structure:** one `h1` per page; landmarks (`nav`, `main`, `aside`); skip link "Aller au contenu"; drawers are `role="dialog"` with `aria-labelledby`.
6. **Live regions:** toasts, async validation, new-item pill, test-console transcript (polite), errors (assertive only for blocking errors).
7. **Status never by colour alone** (icon + text).
8. **Media:** the transcript is the text alternative for recordings; the audio player is keyboard-operable.
9. **Charts:** hidden data table + focusable marks.
10. **Language:** `<html lang>` follows the UI locale; customer content in another language gets `lang` on its container (transcripts).
11. **Forms:** labels, `autocomplete` attributes, errors linked with `aria-describedby`, no CAPTCHA on public pages (3.3.8 Accessible Authentication — public pages have no auth; login uses password managers, allow paste).
12. **Redundant entry (3.3.7):** onboarding and the booking flow never ask twice for the same data in one process.
13. **Consistent help (3.2.6):** "Aide" lives in the same place (user menu) on every app page.
14. **Reduced motion and zoom:** reflow at 320 CSS px without loss (except tables, which scroll internally); 200 % text zoom without clipping.
15. Tooling: `eslint-plugin-jsx-a11y` + axe in the component gallery and in E2E (QA owns the harness).

---

## 11. Customer-facing surfaces (manage booking, booking/request page, chat widget)

- These pages represent **the business**, not Lunex. Light theme by default, following `prefers-color-scheme` (dark uses the charcoal tokens). Business name (and logo when provided, P1) at the top; "Propulsé par Lunex · Confidentialité" footer in ink-3.
- `public-body` 16 px type, 44 px controls, single column ≤480 px content width, no sidebar, no app chrome.
- Accent: ember by default. **P1:** a business may choose an accent colour; it is accepted only if on-accent text reaches 4.5:1 and the accent reaches 3:1 on white, otherwise Lunex falls back to ember and tells the owner why.
- AI disclosure visible in the widget header ("Assistant virtuel de Déménagements Martin") and in the first message.

## 12. Ops console surface

Same tokens and components. Distinct chrome so an operator never confuses it with a tenant workspace: a permanent top bar in `char-950` (in both themes) with `shield` icon + "Lunex Ops", environment tag (`local`, `staging`, `prod` — prod in danger tint), and a **support-access session banner** (warning) whenever tenant content is visible: "Accès support · Déménagements Martin · lecture seule · se termine à 14:31 · Terminer".

## 13. Component gallery

A dev-only route `/__ui` (excluded from production builds) renders every component in every state, both themes, FR and EN, at a chosen width. It replaces Storybook for P0 (no new toolchain). QA can point axe and visual snapshots at it. Fixture data uses the fictional *Déménagements Martin* set.

## 14. Change control

- New tokens or components need an entry here first (PR touching `15-DESIGN-SYSTEM.md`).
- Page code may not use raw hex values, arbitrary Tailwind values for colour, or radii > 12 (lint rule: a small ESLint/stylelint check in UX-030).
