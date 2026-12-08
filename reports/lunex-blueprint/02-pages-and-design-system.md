# 02 · Pages, AI configuration and design system

[← Index](README.md)

Everything here is **[REC]** unless a source is cited. The example data is fictional and based on a Lyon moving company, *Déménagements Martin*: owner Alex Martin, estimator Sam Diallo, office admin Léa Petit. UI strings are given FR / EN where they matter. French is the default locale.

## 8. Page-by-page specification

### 8.0 Page inventory

| Page | Exists? | Decision |
|---|---|---|
| Home | ✓ P0 | Replaces Overview |
| Inbox | ✓ P0 | Merges Calls, Conversations, Requests and Notifications |
| Interaction detail | ✓ P0 | A drawer from Inbox, Contact or Lead. A full page only via deep link |
| Leads | ✓ P0 | Table + board views of the same records |
| Calendar | ✓ P0 | Appointments. Replaces Appointments |
| Contacts + Contact page | ✓ P0 | Customer list and timeline |
| Receptionist (editor, Test, History) | ✓ P0 | Replaces Business setup and Playground |
| Settings (Business, Team, Phone, Notifications, Billing, Privacy, Audit, Profile) | ✓ P0 (Integrations P1) | — |
| Reports | P1 | Two Home cards cover P0 |
| Tasks page | ✗ | Tasks live on Home ("Due today"), in the Inbox and on leads. A to-do page would sit empty |
| Calls page | ✗ | Inbox → All, filter Channel = Phone |
| Conversations page | ✗ | Same as above |
| Knowledge base page | ✗ | A section of Receptionist |
| Workflows page | ✗ (P3) | Fixed, well-chosen automations instead of a builder |
| Phone numbers page | ✗ | Settings → Phone |
| Notifications page | ✗ | Inbox + Settings → Notifications |
| Help | ✗ | A link to the help site, plus a "Contact support" form in the user menu |

### 8.1 Home

**Purpose:** in five seconds, answer "Is the receptionist working, what came in, and what needs me?" **Users:** all roles. Staff see their own work.

**Layout (desktop):** a single column with a maximum width of 1080 px.
1. **Header row:** `Bonjour Alex` (h1, 20 px). Subline: `Mardi 8 décembre · Réceptionniste active depuis 26 jours`. Right side: period select `Today · 7 days · 30 days` (default 7 days).
2. **Needs action strip** (only if count > 0): a list card titled `À traiter (4)` with up to 5 rows, each one actionable inline. Footer link: `Tout voir dans l'Inbox →`.
3. **KPI row:** four stat tiles. No sparklines in P0.
4. **Chart card:** "Appels par jour" (spec below).
5. **Two-column row:** `Prochains rendez-vous` (next 5 appointments) | `Pourquoi les gens appellent` (top 5 reasons, horizontal bars).
6. **Footer card (owner only):** usage meter and plan.

**KPI tiles (decided):**

| Tile | Definition | Why it is actionable | Example |
|---|---|---|---|
| Appels traités / Calls handled | Phone interactions answered by the AI in the period, excluding spam | Proves the product works. Click → Inbox (All, Phone) | **86** ↑ 12 % vs previous 7 days |
| Prospects qualifiés / Qualified leads | Leads created with the required qualification answers present | The value metric. Click → Leads (created in period) | **23** |
| Visites réservées / Visits booked | Appointments created by the AI in the period | Direct revenue proxy. Click → Calendar | **9** · 39 % of bookable calls |
| À rappeler / Follow-ups due | Open tasks due by today plus untouched leads older than 2 h | Drives action. Turns amber above 0 if overdue | **4** · 1 overdue |

**Optional fifth tile, hidden until the owner sets an average job value:** `Pipeline estimé : ≈ 11 500 €`. It is `open qualified leads × average job value`, labelled "estimation". Revenue is never presented as fact (ServiceTitan only counts invoiced revenue, [DOC]).

**Moved to Reports, not on Home:** average call duration (high is not good or bad), sentiment (unreliable), "AI resolution rate" (ambiguous; replaced by the bookable-call booking rate), cost per call, peak hours heat-map.

**Chart: "Appels par jour / Calls per day" (the only chart on Home)**
- Type: stacked vertical bar, one bar per day.
- Data: `interactions` where channel = phone, grouped by local date and `outcome_group`.
- X: date (7 or 30 bars; for "Today", 24 hourly bars). Y: count of calls, integer ticks.
- Stacks (3 maximum): `Prospect / RDV` (brand) · `Info donnée` (neutral-500) · `Transféré ou à rappeler` (amber). Spam and hang-ups are excluded, with a note: `12 appels indésirables exclus`.
- Comparison: none on the chart. The delta lives in the KPI tiles.
- Tooltip: `Lun. 7 déc. · 14 appels · 5 prospects/RDV · 7 infos · 2 à rappeler`.
- Interaction: clicking a bar opens Inbox filtered to that day.
- Necessary? Yes. It is the only view of *when* calls arrive and whether the AI is producing outcomes. Everything else is a list.

**"Pourquoi les gens appellent" card:** horizontal bars of `interaction.reason` (a taxonomy from the industry template; movers: *Demande de devis*, *Question tarif*, *Disponibilités*, *Suivi de dossier*, *Réclamation*, *Autre*). Clicking a bar filters the Inbox. It tells owners what to add to the knowledge base and where the money is.

**Needs-action row anatomy:**
`[icon] Claire Dubois · Devis T3 Lyon 3e → Villeurbanne, 14 févr. · il y a 12 min   [Rappeler] [✓]`
Icons: `phone-incoming` lead · `phone-forwarded` failed transfer · `circle-help` unanswered question · `triangle-alert` failed call · `file-text` form.

**States**
- Empty (before go-live): replace everything with the **Setup checklist** card (5 items, 3/5 done), with a prominent `Tester ma réceptionniste` button.
- Empty (live, no calls yet): `Aucun appel pour l'instant. Appelez le 04 •• •• 12 34 pour voir un exemple arriver ici.`
- Loading: skeletons for tiles and a chart with a fixed height (no layout shift).
- Error: an inline card per block, `Impossible de charger les rendez-vous · Réessayer`. Other blocks still render.
- Receptionist issue: a red banner above everything: `Votre réceptionniste ne répond plus depuis 14:02 (renvoi d'appel désactivé ?). Les appels vont sur votre messagerie. [Diagnostiquer]`.

**Mobile:** order = banner → needs action → KPIs (2×2) → appointments → chart (30-day becomes 7-day) → reasons.
**Data:** `GET /w/:ws/home?period=7d` returns `{status, needs_action[], kpis{}, series[], upcoming[], reasons[], usage{}}` in one call.

### 8.2 Inbox

**Purpose:** triage and act on every interaction. **Layout (≥1280 px):** list (400 px) + detail (flex). Between 1024 and 1279 px: the list is full width and the detail opens as a 640 px right drawer. Below 768 px: the list, then a full-screen sheet.

**Header:** `Inbox`. View tabs: `À traiter 4 · Assignés à moi 2 · Tous · Indésirables`. Right side: search input (name, phone, text in summary), `Filtres` popover (Channel: Phone / Chat / Form; Outcome; Reason; Assignee; Date). Primary action: none (items come in; you do not create them).

**List row (72 px):**
```
● Claire Dubois                               14:32
  Devis T3 Lyon 3e → Villeurbanne · 14 févr.
  [Prospect] [Visite réservée]   ☎ 3 min   (SD)
```
- Bold name = unread. A dot = needs action.
- Line 2 = the one-line AI summary (maximum 80 characters).
- Chips = outcome badges. Avatar = assignee.
- Unknown caller: `06 •• •• 42 18` (masked in lists, full number in the detail view).

**Sort:** "À traiter": oldest first (FIFO: nobody waits longest). Other views: newest first.

**Bulk:** checkbox on hover, then `Assigner · Marquer traité · Indésirable`.

**Detail view (the key screen):** see the wireframe in §9.2. The order is deliberate: summary and next action first, then extracted fields, then transcript with audio.

Header:
- Contact name (link to Contact page) and phone.
- `Assigné à ▾`, `Reporter ▾` (snooze: 1 h, tomorrow 9:00, Monday), `✓ Marquer traité`, `⋯` (Mark as spam, Report a problem with this call, Delete).

Body, left column (flex):
1. **Résumé / Summary card:** 2–4 sentences written for a person, plus a `Prochaine étape` line (e.g. "Rappeler Claire avant jeudi pour confirmer l'accès au 4e étage sans ascenseur").
2. **Informations recueillies / Collected details:** a key-value grid driven by the industry's qualification questions (movers: Départ, Arrivée, Date souhaitée, Volume / type de logement, Étage / ascenseur, Monte-meuble, Services (emballage), Budget). Missing answers show `— non demandé` in muted text. Each value is editable inline. An edit writes to the lead and is logged as `edited by Alex`.
3. **Transcript:** an audio player (if recording is enabled) pinned at the top of the card: play, 1×/1.5×/2×, scrubber with outcome markers. Turns are labelled `Réceptionniste` / `Claire`. Clicking a turn seeks the audio (Quo time-stamped transcripts [DOC]). A `Rechercher dans la transcription` box. Tool events appear inline as small system rows: `📅 Visite réservée mer. 10 déc. 10:00 avec Sam`, `↪ Transfert vers Alex — pas de réponse → rappel créé`.
4. **Notes internes / Internal notes:** composer with @mention. Notes belong to the contact and are labelled with this interaction.

Body, right column (320 px, collapsible):
- **Contact card:** name, phone, email, language, `3 interactions`, `Client depuis mars 2025` if known.
- **Lead card:** stage select, service, value, owner. `Ouvrir le prospect →`. If no lead: `Créer un prospect`.
- **Rendez-vous card:** the next appointment with `Modifier / Annuler`, or `Planifier une visite`.
- **Tâches card:** open tasks with a due date, plus `+ Tâche`.
- **Pourquoi cette réponse ? / Why this answer?** (admin+, collapsed): knowledge snippets used, rules triggered (`Hors horaires`, `Mot-clé urgence`), tools called. This replaces exposing prompts.

**Primary inline action** depends on the outcome:
- `lead_captured` without appointment → `Rappeler` (opens `tel:` on mobile; on desktop shows the number with copy, and logs a `call_attempt`).
- `callback_requested` → `Rappeler`.
- `transfer_failed` → `Rappeler maintenant`.
- `unanswered_question` → `Répondre au client` + `Ajouter la réponse à la base de connaissances` (pre-fills a Receptionist FAQ draft with the question).
- `failed` → `Voir le diagnostic`.

**States**
- Empty "À traiter": `Tout est traité 🎉` (the only emoji allowed). Subline: `Les nouveaux appels qui demandent une action apparaîtront ici.`
- Empty "Tous" pre-launch: `Aucune conversation. Testez votre réceptionniste →`.
- Loading: 8 skeleton rows. The detail shows a skeleton of the summary card.
- Error loading an item: `Cette conversation est introuvable ou a été supprimée.` with a back link.
- Success: marking as done removes the row with a 150 ms height collapse, a toast `Marqué comme traité · Annuler` (5 s) and auto-advance to the next item.
- Realtime: new items slide in at the top with a `1 nouveau` pill if the user has scrolled.

**Permissions:** all roles. Staff can be limited to "Assignés à moi" + unassigned (P1 setting).
**Data:** `GET /inbox?view&cursor&filters` and `GET /interactions/:id` (with transcript segments, extracted fields, linked contact, lead, appointments and tasks), `PATCH /interactions/:id {state, assignee_id, snoozed_until}`, `POST /notes`. Server-sent events on `/w/:ws/events` push `interaction.created|updated`.

### 8.3 Leads

**Purpose:** follow every potential job to won or lost. **Header:** `Prospects`. Toggle `Tableau | Tableau Kanban`; filters (Stage, Owner, Service, Source, Created). Primary action: `+ Prospect`. Overflow: `Exporter CSV` (owner and admin).

**Stages (fixed in P0, renameable in P1):** `Nouveau` → `Contacté` → `Visite planifiée` → `Devis envoyé` → `Gagné` / `Perdu`. Wedding venues get `Visite du lieu` instead of `Visite planifiée`, and garages `RDV atelier`, through template labels. Won and lost leads leave the board and remain in the table with a filter (Pipedrive [DOC]).

**Table columns:** Name · Service (e.g. *Déménagement T3*) · Key detail (industry-specific, e.g. *14 févr. · Lyon → Villeurbanne*) · Stage · Value (optional) · Owner · Next step (due date, red if overdue) · Source (☎ / 💬 / form icon) · Created. Sticky header. Rows: 48 px. Click → lead drawer.

**Board card:** name, service, key detail, value, owner avatar, next-step date. Drag between columns. Dropping on *Perdu* asks for a lost reason (Prix, Indisponible, Pas de réponse, Concurrent, Autre).

**Lead drawer (640 px):** header (name, stage select, owner select, `⋯`). Tabs: `Aperçu` (qualification answers, value, next step, notes) · `Activité` (timeline of interactions, stage changes, appointments, tasks: the Contact timeline filtered to this lead).

**Duplicate prevention:** at most one *open* lead per contact and service. A new call from the same number with the same service updates the open lead and adds an activity entry. It does not create a new lead. The current `UNIQUE(business, contact)` constraint is too strict, because it blocks a second job from the same customer; replace it with this rule.

**Empty:** `Les prospects apparaissent ici quand votre réceptionniste qualifie un appel. Vous pouvez aussi en créer un.` with `+ Prospect`.
**Mobile:** table becomes a card list. The board is a horizontally swipeable column per stage.
**Data:** `GET /leads?view&filters&cursor`, `PATCH /leads/:id`, `POST /leads`, `GET /leads/export.csv`.

### 8.4 Calendar

**Purpose:** see and manage visits and appointments. **Header:** `Agenda`. View `Semaine | Jour | Liste` (mobile defaults to Liste). Date navigator. Filter by team member. Primary action: `+ Rendez-vous`.

**Week grid:** 7 columns from the workspace hours (e.g. 8:00–19:00), 30-minute rows. Events show time, customer and visit type, coloured by **type** (max 3 types; neutral fills with a coloured left border, never full saturated blocks). Created-by-AI events carry a small `✦` marker. Hatched grey = closed hours or holidays. Click an empty slot → new appointment popover. Drag to move, with a conflict check. If dropped on a conflict, the event snaps back and a toast explains why.

**Appointment drawer:** customer (link), type, start and end, address (for on-site estimates, with a map link), assigned estimator, notes, linked lead. Actions: `Reprogrammer`, `Annuler` (asks "Prévenir le client par SMS ?", checked by default), `Marquer effectué` / `Absent`. The history lists the confirmation SMS sent, reschedules by customer via link, and reminders sent.

**Availability** is edited in Receptionist → Rendez-vous (the AI's booking rules) and in Settings → Business hours. The calendar shows the result. Personal calendar sync (Google or Outlook, read busy and write events) is P1.

**States:** empty week: `Aucun rendez-vous cette semaine.` Conflict: `Sam a déjà une visite de 10:00 à 11:00.` Loading: a grid skeleton.

### 8.5 Contacts and Contact page

**Contacts list:** a search-first table: Name · Phone · Email · Last interaction · Open lead stage · Interactions (count). Filters: Has open lead, Language, Created. Primary action: `+ Contact`. Overflow: Export CSV, `Fusionner` (when 2 are selected, P1).

**Contact page** `/contacts/:id`. Two columns.
- Left (320 px): identity block (name, phones, emails, language, address), consent flags (`SMS ok`, `Opposé à l'enregistrement`), owner, tags (P1). Actions: `Appeler`, `Envoyer un SMS` (P1), `⋯ Exporter les données`, `Supprimer (RGPD)`.
- Right: `À venir` (appointments and tasks, pinned, HubSpot pattern [DOC]), then the **timeline**: interactions (with summary and expandable transcript), notes, stage changes, appointments, messages sent. Filter chips: Tout · Appels · Notes · Rendez-vous · Messages.

**Matching rule:** an inbound caller is matched by normalised E.164 phone, then by email for chat or form. If a withheld number is detected (French caller-ID masking under MAN can hide numbers, see [telephony_france.md](../../research_notes/DentAI%20product%20plan%20France/telephony_france.md)), the AI asks for a callback number and a new contact is created, flagged `Numéro masqué`.

### 8.6 Receptionist (configuration)

Full design in §14. The page has a left section index and a right form.
Header: `Réceptionniste`, status pill, `Tester` (secondary), `Publier les modifications (3)` (primary, disabled when there is no diff).

### 8.7 Settings

A left sub-nav inside the page, and one form per sub-page with a sticky "Enregistrer" footer bar that appears only when the form is dirty.

| Sub-page | Contents | Roles |
|---|---|---|
| Entreprise / Business | Name, legal name, SIREN (needed for the French number), address, timezone, opening hours and closure dates, average job value (optional), industry | Owner, Admin |
| Équipe / Team | Members table (name, email, role, last active, status), `Inviter`, pending invites with resend or revoke, role change, remove or restore. Already implemented [REPO]; restyle only | Owner (all), Admin (staff only) |
| Téléphone / Phone | Your Lunex number, forwarding status (✓ verified on 3 Dec), carrier-specific forwarding instructions, `Vérifier le renvoi` (we call your line), transfer numbers, recording on or off, call disclosure preview | Owner, Admin |
| Notifications | Matrix: event × channel (Email, SMS, Push P1) for *me*. A workspace section: who receives new leads (round-robin P1 / specific person / everyone), daily digest time | All for self; Owner and Admin for workspace |
| Facturation / Billing | Plan card, usage meter (calls or minutes this cycle, projected), `Changer de plan`, `Gérer le paiement` (Stripe portal), invoices list | Owner |
| Confidentialité / Privacy | Retention (transcripts 7–365 days, already implemented; recordings 30–90 days), export workspace data, deletion requests log, DPA download, sub-processors list | Owner |
| Journal / Audit | Filterable table: when, who (user / receptionist / Lunex support), action, target | Owner, Admin |
| Intégrations (P1) | Google Calendar, Outlook, Slack/WhatsApp notifications, webhook / Zapier, HubSpot | Owner, Admin |
| Mon profil | Name, email, password, language, theme, 2FA (P1), sessions | Self |

### 8.8 Reports (P1)

One page with a period picker and a comparison to the previous period:
1. Funnel (horizontal steps): Calls handled → Bookable calls → Qualified leads → Visits booked → Won (if stages are used).
2. Booking rate for the AI on bookable calls, 30-day trend (line).
3. Transfer and escalation reasons (ranked bar with %, ServiceTitan [DOC]).
4. Unanswered questions (a list grouped by similarity, with `Ajouter à la base` per group). This is the most actionable report for improving the receptionist.
5. Calls by hour × weekday heat-map (staffing decisions).
6. Lead source and stage conversion table.

## 9. Text wireframes

### 9.1 Home (desktop, owner)

```
┌────────────┬──────────────────────────────────────────────────────────────────────┐
│ SIDEBAR    │ Bonjour Alex                                   [ 7 derniers jours ▾ ]│
│            │ Mardi 8 décembre · Réceptionniste active depuis 26 jours             │
│            │                                                                      │
│            │ ┌ À traiter (4) ─────────────────────────────────────────────────┐   │
│            │ │ ☎ Claire Dubois · Devis T3 Lyon 3e→Villeurbanne · 12 min [Rappeler]│ │
│            │ │ ↪ 06 •• •• 77 03 · Transfert échoué, urgence fuite · 40 min [Rappeler]│
│            │ │ ? Marc Lefèvre · « Faites-vous le garde-meuble ? » · 2 h [Répondre]│ │
│            │ │ ▤ Formulaire · Nadia B. · Piano à déplacer · hier      [Ouvrir]   │  │
│            │ │                                       Tout voir dans l'Inbox →   │  │
│            │ └──────────────────────────────────────────────────────────────────┘ │
│            │ ┌ Appels traités ┐┌ Prospects qual. ┐┌ Visites réservées ┐┌ À rappeler ┐│
│            │ │ 86   ↑12 %     ││ 23   ↑4         ││ 9  · 39 % réserv. ││ 4 · 1 retard││
│            │ └────────────────┘└─────────────────┘└───────────────────┘└────────────┘│
│            │ ┌ Appels par jour ─────────────────────────────────────────────────┐ │
│            │ │  ▇▇   ▆▆   ▇▇   ▅▅   ▇▇   ▂▂   ▁▁      ■ Prospect/RDV ■ Info ■ À rappeler│
│            │ │  lun  mar  mer  jeu  ven  sam  dim     12 appels indésirables exclus│ │
│            │ └──────────────────────────────────────────────────────────────────┘ │
│            │ ┌ Prochains rendez-vous ────────┐┌ Pourquoi les gens appellent ───┐ │
│            │ │ mer. 10:00 Visite · C. Dubois ││ Demande de devis    ███████ 41 │ │
│            │ │   Sam · 12 rue Paul Bert      ││ Question tarif      ███ 18     │ │
│            │ │ jeu. 14:30 Visite · R. Haddad ││ Disponibilités      ██ 11      │ │
│            │ └───────────────────────────────┘└────────────────────────────────┘ │
│            │ Forfait Pro · 312 / 500 appels · renouvellement le 1er janv.  [Gérer]│
└────────────┴──────────────────────────────────────────────────────────────────────┘
```

### 9.2 Inbox with detail (desktop ≥1280 px)

```
┌──────────┬─────────────────────────────┬───────────────────────────────────────────────────────┐
│ SIDEBAR  │ Inbox                        │ Claire Dubois  06 12 34 42 18          [Assigné: Sam ▾]│
│          │ [À traiter 4][À moi 2][Tous] │ Appel entrant · aujourd'hui 14:32 · 3 min 12   [Reporter ▾][✓ Traité][⋯]│
│          │ 🔍 Rechercher…     [Filtres]  │ ┌ Résumé ────────────────────────────┐ ┌ Contact ────────────┐ │
│          │ ─────────────────────────── │ │ Claire déménage un T3 (≈ 35 m³) du   │ │ Claire Dubois       │ │
│          │ ● Claire Dubois       14:32 │ │ 4e sans ascenseur, Lyon 3e, vers une │ │ 06 12 34 42 18      │ │
│          │   Devis T3 Lyon→Villeurb.   │ │ maison à Villeurbanne, le 14 février.│ │ claire@example.test │ │
│          │   [Prospect][Visite]   (SD) │ │ Visite réservée mer. 10 déc. 10:00.  │ │ Français · 1ère fois│ │
│          │ ● 06 •• •• 77 03     13:52 │ │ Prochaine étape : confirmer le besoin│ ├ Prospect ───────────┤ │
│          │   Transfert échoué          │ │ d'un monte-meuble avant la visite.   │ │ Visite planifiée ▾  │ │
│          │   [À rappeler]              │ └─────────────────────────────────────┘ │ Déménagement T3     │ │
│          │ ● Marc Lefèvre       12:40 │ ┌ Informations recueillies ─────────────┐│ ≈ 1 800 € · Sam     │ │
│          │   « Garde-meuble ? »        │ │ Départ    Lyon 3e, 4e sans ascenseur ✎││ Ouvrir →            │ │
│          │   [Question sans réponse]   │ │ Arrivée   Villeurbanne, maison        ✎│├ Rendez-vous ────────┤ │
│          │   Nadia B.           hier   │ │ Date      14 févr. (flexible ±3 j)    ✎││ mer. 10 déc. 10:00  │ │
│          │   Piano à déplacer          │ │ Volume    T3 ≈ 35 m³                  ✎││ Visite · Sam        │ │
│          │   [Formulaire]              │ │ Services  Emballage cartons           ✎││ [Modifier][Annuler] │ │
│          │                             │ │ Budget    — non demandé                ││├ Tâches ─────────────┤ │
│          │                             │ └───────────────────────────────────────┘│ ☐ Confirmer monte-  │ │
│          │                             │ ┌ Transcription ─────────────── 🔍 ─────┐│   meuble · jeu.     │ │
│          │                             │ │ ▶ ━━━━━●━━━━━━━━━━━━  0:47 / 3:12 1×  ││ + Tâche             │ │
│          │                             │ │ Réceptionniste  Bonjour, Déménagements ││├ Pourquoi cette ────┤ │
│          │                             │ │   Martin, je suis Léo, l'assistant IA… ││  réponse ? ▸        │ │
│          │                             │ │ Claire  Bonjour, je voudrais un devis… ││└────────────────────┘ │
│          │                             │ │   📅 Visite réservée mer. 10:00 · Sam   │                       │
│          │                             │ └───────────────────────────────────────┘│                       │
│          │                             │ ┌ Note interne… @mention   [Ajouter]    ┐│                       │
└──────────┴─────────────────────────────┴───────────────────────────────────────────────────────┘
```

### 9.3 Inbox detail (mobile 375 px, full-screen sheet)

```
┌─────────────────────────────┐
│ ←  Claire Dubois        ⋯   │
│ Appel · 14:32 · 3 min       │
│ [Prospect] [Visite réservée]│
├─────────────────────────────┤
│ Résumé                      │
│ Claire déménage un T3…      │
│ ▸ Prochaine étape : …       │
├─────────────────────────────┤
│ Informations   (6) ▾        │
│ Rendez-vous  mer. 10:00 ▾   │
│ Transcription ▶ 3:12  ▾     │
│ Notes (0) ▾                 │
├─────────────────────────────┤
│ [ 📞 Rappeler ] [ ✓ Traité ]│  ← sticky action bar
└─────────────────────────────┘
```

### 9.4 Leads board

```
Prospects                                [Tableau | Kanban]  [Filtres]   [+ Prospect]
┌ Nouveau (5) ──────┐┌ Contacté (3) ────┐┌ Visite planifiée (4)┐┌ Devis envoyé (6) ┐
│ Claire Dubois     ││ Rami Haddad      ││ Inès Moreau         ││ Paul Girard      │
│ Déménagement T3   ││ T2 · 3 janv.     ││ Maison 5p · 20 mars ││ Studio · 9 janv. │
│ 14 févr. · ≈1 800€││ ≈ 950 €     (AM) ││ ≈ 3 400 €      (SD) ││ 620 €       (AM) │
│ ⏰ aujourd'hui (SD)││ ⏰ ven.           ││ ⏰ mer. visite       ││ ⏰ relance lun.   │
└───────────────────┘└──────────────────┘└─────────────────────┘└──────────────────┘
```

### 9.5 Receptionist editor

```
Réceptionniste  ● Active (v7 publiée le 3 déc.)        [ Tester ]  [ Publier (3) ]
┌ Sections ─────────────┐┌──────────────────────────────────────────────────────────┐
│ ● Identité et voix    ││ Identité et voix                                          │
│ ● Accueil             ││ Prénom      [ Léo            ]                            │
│ ● Votre entreprise    ││ Voix        (●) Léo — calme      ▶  ( ) Camille — chaleureuse ▶ │
│ ● Services et tarifs  ││             ( ) Hugo — dynamique ▶  ( ) Inès — posée ▶   │
│ ● Questions fréquentes││ Langues     [✓] Français  [✓] English  (détection auto)  │
│ ◐ Qualification   ⚠ 1 ││ Ton         [ Professionnel et chaleureux ▾ ]            │
│ ● Rendez-vous         ││                                                           │
│ ● Transferts/urgences ││ Annonce IA (obligatoire)                                   │
│ ● Notifications       ││ « Je suis Léo, l'assistant virtuel de Déménagements …»   │
│ ───────────────────── ││  🔒 Requis par la loi européenne sur l'IA                  │
│ Historique des versions││                                                          │
│ Mode avancé           ││                         Modifications non publiées : 3 ●  │
└───────────────────────┘└──────────────────────────────────────────────────────────┘
```

### 9.6 Test console (Receptionist → Test)

```
┌ Tester votre réceptionniste ────────────────────────┬ Ce que Lunex a compris ─────────┐
│ Version testée : [ Brouillon (3 modifs) ▾ ]          │ Raison : Demande de devis        │
│                                                      │ Départ : Lyon 3e ✓               │
│        ( 🎙  Démarrer l'appel test )                  │ Arrivée : Villeurbanne ✓         │
│        ou  [ Écrire au lieu de parler ]               │ Date : 14 févr. ✓                │
│                                                      │ Volume : —                       │
│ Scénarios rapides :                                   │ Outils : vérifier_dispo → 3 créneaux│
│ [Demande de devis] [Question tarif] [Urgence]        │ Règles : aucune                  │
│ [Client mécontent] [Hors sujet] [Anglais]            │ Résultat prévu : Visite réservée │
│                                                      │ ─────────────────────────────── │
│ Réceptionniste : Bonjour, Déménagements Martin…      │ Ce test ne crée aucun prospect   │
│ Vous : Je voudrais un devis pour un T3…              │ ni rendez-vous réel.             │
│                                                      │ [👎 Réponse incorrecte] → note   │
└──────────────────────────────────────────────────────┴──────────────────────────────────┘
```

## 10. Component inventory

| Component | Used in | Notes |
|---|---|---|
| AppShell (sidebar, mobile tab bar, content) | All app pages | Sidebar collapse state in localStorage |
| WorkspaceSwitcher | Sidebar | Hidden with one workspace |
| ReceptionistStatusPill + popover | Sidebar, Receptionist | 4 states |
| UsageMeter | Sidebar (owner), Home, Billing | Amber at 80 %, red at 100 % |
| PageHeader (title, subtitle, actions, breadcrumbs) | All pages | One primary button maximum |
| StatTile | Home, Reports | Value, label, delta, optional link |
| BarChart (stacked), HBarList, LineChart, Heatmap | Home, Reports | Recharts, already a dependency |
| ActionList / NeedsActionRow | Home | Inline primary action |
| InboxList / InboxRow | Inbox | Virtualised above 200 rows |
| ViewTabs | Inbox, Leads | URL-synced |
| FilterPopover + FilterChips | Lists | Chips show active filters, × removes |
| SearchInput | Lists | 250 ms debounce, `/` focuses |
| DataTable | Leads, Contacts, Team, Audit, Invoices | TanStack Table; sticky header; column sort; row click |
| KanbanBoard / LeadCard | Leads | dnd-kit, keyboard drag support |
| Drawer (right, 640 px) / Sheet (mobile) | Details everywhere | Focus trap, Esc closes, URL param |
| SummaryCard | Interaction detail | Includes next-step line |
| FieldGrid (editable key-values) | Interaction, Lead | Inline edit, Enter saves, Esc cancels |
| TranscriptView + AudioPlayer | Interaction, Contact | Click-to-seek, search, tool events inline |
| Timeline / TimelineItem | Contact, Lead | Grouped by day |
| NoteComposer with @mention | Interaction, Contact, Lead | — |
| AssigneeSelect, StageSelect, SnoozeMenu | Inbox, Leads | — |
| CalendarWeek / CalendarDay / AgendaList | Calendar | Custom-built on CSS grid; avoid heavy calendar libraries |
| SlotPicker | Booking page, appointment popover | Shared with the public page |
| SectionNav + FormSection | Receptionist, Settings | Dirty indicators per section |
| VoicePicker (radio + preview) | Receptionist, Onboarding | Preview audio cached |
| QuestionListEditor | Receptionist → Qualification | Reorder, required toggle, type |
| FAQEditor | Receptionist | Question/answer pairs + import |
| KnowledgeSourceList | Receptionist | Website, file, text; sync status |
| RuleRow ("Si … alors …") | Transfers and urgent cases | Plain-language rule builder (fixed templates, no free logic) |
| PublishBar + DiffDialog | Receptionist | Shows changes in words |
| TestConsole | Receptionist → Test, Onboarding | Voice via browser WebRTC from provider SDK |
| ChecklistCard | Home (pre-live), Onboarding | — |
| Stepper | Onboarding | — |
| EmptyState | All lists | Icon (lucide, 24 px, muted) + 1 sentence + 1 action |
| Skeleton | All | Same geometry as content |
| Toast (with Undo) | Global | Sonner |
| ConfirmDialog | Destructive actions | Type the name to delete a workspace only |
| Banner (info, warning, danger) | Top of page | For system state, not marketing |
| Badge / OutcomeChip | Lists | Colour + text, never colour alone |
| Avatar / AvatarStack | Assignee | Initials on a tinted background |
| Tooltip | Icon buttons, metrics definitions | 400 ms delay |
| CommandPalette (P1) | Global | cmdk |

## 11. Visual design system

### 11.1 Evaluation of the current identity [REPO]

- **Landing** (`landing.css`): charcoal `#100e0c` / `#1b1715`, ember `#f8520f`, cream text `#fff8f1`, DM Sans, large display type, two custom script fonts, ambient radial ember glows. It is distinctive and warm. Keep it for marketing.
- **App** (`index.css`): a light DentAi token set (porcelain, linen, sand, navy text, teal accent, reserved red and amber) and tabular numerals. The current Lunex workspace reuses the dark landing panels.
- **Verdict:** keep **DM Sans**, **ember as the single brand accent**, the **warm neutral ramp** (porcelain, linen, sand, line) and the **reserved red and amber** rule. Drop teal as a second accent: two accents dilute the identity. Drop glows, gradients and script fonts inside the app. The app is **light by default** (long sessions, data density, printing to colleagues). A **dark theme** is derived from the landing charcoal so the two feel like one brand.

### 11.2 Colour tokens

Contrast ratios are calculated against the surface they sit on (WCAG relative luminance). Values marked * should be re-checked with a contrast tool during implementation.

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#fcfbf9` porcelain | `#100e0c` | App background |
| `--surface` | `#ffffff` | `#1b1715` | Cards, drawers |
| `--surface-2` | `#f5f3ef` linen | `#231e1b` | Hover rows, table header, inputs (dark) |
| `--surface-3` | `#ece8e1` sand | `#2e2724` | Selected row, pressed |
| `--border` | `#e3dfd8` | `#3a2f2a` | Dividers, card borders |
| `--border-strong` | `#c9c4ba` | `#55463e` | Inputs, focus-adjacent |
| `--text` | `#1c1916` | `#fff8f1` | Primary text (≈ 16:1 / 17:1) |
| `--text-2` | `#5a544d` | `#c4b8af` | Secondary (≈ 7:1* / 9:1*) |
| `--text-3` | `#736c64` | `#95887e` | Placeholder, meta (light 5.2:1 on white, 4.7:1 on `--surface-2`; dark 5.2:1) |
| `--brand` | `#f8520f` ember | `#f8520f` | Primary button fill, chart series 1, focus ring, active nav marker |
| `--on-brand` | `#1d0d06` | `#1d0d06` | Text on ember (≈ 5.6:1) |
| `--brand-text` | `#c43f0a` | `#ff7a3d` | Links, brand text on surfaces (≈ 5.2:1 on white) |
| `--brand-tint` | `#fff0e8` | `#3a1d10` | Selected nav item background, brand badges |
| `--success` / tint | `#1f7a4d` / `#e6f4ec` | `#4cc38a` / `#12301f` | Booked, won, verified |
| `--warning` / tint | `#855000` / `#fbf3e3` | `#f0b54a` / `#33250b` | Overdue, needs attention, 80 % usage |
| `--danger` / tint | `#a8281f` / `#fbf0ee` | `#ff6b5e` / `#3a1412` | Failed, urgent, destructive |
| `--info` / tint | `#1d5fa8` / `#e8f0fa` | `#7cb4ff` / `#11233a` | Neutral system info, chat channel |

**Rules:**
- Ember marks **action and identity only**: the primary button, the active nav indicator, focus ring, first chart series and the receptionist "active" dot. Ember is never used for status. Status uses success, warning and danger, always with an icon or text.
- One primary (ember) button per view.
- Chart palette: `brand`, `#8a817a` (neutral), `warning`. More than 3 series is not allowed on Home.

### 11.3 Typography

DM Sans (already self-hosted, variable 400–700). Base app size **14 px** (dense work UI); marketing stays at 16 px or more. `font-variant-numeric: tabular-nums` on numbers, times, money and phone numbers (the existing `num` utility).

| Token | Size / line height | Weight | Use |
|---|---|---|---|
| `display` | 28/34 | 600 | Onboarding step titles only |
| `h1` | 20/28 | 600 | Page titles |
| `h2` | 16/24 | 600 | Card and section titles |
| `h3` | 14/20 | 600 | Sub-sections, table group headers |
| `body` | 14/20 | 400 | Default |
| `body-strong` | 14/20 | 550 | Names in lists |
| `small` | 13/18 | 400 | Meta, secondary lines |
| `caption` | 12/16 | 500 | Badges, table headers (no uppercase; −0.01 em) |
| `stat` | 28/32 | 600, tabular | KPI values |

No uppercase eyebrow labels and no letter-spaced caps. French strings run about 20–30 % longer than English, so every label must fit when it grows by 30 %.

### 11.4 Space, layout, radius, elevation

- **Spacing scale (px):** 2, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64. Card padding 16 (dense) or 20. Page gutter 24 desktop, 16 mobile. Gap between cards: 16.
- **Grid:** content maximum width 1080 px (Home, Settings, Receptionist). Lists and Inbox are fluid. Breakpoints: 640 / 768 / 1024 / 1280 / 1536.
- **Radius:** 6 (inputs, buttons, badges 999 for pills only), 10 (cards, drawers' inner cards), 12 (dialogs, popovers). Never above 12 in the app (the landing's 16 stays on marketing).
- **Borders over shadows.** Cards use a 1 px border and no shadow. Shadows only on floating layers: `--shadow-pop: 0 8px 24px rgb(28 25 22 / .12)` for popovers and menus, and `--shadow-drawer` / `--shadow-dialog` (already defined). In dark mode shadows are replaced by a lighter border.
- **Row heights:** table 44, inbox 72, nav item 32, input 36 (44 on touch).

### 11.5 Component rules

- **Buttons:** `primary` (ember fill, on-brand text), `secondary` (surface + border), `ghost` (text only, hover surface-2), `danger` (danger text; fill only inside a confirm dialog). Sizes 28 / 36 / 44. Icon + label; icon-only buttons need a tooltip and `aria-label`. Loading replaces the label with a spinner and keeps the width.
- **Inputs:** label above (never placeholder-as-label), helper text below, error replaces helper text in danger with an icon. Phone input normalises to E.164 on blur and displays French spacing `06 12 34 42 18`.
- **Selects / menus:** Radix or Base UI primitives; type-ahead; current value checked.
- **Tabs:** underline style, 2 px ember indicator, counts in muted text.
- **Tables:** no zebra stripes; hover surface-2; selected surface-3; numeric columns right-aligned; truncation with tooltip; empty cells show `—`.
- **Cards:** only for grouping a distinct object or block. Do not nest a card inside a card. Lists inside cards use dividers, not sub-cards.
- **Badges:** 20 px pill, caption text, tint background + strong text colour. Outcome map: Prospect (brand-tint), Visite réservée (success), À rappeler (warning), Transfert échoué (danger), Question sans réponse (warning), Info (neutral), Indésirable (neutral muted).
- **Tooltips:** for definitions of every metric ("Prospects qualifiés : appels où toutes les questions obligatoires ont une réponse").
- **Dialogs:** only for confirmation and short forms (≤ 3 fields). Anything longer uses a drawer.
- **Drawers:** right, 640 px, URL-addressable, Esc closes, focus returns to the row.
- **Toasts:** bottom-right desktop, top on mobile; 5 s; an Undo action for reversible actions; errors persist until dismissed.
- **Avatars:** initials, 24 / 32 px, background from a hashed neutral-tint set (not brand).
- **Icons:** lucide-react (already installed), 16 px in UI, 20 px in nav, stroke 1.75. Icons accompany labels; never use an icon as the only carrier of meaning.
- **Skeletons:** surface-2 blocks with a 1.4 s opacity pulse (the existing `breathe` keyframes), disabled with reduced motion.
- **Empty states:** a 24 px muted lucide icon, one sentence, one action. **No illustrations in the app.** Illustrations and photos stay on marketing.

### 11.6 Motion

Durations 120 ms (hover, press), 180 ms (drawers, popovers), 240 ms (page-level). Easing `cubic-bezier(.2,.8,.2,1)`. Animate opacity and transform only. Uses: drawer slide, toast, row removal, new-item insert, KPI count-up only on first load (300 ms). Everything is honoured off with `prefers-reduced-motion` (already in `index.css`). Framer-motion is already installed; use CSS transitions where they suffice.

### 11.7 When to use images, illustrations, icons, charts and animation

| Medium | Use | Do not use |
|---|---|---|
| Photos | Marketing industry pages (the repo already has industry photos) | Inside the app |
| Illustrations | Not at all in P0 | Empty states, onboarding decoration |
| Icons | Nav, row type, buttons with labels, empty states | Decorative clusters, icon-only meaning |
| Charts | Only when time or distribution matters and the chart leads to a click | KPI decoration, gauges, donuts for 2 values |
| Animation | State change feedback | Ambient glows, looping effects, the equaliser in app (the landing's `HeroEqualizer` stays on marketing; a small static waveform is acceptable in the test console while speaking) |

### 11.8 Libraries

| Need | Choice | Why |
|---|---|---|
| Primitives and components | **shadcn/ui** copied into `web/src/components/ui`, Radix base (or Base UI, the 2026 default, [DOC]) | Accessible, owned source, Tailwind v4 compatible |
| Tables | TanStack Table | Headless, used by shadcn data table |
| Drag and drop | dnd-kit | Accessible keyboard dragging |
| Charts | **Recharts** (already a dependency) | Enough for bars, lines and a heat-map grid |
| Icons | **lucide-react** (already installed) | Matches shadcn |
| Toasts | sonner | Undo actions |
| Command palette | cmdk (P1) | Standard |
| Routing | react-router | Real URLs for drawers, views and deep links from emails |
| Data fetching | TanStack Query | Caching, optimistic updates, SSE invalidation |
| Forms | react-hook-form + zod | Dirty tracking for the Publish bar |
| i18n | i18next + react-i18next, ICU plurals | Replace the inline `t(fr, en)` helper with keys; FR is the source locale |
| Dates | `Intl` + date-fns-tz | Workspace timezone, not browser timezone |

### 11.9 Design tokens (CSS)

```css
@theme {
  --font-sans: "DM Sans", ui-sans-serif, system-ui, sans-serif;
  --text-xs: 12px; --text-sm: 13px; --text-base: 14px; --text-md: 16px; --text-lg: 20px; --text-xl: 28px;
  --radius-sm: 6px; --radius-md: 10px; --radius-lg: 12px;
  --color-brand: #f8520f; --color-on-brand: #1d0d06; --color-brand-text: #c43f0a; --color-brand-tint: #fff0e8;
  --color-bg: #fcfbf9; --color-surface: #ffffff; --color-surface-2: #f5f3ef; --color-surface-3: #ece8e1;
  --color-border: #e3dfd8; --color-border-strong: #c9c4ba;
  --color-text: #1c1916; --color-text-2: #5a544d; --color-text-3: #736c64;
  --color-success: #1f7a4d; --color-success-tint: #e6f4ec;
  --color-warning: #855000; --color-warning-tint: #fbf3e3;
  --color-danger: #a8281f;  --color-danger-tint: #fbf0ee;
  --color-info: #1d5fa8;    --color-info-tint: #e8f0fa;
  --shadow-pop: 0 8px 24px rgb(28 25 22 / .12);
  --ease-out: cubic-bezier(.2,.8,.2,1);
}
[data-theme="dark"] {
  --color-bg: #100e0c; --color-surface: #1b1715; --color-surface-2: #231e1b; --color-surface-3: #2e2724;
  --color-border: #3a2f2a; --color-border-strong: #55463e;
  --color-text: #fff8f1; --color-text-2: #c4b8af; --color-text-3: #95887e;
  --color-brand-text: #ff7a3d; --color-brand-tint: #3a1d10;
  --color-success: #4cc38a; --color-warning: #f0b54a; --color-danger: #ff6b5e; --color-info: #7cb4ff;
}
```

### 11.10 Accessibility

WCAG 2.2 AA. Visible focus (2 px ember ring, 2 px offset; already global). All drawers and dialogs trap focus and restore it. Every list is keyboard-navigable. Touch targets are 44 px on coarse pointers (already in `index.css`). The transcript is the text alternative for audio. Status is never shown by colour alone. Charts get a visually hidden data table. Language attributes switch with the locale (`lang="fr"`). Errors are announced with `aria-live="polite"`.

## 14. AI receptionist configuration experience

### 14.1 Principles

1. **Forms, not prompts.** Owners answer questions about their business. Lunex compiles the prompt. Research supports this: Fonio and Synthflow put the prompt at the centre and reviewers report long setups ([3P] G2); Aircall's guided sections ([DOC]) and Ringover's templates ([DOC]) are closer to what owners can do.
2. **Every field has an industry default.** An owner who changes nothing still gets a good receptionist.
3. **Draft → test → publish.** Edits never reach live calls until published. Every publish is a version with restore (Synthflow [DOC]).
4. **Rules, not graphs.** Transfers and urgent cases use plain-language rule rows from fixed templates.
5. **Explain, don't expose.** The "Pourquoi cette réponse ?" panel and the test console show what the AI understood and which facts it used. Prompts, model names and temperatures are hidden from owners. "Mode avancé" is operator-only in P0.

### 14.2 Sections

| Section | Fields (default for movers in italics) | Notes |
|---|---|---|
| Identité et voix | First name (*Léo*); voice (4 curated FR voices + 2 EN, each with a 6 s preview of the actual greeting); languages (*FR + EN, auto-detect*); tone (*Professionnel et chaleureux* / Direct et efficace / Très formel) | Previews generated once per voice + greeting, cached |
| Accueil / Greeting | Greeting (*« Bonjour, Déménagements Martin, je suis Léo, l'assistant virtuel. Comment puis-je vous aider ? »*); AI disclosure (locked sentence, editable wording only around it); recording notice (if recording on); after-hours variant | The disclosure is required by EU AI Act Art. 50 from 2 Aug 2026 ([CMS](https://cms.law/en/gbr/legal-updates/eu-ai-act-transparency-real-world-examples), [Travers Smith](https://www.traverssmith.com/knowledge/knowledge-container/is-it-a-bot-eu-ai-act-transparency-rules-take-effect-2-august-2026/), [3P legal]) |
| Votre entreprise | Description, service area (cities or postcodes, *Métropole de Lyon + 100 km*), address, hours (from Settings), what you **don't** do (*Pas de transport international, pas de garde-meuble*) | "What you don't do" sharply reduces wrong promises |
| Services et tarifs | Table: service, description, price type (*fixed*, *from*, *on quote only*), price, duration. Movers: *Visite technique gratuite*, *Déménagement T1–T5 : sur devis*, *Monte-meuble : à partir de 180 €* | "On quote only" forces the AI to never invent a price |
| Questions fréquentes | Q/A pairs (template provides 8), `Importer depuis mon site`, sources list (website, PDF, text) with sync status and size warning ([REC]: warn when a source is very large, because long sources lose detail) | Website import uses the same crawl as onboarding |
| Qualification | Ordered questions with *required* toggle and type (text, date, number, choice, address). Movers: *Adresse de départ (étage, ascenseur)*, *Adresse d'arrivée*, *Date souhaitée*, *Type de logement / volume*, *Objets lourds ou fragiles*, *Services en plus*, *Nom et rappel*. Wedding venues: *Date*, *Nombre d'invités*, *Budget*, *Type d'événement*. Garages: *Véhicule (marque, modèle, immatriculation)*, *Problème*, *Véhicule roulant ?* | Required answers define "qualified lead" |
| Rendez-vous | What the AI can book (*Visite technique 45 min, sur place*); who (*Sam*), when (template schedule), buffer (*30 min* travel), lead time (*≥ 24 h*), horizon (*14 days*), max per day; or *Ne pas réserver : proposer un rappel* | Uses the existing booking engine (atomic overlap check) |
| Transferts et urgences | Transfer number(s) with hours; rule rows: **Si** [le client demande un humain / mot urgent / client existant avec problème / question hors périmètre] **alors** [transférer à … / créer un rappel urgent / prendre un message]. Fallback if no answer: *créer une tâche À rappeler + SMS au responsable* | Templates provide sensible urgent keywords per industry (garage: *panne sur l'autoroute*; home services: *fuite, inondation, plus de chauffage*) |
| Notifications | Who gets what for new lead, booking and failed transfer (links to Settings → Notifications) | Shown here because owners look for it here |

Each section header shows a status dot: ● complete, ◐ incomplete optional, ⚠ problem (e.g. "Une question obligatoire n'a pas de libellé").

### 14.3 Publish, history and rollback

- **Publish** opens a dialog listing changes **in words**: `Tarif « Monte-meuble » : 150 € → 180 €`, `Nouvelle question : « Objets lourds ou fragiles ? »`. The owner must run at least one test on the draft if the greeting, transfer rules or booking rules changed (a soft gate: `Publier sans tester` is a secondary link).
- **History** lists versions: `v7 · publiée par Alex · 3 déc. 18:04 · 3 changements`, with `Voir`, `Comparer avec la version actuelle` and `Restaurer` (creates v8 identical to the chosen one).
- **Calls are tagged with the version** that handled them. Reports (P1) can compare versions.

### 14.4 Test console

- **Voice test in the browser** (WebRTC through the voice provider's web SDK) against draft or published, plus a "type instead" mode for noisy environments.
- **Quick scenarios** generate a synthetic caller opening line per industry ("Devis", "Urgence", "Client mécontent", "Anglais", "Hors sujet").
- The **right panel** live-updates collected fields, tools called and rules triggered.
- **Test calls never create real records.** They are stored as `interaction.is_test = true`, visible in the History tab of the test console for 7 days.
- `👎 Réponse incorrecte` attaches the turn to a note. If the owner types the correct answer, it offers `Ajouter à la FAQ`.
- **P1:** saved scenarios re-run automatically before publish (lightweight regression, inspired by Vapi test suites [DOC]).

### 14.5 Advanced and debug (operator, later owners)

The operator console shows, per call: the compiled system prompt and version, the model and voice provider, the per-turn latency, tool calls with payloads, knowledge chunks retrieved, rule evaluations and provider cost. Owners never see this in P0. In P2, consider an opt-in "Mode avancé" for agencies with a custom-instructions field appended to the compiled prompt, behind a warning.

## 20. UX acceptance criteria (essential pages)

**Global**
- Every page renders at 375, 768, 1280 and 1536 px without horizontal scroll (except tables, which scroll inside their container).
- All text is translatable; FR and EN complete; no string overflows when it grows by 30 %.
- Axe or Lighthouse accessibility shows no serious issues; full keyboard operation; focus visible.
- Every list has empty, loading, error and populated states implemented and reachable in Storybook or a fixture route.
- No tenant can read another tenant's data via any route (automated test per endpoint).
- Time-to-interactive under 2.5 s on a mid-range phone on 4G for Home and Inbox.

**Home**
- KPI values equal the counts from Inbox, Leads and Calendar filters for the same period (automated reconciliation test).
- With 0 calls and not live, only the setup checklist shows.
- Needs-action rows act inline; completing one updates the count without a reload.
- A receptionist outage banner appears within 2 minutes of detection.

**Inbox**
- A call that ended appears in the list with summary and outcome within 60 s (p95) of hang-up.
- Opening an item with the keyboard (`Enter`) and closing it (`Esc`) returns focus to the same row.
- "Marquer traité" auto-advances, and Undo restores the item within 5 s.
- The transcript click-to-seek is accurate to within 1 s.
- Editing an extracted field updates the linked lead and logs the change.
- Masked numbers in the list; full number in detail; staff see the same.

**Leads**
- A second call from the same number about the same service does not create a second open lead.
- Dragging to Perdu requires a reason; dragging is possible by keyboard.
- CSV export contains exactly the filtered rows; hidden from staff.

**Calendar**
- AI-booked and manual appointments share one capacity; double-booking is impossible under concurrent requests (the existing test continues to pass).
- Cancelling with "Prévenir le client" sends SMS or email and logs it on the contact.
- All times show in the workspace timezone, labelled when it differs from the browser's.

**Receptionist**
- No change affects live calls before Publish.
- Publish shows a human-readable diff; restoring any version creates a new version.
- The AI disclosure sentence cannot be removed.
- A test call starts within 3 s of clicking and creates no real records.

**Onboarding** (see [03 §13](03-journeys-and-experiences.md#13-onboarding-architecture))
- A new owner can complete a browser test call within 10 minutes of sign-up without help (measured in usability tests).
- Every step can be resumed after closing the browser.
