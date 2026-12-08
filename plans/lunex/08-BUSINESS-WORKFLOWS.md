# 08 · Business workflows and industry templates (WF)

Agent 7, Business Workflow Architect. Written 8 December 2026. Planning only: no application code was changed.

Evidence labels: **[REPO]** seen in this repository · **[DOC]** vendor or official documentation · **[3P]** third-party source · **[REC]** my recommendation. Sector facts come from `research_notes/AI receptionist sectors France/*.md` (cited as *research_notes/<file>*). Where a sector fact has legal weight and was not verified there, it is marked **to verify**.

---

## Contents

1. Current implementation assessment
2. Relevant repository files
3. Existing functionality to preserve
4. Missing functionality
5. Proposed architecture
   - 5.1 Principles: rules decide, the model words it
   - 5.2 Workflow runtime (events, handlers, sweeper)
   - 5.3 Lead state machine
   - 5.4 Appointment state machine
   - 5.5 Qualification and scoring model
   - 5.6 Workflow catalogue (15 workflows)
   - 5.7 Assignment rules
   - 5.8 Notification routing defaults
   - 5.9 SLA and business-time rules
   - 5.10 Industry template schema (one schema, JSON)
   - 5.11 The six industry templates
   - 5.12 Demo seed data
6. Required changes
7. Dependencies on other agents
8. Implementation tasks (summary)
9. Risks and blockers
10. Acceptance criteria
11. Estimated complexity
12. Recommended implementation order
13. Disagreements with the blueprint

---

## 1. Current implementation assessment

What the repository does today for business workflows [REPO, `api/lunex.py` @ `SCHEMA_VERSION = 10`]:

| Area | What exists | Workflow gap |
|---|---|---|
| Industry | `Profile.industry` is free text (≤100 chars). Nothing reads it | No templates, so the industry choice changes nothing |
| Demo businesses | `DEMO` list of six tuples (name, one-line services): Rhone Moving, Northside Auto, Maple Home Services, Rivergate Realty, Orchard Hall, Studio Meridian. Used only by the anonymous landing chat (`start_chat(example=i)`) as the `facts` given to Ollama. The landing page lists the same six sectors (`Landing.jsx` `sectors`) | No persisted demo workspaces, no leads, appointments or history to show staff workflows |
| Enquiries | Public request link (`intake_links`, `customer_requests`: name, contact, free-text details, `handled` 0/1). `GET /intake` inbox sorted unhandled-first; `PUT /intake/requests/{id}/handled` | No qualification, no assignment, no due time, no reason, no link to a contact record |
| Leads | `leads(name, contact, service, status, notes)` with `status ∈ {New, Qualified, Contacted, Booked, Converted, Lost}` set freely by any member; `UNIQUE(business, contact)` → 409 on a second job from the same customer; search and CSV export | No transition rules, no lost reason, no owner, no next step, no score; "Qualified" is a stage rather than a fact |
| Lead capture by AI | `POST /conversations/{id}/lead-draft`: Ollama structured extraction of `{name, contact, service, notes}` from the last 8 customer turns, contact kept only if it occurs verbatim in the customer's words. The owner must review and save | Good safety pattern. No industry questions, nothing automatic |
| Appointments | `appointments(name, service, starts, ends, status ∈ {confirmed, cancelled})`. Atomic overlap check inside `BEGIN IMMEDIATE` (`overlaps()`), **business-wide**: only one confirmed appointment at a time across the whole business. Staff create/update/cancel; working hours, closed dates and DST ambiguity validated | No appointment types, no assignee, no capacity (two estimators cannot both have a 10:00 visit), no completed/no-show, no reminders |
| Public booking | One bookable service (`booking_service`, `booking_minutes`), 30-min grid, 14-day horizon, ≥1 h lead time; booking writes an appointment + a `customer_requests` row + a signed manage link (`booking_management`, digest only) | Good engine to preserve. One service only |
| Manage link | View, list slots, reschedule, cancel; each change writes a `customer_requests` row ("Customer rescheduled…") so staff see it | Good. No cut-off before start, no notification beyond the inbox row |
| Chat | Public chat with FAQ facts; `public_chat_action()` regex suggests a `request` or `booking` form for intents (cancel, book, call back, quote, devis…). The model is told it cannot act | Shows the right instinct: code decides the action, the model words it |
| Notifications | None except password-reset email (`lunex_mail.py`) | Every workflow in this document needs a notification request |
| Tasks, notes, mentions, assignment, SLAs, reminders, escalation, knowledge gaps | **None** | All new |

Verdict: the repo has the *records* and a trustworthy booking engine, but no *workflow*: nothing happens automatically after a request, a booking or a status change, and nothing is industry-aware. The blueprint (03 §12, 04 §17) designs the target; it leaves the operational rules (timers, transitions, assignment, scoring, reminders, gap loop) at sketch level. This document specifies them.

## 2. Relevant repository files

| File | Relevance |
|---|---|
| `api/lunex.py` L39–46 `DEMO` | The six fictional businesses and their prices. Seed content must stay consistent with them |
| `api/lunex.py` L48–150 schemas | `leads`, `appointments`, `customer_requests`, `booking_management`, `team_roles` |
| `api/lunex.py` L266–308 `Profile`, `opening_days`, `is_open_date` | Business hours, closures, timezone: the inputs of business-time SLA calculation |
| `api/lunex.py` L582–612 `Lead`, `save_lead` | Free stage changes today; becomes the stage machine |
| `api/lunex.py` L614–623 `normalize_contact` | Phone/email normalisation; basis of existing-customer recognition |
| `api/lunex.py` L625–747 intake | Form channel; becomes `interaction(channel='form')` |
| `api/lunex.py` L802–1026 booking | `overlaps`, `public_slots`, public booking, manage link, staff appointments |
| `api/lunex.py` L1296–1328 `lead_draft` | Pattern for post-conversation extraction |
| `api/lunex.py` L1334–1345 `public_chat_action` | Deterministic intent → action pattern |
| `web/src/components/Landing.jsx` L8–15 | Six landing sectors (FR/EN labels) |
| `web/src/components/LunexIntake.jsx`, `LunexWorkspace.jsx`, `LunexBooking.jsx` | Current request, lead and booking UI |
| `reports/lunex-blueprint/02-pages-and-design-system.md` §8.1–8.4, §14 | Home, Inbox, Leads, Calendar, receptionist sections |
| `reports/lunex-blueprint/03-journeys-and-experiences.md` §12, §15 | Journeys, message templates, manage page |
| `reports/lunex-blueprint/04-technical-and-roadmap.md` §17.2–17.8 | Tables, outcome enum, state rule, notifications |
| `research_notes/AI receptionist sectors France/*.md` | Sector call reasons, urgency, value, competition |

## 3. Existing functionality to preserve

1. **The atomic overlap check** (`BEGIN IMMEDIATE` + `overlaps`) and DST-safe slot generation. Workflows never write appointment times directly; they call the booking engine (BE).
2. **Signed manage-booking links** (digest only, single purpose). Every customer-facing reminder and confirmation carries this link.
3. **"Every customer action leaves a staff-visible record"**: manage-link changes already write an inbox row. Keep this as a rule: every customer or AI action creates or updates an interaction.
4. **Owner review of AI-proposed facts**: `lead_draft` never saves automatically from untrusted text, and drops contacts that do not appear in the customer's words. Keep both: AI extraction proposes, deterministic code validates (contact must be normalisable, service must be a template key, answers must match question types), and staff edits are never overwritten by later AI extraction (blueprint 12.3).
5. **Deterministic intent routing** (`public_chat_action`): the model never decides to perform an action. Escalation and booking decisions stay in code.
6. **The six demo businesses and their prices** (`DEMO`): seed workspaces reuse them so the landing demo and the seeded workspaces tell the same story.
7. **Role semantics** owner/admin/staff and the rule that staff can work leads and appointments but not change settings.

## 4. Missing functionality

| # | Missing | Milestone |
|---|---|---|
| M1 | Industry template schema, six templates, template application to a workspace | A |
| M2 | Lead stage machine with guards (lost reason, won value, reopen), timeline entries | A |
| M3 | Qualification evaluator (required answers, disqualifiers), score and priority | A |
| M4 | Post-interaction outcome processor: contact match → one open lead per contact+service → qualification → stage → inbox state → tasks → notifications | A |
| M5 | Appointment types (estimate visit vs service vs viewing), statuses `requested/confirmed/completed/no_show/cancelled`, side effects on the lead | A |
| M6 | Follow-up rules (callback due, prepare quote, quote follow-ups, record outcome, no-show) as tasks with due times | A |
| M7 | SLA sweeper: overdue detection, escalation of overdue items, stale leads | A |
| M8 | Appointment reminders (scheduling, quiet hours, reschedule/cancel invalidation) | A (delivery "not connected" until VOX), B (real SMS) |
| M9 | Assignment rules (ordered rule rows, sticky owner, fallback; round-robin optional) | A |
| M10 | Existing-customer recognition and verification policy | A |
| M11 | Escalation decision (asks human, urgent, safety, existing-customer problem, out of scope, unhappy) and failed-transfer handling | A (simulated transfer), B (real transfer) |
| M12 | Knowledge-gap loop: unanswered question → grouped gap → answer → FAQ draft → publish → resolved | A |
| M13 | @mention and ownership notifications | A |
| M14 | Notification recipient routing (who gets what) | A |
| M15 | Daily digest content | A (in-app/email if connected), B |
| M16 | Workflow settings page (assignment, timers, reminders, reasons, stage labels) | A |
| M17 | Demo seed for six businesses with relative dates | A |
| M18 | Owner-triggered quote follow-up message, workflow reports | B |

---

## 5. Proposed architecture

### 5.1 Principles: rules decide, the model words it

1. **Deterministic first.** Every decision in this document (stage, qualification, score, assignee, due time, reminder time, escalation action, gap grouping in A) is a pure function of stored data, configuration and the clock. Same inputs → same output, testable with a frozen clock. The LLM only (a) words things to callers and (b) extracts structured facts after a conversation.
2. **Fixed vocabularies, not a workflow builder.** Conditions and actions come from closed lists defined in this document (about 10 condition types and 8 action types). Owners edit *values* (who, how long, which keywords) in forms, never graphs. Justification: the blueprint lists a visual flow builder as P3 / "do not build" (04 §18); service SMBs need about a dozen rules; a builder multiplies the test surface for a solo developer. **No general workflow builder in Milestone A or B.**
3. **Industries are data.** One template schema; six JSON files; the code has no `if industry == "moving"`. Industry differences are expressed as questions, services, appointment types, keywords, labels, timers and reasons.
4. **Explainable.** Every automatic action writes a timeline entry with the rule that fired: `Attribué à Sam · règle « Visites zone 69 »`, `Score 75 : date dans 30 jours (+15), visite réservée (+20)…`. This feeds the blueprint's "Pourquoi ?" panel.
5. **Idempotent.** Every handler has a dedupe key; replays of an event never create a second task, reminder or notification.
6. **Staff always win.** A manual change (stage, assignee, answer, due date) is never overwritten by automation. Automation may *suggest* (a pill, a task) but not revert.

### 5.2 Workflow runtime

```mermaid
flowchart LR
  subgraph Sources
    A1[AI live tools<br/>book / escalate / recognise]
    A2[Post-conversation extraction<br/>AI job]
    S1[Staff actions<br/>API]
    C1[Customer actions<br/>public booking, manage link, form]
    CLK[Clock<br/>sweeper every 60 s]
  end
  A1 & A2 & S1 & C1 -->|write entity + event in one transaction| OB[(events outbox — BE)]
  OB --> W[Worker dispatch — BE]
  W --> H{WF handlers<br/>api/lunex/workflows/handlers.py}
  CLK --> SW[WF sweeper job]
  H --> R[Pure rule modules<br/>qualification · assignment · followups ·<br/>reminders · escalation · gaps]
  SW --> R
  R --> X[Effects: tasks, lead stage,<br/>interaction state, scheduled jobs,<br/>notification requests, timeline]
  X --> OB
```

- **Pure rule modules** (`api/lunex/workflows/rules/*.py`): no DB access, no clock reads; they receive a context object and return a list of *effects*. This is where 90% of tests live.
- **Handlers** (`handlers.py`): load the context, call the rule module, apply effects in one transaction, write follow-on events. One handler per event type. Registered in a dict `HANDLERS = {"lead.created": [...], ...}`.
- **Sweeper** (`sweeper.py`): a periodic job (every 60 s, via the BE job runner) that finds due timers: overdue tasks, due reminders, expired appointment requests, stale leads, gap thresholds. It is a query + the same pure rules.
- **Synchronous helpers** for live decisions that cannot wait for the worker: `decide_escalation()`, `recognise_caller()`, `booking_policy_for(type)`. The AI tool layer calls them inside the request.

**Effects vocabulary** (closed list): `create_task`, `complete_tasks`, `set_lead_stage`, `set_lead_fields`, `assign`, `set_interaction_state`, `schedule_job`, `cancel_jobs`, `request_notification`, `add_timeline_entry`, `record_gap_occurrence`.

**Dedupe keys** (unique per workspace): `task:{kind}:{subject_id}:{discriminator}`, `reminder:{appointment_id}:{offset}:{starts}`, `notify:{event_id}:{recipient}:{channel}`.

### 5.3 Lead state machine

Stage keys are the blueprint's (04 §17.3); industries only relabel them (§5.11). Qualification is **not** a stage: it is `qualification_status ∈ {incomplete, qualified, disqualified}` plus a score (§5.5).

```mermaid
stateDiagram-v2
  [*] --> new: lead.created (AI outcome processor, form, chat, manual)
  new --> contacted: staff logs "reached" / manual
  new --> visit_planned: appointment booked (type.lead_stage_on_book)
  contacted --> visit_planned: appointment booked
  visit_planned --> contacted: last future appointment cancelled (auto)
  new --> quote_sent: quote recorded (amount optional)
  contacted --> quote_sent: quote recorded
  visit_planned --> quote_sent: quote recorded
  quote_sent --> visit_planned: new appointment booked
  new --> won: manual (value optional)
  contacted --> won
  visit_planned --> won
  quote_sent --> won
  new --> lost: manual + lost_reason required
  contacted --> lost
  visit_planned --> lost
  quote_sent --> lost
  won --> contacted: reopen (owner/admin)
  lost --> contacted: reopen (owner/admin)
  won --> [*]
  lost --> [*]
```

**Transition table** (anything not listed is rejected with `409 invalid_transition`):

| From | To | Who | Guard | Side effects |
|---|---|---|---|---|
| (none) | `new` | AI processor, form, chat, staff | No other **open** lead for (contact, service_key); otherwise the existing lead is updated instead | `lead.created`; qualification computed; assignment; first-contact task due by SLA |
| `new` | `contacted` | staff; auto when staff logs a call attempt with result `reached` | — | `stage_changed_at`; completes the open `callback`/`first_contact` task for this lead; interaction → `done` (blueprint 12.5) |
| open stage | `visit_planned` | auto on `appointment.booked`/`.confirmed` whose type has `lead_stage_on_book = visit_planned`; staff | An active appointment exists | Completes first-contact task |
| `visit_planned` | `contacted` | auto | The cancelled/no-show appointment was the lead's last future appointment and the stage was set by automation | Timeline "Visite annulée → retour à Contacté". If staff set `visit_planned` by hand, no auto-revert, only a suggestion pill |
| `new`/`contacted`/`visit_planned` | `quote_sent` | staff (`Devis envoyé`) | optional `quote_cents`, `quote_valid_until` | `quote_sent_at`; schedules quote follow-ups (§5.6 W6) |
| `quote_sent` | `visit_planned` | auto on a new booking | — | Cancels pending quote follow-up tasks |
| any open | backwards to any earlier open stage | staff (drag on board) | — | Logged; no automation reverses it |
| any open | `won` | staff | `value_cents` optional; `won_reason` optional; if future appointments exist, dialog "Conserver les rendez-vous ?" (default keep) | `closed_at`; `contact.customer_since` set if empty; open follow-up tasks of this lead completed as `cancelled`; `lead.won` |
| any open | `lost` | staff; never automatic | `lost_reason` required (template list); `lost_note` required when reason = `other`; if future appointments exist: checkbox "Annuler les rendez-vous et prévenir le client" (default **checked**) | `closed_at`; tasks cancelled; appointments cancelled via BE engine if checked; `lead.lost` |
| `won`/`lost` | `contacted` | owner/admin | No other open lead for (contact, service_key) → else `409 open_lead_exists` with its id | `closed_at = null`, reason kept in history; `lead.reopened` |

**Stale leads** (never auto-lost): an open lead with no activity for `stale_lead_days` (template default 30; venues 60) gets a *suggestion* in the Leads table (`Sans activité depuis 31 j · Marquer perdu ?`) and a line in the owner's digest. Auto-closing was rejected: it would hide jobs that are simply slow (wedding venues decide over months).

**Lost reasons** (base list, keys stable, labels FR/EN): `price` Prix · `no_response` Pas de réponse · `competitor` Concurrent · `unavailable` Indisponible (nous) · `customer_cancelled` Projet abandonné · `out_of_area` Hors zone · `not_offered` Prestation non proposée · `other` Autre (note required). Templates add keys (e.g. venues: `date_taken`, `capacity`). The blueprint's five reasons (02 §8.3) are a subset.

**Won reasons** (optional, for reports): `speed` Réactivité · `price` Prix · `reputation` Avis/réputation · `referral` Recommandation · `availability` Disponibilité · `other`.

### 5.4 Appointment state machine

Appointments carry a **type** from the template (§5.10): an *estimate visit* (on-site survey that produces a quote), a *service* (the job itself, or a workshop drop-off), a *viewing/tour* (customer visits a place), or a *remote* call/video. The type decides duration, buffer, location, confirmation mode, reminders, outcome tracking and the lead stage it sets.

```mermaid
stateDiagram-v2
  [*] --> requested: AI / public booking, type.requires_confirmation = true
  [*] --> confirmed: staff / AI / public booking, requires_confirmation = false
  requested --> confirmed: staff confirms (overlap re-checked)
  requested --> cancelled: staff declines (reason) / customer cancels / expiry
  confirmed --> confirmed: rescheduled (staff, manage link, verified caller)
  confirmed --> cancelled: staff / manage link / verified caller (before start)
  confirmed --> completed: staff, after start
  confirmed --> no_show: staff, after start
  completed --> [*]
  no_show --> [*]
  cancelled --> [*]
```

| Transition | Who | Guards | Side effects |
|---|---|---|---|
| create → `confirmed` | staff, AI `book_visit`, public page | BE engine: hours, closures, lead time, horizon, buffer, capacity, overlap (atomic) | `appointment.booked`; lead stage per type; reminders scheduled; confirmation notification to customer (+ manage link); assignee notified |
| create → `requested` | AI, public page | Same validity checks; **does not hold capacity** in A (simpler; the staff confirm step re-checks) [REC] | `appointment.requested`; task `confirm_request` for the assignee due `confirm_within_minutes` (business time); customer told "demande enregistrée, confirmation par SMS/e-mail" |
| `requested` → `confirmed` | staff | Overlap/capacity re-check; if taken → `409` and the UI proposes the 3 nearest free slots | Same as booking; task completed |
| `requested` → `cancelled` | staff (decline + reason), customer link, sweeper (expiry) | Expiry = start time reached while still requested | Customer notified with a rebook path; task completed; lead stays at its stage |
| `confirmed` → `confirmed` (reschedule) | staff, manage link, AI for a **verified** caller (§W9) | `starts` in future; customer changes close `customer_change_cutoff_hours` before start (default 12 h, blueprint 15.5); same engine checks | `appointment.rescheduled`; `reschedule_count += 1`; reminders re-planned (old ones invalidated by the starts-based dedupe key); customer + assignee notified |
| `confirmed` → `cancelled` | staff, manage link, AI for a verified caller | Before start (after start use `no_show`) | `cancel_reason`, `cancelled_by ∈ {user, customer_link, receptionist, system}`; reminders cancelled; lead auto-revert rule (§5.3); staff-cancel dialog "Prévenir le client ?" checked by default (blueprint 8.4) |
| `confirmed` → `completed` | staff | `now ≥ starts` | `appointment.completed`; if `type.kind = onsite_estimate` → task `prepare_quote` (W6); if `type.track_outcome` the `record_outcome` task is closed |
| `confirmed` → `no_show` | staff | `now ≥ starts` | `appointment.marked_no_show`; task `follow_up` "Recontacter (absent)" due +2 business hours; lead auto-revert rule |

**Outcome prompt:** at `ends + 60 min`, for types with `track_outcome = true`, the sweeper creates a `record_outcome` task for the assignee ("Visite chez Claire Dubois : effectuée ?") with one-tap `Effectuée / Absent`. No automatic completion: reports would otherwise count visits that did not happen. Open `record_outcome` tasks older than 3 days appear in the digest.

**Status naming:** keep the repo's `confirmed` (not the blueprint's `booked`); see §13.

### 5.5 Qualification and scoring model

Inputs: the lead's `answers` (keyed by template question key, each `{value, source: ai|staff|customer_form, confidence?, needs_review?}`), the contact (phone/email), the service key, appointments, the clock, workspace settings (service area).

**1. Qualification status (deterministic, the blueprint's "qualified" definition):**

```
if any disqualifier matches            → disqualified (reasons listed)
elif all required questions answered
     and contact reachable (valid phone or email)  → qualified
else                                   → incomplete (missing keys listed)
```

- "Required" = questions with `required: true` whose `services` filter includes the lead's service (conditional questions: e.g. `property_reference` only for buyers/renters).
- "Answered" = non-empty value that validates against the question type (date parses and is not in the past, number in range, choice key exists, postcode matches `^\d{5}$` for FR).
- **Disqualifier operators** (closed list): `outside_service_area` (postcode/department not in `settings.service_area`; ignored when the area is unset), `date_in_past`, `gt` / `lt` against a workspace setting (e.g. `guest_count gt settings.max_guests`), `service_not_offered` (extraction returned a service in `does_not_do`).
- Disqualified leads are still created (they are real enquiries) but get priority `low`, no first-contact SLA, and a suggested lost reason (`out_of_area`, `not_offered`, `capacity`). Staff decide.

**2. Score 0–100 (explainable, used for sorting and "hot" badges, never for hiding):**

```
score = round(50 × answered_required / total_required)       # completeness, max 50
      + Σ points of matching template signals                # fit and intent, each ±5..25
      clamp to [0, 100]; disqualified → score shown as "—"
band  = hot  if score ≥ hot_at  (default 70)
        warm if score ≥ warm_at (default 40)
        cold otherwise
```

**Signal operators** (closed list): `present`, `eq`, `in`, `gte`, `lte`, `within_days` (date field within N days from today), `beyond_days`, `has_appointment` (any active appointment), `returning_customer` (contact has a won lead or completed appointment), `channel_in`. Each signal has an `explain` label shown in the "Pourquoi ce score ?" popover.

**3. Priority** (drives SLA and Inbox order inside "À traiter", where blueprint FIFO applies within the same priority):

| Priority | Rule (first match) |
|---|---|
| `urgent` | escalation reason `urgent` or `safety`, or a failed transfer |
| `high` | band `hot`, or a template signal flagged `raises_priority` (e.g. move date within 14 days) |
| `low` | disqualified |
| `normal` | everything else |

**Recalculation:** on lead create, on any answer edit (staff or AI), on appointment booked/cancelled, daily at 03:00 local for `within_days` signals. A staff override of priority is sticky (`priority_source = staff`).

**Why not ML scoring:** no historical data at launch, owners need to trust and explain it, and a solo developer cannot calibrate a model. Signals can be re-weighted per template after the pilot using won/lost data (task WF-037).

### 5.6 Workflow catalogue

Each workflow: **Trigger · Actors · System actions · Notifications · SLA**. "Business time" means the workspace's opening hours and closures (§5.9). In Milestone A, the phone channel does not exist: the same workflows run from the chat widget, the public request form, the public booking page, the manage link, manual entry and the receptionist test console. Anything that would be sent externally and is not connected shows `Non connecté` on the timeline entry (never silently dropped).

#### W1 · New customer enquiry (any channel) and W2 · Lead capture

```mermaid
flowchart TD
  IN[Interaction ends<br/>call / chat / form / booking / manual] --> SP{spam or test?}
  SP -- test --> T[Stored is_test, no records]
  SP -- spam --> X[state info, is_spam, no lead]
  SP -- no --> CM[Match contact<br/>phone E.164 → email → none]
  CM --> NEW{Matched?}
  NEW -- no --> CC[Create contact<br/>flag phone_masked if withheld]
  NEW -- yes --> EC[Existing-customer path W9]
  CC --> INT{Service intent?<br/>extraction.service_key}
  EC --> INT
  INT -- info only --> INFO[outcome question_answered<br/>state info]
  INT -- unanswered question --> GAP[W13 knowledge gap<br/>+ callback task]
  INT -- service/quote/booking --> LU{Open lead for<br/>contact + service?}
  LU -- yes --> UPD[Update answers<br/>never overwrite staff values<br/>timeline: new interaction]
  LU -- no --> CRL[Create lead stage new]
  UPD & CRL --> Q[W3 qualify + score + priority]
  Q --> AS[W7 assign]
  AS --> ST{Appointment booked<br/>in this interaction?}
  ST -- yes --> VP[stage per type; state info<br/>unless something else needs action]
  ST -- no --> NA[state needs_action<br/>task first_contact due by SLA]
  VP & NA --> NT[Notifications §5.8]
```

| | |
|---|---|
| Trigger | `interaction.processed` (after AI extraction for phone/chat; immediately for form, public booking, manual) |
| Actors | System (outcome processor), AI (extraction only), staff (later) |
| System actions | Contact match/create; lead upsert keyed by (contact, `service_key`); answers merged (`source=ai` values never replace `source=staff`; two conflicting AI values → keep the last confirmed, set `needs_review` = amber dot, blueprint 12.3); qualification; assignment; interaction `outcome` + `state` per blueprint state rule; `first_contact` task when no appointment was booked |
| Notifications | `lead.qualified` → assignee (or owner if unassigned) immediately; incomplete lead → no push, appears in Inbox as "Prospect incomplet" (blueprint 12.3) |
| SLA | First contact due = `sla.first_contact_minutes[priority]` in business time (§5.9). Urgent ones use wall-clock time |

**Form and chat specifics (A):** the public request form gets an optional *service* select and the template's required questions for that service (rendered from the template, ONB/FE), so form leads can be qualified without AI. The chat channel uses the same extraction as phone.

**Manual lead (`+ Prospect`):** same processor with `source=staff`; skips notifications to the creator.

#### W3 · Lead qualification

Trigger: lead created/updated (answers, service, appointments). Pure function §5.5. Effects: `qualification_status`, `missing_keys`, `score`, `band`, `priority`, timeline entry when status changes ("Qualifié : toutes les réponses obligatoires"). Notification only on the first transition to `qualified` (dedupe key `notify:lead.qualified:{lead_id}`). During a live call, the AI tool layer can call `qualification_gaps(lead_draft)` to know which required question to ask next (AI owns the call; WF provides the function).

#### W4 · Quote requests

A quote request is a lead whose service has `price_type = quote` (or any service when the caller asks for *un devis*). Two shapes, chosen by the template's service config:

```mermaid
flowchart LR
  QR[Quote request captured] --> V{service.quote_mode}
  V -- estimate_visit --> BV[Offer estimate visit<br/>W5] --> VD[Visit completed] --> PQ[Task prepare_quote<br/>due +2 business days]
  V -- remote --> PQ2[Task prepare_quote<br/>due quote_within_minutes<br/>after qualified]
  V -- callback_first --> CB[Task first_contact<br/>staff qualifies by phone] --> PQ2
  PQ & PQ2 --> QS[Staff: Devis envoyé<br/>amount optional → quote_sent]
  QS --> F1[Follow-up task +3 days]
  F1 --> F2[Follow-up task +7 days<br/>if still quote_sent]
  F2 --> STALE[Stale suggestion after stale_lead_days]
  QS --> WL{Customer decides}
  WL --> WON[won] & LOST[lost + reason]
```

| | |
|---|---|
| Trigger | Lead with a quote-type service; `appointment.completed` (estimate); stage → `quote_sent` |
| Actors | AI (captures, never quotes a price for `quote` services, blueprint 14.2), estimator, owner |
| System actions | `prepare_quote` task; on `quote_sent` schedule follow-ups per template (`quote_followups_days`, default `[3, 7]`); any customer interaction on the lead re-bases the next follow-up (completed early, timeline "Client a rappelé") |
| Notifications | Assignee: task due reminder at due time (in-app, email if connected). Digest: "3 devis sans réponse > 7 j" |
| SLA | Remote quote default 1 business day; after estimate visit 2 business days; venues 1 business day after tour |
| Not in scope | Quote document generation, e-signature, pricing calculators (no evidence of need for A; movers use their own software [3P property_services]) |

The P1 blueprint item "owner-triggered *relance devis* SMS from the Lead drawer" is task WF-036 (Milestone B).

#### W5 · Appointment booking (estimate visits vs services)

| Aspect | Estimate visit (`onsite_estimate`) | Service / workshop / viewing (`onsite_service`, `at_premises`) | Remote (`remote`) |
|---|---|---|---|
| Purpose | Survey to produce a quote (movers, installs, venues' tour, seller valuation) | Do the job or receive the customer (garage drop-off, maintenance, viewing) | Phone/video estimate or consultation |
| Required before booking | Contact phone, address (origin address for movers), required questions **for the visit** (`required_before_booking`) | Service key, contact, service-specific fields (vehicle for garages) | Contact |
| Location | Customer address (from answers) | Business address or listing address | Phone/video link (staff adds) |
| Duration / buffer | From type (movers 45 min + 30 min travel) | From **service** duration if set, else type | Type |
| Assignee | Eligible members of the type (estimators) with capacity; lead owner follows estimator if `lead_owner_follows_estimator` | Capacity pool (garage bays) or assignee | Assignee |
| Confirmation | Instant (default) | Instant; viewings `requires_confirmation` (agent checks with occupant) | Instant |
| Lead effect | `visit_planned` | Garage: `visit_planned` labelled "RDV atelier"; service jobs on an already-won lead: none | `visit_planned` |
| After | `record_outcome` → `prepare_quote` | `record_outcome` optional (garages off) | `prepare_quote` if quote service |

**AI booking protocol** (live; AI owns wording, WF owns policy): AI calls `check_availability(type, window)` → BE engine applies `booking_policy_for(type)` (WF supplies: duration, buffers, lead time, horizon, max per day, eligible assignees, capacity) → AI offers ≤2 slots → confirms address and phone → `book_visit` → on `conflict` offer the new slots → no slot within horizon → callback task (blueprint 12.4).

**Capacity requirement (BE):** the current business-wide overlap check must become: overlap per assignee when the type is `per_assignee`, or count ≤ `max_concurrent` per type when it is a pooled resource (garage bays). Without it, two estimators cannot both have a 10:00 visit. Requested from BE (§7).

#### W6 · Customer follow-ups

Follow-ups are **tasks** (blueprint: no separate tasks page; tasks show in Inbox, Home "À rappeler", Leads "Next step"). Rules are a fixed list, parameterised by the template:

| Rule id | On | Condition | Task kind | Due (business time unless noted) | Auto-completes when |
|---|---|---|---|---|---|
| `F1 first_contact` | lead created, no appointment | priority ≠ low | `callback` | `sla.first_contact_minutes[priority]` | stage leaves `new`, call attempt `reached`, appointment booked |
| `F2 callback_requested` | interaction outcome `callback_requested` | — | `callback` | `callback_promise_minutes` (default "today before close", i.e. close of the current business day, or +60 min if < 60 min left) — the same window promised to the caller in the SMS (blueprint 15.4) | call attempt logged |
| `F3 urgent_callback` | `transfer.failed` or urgent with no transfer | — | `callback` priority urgent | **now** (wall clock) | call attempt logged |
| `F4 confirm_request` | `appointment.requested` | — | `confirm_request` | `confirm_within_minutes` (default 240) | appointment confirmed/cancelled |
| `F5 record_outcome` | sweeper at `ends + 60 min` | `type.track_outcome` | `record_outcome` | `ends + 1 day` | completed / no_show |
| `F6 prepare_quote` | `appointment.completed` with `onsite_estimate`, or qualified remote-quote lead | lead open | `prepare_quote` | `quote_within_minutes` | stage → `quote_sent`/`won`/`lost` |
| `F7 quote_followup` | stage → `quote_sent` | — | `follow_up` (one per offset) | `quote_followups_days` [3, 7] | any later stage; customer interaction re-bases |
| `F8 no_show` | `appointment.marked_no_show` | — | `follow_up` | +120 min | call attempt / new appointment |
| `F9 answer_question` | knowledge gap occurrence with reachable contact | — | `answer_question` | `callback_promise_minutes` | answered via W13 or call attempt |
| `F10 cancelled_by_customer` | `appointment.cancelled` with `cancelled_by=customer_link` and lead open | — | `follow_up` "Comprendre l'annulation" | +1 business day | any contact |

**Call attempt logging:** tapping `Rappeler` logs a `call_attempt` (blueprint 12.5); staff choose `Joint` / `Pas de réponse` / `Message laissé`. `Pas de réponse` on a `callback` task reschedules the same task +2 business hours up to 3 attempts, then reassigns to the owner's digest ("3 tentatives sans réponse"). This is the only automatic retry; no automated outbound calls or marketing messages (blueprint 15.6; French rules on outbound commercial calls [3P automotive.md]).

#### W7 · Lead assignment — see §5.7.

#### W8 · Staff collaboration (mentions, notes, ownership)

| Element | Rule |
|---|---|
| Ownership | Three separate owners, by design: **lead owner** (`owner_user_id`, accountable for the job), **interaction assignee** (who triages this item), **task assignee** (who does this step). Default: interaction and tasks follow the lead owner; an appointment's tasks follow the appointment assignee |
| Claim | Any member can `Prendre` an unassigned item (sets assignee = self). Taking an item assigned to someone else needs a confirm and notifies the previous assignee |
| Reassign | Owner/admin can reassign anything; staff can reassign items assigned to themselves. Reassigning a lead asks "Réattribuer aussi les tâches ouvertes ?" (default yes) |
| Notes | Belong to the contact, tagged with the interaction/lead (blueprint 8.2). Markdown-free plain text, ≤ 4,000 chars |
| @mentions | `@Prénom` autocomplete over active members; stored as user ids in `mentions_json`. Each mention → notification to that user (in-app; email if connected) with a deep link; dedupe per (note, user); never notify the author; mentioning a disabled member is rejected at write time |
| Watching | Not built. Mentions + assignment cover the need at 1–20 staff |
| Visibility | All members see all items (blueprint). P1 setting "Staff voit seulement ses éléments + non attribués" (blueprint 8.2); WF assignment makes it meaningful |
| Hand-off on removal | When a member is disabled (existing team flow), their open leads/tasks are reassigned to the owner and the owner gets one summary notification ("12 éléments de Sam réattribués") |

#### W9 · Existing-customer enquiries (recognition by phone/email)

```mermaid
flowchart TD
  S[Inbound interaction] --> M{Identifier}
  M -- caller ID E.164 matches contact --> P[recognition = phone_match]
  M -- email matches contact (chat/form) --> E[recognition = email_match]
  M -- manage link token --> V[recognition = verified]
  M -- withheld / no match --> N[recognition = none]
  P --> Q{Caller confirms<br/>name on file?}
  Q -- yes --> V
  Q -- no / different person --> N2[treat as new person<br/>on the same number]
  V --> I{Intent}
  P --> I
  I -- status of my appointment --> A1[verified: read date/time<br/>phone_match: send manage link to the number on file]
  I -- reschedule / cancel --> A2[verified: AI may reschedule/cancel via engine<br/>otherwise: send manage link]
  I -- problem / complaint --> A3[escalation reason existing_customer_problem → W10]
  I -- new job --> A4[W2 lead for new service key]
  I -- question --> A5[answer from knowledge / W13]
```

Rules [REC]:

1. **Matching:** normalised E.164 phone first (`normalize_contact` today), then email. Fuzzy name matching never merges contacts automatically (P1 merge is manual, blueprint 8.5).
2. **Caller ID is not authentication** (it can be spoofed, and family members share numbers). With `phone_match` only, the AI may greet neutrally and **may not** read back appointment details, addresses or notes. It may offer to **send the manage link to the number/email on file**, which proves possession.
3. **Verified** = manage-link token, or `phone_match` + the caller states the first and last name on file (case/accents-insensitive) — the AI asks "À quel nom est le rendez-vous ?", never "Êtes-vous Claire Dubois ?". Verified callers can hear their appointment time and reschedule/cancel by voice/chat through the same engine as the manage link.
4. **Personalised greeting** ("Bonjour Claire") is **off** by default (privacy on shared lines). Template setting `greet_known_callers_by_name`.
5. **Context for staff:** the interaction is attached to the contact; the Inbox shows `Client existant · 3 interactions · Visite mer. 10:00`; reason `existing_customer_followup`.
6. **Masked numbers:** recognition `none`, contact flagged `phone_masked`, AI asks for a callback number (blueprint 8.5).

The function `recognise_caller(workspace, identifiers, stated_name?) → {level, contact_id?, allowed_actions[], context_for_ai}` is synchronous; `context_for_ai` contains only what the level allows (e.g. `has_upcoming_appointment: true` without the date for `phone_match`).

#### W10 · Human escalation

```mermaid
flowchart TD
  SIG[Signals from the live agent and code:<br/>asks_human · urgent keyword · safety keyword ·<br/>existing_customer_problem · out_of_scope · unhappy] --> SAFE{Safety keyword?}
  SAFE -- yes --> SCR[AI reads the template safety script first<br/>e.g. gas smell: leave, call emergency number]
  SCR --> RULES
  SAFE -- no --> RULES[Evaluate escalation rules in order<br/>first match wins]
  RULES --> W{Within rule window<br/>and target set?}
  W -- yes --> TR[transfer to target<br/>A: simulated, B: warm transfer]
  W -- no --> FB[fallback action]
  TR -- answered --> OK[outcome transferred]
  TR -- no answer 25 s / busy --> TF[transfer.failed → F3 urgent callback<br/>notify target + owner immediately]
  FB --> UC[urgent_callback / callback / take_message]
```

| | |
|---|---|
| Trigger | Live agent requests `escalate(reason)` or code detects a keyword in the transcript turn (keyword matching is done by code on the normalised text, not by the model) |
| Decision | `decide_escalation(signals, now, rules, targets, hours) → {action, target?, script_key?, reason}` — pure and synchronous |
| Actions (closed list) | `transfer`, `urgent_callback`, `callback`, `take_message` |
| Reasons (fixed, blueprint 12.7) | `asks_human` Demande un humain · `urgent` Urgence · `existing_customer_problem` Client existant – problème · `out_of_scope` Hors périmètre · `unhappy` Client mécontent · plus `safety` Sécurité (new, see §13) |
| Windows | `always`, `open_hours`, `after_hours`, or explicit `HH:MM–HH:MM` per weekday (e.g. owner 07:00–20:00) |
| Milestone A | No telephony: the chat/test console shows the decision as a system row `↪ Transfert vers Alex (simulé — téléphonie non connectée)` and applies the **failure** path (urgent callback task + notification), because in A nobody can actually be reached live. This keeps demos honest |
| Milestone B | Voice provider performs the warm transfer (VOX); `transfer.failed` from the provider webhook enters the same handler |
| Notifications | Failed/urgent: SMS (B) / in-app + email (A) to the rule target and the owner immediately; dedupe per interaction |
| Health rule | ≥3 failed transfers to the same target within 24 h → Home warning "Le transfert vers Alex échoue souvent. Ajouter un second numéro ?" (blueprint 12.7) |

#### W11 · Lead conversion and W12 · Won/lost

- **Conversion points** tracked as timestamps on the lead for the funnel: `created_at` (enquiry) → `qualified_at` → `first_contacted_at` → `visit_planned_at` → `quote_sent_at` → `closed_at` (+ `won`/`lost`). Reports (B) compute conversion and median time between steps; Home's KPI "Prospects qualifiés" uses `qualified_at`.
- **Won:** contact becomes a customer (`customer_since`); future enquiries by that contact score `returning_customer`; any new service request opens a new lead (one open lead per contact **and service**, blueprint 8.3).
- **Lost:** reason required; optional note; reopen rule §5.3. The "Perdu" drop on the board opens the reason dialog (blueprint 8.3).
- **Interaction → lead conversion:** Inbox `Créer un prospect` runs the W2 processor with `source=staff` and the interaction's extracted answers pre-filled.
- **Request → booking conversion:** staff `Planifier une visite` from an interaction/lead opens the Calendar popover pre-filled with type, contact, address, duration.

#### W13 · Unanswered questions → knowledge loop

```mermaid
flowchart LR
  U[AI could not answer<br/>live tool report_unknown or<br/>extraction.unanswered_questions] --> N[Normalise text<br/>casefold, strip accents, stop words]
  N --> G{Similar open gap?<br/>same language, token Jaccard ≥ 0.6}
  G -- yes --> O[Add occurrence]
  G -- no --> NG[New gap, status open]
  O & NG --> T{≥ 3 occurrences in 7 days?}
  T -- yes --> H[Home needs-action row once<br/>owner notification]
  O & NG --> CB[F9 answer_question task<br/>if the contact is reachable]
  H --> A[Owner answers in Receptionist → Questions sans réponse]
  A --> D1[FAQ entry added to the receptionist DRAFT]
  A --> D2[Optional: reply tasks for open occurrences]
  D1 --> P[Owner publishes] --> R[Gaps whose faq_entry is in the published version → resolved]
  A -. dismiss .-> X[dismissed · optional add to does_not_do]
```

| | |
|---|---|
| Statuses | `open` → `answered` (FAQ draft entry created, not yet live) → `resolved` (published) · `open` → `dismissed` |
| Grouping in A | Deterministic normalisation + token-set Jaccard ≥ 0.6 against open gaps of the same language; owner can merge/split manually. P1 (blueprint 12.9): embedding similarity as a batch job, same table |
| Safety | Question text comes from callers: stored as data, shown escaped, never fed back into prompts except as the owner-approved FAQ answer |
| Notifications | Not urgent; included in new-items notification and digest; threshold alert once per gap |
| SLA | Customer reply task (F9) uses the callback promise window; no SLA on the owner adding the FAQ, but the digest lists gaps open > 7 days |

#### W14 · Appointment reminders

```mermaid
sequenceDiagram
  participant E as Booking engine (BE)
  participant H as WF handler
  participant J as Jobs (BE)
  participant N as Notifications (VOX)
  E->>H: appointment.booked / rescheduled (starts)
  H->>H: plan offsets from type.reminders, quiet hours, late-booking skip
  H->>J: schedule reminder jobs, dedupe key reminder:{id}:{offset}:{starts}
  Note over J: time passes
  J->>H: reminder due
  H->>H: re-load appointment; send only if status = confirmed and starts unchanged
  H->>N: notification.requested(template appointment_reminder, manage link)
  E->>H: appointment.cancelled
  H->>J: cancel pending reminder jobs (or they no-op at send time)
```

| Rule | Value |
|---|---|
| Default offsets | 24 h before (blueprint 15.4) for customers. Garages/home services/general add 2 h before for same-day jobs (`[1440, 120]`); venues add 7 days before for tours booked far ahead (`[10080, 1440]`) |
| Late-booking skip | Skip an offset if the appointment is booked less than `offset + 60 min` before start (no "reminder" 30 min after the confirmation) |
| Quiet hours | No customer messages 20:30–08:00 local [REC]; a reminder falling inside is moved to 19:00 the previous evening, or to 08:00 if that is still ≥ 60 min before start |
| Channels | SMS if contact has a phone and `sms_ok`; email if an address exists; both allowed. A: delivered as "Non connecté" timeline entries unless local email is configured (VOX decides) |
| Staff | Assignee gets the confirmation at booking and a daily agenda in the digest (no per-appointment staff reminders by default) |
| Content | Blueprint 15.4 templates; always the manage link; language = contact language |
| Requested appointments | No reminders until confirmed |
| Failure | Delivery failure (B) → task `follow_up` "Rappel non délivré — appeler le client" when the appointment is within 24 h |

#### W15 · Daily digest (supporting)

08:00 local (configurable), per member, skipped when empty. Owner/admin: new leads (count, qualified), overdue tasks, today's appointments, failed transfers, open gaps > 7 days, stale leads, record-outcome tasks > 3 days. Staff: own items only. WF builds content; VOX/BE deliver.

### 5.7 Assignment rules

Ordered rule rows, first match wins; settings form, not a builder.

```json
{
  "assignment": {
    "keep_existing_owner": true,
    "lead_owner_follows_estimator": true,
    "default": {"user": "owner"},
    "rules": [
      {"id": "r1", "name": "Urgences → Alex", "enabled": true,
       "when": {"priority_in": ["urgent"]},
       "assign": {"user": "usr_alex"}},
      {"id": "r2", "name": "Zone 69 → Sam", "enabled": true,
       "when": {"postcode_prefix_in": ["69"], "service_in": ["local_move", "long_distance_move"]},
       "assign": {"user": "usr_sam"}},
      {"id": "r3", "name": "Anglais → Léa", "enabled": true,
       "when": {"language_in": ["en"]},
       "assign": {"pool": ["usr_lea", "usr_sam"], "strategy": "least_open"}}
    ]
  }
}
```

**Evaluation order:**

1. `keep_existing_owner`: if the contact already has an open lead owner or `contacts.owner_user_id` who is an active member → that person (repeat customers stay with "their" person).
2. If an appointment was booked in the same interaction and `lead_owner_follows_estimator` → the appointment assignee.
3. Rules in order. Conditions (closed list, AND within a rule): `service_in`, `appointment_type_in`, `postcode_prefix_in`, `language_in`, `priority_in`, `channel_in`, `reason_in`, `qualification_in`. Targets: `{"user": id|"owner"}` or `{"pool": [ids], "strategy": "round_robin"|"least_open"}`. Disabled/removed members are skipped (next member in pool, else next rule).
4. `default` (owner unless changed).

Output includes `rule_id` for the timeline. Assignment runs once at creation and again only when the lead is unassigned; it never overrides a manual assignment. `round_robin` keeps a per-rule cursor in `workflow_settings_state`; `least_open` counts open leads per member (ties → alphabetical by name for determinism). Blueprint lists round-robin as P1; it is cheap and isolated, so it is task WF-017 at priority P2 in Milestone A.

### 5.8 Notification routing defaults

WF decides **who** gets **which** notification request; BE stores it, VOX/INT deliver. Defaults follow blueprint 01 §5:

| Event (WF emits `notification.requested`) | Recipients (default) | Channels default (B) | A behaviour |
|---|---|---|---|
| `lead.qualified` | assignee, else owner; owner always (email) | assignee: SMS/push; owner: email | in-app + email if configured |
| `appointment.booked` by AI/customer | appointment assignee (SMS + .ics), owner/admins (email) | as left | in-app |
| `appointment.requested` | assignee (or owner) | email + in-app | in-app |
| `appointment.rescheduled`/`.cancelled` by customer | assignee; lead owner if different | SMS | in-app |
| `transfer.failed` / urgent callback | rule target + owner immediately | SMS | in-app + email |
| `task.overdue_detected` (first time only) | task assignee | in-app; email for urgent | in-app |
| Overdue escalation: task urgent > 30 min overdue, or normal > 1 business day overdue | owner | SMS for urgent, digest otherwise | in-app |
| `note.created` with mention | mentioned users | in-app + email | in-app |
| `lead.assigned` (by someone else) | new assignee | in-app | in-app |
| `knowledge_gap.threshold_reached` | owner, admins | email | in-app |
| Customer confirmation / reminder / change | contact | SMS + email | timeline "Non connecté" unless email configured |

Per-user overrides belong to the notification preferences (BE/FE); WF only proposes recipients and a `severity ∈ {urgent, normal, digest}`.

### 5.9 SLA and business-time rules

- **Business time:** minutes counted only inside the workspace opening hours, skipping closed weekdays and `closed_dates`, in the workspace IANA timezone, DST-safe (reuse `is_open_date`). Example: a lead created Friday 17:30 with a 120-min SLA at 9:00–18:00 Mon–Fri is due Monday 10:30.
- **Wall-clock exceptions:** `urgent` priority, `F3` urgent callbacks and reminders use wall-clock time.
- **Promise consistency:** the callback window the AI promises ("aujourd'hui avant 18 h" / "demain matin") is computed by the same function (`callback_promise(now)`), so what the caller hears matches the task due time. AI wording uses the returned `{due_at, phrase_fr, phrase_en}`.
- **Overdue display:** a task is `due_soon` within 30 min, `overdue` after `due_at`. Home "À rappeler" counts open tasks due today + overdue (blueprint KPI). Lead untouched 2 h → overdue (blueprint 12.5) is the default `first_contact_minutes.normal = 120`.
- **Holidays:** French public holidays as default closures are task WF-035 (B, P2). In A, owners add closures manually (existing `closed_dates`).

Default SLA table (overridable in Settings → Suivi):

| Industry | Urgent | High | Normal | Remote quote | Confirm request | Quote follow-ups (days) | Stale (days) |
|---|---|---|---|---|---|---|---|
| Moving | 15 min | 60 | 120 | 1 bd | 240 | 3, 7 | 30 |
| Garage | 15 | 60 | 120 | 0.5 bd | 120 | 2, 5 | 21 |
| Home services | 15 | 60 | 120 | 1 bd | 120 | 3, 10 | 30 |
| Wedding venue | 60 | 240 | 480 | 1 bd | 240 | 5, 14 | 60 |
| Real estate | 30 | 60 | 120 | 1 bd | 240 | 3, 7 | 45 |
| General | 30 | 120 | 240 | 1 bd | 240 | 3, 7 | 30 |

(minutes of business time unless noted; bd = business day). Moving's 60-min high SLA reflects "first firm to answer wins" [3P vendor claim, property_services.md].

### 5.10 Industry template schema (one schema, JSON)

One schema for all industries, validated by pydantic models in `api/lunex/templates/schema.py` with an exported JSON Schema (`templates/template.schema.json`) used by tests and editors. Templates are **code-owned files** (`api/lunex/templates/data/<key>.json`), versioned with the app. Applying a template **copies** values into the workspace (receptionist draft config + workflow settings), so later template updates never change a live tenant; the workspace records `template_key` and `template_version` for reference.

Key conventions: snake_case keys, stable forever (reports and stored answers depend on them); every user-facing string is `{"fr": "...", "en": "..."}`; prices in cents; durations in minutes.

```jsonc
{
  "schema_version": 1,
  "key": "moving",                         // moving | garage | home_services | venue | real_estate | other (blueprint industry enum)
  "version": "2026.12.1",
  "label": {"fr": "Déménagement", "en": "Moving company"},
  "defaults": {
    "languages": ["fr", "en"], "timezone": "Europe/Paris", "assistant_name": "Léo", "tone": "professional",
    "hours": {"mon": [["08:00","19:00"]], "tue": [["08:00","19:00"]], "wed": [["08:00","19:00"]],
              "thu": [["08:00","19:00"]], "fri": [["08:00","19:00"]], "sat": [["09:00","12:00"]], "sun": []},
    "settings": {"service_area": {"kind": "postcode_prefixes", "values": []}, "max_guests": null}
  },
  "receptionist": {
    "greeting": {"fr": "Bonjour, {business}, je suis {assistant}, l'assistant virtuel de l'entreprise. Comment puis-je vous aider ?",
                 "en": "Hello, {business}, I'm {assistant}, the company's virtual assistant. How can I help?"},
    "after_hours_greeting": {"fr": "...", "en": "..."},
    "greet_known_callers_by_name": false,
    "does_not_do": [{"fr": "Pas de déménagement international", "en": "No international moves"}],
    "price_disclosure_note": null           // home services: callout fee must be stated before booking (to verify)
  },
  "services": [
    {"key": "estimate_visit", "label": {"fr": "Visite technique", "en": "Estimate visit"},
     "description": {"fr": "...", "en": "..."},
     "price_type": "free",                  // free | fixed | from | quote
     "price_cents": null, "duration_min": null,
     "appointment_type": "estimate_visit",  // null = not bookable
     "quote_mode": null,                    // for quote services: estimate_visit | remote | callback_first
     "bookable_by_ai": true, "enabled": true, "needs_review": false}
  ],
  "questions": [
    {"key": "move_date", "label": {"fr": "Date souhaitée", "en": "Preferred date"},
     "ask": {"fr": "Pour quelle date envisagez-vous le déménagement ?", "en": "What date are you planning to move?"},
     "type": "date",                        // text | long_text | date | number | choice | multi_choice | address | postcode | boolean | phone | email
     "options": [],                          // [{key, label{fr,en}}] for choice types
     "min": null, "max": null, "unit": null,
     "required": true, "required_before_booking": false,
     "services": ["local_move", "long_distance_move"],  // ["*"] = all
     "order": 30, "sensitive": false, "extract_hint": "ISO date; null if vague"}
  ],
  "contact_fields": {"name": "required", "phone": "required", "email": "optional"},
  "reasons": [{"key": "quote_request", "label": {"fr": "Demande de devis", "en": "Quote request"}, "bookable": true}],
  "lead": {
    "stage_labels": {"new": {"fr": "Nouveau", "en": "New"}, "contacted": {"fr": "Contacté", "en": "Contacted"},
                     "visit_planned": {"fr": "Visite planifiée", "en": "Visit planned"},
                     "quote_sent": {"fr": "Devis envoyé", "en": "Quote sent"},
                     "won": {"fr": "Gagné", "en": "Won"}, "lost": {"fr": "Perdu", "en": "Lost"}},
    "extra_lost_reasons": [],
    "key_detail": ["move_date", "origin_city", "destination_city"],   // Leads table "Key detail" column (blueprint 8.3)
    "scoring": {
      "hot_at": 70, "warm_at": 40,
      "signals": [{"id": "soon", "when": {"field": "move_date", "op": "within_days", "value": 60},
                   "points": 15, "raises_priority": false,
                   "explain": {"fr": "Date dans moins de 60 jours", "en": "Date within 60 days"}}],
      "disqualifiers": [{"id": "area", "when": {"field": "origin_postcode", "op": "outside_service_area"},
                         "suggested_lost_reason": "out_of_area",
                         "explain": {"fr": "Hors zone desservie", "en": "Outside service area"}}]
    }
  },
  "appointment_types": [
    {"key": "estimate_visit", "label": {"fr": "Visite technique", "en": "Estimate visit"},
     "kind": "onsite_estimate",             // onsite_estimate | onsite_service | at_premises | remote | staff_only
     "location": "customer_address",        // customer_address | business | listing | phone | video
     "duration_min": 45, "buffer_before_min": 0, "buffer_after_min": 30,
     "lead_time_hours": 24, "horizon_days": 14, "max_per_day": 4,
     "capacity": {"mode": "per_assignee", "max_concurrent": 1},   // per_assignee | pooled
     "requires_confirmation": false, "bookable_by_ai": true, "customer_can_self_book": true,
     "lead_stage_on_book": "visit_planned", "track_outcome": true,
     "customer_change_cutoff_hours": 12,
     "reminders": [{"offset_minutes": 1440, "channels": ["sms", "email"]}],
     "color": "brand"}
  ],
  "escalation": {
    "urgent_keywords": {"fr": ["camion n'est pas arrivé"], "en": ["truck hasn't arrived"]},
    "safety": [],                           // [{key, keywords{fr,en}, script{fr,en}}]
    "rules": [
      {"id": "e1", "if": "urgent", "existing_customer_only": true, "during": "07:00-20:00",
       "then": "transfer", "target": "owner"},
      {"id": "e2", "if": "asks_human", "during": "open_hours", "then": "transfer", "target": "owner"},
      {"id": "e3", "if": "unhappy", "during": "always", "then": "callback", "target": "owner"}
    ],
    "fallback": "urgent_callback",
    "transfer_ring_seconds": 25
  },
  "workflow": {
    "sla": {"first_contact_minutes": {"urgent": 15, "high": 60, "normal": 120, "low": null},
            "callback_promise": "end_of_business_day", "confirm_within_minutes": 240,
            "quote_within_minutes": 540, "quote_followups_days": [3, 7], "stale_lead_days": 30},
    "assignment": {"keep_existing_owner": true, "lead_owner_follows_estimator": true,
                   "default": {"user": "owner"}, "rules": []},
    "digest_time": "08:00"
  },
  "faqs": [{"key": "area", "q": {"fr": "...", "en": "..."}, "a": {"fr": "...", "en": "..."},
            "status": "suggested"}],        // suggested = excluded from the live prompt until the owner confirms
  "test_scenarios": [{"key": "quote", "label": {"fr": "Devis", "en": "Quote"},
                      "opening": {"fr": "Bonjour, je voudrais un devis pour un T3.", "en": "..."}}],
  "demo": {"seed_file": "demo/moving.json"}
}
```

**Validation rules (template linter, WF-008):** keys unique within each list; every referenced key exists (service → appointment type, signal field → question, `key_detail` → question, rule target syntax); every string has `fr` and `en`; greeting contains `{assistant}` and the word *virtuel*/*virtual* (AI disclosure, blueprint 14.2; ONB/AI lock the disclosure sentence itself); at least one required question; `quote` services have a `quote_mode`; `faqs` all `suggested`; no question of `type` free text marked `sensitive` is required; durations fit inside default hours; `max_concurrent ≥ 1`; SMS reminder template variables exist.

**FAQ safety rule [REC]:** template FAQ answers are *suggestions* with placeholders (e.g. `[rayon] km`). They are shown in onboarding pre-filled but are **excluded from the live prompt until the owner confirms each one**. A template must never make the AI state a fact about a business that the business did not confirm (blueprint risk "wrong answer or invented price").

**Where applied values live:**

| Part of template | Copied into | Versioned? | Edited in |
|---|---|---|---|
| greeting, does_not_do, services, questions, faqs, appointment types, escalation | receptionist draft `config_json` (ONB/AI) | Yes, publish/restore | Receptionist editor (ONB) |
| reasons, stage labels, lost reasons, scoring, SLA, assignment, digest | `workflow_settings` (WF) | Audit log only (changes apply immediately) | Settings → Suivi et attribution (WF-032) |
| hours, service area, max guests | workspace settings (BE) | Audit log | Settings → Entreprise |

Rationale for the split: anything that changes what the AI *says* must go through draft → test → publish (blueprint 14.1); internal follow-up rules do not need it.

**Re-applying / changing industry:** allowed only while the workspace is `onboarding` or via an explicit owner action "Réappliquer le modèle" that *adds* missing questions/services/types and never overwrites edited ones (fields carry `origin: template|owner`).

### 5.11 The six industry templates

All content below is **[REC]** template defaults, derived from the blueprint and the sector notes; prices marked *demo* come from `DEMO` [REPO]; every FAQ ships as `suggested`.

#### 5.11.1 Moving companies — `moving` (reference template, deepest coverage)

Sector basis: quote-intake + estimate booking is the fit; "first to answer wins" (vendor claim); jobs €500–5,000 [3P property_services.md].

| Element | Content |
|---|---|
| Services | `estimate_visit` Visite technique (free; *demo Rhone Moving: €35 credited toward the move*) → type `estimate_visit` · `video_estimate` Visite virtuelle (free, remote 30 min) · `local_move` Déménagement local (quote, `quote_mode: estimate_visit`) · `long_distance_move` Déménagement longue distance (quote, estimate_visit) · `small_move` Petit déménagement / quelques meubles (quote, `remote`) · `furniture_lift` Monte-meuble (from €150, needs_review) · `packing` Emballage (quote) · `storage` Garde-meuble (quote, **disabled** by default) |
| Questions (order, *required*) | `move_type` choice (logement complet / quelques meubles / bureau) *req* · `origin_address` address *req, before booking* · `origin_postcode` postcode *req* · `origin_access` text "étage, ascenseur, distance au camion" *req* · `destination_address` address *req* · `destination_access` text · `move_date` date *req* · `date_flexibility` choice (fixe / ± 1 semaine / flexible) · `housing_size` choice (studio, T1, T2, T3, T4, T5+, maison) *req* · `volume_m3` number (1–200) · `heavy_items` text (piano, coffre-fort…) · `extra_services` multi (emballage, démontage/remontage, monte-meuble, garde-meuble) |
| Required fields (qualified) | name, phone, `move_date`, `origin_postcode`, `origin_address`, `destination_address`, `housing_size` |
| Lead stages | Nouveau · Contacté · Visite planifiée · Devis envoyé · Gagné · Perdu |
| Appointment types | `estimate_visit` on-site 45 min + 30 min travel buffer, lead 24 h, horizon 14 d, 4/day/estimator, per-assignee, track outcome, reminders 24 h · `video_estimate` remote 30 min, lead 4 h, horizon 7 d · `move_day` staff_only 480 min (not AI-bookable; blocks the crew in the calendar) |
| Reasons | `quote_request` (bookable) · `price_question` · `availability_question` (bookable) · `existing_move_followup` · `complaint` · `other` |
| Scoring signals | date ≤ 60 d +15 · date ≤ 14 d +10 *raises priority* · housing ≥ T3 or maison +10 · `extra_services` present +5 · has appointment +20 · returning customer +5 · **Disqualifiers:** origin postcode outside area; date in past |
| Extra lost reasons | `date_taken` Date indisponible |
| Escalation | Urgent keywords FR: « camion n'est pas arrivé », « déménageurs ne sont pas venus », « pas arrivés », « objet cassé », « dégât », « bloqués », « aujourd'hui c'est le déménagement »; EN equivalents. Rules: urgent + existing customer 07:00–20:00 → transfer owner; asks human in open hours → transfer owner; unhappy → callback owner (high); fallback urgent callback |
| Follow-ups | prepare quote 2 bd after visit; quote follow-ups 3 d, 7 d; stale 30 d |
| Greeting | FR « Bonjour, {business}, je suis {assistant}, l'assistant virtuel de l'entreprise. Je peux préparer votre demande de devis ou planifier une visite technique. Comment puis-je vous aider ? » · EN equivalent |
| Sample FAQs (suggested) | Zone desservie (« [ville] et [rayon] km ») · La visite technique est-elle payante ? · Sous quel délai recevrai-je le devis ? · Fournissez-vous les cartons ? · Faut-il réserver une autorisation de stationnement ? (« nous nous en chargeons / à votre charge » – owner picks) · Assurance et valeur déclarée · Acompte et moyens de paiement · Délai pour réserver en été |
| Test scenarios | Devis T3 · Urgence jour J · Client mécontent · Anglais · Hors sujet (garde-meuble when disabled → gap) |

#### 5.11.2 Automotive garages — `garage`

Sector basis: largest pool (~57,800 independent workshops); value ≈ €400 per job; structured capture (vehicle, plate, symptoms, availability) + callback is credible without booking [3P automotive.md].

| Element | Content |
|---|---|
| Services | `brake_inspection` Contrôle freins (fixed €39, 30 min, *demo Northside Auto*) · `oil_service` Vidange / révision (from €85, 60 min, *demo*) · `diagnostic` Diagnostic (fixed, price needs_review, 60 min) · `tyres` Pneus (from, 45 min) · `timing_belt` Distribution (quote, `callback_first`) · `repair_other` Autre réparation (quote, `callback_first`) · `bodywork` Carrosserie (quote, disabled by default) · `pre_ct_check` Pré-contrôle technique (fixed, needs_review) |
| Questions | `vehicle_make_model` text *req* · `plate` text (AA-123-AA pattern, optional; recommended) · `mileage` number · `problem` long_text *req* (for repair/diagnostic) · `drivable` boolean *req* (diagnostic/repair) · `warning_lights` text · `preferred_dropoff` date · `courtesy_car` boolean · `fleet_or_pro` boolean |
| Required fields | name, phone, `vehicle_make_model`, and `problem` + `drivable` for repair/diagnostic services |
| Lead stages | Nouveau · Contacté · **RDV atelier** · Devis envoyé · Gagné · Perdu |
| Appointment types | `workshop_dropoff` at_premises, duration = service duration (default 60), **pooled capacity** `max_concurrent = bays` (default 2), lead 2 h, horizon 14 d, no outcome tracking, reminders 24 h + 2 h · `diagnostic_slot` at_premises 60 min pooled · `tow_in` staff_only |
| Reasons | `book_service` (bookable) · `repair_quote` · `price_question` · `vehicle_status` « ma voiture est-elle prête ? » · `breakdown` · `complaint` · `other` |
| Scoring | drivable = false +15 *raises priority* · preferred drop-off ≤ 7 d +10 · plate present +5 · fixed-price service +10 (easy booking) · has appointment +20 · returning +10 |
| Escalation | Urgent FR: « en panne », « ne démarre plus », « sur l'autoroute », « accident », « freins ne répondent plus ». **Safety script** `unsafe_vehicle` (keywords: freins, fumée, odeur d'essence, surchauffe): « Par sécurité, ne roulez pas avec le véhicule. Si vous êtes en danger, appelez le 112. » **Motorway** (keywords: autoroute): « Sur autoroute, utilisez une borne d'appel d'urgence ou le 112 : seuls les dépanneurs agréés peuvent intervenir » (**to verify** before launch). Rules: breakdown in open hours → transfer owner; vehicle_status → callback (normal, F2) because the AI has no workshop system; fallback urgent callback |
| Follow-ups | quote follow-ups 2 d, 5 d (repair decisions are fast); stale 21 d |
| Greeting | « Bonjour, {business}, je suis {assistant}, l'assistant virtuel du garage. Je peux prendre un rendez-vous atelier ou noter votre demande de devis. » |
| Sample FAQs | Horaires de dépôt et récupération · Véhicule de courtoisie ? · Marques entretenues · Garantie constructeur préservée en garage indépendant ? (suggested answer needs owner/legal confirmation) · Délai pour un diagnostic · Moyens de paiement · Pièces d'origine ou équivalentes · Prise en charge des pneus fournis par le client |
| Test scenarios | Révision · Voyant moteur · Panne autoroute · « Ma voiture est prête ? » · Anglais |

#### 5.11.3 Home services (plumbing, heating, electrical) — `home_services`

Sector basis: urgent jobs €150–600; heat pumps/boilers are high-value leads; phone is the channel; structured capture + live transfer of real emergencies fits better than booking; risks: price-information rules for *dépannage* (2017 arrêté) and gas/safety emergencies [3P home_trades.md].

| Element | Content |
|---|---|
| Services | `emergency_callout` Dépannage urgent (fixed callout €75, 60 min, *demo Maple Home Services*; parts separate) · `repair` Réparation planifiée (from, 60) · `boiler_service` Entretien chaudière (fixed, needs_review, 60) · `water_heater` Chauffe-eau (quote, estimate_visit) · `heat_pump` Pompe à chaleur (quote, estimate_visit) · `bathroom` Rénovation salle de bain (quote, estimate_visit) · `electrical` Électricité (quote/callback_first) |
| Questions | `problem_type` choice (fuite, plus de chauffage, plus d'eau chaude, électricité, canalisation bouchée, entretien, installation) *req* · `description` long_text *req* · `address` address *req before booking* · `postcode` postcode *req* · `urgency` choice (maintenant, aujourd'hui, cette semaine, flexible) *req* · `property_type` choice (maison, appartement, local pro) · `occupancy` choice (propriétaire, locataire) · `equipment` text (marque, âge) · `access_notes` text |
| Required fields | name, phone, `problem_type`, `description`, `postcode`, `urgency` (+ `address` before booking) |
| Lead stages | Nouveau · Contacté · **Intervention planifiée** · Devis envoyé · Gagné · Perdu |
| Appointment types | `intervention` onsite_service 60 min, buffer 30, lead 2 h, horizon 7 d, per technician, reminders 24 h + 2 h, track outcome · `maintenance_visit` onsite_service 60, lead 24 h, horizon 30 d · `estimate_visit` onsite_estimate 45, lead 24 h, horizon 14 d, track outcome |
| Emergency rule | `urgency = maintenant` or urgent keyword → **no slot offer**; transfer to on-call number (`astreinte`) if set (`always` window) else urgent callback ≤ 15 min; AI says the callout fee before anything is arranged (`price_disclosure_note`, **to verify** against the 2017 dépannage price-information arrêté) |
| Reasons | `emergency` · `book_repair` (bookable) · `maintenance` (bookable) · `install_quote` · `price_question` · `existing_job_followup` · `complaint` · `other` |
| Scoring | urgency maintenant +25 *raises priority* · aujourd'hui +15 · install project (heat_pump, water_heater, bathroom) +15 · owner occupant +5 · has appointment +20 · returning +5 · **Disqualifier:** postcode outside area |
| Escalation | Urgent FR: « fuite », « inondation », « dégât des eaux », « plus de chauffage », « plus d'eau chaude », « disjoncte ». **Safety scripts:** `gas` (« odeur de gaz », « ça sent le gaz ») → « Quittez le logement, n'actionnez aucun interrupteur, et appelez Urgence Sécurité Gaz au 0 800 47 33 33 ou le 112 » (number **to verify**); `electric_danger` (« étincelles », « fumée », « électrocuté ») → « Coupez le disjoncteur général si vous pouvez le faire sans risque et appelez le 18 ou le 112 »; `water` (« inondation ») → « Coupez l'arrivée d'eau générale » then transfer. Rules: emergency `always` → transfer on-call; asks human open hours → transfer owner; fallback urgent callback |
| Follow-ups | quote follow-ups 3 d, 10 d; stale 30 d; maintenance reminder (annual) **not** automated (no marketing, blueprint 15.6) |
| Greeting | « Bonjour, {business}, je suis {assistant}, l'assistant virtuel. S'agit-il d'une urgence ou d'une demande d'intervention ou de devis ? » |
| Sample FAQs | Tarif de déplacement et taux horaire · Zone d'intervention · Intervenez-vous le week-end / la nuit ? · Délai pour un entretien chaudière · Attestation d'entretien fournie ? · Aides (MaPrimeRénov') : « nous vous orientons » (owner confirms; no eligibility promises) · Moyens de paiement · Garantie des travaux |
| Test scenarios | Fuite urgente · Odeur de gaz · Entretien chaudière · Devis PAC · Anglais |

#### 5.11.4 Wedding and reception venues — `venue`

Sector basis: listed among the stronger less-obvious niches (seasonal, multilingual, high value, low-to-medium confidence) [3P underserved_niches.md]; event decisions take months.

| Element | Content |
|---|---|
| Services | `venue_tour` Visite du lieu (free, 45 min, *demo Orchard Hall*) · `wedding` Mariage (from €2,400, *demo*; `quote_mode: estimate_visit` = the tour) · `private_event` Réception privée (quote, remote) · `corporate_event` Séminaire / événement pro (quote, remote) · `tasting` Dégustation menu (fixed, disabled) |
| Questions | `event_type` choice (mariage, anniversaire, baptême, séminaire, autre) *req* · `event_date` date *req* · `date_flexibility` choice (date fixe, même mois, saison, ouvert) · `guest_count` number (1–1000) *req* · `budget` number (€) · `catering` choice (traiteur du lieu, traiteur libre, à définir) · `accommodation` boolean · `ceremony_on_site` boolean · `heard_from` choice (Google, Instagram, salon, recommandation, autre) |
| Required fields | name, phone **or** email (venues often work by email), `event_type`, `event_date`, `guest_count` |
| Date availability rule | The AI **never confirms** that a date is free. It says the team confirms availability, and W6 creates `confirm_request`-style task `check_date` due 4 business hours. Reason: event bookings live outside Lunex in A; a wrong "free" is costly. (P2 idea: a blocked-dates list that lets the AI say "cette date est déjà réservée".) |
| Lead stages | Nouveau · Contacté · **Visite du lieu** · **Proposition envoyée** · **Contrat signé** · Perdu |
| Appointment types | `venue_tour` at_premises 45 min, buffer 15, lead 24 h, horizon 30 d, Sat mornings allowed, per coordinator, reminders 7 d + 24 h, track outcome · `planning_meeting` at_premises 60, staff only for won leads · `event_day` staff_only full day |
| Reasons | `wedding_enquiry` (bookable) · `event_enquiry` · `date_availability` · `price_question` · `existing_event_followup` · `supplier` (prestataire) · `other` |
| Scoring | budget ≥ minimum package +15 · event date 6–18 months ahead +10 · guest_count ≤ max_guests +10 · tour booked +20 · referral +5 · **Disqualifiers:** `guest_count gt settings.max_guests` (suggested lost reason `capacity`); date in past |
| Extra lost reasons | `date_taken` Date déjà prise · `capacity` Capacité insuffisante · `budget` Budget |
| Escalation | Urgent only for existing events: « le mariage est demain », « aujourd'hui », « les invités arrivent », « problème le jour J » → transfer coordinator (always); asks human → transfer in open hours else callback; suppliers → take message |
| Follow-ups | proposal due 1 bd after tour; follow-ups 5 d, 14 d; stale 60 d |
| Greeting | « Bonjour, {business}, je suis {assistant}, l'assistant virtuel du domaine. Je peux vous renseigner, noter votre projet ou planifier une visite du lieu. » |
| Sample FAQs | Capacité (assis / cocktail) · Hébergement sur place · Traiteur imposé ou libre · Heure de fin de soirée / nuisances · Cérémonie laïque possible · Acompte et échéancier · Dates disponibles (« l'équipe confirme ») · Parking et accès PMR |
| Test scenarios | Mariage juin prochain · Séminaire 40 pers. · Problème le jour J · Anglais (foreign couple) |

#### 5.11.5 Real estate agencies — `real_estate` (basic in the blueprint; full content here)

Sector basis: ~30k agencies/ADB; strong per-lead value; contested (Joe AI etc.); legal framework (Hoguet, ALUR) **not researched** [3P property_services.md]. Syndic incident lines are **out of scope** for this template (high liability; would need on-call routing per building).

| Element | Content |
|---|---|
| Services | `viewing` Visite d'un bien (free, 30 min, *demo Rivergate Realty*) · `buyer_consultation` Rendez-vous acquéreur (free, 30, *demo*) · `valuation` Estimation de votre bien (free, 60, `quote_mode: estimate_visit`) · `rental_enquiry` Location (callback_first) · `property_management` Gestion locative (callback_first) |
| Questions (conditional by service) | `enquiry_type` choice (acheter, vendre, louer, mettre en location/gestion) *req* · `property_reference` text (*req* for viewing) · `search_area` text (buyers/renters) · `budget` number (buyers/renters) · `financing` choice (accord de principe, en cours, pas commencé; buyers) · `property_address` address (*req* for valuation) · `property_type` choice (appartement, maison, terrain, local) · `surface_m2` number · `sale_timeline` choice (< 3 mois, 3–6 mois, > 6 mois, je me renseigne) · `move_in_date` date (renters) |
| **Fairness rule** | No questions about origin, nationality, family situation, health, etc.; rental questions limited to the list above. The French list of documents a landlord may request (décret 2015-1437) and anti-discrimination law apply: **legal review before launch** (to verify). The template linter blocks additional `sensitive` questions for this industry |
| Required fields | name, phone, `enquiry_type`, plus `property_reference` (viewing) or `property_address` (valuation) |
| Lead stages | Nouveau · Contacté · **Visite / RDV planifié** · **Offre / mandat proposé** · Gagné · Perdu |
| Appointment types | `viewing` onsite_service at `listing` address (staff enters/links), 30 min, buffer 15, lead 24 h, horizon 14 d, **`requires_confirmation: true`** (agent must check with the occupant/owner), reminders 24 h + 2 h · `valuation_visit` onsite_estimate 60, lead 24 h, horizon 21 d, track outcome · `office_meeting` at_premises 30 |
| Reasons | `viewing_request` (bookable) · `seller_valuation` (bookable) · `buyer_search` · `rental_enquiry` · `landlord_enquiry` · `existing_file_followup` · `other` |
| Scoring | seller valuation +20 (mandate value) · sale timeline < 3 mois +10 · financing accord +15 · viewing confirmed +15 · returning +5 |
| Assignment defaults | sellers/valuation → owner (rule); rentals/management → owner until changed; `keep_existing_owner` on |
| Escalation | Urgent: tenants with emergencies (« dégât des eaux », « fuite », « plus de chauffage ») for managed properties → **take message + urgent callback** (no transfer by default; the agency sets an on-call number if it manages rentals); asks human → transfer in open hours |
| Follow-ups | after valuation: proposal due 2 bd; follow-ups 3 d, 7 d; stale 45 d |
| Greeting | « Bonjour, {business}, je suis {assistant}, l'assistant virtuel de l'agence. Vous souhaitez acheter, vendre ou louer ? » |
| Sample FAQs | Honoraires (« affichés en agence et sur notre site » — owner links barème) · Zone couverte · Documents pour une location (owner confirms; legal list) · Délai pour une estimation · Visites le samedi · Le bien [réf] est-il encore disponible ? (AI: « l'agent vous confirme ») |
| Test scenarios | Visite réf. A123 · Estimation maison · Location étudiant · Anglais |

#### 5.11.6 General service businesses — `other`

For any appointment-based service (consultants, studios, coaching, cleaning, etc.). *Demo Studio Meridian.*

| Element | Content |
|---|---|
| Services | `initial_consultation` Première consultation (fixed €45, 30 min, *demo*) · `follow_up_session` Suivi (fixed €30, 30, *demo*) · `custom_quote` Demande sur devis (quote, callback_first) |
| Questions | `service_wanted` choice (from services) *req* · `description` long_text *req* for quotes · `new_client` boolean · `preferred_times` choice (matin, après-midi, soir, indifférent) · `how_heard` choice |
| Required fields | name, phone or email, `service_wanted` |
| Lead stages | Nouveau · Contacté · **RDV planifié** · Devis envoyé · Gagné · Perdu |
| Appointment types | `consultation` at_premises (or video), duration from service, buffer 10, lead 2 h, horizon 30 d, per assignee, reminders 24 h + 2 h, self-booking on · `call_back_slot` remote 15 min (optional) |
| Reasons | `booking` (bookable) · `quote_request` · `price_question` · `existing_client` · `reschedule` · `other` |
| Scoring | has appointment +30 · new client +5 · preferred time given +5 |
| Escalation | asks human open hours → transfer owner; unhappy → callback; fallback callback (no urgent category by default) |
| Follow-ups | quote follow-ups 3 d, 7 d; no-show follow-up +2 h; stale 30 d |
| Greeting | « Bonjour, {business}, je suis {assistant}, l'assistant virtuel. Je peux répondre à vos questions ou prendre un rendez-vous. » |
| Sample FAQs | Tarifs · Durée d'une séance · Annulation (délai) · Adresse et accès · Séances à distance ? · Moyens de paiement |

**Reuse check:** all six fit the one schema without industry-specific code. Variation is in data: conditional questions (`services` filter), pooled vs per-assignee capacity, `requires_confirmation`, safety scripts, stage labels, SLA numbers.

### 5.12 Demo seed data

Goal: Milestone A demos show a lived-in workspace for each of the six businesses within seconds, with every workflow visible. Seeds are **template-driven JSON** (`api/lunex/templates/data/demo/<key>.json`) loaded by `python -m api.lunex.seed --demo [--industry moving] [--reset]`. All dates are **relative** (`"starts": "+1d 10:00"`, `"created": "-3h"`) so the demo is always fresh. All people, numbers and addresses are fictional; phones use the reserved fictional range style (`06 •• •• •• ••` rendered from `+33 6 00 00 00 xx`) and emails `@example.test`. Seed workspaces are flagged `is_demo` and cannot receive real channels.

Each seed contains: owner + 2 staff (e.g. Alex owner, Sam estimator, Léa office), workflow settings with 2 assignment rules, ~10 contacts, 8–10 leads across all stages (including 1 disqualified, 1 lost with reason, 1 won with value), 5–7 appointments (past completed, past no-show, today, tomorrow requested), 12–15 interactions with short transcripts and extracted answers (2 chat, 3 form, rest `phone` marked `simulated`), tasks (2 overdue, 1 due soon), 2–3 notes with an @mention, 2 knowledge gaps (one at threshold 3), 1 failed transfer, published receptionist v1 with confirmed FAQs.

| Business | Story beats to seed |
|---|---|
| **Rhone Moving** (Lyon) | Claire Dubois T3 Lyon 3e → Villeurbanne, visit tomorrow 10:00 with Sam (hot, 85) · Marc asked « faites-vous le garde-meuble ? » ×3 this week (gap at threshold) · quote sent 8 days ago, follow-up overdue · urgent "camion pas arrivé" failed transfer → urgent task · won 3,200 € · lost (price) · disqualified: origin Marseille, outside area |
| **Northside Auto** | Brake inspection booked today 14:00 (2 of 2 bays used at 14:00 to show capacity) · non-drivable car, urgent callback · « ma voiture est prête ? » callback · diagnostic completed → quote sent → won 640 € · motorway breakdown safety script transcript |
| **Maple Home Services** | Gas-smell call with safety script then transfer failed → urgent task · leak emergency transferred · boiler service booked next week · heat-pump estimate visit completed → prepare_quote task due · gap « intervenez-vous le dimanche ? » |
| **Rivergate Realty** | Viewing request ref. A123 **requested** awaiting agent confirmation (confirm_request task) · seller valuation booked → hot lead · rental enquiry (fairness: only allowed questions) · lost (competitor) |
| **Orchard Hall** | Wedding enquiry June next year, 120 guests, tour Saturday · `check_date` task · 260-guest enquiry disqualified (capacity 180) · proposal sent 15 days ago (stale-ish) · day-of issue transferred · won (contract signed) |
| **Studio Meridian** | Self-booked consultations via the public page (with manage-link reschedule history) · no-show yesterday → follow-up task · quote request for workshop · English-language client |

---

## 6. Required changes

**New modules (WF-owned)** — within the BE package layout (`api/lunex/…`, blueprint 17.1 split):

```
api/lunex/templates/
  schema.py               # pydantic models + JSON Schema export
  registry.py             # load/validate/cache templates
  apply.py                # apply_template(), reapply (additive)
  data/{moving,garage,home_services,venue,real_estate,other}.json
  data/demo/*.json        # seed content
  template.schema.json    # generated, checked in
api/lunex/workflows/
  business_time.py        # SLA/due computation, quiet hours, callback promise
  rules/lead_stages.py    # transition table + guards (pure)
  rules/appointments.py   # appointment status transitions (pure)
  rules/qualification.py  # status, score, band, priority (pure)
  rules/assignment.py     # rule evaluation (pure)
  rules/followups.py      # F1–F10 (pure)
  rules/reminders.py      # offsets, quiet hours, skip (pure)
  rules/escalation.py     # decide_escalation (pure)
  rules/recognition.py    # recognise_caller policy (pure)
  rules/gaps.py           # normalisation + grouping (pure)
  outcome.py              # post-interaction processor (W1/W2)
  handlers.py             # event → rules → effects
  effects.py              # apply effects transactionally
  sweeper.py              # periodic timers
  digest.py               # digest content
  settings.py             # workflow_settings API
  routes.py               # WF endpoints
api/lunex/seed.py         # demo seed loader
web/src/pages/settings/WorkflowSettings.jsx   # Settings → Suivi et attribution
web/src/components/knowledge/GapsPanel.jsx    # Questions sans réponse (exact location per FE/ONB)
```

**WF endpoints** (paths shown under `/api/v1`; workspace scoping per BE convention, e.g. `/api/v1/w/{ws}/…`):

| Endpoint | Purpose |
|---|---|
| `GET /api/v1/templates` · `GET /api/v1/templates/{key}` | List/preview templates (onboarding) |
| `POST /api/v1/workspace/template/apply` | Apply or additively re-apply a template |
| `GET/PUT /api/v1/workflow-settings` | Assignment, SLA, follow-ups, reminders, reasons, stage labels |
| `POST /api/v1/leads/{id}/stage` | Stage transition with guards (`{to, lost_reason?, lost_note?, value_cents?, won_reason?, quote_cents?, cancel_appointments?}`) |
| `POST /api/v1/leads/{id}/requalify` | Force re-evaluation (admin/debug) |
| `GET /api/v1/leads/{id}/explain` | Score, qualification and assignment explanation |
| `POST /api/v1/appointments/{id}/status` | `{to: confirmed|completed|no_show|cancelled, reason?, notify_customer?}` for post-booking transitions (book/reschedule stay BE) |
| `POST /api/v1/call-attempts` | `{lead_id?, interaction_id?, task_id?, result: reached|no_answer|voicemail}` |
| `GET /api/v1/knowledge-gaps` · `POST /api/v1/knowledge-gaps/{id}/answer` · `POST …/{id}/dismiss` · `POST …/merge` | Gap loop |
| `POST /api/v1/workflows/escalation/decide` (internal, tool layer) · `POST /api/v1/workflows/recognise` (internal) | Synchronous decisions for the AI tool layer (internal call; may be in-process functions only) |
| `GET /api/v1/digest/preview` | Owner preview of tomorrow's digest |

**DB changes (requested from BE; WF supplies the column semantics)** — see notes file for the field list: leads (`service_key`, `qualification_status`, `missing_keys_json`, `score`, `band`, `priority`, `priority_source`, `quote_cents`, `quote_valid_until`, `won_reason`, `lost_note`, conversion timestamps), appointments (`type_key`, statuses `requested/completed/no_show`, `cancel_reason`, `cancelled_by`, `reschedule_count`, `assignee_user_id`, `location`), contacts (`customer_since`, `owner_user_id`), tasks (`kind` extended, `priority`, `dedupe_key` unique, `attempts`), new WF tables `workflow_settings`, `knowledge_gaps`, `knowledge_gap_occurrences`, `call_attempts`.

**Existing code that changes behaviour:** `save_lead` status writes go through the stage machine; `UNIQUE(business, contact)` replaced (BE migration 14); `public_chat_action` remains but its "request"/"booking" outcomes now feed the outcome processor; manage-link change/cancel emits `appointment.rescheduled/cancelled` events instead of only a `customer_requests` row.

## 7. Dependencies on other agents

| Need | From | Why |
|---|---|---|
| Events outbox + worker dispatch + scheduled jobs (`run_after`) + periodic tick | BE | Handlers, reminders, sweeper |
| Contacts, interactions, tasks, notes, appointments, leads tables with the columns above; migrations framework | BE | WF writes through BE repositories |
| Booking engine with appointment types, per-assignee and pooled capacity, `requested` status not holding capacity | BE | W5 |
| Notification store (`notifications_sent`) + `notification.requested` consumer | BE, VOX | All notifications |
| Extraction schema: `service_key` (enum from template), `answers{question_key: value}`, `unanswered_questions[]`, `escalation_signals[]`, `existing_customer_intent`, `outcome`, `reason` | AI | W1–W3, W9, W13 |
| Live tools calling `decide_escalation`, `recognise_caller`, `qualification_gaps`, `callback_promise`, `booking_policy_for` | AI | Live behaviour follows the rules |
| Receptionist draft API: `add_faq_to_draft(entry)`, published-version hook (`receptionist.published` event with FAQ keys) | ONB | W13 resolve |
| Onboarding industry step calls `apply_template`; editor sections use the template question/type/escalation shapes | ONB | M1 |
| Leads board/drawer (stage dialogs), Inbox actions (`Rappeler` → call attempt, `Prendre`), Home rows, Calendar status actions | FE | UI of the workflows |
| Components: reason dialog, score popover, due-date chip | UX | Consistency |
| SMS/email delivery, sender status, delivery failures webhook | VOX | W14 B |
| Outbound webhooks of WF events | INT | Extensions |
| Rate limits on call-attempt and gap endpoints, privacy of recognition | SEC | |
| E2E harness and frozen-clock utilities | QA | Scenario tests |

## 8. Implementation tasks (summary)

Full details in `_work/tasks-WF.json`.

| ID | Title | Pri | MS | Ph | Deps |
|---|---|---|---|---|---|
| WF-001 | Template schema (pydantic + JSON Schema) and registry | P0 | A | 1 | — |
| WF-002 | Moving template (reference, FR/EN) | P0 | A | 2 | WF-001 |
| WF-003 | Garage template | P0 | A | 2 | WF-001 |
| WF-004 | Home services template with safety scripts | P0 | A | 2 | WF-001 |
| WF-005 | Wedding venue template | P1 | A | 2 | WF-001 |
| WF-006 | Real estate template with fairness constraints | P1 | A | 2 | WF-001 |
| WF-007 | General services template | P0 | A | 2 | WF-001 |
| WF-008 | Template linter test suite | P0 | A | 2 | WF-001 |
| WF-009 | apply_template and additive re-apply | P0 | A | 4 | WF-001, BE, ONB |
| WF-010 | Workflow settings storage, validation, API | P0 | A | 2 | WF-001, BE |
| WF-011 | Business-time and callback-promise helper | P0 | A | 2 | — |
| WF-012 | Lead stage machine and stage endpoint | P0 | A | 2 | BE leads |
| WF-013 | Qualification, score, band, priority | P0 | A | 2 | WF-001 |
| WF-014 | Post-interaction outcome processor | P0 | A | 2 | WF-012, WF-013, WF-016, BE, AI |
| WF-015 | Existing-customer recognition policy | P0 | A | 3 | BE contacts |
| WF-016 | Assignment rule engine | P0 | A | 2 | WF-010 |
| WF-017 | Pool strategies round-robin / least-open | P2 | A | 2 | WF-016 |
| WF-018 | Appointment status machine and endpoint | P0 | A | 2 | BE booking |
| WF-019 | Requested-appointment confirmation flow | P1 | A | 2 | WF-018, WF-021 |
| WF-020 | Appointment-type booking policy adapter | P0 | A | 2 | WF-001, BE booking |
| WF-021 | Follow-up rules F1–F10 as tasks | P0 | A | 2 | WF-011, BE tasks |
| WF-022 | SLA sweeper and overdue escalation | P0 | A | 2 | WF-021, BE jobs |
| WF-023 | Appointment reminder scheduler | P0 | A | 2 | WF-011, WF-018, BE jobs |
| WF-024 | Escalation decision + failed-transfer handling | P0 | A | 3 | WF-001, WF-011 |
| WF-025 | Knowledge-gap capture and grouping | P0 | A | 3 | BE, AI |
| WF-026 | Knowledge-gap resolution loop | P0 | A | 3 | WF-025, ONB |
| WF-027 | Knowledge-gaps review UI | P1 | A | 3 | WF-026, UX |
| WF-028 | Won/lost reasons, conversion timestamps, reopen | P1 | A | 2 | WF-012 |
| WF-029 | Mentions, claim, reassign and member-removal hand-off | P0 | A | 2 | BE notes |
| WF-030 | Notification recipient routing | P0 | A | 2 | BE notifications |
| WF-031 | Daily digest content | P1 | A | 2 | WF-022, WF-030 |
| WF-032 | Settings → Suivi et attribution page | P1 | A | 4 | WF-010, FE, UX |
| WF-033 | Demo seed loader | P0 | A | 2 | WF-009, BE |
| WF-034 | Demo seed content for six businesses | P0 | A | 2 | WF-033, templates |
| WF-035 | Workflow scenario test suite (frozen clock) | P0 | A | 7 | WF-014…WF-026 |
| WF-036 | Owner-triggered quote follow-up message | P1 | B | 5 | VOX |
| WF-037 | Real-channel reminders, delivery failures, French holidays | P1 | B | 5 | WF-023, VOX |
| WF-038 | Voice-provider transfer outcomes into W10 | P0 | B | 5 | WF-024, VOX |
| WF-039 | Workflow reports data (funnel, SLA attainment, reasons) | P1 | B | 7 | WF-028 |

39 tasks: 35 in Milestone A, 4 in Milestone B.

## 9. Risks and blockers

| Risk | Impact | Mitigation |
|---|---|---|
| BE schema/outbox/jobs slip | WF handlers cannot run | All rules are pure modules with unit tests (can be built first); handlers wired once BE lands; temporary synchronous call path from endpoints if the worker is late (documented, removed later) |
| Ownership overlap: outcome processor (WF) vs extraction (AI) vs entity CRUD (BE) | Duplicate or conflicting code | Clear contract: AI returns `Extraction`; WF owns `process_outcome(extraction)`; BE owns repositories. Stated in notes for the lead to confirm |
| Templates state wrong facts (prices, legal claims) | Reputational/legal harm | FAQs `suggested` until confirmed; `price_type: quote` blocks prices; safety numbers and price-disclosure rules marked to verify before B |
| Real-estate and home-services legal rules not researched | Non-compliant questions or scripts | Fairness constraint in linter; legal review task listed as open decision |
| Notification spam | Owners disable notifications | Dedupe keys; first-overdue-only; digest for non-urgent; quiet hours |
| Business-time bugs (DST, closures, midnight close `closes=24`) | Wrong due times | Reuse `is_open_date`; property-based tests over DST weekends; frozen-clock suite |
| Business-wide overlap check today | Multi-estimator demos fail | BE capacity change is a declared dependency of WF-020; demo seeds avoid conflicts until then |
| Caller-ID spoofing | Data disclosure | Verification policy W9; phone match alone never reveals details |
| Scope creep toward a workflow builder | Months lost | Closed vocabularies; settings form only |

## 10. Acceptance criteria

1. Each of the six templates validates against the schema and passes the linter; applying any template to an empty workspace yields a receptionist draft and workflow settings with zero manual steps; switching the industry picker visibly changes questions, stage labels and appointment types.
2. A lead cannot reach `lost` without a reason; a second open lead for the same contact and service is never created (the existing one is updated); reopening a lead when another is open returns `409 open_lead_exists`.
3. Given fixed inputs and a frozen clock, qualification/score/priority/assignee/due times are identical across runs; every automatic change has a timeline entry naming the rule.
4. Booking an estimate visit moves the lead to `visit_planned`, schedules a 24 h reminder, and notifies the assignee; cancelling it as the last future visit reverts the stage to `contacted` (when set by automation) and invalidates the reminder.
5. Rescheduling an appointment never sends the old-time reminder (dedupe on `starts`).
6. Marking an estimate visit `completed` creates exactly one `prepare_quote` task; `quote_sent` schedules follow-ups at the template offsets; any later stage cancels them.
7. With hours 09:00–18:00 Mon–Fri, a normal lead created Friday 17:30 has its first-contact task due Monday 10:30 local, including across a DST change.
8. An urgent keyword in A produces a simulated-transfer row and an urgent callback task due now plus owner notification; a safety keyword returns the safety script before any other action.
9. A `phone_match` caller cannot hear appointment details; a verified caller can reschedule through the same engine as the manage link.
10. Three similar unanswered questions within 7 days produce one gap with 3 occurrences and one Home needs-action row; answering it creates a draft FAQ entry; publishing marks it resolved.
11. `seed --demo --reset` creates six workspaces in < 10 s whose Home shows non-zero KPIs, overdue tasks, a gap at threshold and upcoming appointments relative to today; re-running is idempotent.
12. No WF path sends a customer message between 20:30 and 08:00 local.

## 11. Estimated complexity

| Group | Tasks | Estimate (dev-days) |
|---|---|---|
| Templates (schema, six files, linter, apply) | WF-001–009 | 8–10 |
| Core rules (business time, stages, qualification, assignment, appointments, follow-ups, reminders, escalation, recognition) | WF-011–024 | 14–17 |
| Outcome processor | WF-014 | 3 |
| Knowledge-gap loop | WF-025–027 | 4–5 |
| Collaboration, notifications, digest, settings UI | WF-028–032 | 5–6 |
| Seeds and scenario tests | WF-033–035 | 5–6 |
| Milestone B | WF-036–039 | 4–5 |
| **Total** | 39 | **≈ 43–52 dev-days** (≈ 9–10 weeks part of the solo developer's time, overlapping BE/FE phases) |

## 12. Recommended implementation order

1. **Pure foundations (no BE dependency):** WF-001, WF-011, WF-013, WF-012 (pure part), WF-016, WF-024 (pure), WF-021/WF-023 (pure rules) — unit-tested with frozen clock.
2. **Templates:** WF-002 (moving, reference), WF-007, WF-003, WF-004, WF-008; then WF-005, WF-006.
3. **Wire to BE** once outbox/jobs/entities exist: WF-010, WF-012 endpoint, WF-018, WF-020, WF-014, WF-021, WF-022, WF-023, WF-030, WF-029.
4. **AI-adjacent:** WF-015, WF-024 integration, WF-025, WF-026 (with AI/ONB).
5. **Demo:** WF-009, WF-033, WF-034 — then QA can run scenario E2E.
6. **Polish A:** WF-019, WF-028, WF-031, WF-032, WF-027, WF-017, WF-035 completion.
7. **Milestone B:** WF-038, WF-037, WF-036, WF-039.

## 13. Disagreements with the blueprint

| # | Blueprint | My position | Evidence / reason |
|---|---|---|---|
| D1 | `appointments.status ∈ (booked, done, no_show, cancelled)` (04 §17.3) | Keep **`confirmed`** (repo value) and add **`requested`** and **`completed`**: `requested, confirmed, completed, no_show, cancelled` | [REPO] `overlaps()`, public booking, manage link and tests all use `'confirmed'`; renaming touches the most valuable verified code for no user benefit. `requested` is needed for real-estate viewings (agent confirms with occupant) and any business that wants to vet bookings; the blueprint has no state for it |
| D2 | Escalation reasons: five fixed values (03 §12.7) | Add **`safety`** as a sixth reason with a pre-transfer script | Gas/electrical/vehicle safety calls need a script before any transfer attempt [3P home_trades.md: "mishandling a gas or safety emergency" is a main risk] |
| D3 | Industry templates: movers full, others basic in P0 (04 §18) | All six get full template **content** in Milestone A; movers remains the reference with the deepest eval/test coverage | Content is cheap JSON; the landing page and `DEMO` already promise six industries [REPO], and the Milestone A demo covers all six. Engineering cost is identical because the schema is shared |
| D4 | Round-robin assignment P1 (04 §18) | Keep it P2 inside Milestone A (WF-017), optional | Small, isolated; makes multi-staff demos credible. Not a blocker if cut |
| D5 | `tasks.kind ∈ (callback, follow_up, answer_question, review)` | Add `confirm_request`, `record_outcome`, `prepare_quote`, `check_date` | Each has its own one-tap action and auto-completion rule (§5.6) |
| D6 | "Qualifié = all required answers present" (03 §12.3) | Same, **plus** a reachable contact and no disqualifier; disqualified leads are still created | A lead without a phone/email cannot be followed up; out-of-area enquiries must stay visible for staff judgement |
| D7 | Repo lead statuses `New, Qualified, Contacted, Booked, Converted, Lost` vs blueprint stages | Agree with the blueprint; migration mapping: New→new, Qualified→new (+qualified), Contacted→contacted, Booked→visit_planned, Converted→won, Lost→lost (`lost_reason = other`, note "migré") | Qualification is an attribute, not a pipeline step [REC]; mapping requested from BE (migration 14) |
| D8 | Existing-customer matching by phone (02 §8.5) | Matching yes; **disclosure and changes require verification** (W9) | Caller ID can be spoofed or shared; this is an addition, not a reversal |
