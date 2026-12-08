# Lead decisions (binding for all remaining planning agents)

Provisional until the master plan; later agents must follow these.

| # | Conflict | Decision | Reason |
|---|---|---|---|
| L1 | Python package path: `lunex/` (AUD, BE) vs `api/lunex/` (WF, SEC, blueprint) | **`lunex/` at repo root**, imported by `api/lunex_server.py`. All plans' `api/lunex/...` paths read as `lunex/...`. | BE owns the layout; avoids a module/package name clash with `api/lunex.py` during the strangler migration. |
| L2 | Appointment statuses: `booked/done` (blueprint, PRD) vs `requested/confirmed/completed` (WF, engine) | **`requested`, `confirmed`, `cancelled`, `completed`, `no_show`.** UI labels may still say "Réservé" / "Terminé". | Matches the existing engine and WF state machine; labels are presentation. |
| L3 | Tasks page | **No Tasks nav item and no standalone page in A.** One `TasksList` component on Home ("Mes tâches"), the Inbox rail, lead drawer and contact page; deep link `?panel=tasks`. BE keeps `/tasks` endpoints. | Blueprint, PRD and UX agree; the brief was wrong. |
| L4 | Session cookie SameSite | **Lax** (+ CSRF token on unsafe methods, Origin check already in repo). | Strict breaks opening the app from notification email links. |
| L5 | Tool names | **AI plan's names are canonical**: `check_availability`, `book_appointment`, `find_booking`, `reschedule_appointment`, `cancel_appointment`, `capture_lead`, `request_callback`, `transfer_to_human`, `lookup_knowledge`. VOX/ONB names are aliases to be renamed. | One registry. |
| L6 | Tool idempotency table | **One `tool_invocations` table** (AI), used by voice webhooks too; VOX's `voice_tool_invocations` dropped. | No duplicate stores. |
| L7 | Extraction job | **`extract_interaction`** (one job for calls, chats, forms). | Channel-agnostic. |
| L8 | Event outbox | **BE's `events` table** (05 §5.5) is the outbox; INT owns webhook delivery consumers. Event names per INT 21 list plus `contact.erased`. | |
| L9 | Integrations nav | Settings → Integrations is visible in A (webhooks, API keys, ICS feed work in A). | INT puts these in A. |
| L10 | Handled-call threshold | **15 s**. | UX + PRD lean. |

Still open (user): keep or remove legacy DentAi (AUD D1); production LLM provider; cancel verification strength; staff booking rules source (BE C4); new frontend dependencies (UX D-UX-*).
