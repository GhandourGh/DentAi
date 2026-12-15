# 03 · Journeys and experiences

[← Index](README.md)

Everything here is **[REC]** unless a source is cited. The example data is fictional: *Déménagements Martin* in Lyon, with owner Alex Martin, estimator Sam Diallo and office admin Léa Petit. The receptionist is called **Léo**, the Lunex number is **04 •• •• 12 34**, and the business line is **04 78 •• •• 90**.

## 12. End-to-end user journeys

Each scenario has one table. Columns repeat in this order: **User · System · AI · Screens · Notifications · Data changes · Failure handling · Outcome**. Mermaid diagrams cover the four flows where timing matters.

### 12.1 Owner creates an account and activates the receptionist

| | |
|---|---|
| User | Alex signs up from `lunex.ai/tarifs`, enters "Déménagements Martin", picks *Déménagement*, pastes the website, accepts the imported services and FAQ, picks voice *Léo*, runs a browser test, requests a number, sets forwarding on the business line, verifies it and clicks `Activer` |
| System | Creates the user, workspace and owner membership. Applies the movers template. Starts the website crawl job. Creates receptionist v1 (draft), provisions the number (or queues it for document checks), places the forwarding check call, and publishes v1 on activation |
| AI | Extracts services, prices, FAQ and service area from the website. During the test call, answers as Léo from the draft |
| Screens | `/signup` → `/onboarding/business` → `/import` → `/receptionist` → `/availability` → `/test` → `/go-live` → Home with the checklist at 5/5 |
| Notifications | Verification email. "Votre numéro est prêt" email (if it was queued). "Réceptionniste active" email with the forwarding summary |
| Data changes | `users`, `workspaces`, `memberships`, `receptionist_versions` v1, `knowledge_sources`, `phone_numbers`, `audit_log` (`receptionist.published`, `phone.forwarding_verified`) |
| Failure handling | Import fails or finds little → manual form pre-filled from the template. Number awaiting documents → "En attente" state; the browser test remains available. Forwarding check fails → carrier-specific help and a retry; activation is blocked until it passes or the owner chooses "Je vérifierai plus tard" (status stays `○ Pas en ligne`) |
| Outcome | Calls to the business line that go unanswered or arrive while the line is busy reach Léo. The trial counter starts at go-live, not at sign-up |

### 12.2 A customer calls a moving company for a quote

```mermaid
sequenceDiagram
  autonumber
  participant C as Caller (Claire)
  participant B as Business line
  participant V as Voice platform
  participant L as Lunex API
  participant W as Worker
  C->>B: Calls 04 78 •• •• 90
  B-->>V: No answer after 15 s → conditional forward
  V->>L: call.started (number, caller ID)
  L-->>V: Published config v7 + contact match (none)
  V->>C: "Bonjour, Déménagements Martin, je suis Léo, l'assistant virtuel…"
  C->>V: "Je voudrais un devis pour un T3…"
  loop Qualification questions
    V->>C: Asks the next required question
    C->>V: Answers
  end
  V->>L: tool check_availability(visit, next 14 days)
  L-->>V: 3 slots
  V->>C: Offers 2 slots
  C->>V: "Mercredi 10 h"
  V->>L: tool book_visit(slot, name, phone, address)
  L-->>V: confirmed (appointment id)
  V->>C: Confirms + "Vous recevez un SMS de confirmation"
  C->>V: Hangs up
  V->>L: call.ended (transcript, duration, recording if enabled)
  L->>W: enqueue post_call(interaction)
  W->>W: Extraction (JSON schema) → summary, fields, reason, outcome
  W->>L: Upsert contact, lead, task. Send SMS + owner notification
  L-->>L: SSE interaction.created → Inbox, Home
```

| | |
|---|---|
| User | Claire calls, answers questions and picks a slot |
| System | Matches the contact by E.164 number, loads the published config, serves tools, stores the transcript, and runs post-call processing |
| AI | Discloses that it is an AI, asks the movers qualification questions in order, never quotes a price for *sur devis* services, and offers slots only from `check_availability` |
| Screens | None for the caller. Staff see Inbox and Home update |
| Notifications | Caller: SMS confirmation (§15.4). Owner: "Nouveau prospect qualifié · Claire Dubois · visite mer. 10:00" (email + SMS by default). Sam: calendar invite + SMS |
| Data changes | `contacts` (new), `interactions` (channel `phone`, outcome `visit_booked`), `transcript_segments`, `leads` (stage `Visite planifiée`), `appointments`, `tasks` (if a next step was extracted) |
| Failure handling | Tool timeout → the AI says it will have someone confirm the slot, and creates a `callback_requested` task. Extraction fails → the interaction is still shown with the transcript and "Résumé indisponible", and the worker retries 3 times |
| Outcome | Within 60 s of hang-up (p95), the item is in Inbox → À traiter with summary, fields and booked visit |

### 12.3 The AI collects the details and creates a lead

This is the post-call half of 12.2. It is specified separately because it is the core data rule.

| | |
|---|---|
| User | None |
| System | Validates the extracted JSON against the industry's question schema. **Lead rule:** one open lead per contact and service. Update it if one exists, otherwise create it. "Qualifié" = all required answers present |
| AI | One extraction call produces `{summary, next_step, reason, outcome, fields{}, language, wants_callback, urgency}`. Values come only from the transcript; anything not said stays null |
| Screens | Inbox detail → "Informations recueillies"; Leads table and board |
| Notifications | "Nouveau prospect" only if qualified; otherwise the item goes into À traiter as "Prospect incomplet" |
| Data changes | `leads.qualification` (JSON), `leads.stage = Nouveau` (or `Visite planifiée` if booked), activity entry on the contact timeline |
| Failure handling | Conflicting values (two dates mentioned) → keep the last confirmed one and flag the field `à vérifier` (amber dot). Staff edits are logged, and Lunex never overwrites staff edits on later calls |
| Outcome | No duplicates. A complete record that staff can act on without listening to the call |

### 12.4 The AI schedules an estimate visit

| | |
|---|---|
| User | Caller chooses a slot. Sam receives the visit |
| System | `check_availability` applies hours, closures, buffer (30 min), lead time (24 h), horizon (14 days) and per-estimator capacity. `book_visit` re-checks inside a transaction (existing atomic overlap check [REPO]) |
| AI | Offers at most 2 slots at a time and reads dates in full ("mercredi 10 décembre à 10 heures"). Confirms address and phone before booking |
| Screens | Calendar (event with ✦ marker), Inbox, Lead drawer |
| Notifications | Caller SMS with manage link. Sam: SMS + `.ics`. Reminder SMS 24 h before (§15.5) |
| Data changes | `appointments` (created_by `receptionist`, `manage_token_digest`), lead stage change |
| Failure handling | Slot taken between offer and booking → the tool returns `conflict` plus new slots and the AI offers them. No slot within the horizon → the AI offers a callback and creates a task |
| Outcome | A confirmed visit with no human involved, and the customer can reschedule without calling |

### 12.5 A staff member receives the lead and follows up

| | |
|---|---|
| User | Sam gets an SMS, taps the link, reads the summary on mobile, taps `Rappeler`, calls Claire, adds a note ("Monte-meuble nécessaire, accès rue étroite"), moves the stage to *Contacté* and later to *Devis envoyé* |
| System | Deep link `/w/martin/inbox?item=…` opens the mobile sheet. `tel:` link logs a `call_attempt`. A stage change is logged, and the item is marked done when the stage moves beyond *Nouveau* or someone presses `✓ Traité` |
| AI | None |
| Screens | Inbox detail (mobile, [02 §9.3](02-pages-and-design-system.md#93-inbox-detail-mobile-375-px-full-screen-sheet)), Lead drawer |
| Notifications | None to others, unless the note contains an @mention |
| Data changes | `notes`, `leads.stage`, `interactions.state = done`, `tasks.completed_at` |
| Failure handling | Lead untouched for 2 h → shows as overdue in "À rappeler" on Home. At 24 h, the owner gets the daily digest line "1 prospect sans suite depuis 24 h" |
| Outcome | The lead moves forward in under a minute of screen time |

### 12.6 A customer asks something the AI cannot answer

| | |
|---|---|
| User | Marc asks: « Faites-vous le garde-meuble ? » The FAQ doesn't say |
| System | Retrieval returns nothing above the confidence threshold |
| AI | Does not guess: « Je n'ai pas cette information, je préfère qu'un conseiller vous réponde. Puis-je prendre votre numéro pour qu'on vous rappelle ? » Then it continues the rest of the call normally |
| Screens | Inbox item with outcome `Question sans réponse`. Actions: `Répondre au client` + `Ajouter la réponse à la base de connaissances` |
| Notifications | Included in the owner's new-items notification. Not urgent |
| Data changes | `interactions.unanswered_questions[]`, task `callback`. When the owner answers, a Receptionist draft FAQ entry is created (not published until the owner publishes) |
| Failure handling | The same question unanswered 3 or more times in 7 days → Home needs-action row "3 clients ont demandé « garde-meuble »" |
| Outcome | The customer is called back, and the next caller gets the answer |

### 12.7 The AI escalates the conversation to a human

```mermaid
sequenceDiagram
  autonumber
  participant C as Caller
  participant V as Voice platform
  participant L as Lunex API
  participant H as Alex (mobile)
  C->>V: "Le camion n'est pas arrivé, c'est urgent !"
  V->>L: Rule check (urgent keyword + existing customer)
  L-->>V: Rule "Transférer à Alex" (hours 7:00–20:00, inside hours)
  V->>C: "Je vous passe Alex tout de suite, restez en ligne."
  V->>H: Warm transfer (whisper: "Client urgent: camion pas arrivé")
  alt Alex answers within 25 s
    H-->>C: Connected
    V->>L: call.ended (transferred = true)
  else No answer / busy / outside hours
    V->>C: "Alex n'est pas disponible. Je crée un rappel urgent, il vous rappelle dans les plus brefs délais."
    V->>L: call.ended (transfer_failed)
    L->>H: SMS "URGENT · rappeler 06 •• •• 77 03 · camion pas arrivé"
    L-->>L: Inbox item danger "Transfert échoué", task due now
  end
```

| | |
|---|---|
| User | Caller asks for a person or says an urgent keyword. Alex answers or does not |
| System | Evaluates rules deterministically (rules decide, the model words it). Warm transfer with a whisper summary |
| AI | Announces the transfer and collects the callback number before transferring |
| Screens | Inbox (`Transféré` or `Transfert échoué`), Home needs-action |
| Notifications | Failed → SMS to the rule target and to the owner immediately |
| Data changes | `interactions.outcome`, `escalation_reason` (fixed list: *Demande un humain*, *Urgence*, *Client existant – problème*, *Hors périmètre*, *Client mécontent*), task with `due_at = now` |
| Failure handling | Transfer target unreachable 3 times in a day → Home warning "Le transfert vers Alex échoue souvent. Ajouter un second numéro ?" |
| Outcome | An urgent caller reaches a person, or gets a guaranteed fast callback |

### 12.8 A business owner updates business information

| | |
|---|---|
| User | Alex changes *Monte-meuble* from 150 € to 180 € and adds a closure for 24–26 Dec, tests "Combien coûte le monte-meuble ?" and publishes |
| System | Saves the draft (dirty dots per section). Publish shows the diff, creates v8, and hot-swaps the config for new calls (calls in progress keep v7) |
| AI | The test console answers 180 € and shows "Source : Services et tarifs" |
| Screens | Receptionist editor → Test → Publish dialog → History |
| Notifications | Owner and admins: "v8 publiée par Alex" (in-app audit only; no email) |
| Data changes | `receptionist_versions` v8, `audit_log`. Hours and closures live in Settings → Business, and a change there also creates a receptionist version automatically |
| Failure handling | Publish validation errors (e.g. a required question without a label) block publishing and jump to the section. Restore v7 in one click if v8 is wrong |
| Outcome | The change is live for the next call, with a version trail |

### 12.9 A manager reviews AI performance

| | |
|---|---|
| User | Léa (admin) opens Home (P0) or Reports (P1), sees 39 % booking rate on bookable calls, opens "Questions sans réponse", adds 2 FAQ answers, checks the top escalation reason and listens to 2 calls marked 👎 |
| System | Computes metrics from interactions (bookable = reason in the template's bookable set) |
| AI | Groups unanswered questions by similarity (P1 batch job) |
| Screens | Home → Reports → Inbox filtered by outcome → Receptionist |
| Notifications | Weekly email (P1): "Cette semaine : 86 appels, 23 prospects, 9 visites, 4 questions sans réponse" |
| Data changes | FAQ drafts, version publish |
| Failure handling | Too few calls for a meaningful rate (< 20 bookable) → show counts, not percentages |
| Outcome | A 10-minute weekly improvement loop |

### 12.10 A business invites a new employee

| | |
|---|---|
| User | Alex opens Settings → Team → `Inviter`, enters sam@example.test with role *Équipe*. Sam opens the email, sets a password and lands on Inbox → Assignés à moi |
| System | Signed single-use invite, 7-day expiry, bound to the email (existing flow [REPO], plus the email delivery that is now P0) |
| AI | None |
| Screens | Settings → Team, `/join/:invite`, staff sidebar ([01 §7](01-research-and-architecture.md#7-navigation-structure)) |
| Notifications | Invite email. Alex: "Sam a rejoint l'espace" |
| Data changes | `invitations`, `users`, `memberships(role=staff)`, `audit_log` |
| Failure handling | Expired → "Invitation expirée, demandez-en une nouvelle à Alex". Email already in another workspace → join creates a second membership, and the switcher appears |
| Outcome | Sam works leads on mobile and never sees settings |

### 12.11 A call fails because of a technical issue

```mermaid
sequenceDiagram
  autonumber
  participant C as Caller
  participant V as Voice platform
  participant L as Lunex API
  participant O as Owner
  participant Ops as Operator console
  C->>V: Forwarded call arrives
  V->>L: call.started / tool call
  L--xV: Timeout (API down) or LLM error
  alt Config fetch fails
    V->>V: Use cached last-known config (fail-safe prompt + no tools)
    V->>C: Takes name, number and reason only
  else Platform cannot run the agent
    V->>C: Fallback: forward to business line / voicemail
  end
  V->>L: call.ended (error code) — retried webhook
  L-->>L: Interaction outcome = failed, Inbox danger item
  L->>O: Email + SMS if ≥ 2 failures in 15 min
  L->>Ops: Alert + incident candidate
```

| | |
|---|---|
| User | Caller hears a degraded but polite flow, or reaches voicemail |
| System | Three layers. (1) The voice platform has a fallback destination configured per number (business line, then voicemail). (2) The webhook is idempotent on `provider_call_id`, and late arrival is reconciled by a 5-minute poll of the provider's call list. (3) A health check calls each tenant's number once a day (P1) |
| AI | In degraded mode: message-taking only, no booking promises |
| Screens | Inbox item `Échec technique` with `Voir le diagnostic` (plain words: "Notre service n'a pas répondu à temps. L'appelant a été redirigé vers votre messagerie."), Home banner if repeated, operator Calls page |
| Notifications | Owner: SMS + email when ≥ 2 failures in 15 min or forwarding appears disabled. Operator: immediate alert |
| Data changes | `interactions.outcome = failed`, `failure_code`, `incidents` (operator) |
| Failure handling | Single failure: Inbox only. Repeated: banner + alert. Global: incident mode (§16.4) |
| Outcome | No call is silently lost. Each failed call is visible with a callback path |

### 12.12 A business reaches its monthly usage limit

**Decision:** never stop answering in the middle of a billing cycle. A missed call costs the owner more than the overage does.

```mermaid
sequenceDiagram
  autonumber
  participant L as Lunex
  participant O as Owner
  participant V as Voice platform
  L->>O: 80 % — email "400/500 appels. Projection : 560 d'ici le 31."
  L->>O: 100 % — email + SMS "Forfait atteint. Les appels continuent (0,40 €/appel). Plafond : 600."
  Note over L: Overage billed per handled call up to the cap (default 120 %)
  L->>O: 120 % — email + SMS "Plafond atteint : mode message activé"
  L->>V: Switch config to message mode (disclose, take name/number/reason, no booking)
  O->>L: Upgrades plan or raises cap in Billing
  L->>V: Restore published config immediately
```

| | |
|---|---|
| User | Owner gets warnings and upgrades or raises the cap |
| System | Counts handled calls (spam and calls under 10 s are excluded and shown as such). Stripe metered overage. The cap is owner-editable (100–200 %) |
| AI | In message mode: short calls, no booking, "Un conseiller vous rappelle" |
| Screens | Usage meter (sidebar, Home, Billing) turns amber at 80 % and red at 100 %. Banner at the cap |
| Notifications | 80 %, 100 %, cap reached, cycle reset |
| Data changes | `usage_counters`, `subscriptions.overage_cap`, `workspace.mode = message_only` |
| Failure handling | Payment fails → 7-day grace with banners, then message mode (never a dead line) |
| Outcome | Predictable bills, and calls are always answered |

### 12.13 A customer requests deletion of their personal information

| | |
|---|---|
| User | Claire emails the business, or says on a call « Supprimez mes données ». The owner opens her Contact → `⋯ Supprimer (RGPD)` |
| System | The dialog lists what will be deleted (contact, transcripts, recordings, notes, open tasks) and what is kept anonymised (appointment slots, invoiced-job references if a legal obligation applies; aggregated counts). It records a `deletion_request` with requester and date. Hard-deletes within 24 h (job), excluding backups, which expire under the backup retention policy (already documented [REPO]) |
| AI | If asked on a call: "Je transmets votre demande, l'entreprise vous confirmera la suppression." It creates a task `Demande RGPD`. **The AI never deletes anything itself** |
| Screens | Contact page, Settings → Privacy → requests log |
| Notifications | Owner: task "Demande de suppression (délai légal 1 mois)". Optional confirmation email or SMS to the customer |
| Data changes | Rows deleted; `audit_log` keeps "contact supprimé (RGPD) par Alex" without personal data; provider recordings deleted through the API |
| Failure handling | Provider delete fails → retried, and shown as "Suppression en cours" until confirmed |
| Outcome | Erasure is done within the 1-month GDPR deadline and can be proven |

## 13. Onboarding architecture

**Goal:** a browser test call in **about 5 minutes**, and the first real AI-handled call the same day. This follows the Vapi and Fonio browser-test pattern ([DOC], [01 §2.1](01-research-and-architecture.md#21-ai-voice-agent-platforms-developer-facing)) and Rosie's website-based setup ([DOC]).

| # | Step | Essential? | Target | Defaults | Validation | Recovery |
|---|---|---|---|---|---|---|
| 0 | Account (email, password, business name) | Yes | 0:45 | — | Email format, password ≥ 12 | Existing email → sign-in link |
| 1 | Business + industry | Yes | 1:00 | Industry template: hours, questions, reasons, greeting, urgent keywords. Timezone from browser | Name, industry, city | — |
| 2 | Website import | Optional (recommended) | 1:00 | Crawl ≤ 30 pages, extract services, prices, FAQ, area | URL reachable | Fails or finds < 3 facts → "Nous n'avons pas trouvé grand-chose" + manual form pre-filled from the template. Google Business profile import in P1 |
| 3 | Receptionist essentials (name, voice, greeting, languages) | Yes, with defaults accepted | 0:45 | *Léo*, voice 1, template greeting, FR+EN | Disclosure locked | — |
| 4 | Lead questions + availability | Yes, with defaults accepted | 1:00 | Template questions, Mon–Fri 9–18, visit 45 min, or "Rappel uniquement" | ≥ 1 required question | — |
| 5 | Test call in the browser | Yes | 1:30 | Quick scenarios | Microphone permission | Microphone blocked → "type instead" mode |
| 6 | Go live: number + forwarding + activate | Yes to go live | 3–10 min (or waiting on documents) | Lunex number; carrier detected from the business line; "renvoi si pas de réponse / occupé" | Verification call succeeds | See below |
| — | Invite team, notifications, billing, integrations | No: Home checklist afterwards | — | Owner gets email + SMS | — | — |

**Progress indicator:** a top stepper `1 Entreprise · 2 Import · 3 Réceptionniste · 4 Questions · 5 Test · 6 Mise en ligne`. Steps are clickable backwards, and each step autosaves so the owner can leave and resume (`/onboarding/:step`). After step 5, a `Passer à plus tard` link lands on Home with the checklist, and the status shows `○ Pas en ligne`.

**The industry choice must visibly change what follows** (Notion lesson, [3P]). Step 4 shows the movers questions with the label "Proposées pour les déménageurs".

**French number and documents.** French local numbers at Twilio require a French address and an Extrait K-bis or SIREN ([telephony_france.md](../../research_notes/DentAI%20product%20plan%20France/telephony_france.md), [DOC] at time of that research). Step 6 therefore asks for SIREN and an uploaded K-bis. If verification is pending: state "Numéro en cours d'attribution (généralement 1–3 jours ouvrés)". The browser test and all editing stay available, and Lunex emails when the number is ready. The exact delay is to be measured in the pilot.

**Forwarding instructions (marked to-verify per carrier before launch).** Conditional forwarding uses the standard GSM codes: no answer `**61*<number>#`, busy `**67*<number>#`, unreachable `**62*<number>#`. Fixed lines and box lines (Orange, SFR, Bouygues, Free) use the carrier's customer area or their own codes. Lunex shows a carrier picker with step-by-step text for each, then `Vérifier le renvoi`: Lunex calls the business line, the owner lets it ring, and the call must reach Léo. Failure states: "L'appel n'est pas arrivé chez Léo. Vérifiez que le renvoi « si pas de réponse » est actif. [Revoir les étapes] [Contacter le support]".

**Trial and billing.** No card is needed to try. The trial includes 50 handled calls or 14 days after go-live, whichever comes first. **The counter starts at go-live, never at sign-up.** A card is requested in-app at 80 % of the trial or 3 days before it ends. Without a card at the end, the receptionist switches to message mode for 7 days, then forwarding is reported as inactive and the owner is asked to remove it. Billing never starts before go-live.

**Wireframes**

```
Step 1 · Entreprise                                    ● ○ ○ ○ ○ ○
┌──────────────────────────────────────────────────────────────┐
│ Parlez-nous de votre entreprise                               │
│ Nom          [ Déménagements Martin                       ]  │
│ Ville        [ Lyon                                        ]  │
│ Activité     (●) Déménagement  ( ) Garage  ( ) Artisan/dépannage│
│              ( ) Lieu de réception  ( ) Immobilier  ( ) Autre   │
│ Site web     [ https://demenagements-martin.example        ]  │
│              On l'utilise pour préremplir vos services et FAQ. │
│                                                 [ Continuer → ]│
└──────────────────────────────────────────────────────────────┘
```

```
Step 2 · Import                                        ● ● ○ ○ ○ ○
┌──────────────────────────────────────────────────────────────┐
│ Voici ce que nous avons trouvé sur votre site  (12 pages lues)│
│ Services et tarifs                                  [Tout ✓]  │
│  ☑ Visite technique — gratuite                                │
│  ☑ Déménagement T1–T5 — sur devis                             │
│  ☑ Monte-meuble — à partir de 150 €          ✎               │
│ Questions fréquentes (6)                            [Voir ▾]  │
│ Zone desservie : Métropole de Lyon + 100 km          ✎        │
│ ⓘ Vérifiez les prix : Léo les dira aux clients.               │
│ [ ← Retour ]                       [ Ajouter à la main ] [ Continuer → ]│
└──────────────────────────────────────────────────────────────┘
```

```
Step 6 · Mise en ligne                                 ● ● ● ● ● ●
┌──────────────────────────────────────────────────────────────┐
│ 1 Votre numéro Lunex     04 •• •• 12 34   ✓ attribué          │
│ 2 Votre opérateur        [ Orange (ligne fixe) ▾ ]             │
│   Activez « renvoi si pas de réponse » vers 04 •• •• 12 34 :   │
│   1. Espace client > Ma ligne > Renvois …   (à vérifier)       │
│   ☐ Aussi quand la ligne est occupée (recommandé)              │
│ 3 Vérification          [ Vérifier le renvoi ]                 │
│   ⏳ Nous appelons le 04 78 •• •• 90… laissez sonner.           │
│   ✓ Léo a bien reçu l'appel.                                   │
│                                          [ Activer Léo ● ]     │
└──────────────────────────────────────────────────────────────┘
```

## 15. Customer-facing experience

**Decision: callers never get an account or an app.** Every caller need is met by the call itself, an SMS, an email and one signed link per booking (already built [REPO]). A **public booking page** (`book.lunex.ai/b/:slug`) is justified only when the business wants online self-booking from its website or Google profile. It is opt-in and off by default. A **customer portal** is not built (P3): no evidence that service-business customers want logins.

### 15.1 Caller journey

1. **Call** the business's usual number. Forwarding is invisible.
2. **Disclosure** in the first sentence (EU AI Act Art. 50 applies from 2 Aug 2026, [3P legal], see [02 §14.2](02-pages-and-design-system.md#142-sections)):
   - FR: « Bonjour, Déménagements Martin, je suis Léo, l'assistant virtuel de l'entreprise. Comment puis-je vous aider ? »
   - EN: "Hello, Déménagements Martin, I'm Léo, the company's virtual assistant. How can I help?"
3. **Language:** auto-detected from the first turn, with a switch on request ("Can we speak English?").
4. **Natural conversation:** one question at a time, confirm by repetition ("Donc le 14 février, c'est bien ça ?"), read numbers in groups, and never more than 2 options at once.
5. **Information** comes only from the knowledge base. For *sur devis* services the AI explains the free estimate visit.
6. **Contact details:** the caller's number is confirmed ("Je peux vous rappeler au 06 12 34 42 18 ?"), so dictation is needed only if it is hidden or different. Email is optional and spelled back.
7. **Quote or booking:** see 12.2–12.4.
8. **Human at any time:** "Je veux parler à quelqu'un" triggers the transfer rule, or a callback with a promised window ("dans l'heure ouvrée").
9. **Close:** recap + "Vous allez recevoir un SMS". Average target length: under 4 minutes.

### 15.2 Recording and transcription

- **Recording is off by default.** Transcription is on because it is needed to deliver the service (summary, lead). The privacy notice and DPA describe it; legal review is needed (see [04 §22](04-technical-and-roadmap.md#22-open-questions-risks-and-assumptions)).
- The CNIL position: recording must not be triggered automatically for all calls and whole conversations, and callers must be informed of their right to object before the end of the call, for example by a message at the start ([CNIL — écoute et enregistrement](https://www.cnil.fr/fr/lecoute-et-lenregistrement-des-appels-sur-le-lieu-de-travail), [CNIL Direct FAQ](https://www.cnil.fr/fr/cnil-direct/question/enregistrement-ou-ecoute-des-conversations-telephoniques-faut-il-informer-ses)) [DOC].
- If the owner opts in (Settings → Phone), the greeting adds: « Cet appel peut être enregistré pour améliorer notre service ; dites "pas d'enregistrement" si vous vous y opposez. » If the caller says so, recording stops for that call, the contact is flagged `Opposé à l'enregistrement`, and the transcript is kept unless they also object to it.
- Recording retention: 30 days by default, 90 days maximum. It is deleted with the contact.

### 15.3 SMS sender

French operators block A2P SMS sent from ordinary mobile numbers. Confirmations must use a **registered alphanumeric sender ID**, and the AF2M rules tightened from 1 March 2026 ([telephony_france.md](../../research_notes/DentAI%20product%20plan%20France/telephony_france.md)). Lunex registers one sender per business (`DEMMARTIN`, max 11 characters). Until a business's sender is approved, Lunex sends under a shared sender `LUNEX` with the business name in the text, and email is used when the caller gave an address. Each SMS is ≤ 160 GSM-7 characters where possible and contains no marketing.

### 15.4 Message templates

| Message | FR | EN |
|---|---|---|
| Visit booked | `Déménagements Martin : visite technique confirmée mer. 10/12 à 10h, 12 rue Paul Bert, Lyon 3e. Modifier/annuler : lnx.to/m/8fK2q` | `Déménagements Martin: estimate visit confirmed Wed 10 Dec 10:00, 12 rue Paul Bert, Lyon 3. Change/cancel: lnx.to/m/8fK2q` |
| Reminder (24 h before) | `Rappel : visite Déménagements Martin demain 10h. Modifier/annuler : lnx.to/m/8fK2q` | `Reminder: Déménagements Martin visit tomorrow 10:00. Change/cancel: lnx.to/m/8fK2q` |
| Callback promised | `Déménagements Martin a bien reçu votre demande. Un conseiller vous rappelle aujourd'hui avant 18h.` | `Déménagements Martin received your request. Someone will call you back today before 6 pm.` |
| Rescheduled / cancelled | `Votre visite est déplacée au jeu. 11/12 à 14h30.` / `Votre visite du 10/12 est annulée. Pour reprendre RDV, appelez le 04 78 •• •• 90.` | `Your visit moved to Thu 11 Dec 14:30.` / `Your visit on 10 Dec is cancelled. To rebook call 04 78 •• •• 90.` |

Email versions carry the same text plus an `.ics` attachment, the business address and a one-line privacy notice with a link. The language follows the call language.

### 15.5 Manage-booking page (`book.lunex.ai/m/:token`)

- **No login.** The signed token is single-purpose, its digest is stored, and it expires at the appointment's end. This is already implemented [REPO]; restyle it.
- **Layout (mobile first):** business name and logo · appointment card (type, date, address, with whom) · `Changer de créneau` (slot picker, same rules as the AI) · `Annuler` (confirm, optional reason) · `Appeler l'entreprise` · footer "Propulsé par Lunex · Confidentialité".
- After a change: the confirmation is shown on the page and sent by SMS, and staff get an Inbox item (`form`) "Claire a déplacé sa visite".
- Lead time: changes close 12 h before the start (configurable), and the page then shows "Pour modifier, appelez le …".
- The page is `noindex` and does not frame the workspace (existing headers [REPO]).

### 15.6 Follow-up communication

- **P0:** transactional only (confirmation, reminder, change, callback promise).
- **P1:** an owner-triggered "relance devis" SMS template from the Lead drawer (manual send, logged).
- **No automated marketing.** Automated outbound calling is also excluded: it is not allowed on standard French local numbers ([telephony_france.md](../../research_notes/DentAI%20product%20plan%20France/telephony_france.md)), and it is a different product.

## 16. Platform administration architecture

**Principle:** the operator console is a separate app at `ops.lunex.ai`. It is served from the same backend with its own router, requires TOTP 2FA and an IP allow-list, and has separate operator accounts (no tenant membership). Tenant *content* (transcripts, recordings, contact details) is not visible by default. Seeing it requires **support access** (§16.3).

### 16.1 What a solo founder needs

| Day one (P0) | Later (P1–P2) |
|---|---|
| Tenants list + detail, suspend or resume | Feature flags per tenant (P1) |
| Failed calls feed with error codes | Cohort and churn analytics (P2) |
| Usage & costs per tenant (calls, minutes, AI cost, telephony cost, SMS cost, revenue, margin) | Automated health-check calls (P1) |
| Health: API, worker queue depth, webhook lag, provider status, SMS delivery rate | Incident status page for customers (P2) |
| Audit log (all operator actions) | Admin roles for a second person (P2) |
| Support access requests | Bulk config migration tooling (P2) |
| Global incident mode | — |

### 16.2 Pages

| Page | Contents | Actions |
|---|---|---|
| **Tenants** | Table: workspace, owner email, plan, status (trial, live, message mode, suspended), number, live since, calls 7 d, failures 7 d, margin 30 d, last login | Search, filter by status, open |
| **Tenant detail** | Header with status + actions. Tabs: Overview (checklist, plan, usage, numbers, forwarding status), Calls (metadata only: time, duration, outcome, failure code, config version, latency, cost), Config versions (diff; content view needs support access), Billing (Stripe links), Audit | `Suspendre`, `Mode message`, `Renvoyer l'email de vérification`, `Demander un accès support` |
| **Calls** | Cross-tenant feed, default `status=failed`. Columns: time, tenant, provider call id, failure code, step (config fetch, tool, LLM, transfer, webhook), latency | Open trace (metadata). Transcript only with support access |
| **Usage & costs** | Per tenant and total: handled calls, minutes, LLM cost, voice platform cost, telephony cost, SMS cost, Stripe revenue, gross margin %. Flags tenants with margin < 50 % | Export CSV |
| **Health** | API p95, worker queue depth and oldest job, webhook lag p95, provider status, SMS delivery %, email bounce %, error rate by code (24 h) | Link to logs or metrics |
| **Audit** | Every operator action and support session: who, when, tenant, reason, actions | Filter, export |
| **Flags** | Global and per-tenant boolean flags (P1) | Toggle with reason |
| **Support access** | Active and past sessions | Request, end |

**Tenant detail wireframe**

```
ops.lunex.ai › Tenants › Déménagements Martin                    ● Live · Pro
┌──────────────────────────────────────────────────────────────────────────────┐
│ Owner alex@example.test · since 12 Nov · Lunex 04 •• •• 12 34 · fwd ✓ 3 Dec    │
│ [ Mode message ] [ Suspendre ] [ Demander un accès support ]                   │
├ Overview │ Calls │ Config │ Billing │ Audit ─────────────────────────────────────┤
│ Usage cycle   312 / 500 calls · projected 455 · overage cap 120 %              │
│ 30-day econ.  revenue 149 € · LLM 11,20 € · voice 38,40 € · tel. 6,10 € · SMS 4,80 €│
│               margin 59 %                                                      │
│ Failures 7 d  2  (webhook_timeout ×1, transfer_no_answer ×1)                    │
│ Config        v7 published 3 Dec by owner                                      │
│ Checklist     ✓ email ✓ number ✓ forwarding ✓ test ✓ live ☐ card                │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 16.3 Support access to tenant data

Patterns from [WorkOS — support impersonation and delegated sessions](https://workos.com/blog/support-impersonation-delegated-sessions) and [Ory — identity-level impersonation](https://www.ory.com/blog/identity-level-impersonation) [3P]: record who, why, when and what; avoid unrestricted "log in as user"; label the session.

- **Tenant setting** (Settings → Privacy): `Autoriser le support Lunex à consulter mes données pour résoudre un problème`. It is off by default, and the owner can also grant a one-off 24 h window from a support email link.
- **Request:** the operator gives a reason (free text + ticket reference) and a scope (read-only by default; config write only if the tenant's grant says so) and a duration (≤ 60 min).
- **Session:** a banner in the operator UI, a read-only API token scoped to the tenant, outbound messages and webhooks blocked, and every view logged.
- **Visibility:** each session appears in the tenant's Settings → Audit as "Support Lunex · consultation · motif : appels échoués 8 déc. · 14:02–14:31". The owner receives an email when a session starts.
- **Exception:** a documented legal request or a security incident. The tenant is still notified afterwards unless the law forbids it.

### 16.4 Suspension and incident mode

- **Suspend tenant** (non-payment after grace, abuse, or the tenant's own request): login shows a notice, the number switches to *forward back to business line* (never a dead line), and data is kept 30 days, then deleted per terms.
- **Incident mode (global kill switch):** one button with a reason. Every tenant's number fallback is set to forward to the business line, then voicemail. Owners get a banner and an email. Inbox items are created later from the provider's call list for calls that reached Lunex. Restoring requires a second confirmation.
- **Account health alerts to the founder (P0):** failure rate > 5 % per tenant over 1 h, webhook lag > 2 min, queue oldest job > 5 min, SMS delivery < 90 %, any tenant margin < 30 %.

## 21. Recommended usability testing scenarios

**Participants:** 6 French SMB owners (2 movers, 1 garage, 1 plumber or heating engineer, 1 wedding venue, 1 estate agent), mixed digital comfort, aged 30–60. Add 3 staff members (estimators or technicians) tested on their own phones. Moderated sessions of 45 min in French with think-aloud, run in person where possible (matching the sales motion in the repo's sector report). Use a staging workspace with fictional data. **Do not record participants without written consent.**

| # | Task (as given to participant) | Success criteria | Metrics |
|---|---|---|---|
| 1 | "Créez votre compte et faites un appel test avec votre réceptionniste." | Test call completed without help | Time (target ≤ 10 min), errors, help requests, SEQ score |
| 2 | "Mettez Léo en ligne sur votre numéro." (Simulated carrier steps) | Forwarding verified, or the participant correctly explains the next step | Completion rate, confidence 1–5 |
| 3 | "Un client a appelé ce matin. Que voulait-il, et que devez-vous faire ?" | States the job and the next action within 30 s of opening | Time to answer, accuracy |
| 4 | "Rappelez ce client depuis votre téléphone et notez ce qu'il vous a dit." (staff, mobile) | Call started, note saved, stage changed | Taps, time, errors |
| 5 | "Le prix du monte-meuble a changé : 180 €. Faites en sorte que Léo le dise." | Edits, tests and publishes | Completion; whether they discover Publish unaided |
| 6 | "Léo n'a pas su répondre sur le garde-meuble. Corrigez-le." | Adds a FAQ answer from the Inbox item and publishes | Completion, path taken |
| 7 | "Quand un client a une urgence, vous voulez qu'on vous appelle tout de suite." | Configures a transfer rule with a fallback | Completion, rule correctness |
| 8 | "Ajoutez Sam à votre équipe ; il ne doit pas voir la facturation." | Invites with role Équipe | Time, role-choice errors |
| 9 | "Combien de visites Léo a-t-il réservées cette semaine, et est-ce bien ?" | Correct number; a reasoned judgment | Accuracy; whether metric definitions are understood |
| 10 | "Une cliente demande qu'on efface ses données." | Finds the contact and completes deletion, understanding what is kept | Completion, comprehension check |

**Caller-side test (separate):** 10 people call a test number with a scenario card (quote, question, urgent, English speaker, hidden number). Measure task success, perceived naturalness (1–5), whether they understood it was an AI (must be 100 %), call length and fall-back rate.

**Pass bar for launch:** tasks 1, 3, 4 and 5 succeed for ≥ 5 of 6 owners or staff without help. Caller task success ≥ 85 %. Zero participants unaware they spoke to an AI.
