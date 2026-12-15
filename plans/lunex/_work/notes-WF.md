# WF notes (business workflows), extracted from 08-BUSINESS-WORKFLOWS.md

Source: `plans/lunex/08-BUSINESS-WORKFLOWS.md`. Tasks: `_work/tasks-WF.json` (39 tasks: 35 in Milestone A, 4 in Milestone B).

## (a) Shared interfaces WF proposes or depends on

### Entities and fields (WF column semantics; BE owns the tables)
- **leads**: service_key, stage (new, contacted, visit_planned, quote_sent, won, lost), stage_changed_at, closed_at, owner_user_id, qualification_status (incomplete, qualified, disqualified), missing_keys_json, score, band (hot, warm, cold), priority (urgent, high, normal, low), priority_source (system, staff), quote_cents, quote_valid_until, won_reason, lost_reason, lost_note, conversion timestamps (created_at, qualified_at, first_contacted_at, visit_planned_at, quote_sent_at, closed_at), answers (keyed by question key: value, source ai|staff|customer_form, confidence, needs_review).
- **appointments**: type_key, status (requested, confirmed, completed, no_show, cancelled), cancel_reason, cancelled_by (user, customer_link, receptionist, system), reschedule_count, assignee_user_id, location, starts, ends.
- **contacts**: customer_since, owner_user_id, phone_masked, sms_ok.
- **tasks**: kind (callback, follow_up, answer_question, review, confirm_request, record_outcome, prepare_quote, check_date), priority, dedupe_key (unique per workspace), attempts, due_at, assignee.
- **interactions**: channel (phone, chat, form, sms, email, booking, manual), outcome, state (needs_action, info, done), is_test, is_spam, is_simulated.
- **notes**: text (max 4,000 chars), mentions_json (user ids).
- **knowledge_gaps**: language, normalised text, status (open, answered, resolved, dismissed), faq_entry reference.
- **knowledge_gap_occurrences**: gap id, interaction id, occurred_at.
- **call_attempts**: lead_id, interaction_id, task_id, result (reached, no_answer, voicemail), attempt number.
- **workflow_settings**: per workspace document (assignment, SLA, follow-ups, reminders, reasons, stage labels, scoring thresholds, digest time).
- **workflow_settings_state**: round-robin cursors per rule.
- **timeline entries**: entity, source (automation, staff, customer, ai), rule_id, text, created_at. Needed for "Pourquoi ?" and every automatic change. Not in the blueprint column list; requested from BE.
- **workspace**: template_key, template_version, is_demo.

### Endpoints (paths from section 6, mapped to tasks by purpose)
- GET /api/v1/templates, GET /api/v1/templates/{key} (WF-001)
- POST /api/v1/workspace/template/apply (WF-009)
- GET and PUT /api/v1/workflow-settings (WF-010)
- POST /api/v1/leads/{id}/stage (WF-012)
- POST /api/v1/leads/{id}/requalify, GET /api/v1/leads/{id}/explain (WF-013)
- POST /api/v1/appointments/{id}/status (WF-018)
- POST /api/v1/call-attempts (WF-021)
- GET /api/v1/knowledge-gaps, POST /{id}/answer, /{id}/dismiss, /{id}/merge (WF-026)
- POST /api/v1/workflows/escalation/decide and POST /api/v1/workflows/recognise, both internal (WF-024, WF-015). May be in-process functions only.
- GET /api/v1/digest/preview (WF-031)
- Mapping of endpoints to tasks is my assignment by purpose; section 6 does not map them.

### Events (WF emits or consumes; names follow entity.verb_past)
- Consumed: interaction.processed, appointment.booked, appointment.requested, appointment.rescheduled, appointment.cancelled, appointment.completed, appointment.marked_no_show, transfer.failed, note.created, receptionist.published, lead.created.
- Emitted: lead.created, lead.qualified, lead.won, lead.lost, lead.reopened, lead.assigned, task.overdue_detected, knowledge_gap.threshold_reached, notification.requested.
- Note: section 5.6 uses `interaction.processed` (not in the blueprint list); assumed valid.

### Effects vocabulary (closed, section 5.2)
create_task, complete_tasks, set_lead_stage, set_lead_fields, assign, set_interaction_state, schedule_job, cancel_jobs, request_notification, add_timeline_entry, record_gap_occurrence.

### Dedupe keys
- `task:{kind}:{subject_id}:{discriminator}`
- `reminder:{appointment_id}:{offset}:{starts}`
- `notify:{event_id}:{recipient}:{channel}`
- Section 5.6 W3 also uses `notify:lead.qualified:{lead_id}`. Treated as the same scheme with a fixed event id; to confirm.

### Synchronous functions for the AI tool layer (AI calls, WF provides)
- `decide_escalation(signals, now, rules, targets, hours) -> {action, target?, script_key?, reason}`
- `recognise_caller(workspace, identifiers, stated_name?) -> {level, contact_id?, allowed_actions[], context_for_ai}`
- `qualification_gaps(lead_draft) -> missing required keys`
- `callback_promise(now) -> {due_at, phrase_fr, phrase_en}`
- `booking_policy_for(type) -> {duration, buffers, lead_time, horizon, max_per_day, eligible_assignees, capacity}`
- `process_outcome(extraction)` (WF owns; AI returns the Extraction)

### Extraction contract (AI produces, WF consumes)
`service_key` (enum from template), `answers{question_key: value}`, `unanswered_questions[]`, `escalation_signals[]`, `existing_customer_intent`, `outcome`, `reason`. Plus is_test and is_spam flags.

### Components (UX and FE)
- Reason dialog (lost, won), score popover ("Pourquoi ce score ?"), due-date chip (due_soon and overdue states), Pourquoi ? timeline panel, "Non connecté" timeline badge, Transfert simulé system row, Client existant pill, Prendre button, Réattribuer dialog.
- Pages: web/src/pages/settings/WorkflowSettings.jsx (WF-032), web/src/components/knowledge/GapsPanel.jsx (WF-027, location per FE and ONB).

### Template content conventions
- Keys snake_case and stable. Strings are {fr, en}. Prices in cents. Durations in minutes.
- Stage keys are fixed; industries relabel only.
- FAQs are `suggested` until the owner confirms; excluded from the live prompt until then.

## (b) Requests to other workstreams

### BE (backend/DB)
1. Migration 14: replace UNIQUE(business, contact) with one open lead per (contact, service_key). Reopen returns 409 open_lead_exists.
2. Appointments: statuses requested, confirmed (keep repo value), completed, no_show, cancelled; columns type_key, cancel_reason, cancelled_by, reschedule_count, assignee_user_id, location.
3. Capacity: per-assignee overlap for per_assignee types; max_concurrent pooled count for pooled types (garage bays). Business-wide overlap check to be replaced. Declared dependency of WF-020 and WF-018. Demo seeds avoid conflicts until then.
4. Leads columns listed in section 6 (see entity list above). **value_cents is used by the stage endpoint and the won guard but is not in the section 6 column list.** BE to add it, or WF to use quote_cents.
5. Tasks: kind extended (confirm_request, record_outcome, prepare_quote, check_date), priority, dedupe_key unique, attempts.
6. New tables: workflow_settings, workflow_settings_state, knowledge_gaps, knowledge_gap_occurrences, call_attempts, timeline entries (not in the section 6 list; required).
7. Interactions: outcome, state, is_test, is_spam, is_simulated (is_test and is_spam are in the section 5.6 W1 flow but not in the column list).
8. Contacts: customer_since, owner_user_id, phone_masked, sms_ok.
9. Notes: mentions_json; member disable hook for hand-off (WF-029).
10. Notifications: notifications_sent table and notification.requested consumer (WF-030).
11. Jobs: run_after scheduling, cancel_jobs, periodic tick every 60 s (WF-022, WF-023).
12. Outbox: events written in the same transaction as the change (all WF handlers).
13. Workspace: template_key, template_version, is_demo (WF-009, WF-033).
14. Failed transfer records for simulated and real transfers (WF-024, WF-038).
15. A migration mapping for existing repo lead statuses: New to new; Qualified to new plus qualified; Contacted to contacted; Booked to visit_planned; Converted to won; Lost to lost with lost_reason other and note "migré" (section 13 D7).

### AI
1. Live tools: escalate(reason), recognise and qualification_gaps usage, report_unknown (W13), check_availability and book_visit (W5), callback_promise wording, decide_escalation.
2. The model never states a price for quote services and never confirms a date is free (venue, real estate).
3. Extraction schema as in section (a).
4. Phone-match prompt must not contain appointment details (WF-015).

### ONB
1. add_faq_to_draft(entry) on the receptionist draft API (WF-026).
2. receptionist.published event with FAQ keys (WF-026).
3. Industry step calls apply_template (WF-009). Editor sections use template shapes for questions, types and escalation.
4. Réappliquer le modèle owner action with origin fields (template or owner).
5. Disclosure sentence wording (greeting must contain virtual assistant).

### FE
1. Leads board stage dialogs (WF-012 consumers), Inbox actions Rappeler (call attempt) and Prendre, Home rows (needs-action gap, overdue tasks, À rappeler), Calendar status actions (WF-018).
2. Settings shell and API client for WF-032.
3. Gap panel (WF-027).

### UX
1. Reason dialog, score popover, due-date chip, Pourquoi ? panel, components named above.
2. Visual design for Non connecté and Transfert simulé rows.

### VOX
1. SMS and email delivery, sender status, delivery failure webhook (WF-037). Customer confirmation and reminder content.
2. Voice-provider transfer webhook and outcomes (WF-038). 25 s ring window.
3. Quote follow-up SMS (WF-036).

### INT
1. Outbound webhooks of WF events (lead.*, appointment.*, task.overdue_detected, knowledge_gap.threshold_reached).

### SEC
1. Rate limits on call-attempt and knowledge-gap endpoints, and on recognition.
2. Privacy of recognition (caller ID is not authentication).
3. Webhook signature verification for VOX events (WF-038).
4. Audit log for settings and template apply (WF-009, WF-010).

### QA
1. Frozen-clock utilities and E2E harness (WF-035 dependency).
2. Scenario tests for the twelve acceptance criteria.

## (c) Conflicts and contradictions

### Blueprint vs repo and blueprint (section 13 of the document)
- D1: appointment statuses. Keep repo `confirmed`, add `requested` and `completed`. Blueprint says booked.
- D2: add `safety` as sixth escalation reason with a pre-transfer script.
- D3: all six templates get full content in Milestone A.
- D4: round-robin kept at P2 (WF-017), optional.
- D5: extra task kinds confirm_request, record_outcome, prepare_quote, check_date.
- D6: qualified also needs a reachable contact and no disqualifier. Disqualified leads still created.
- D7: repo lead status mapping (see BE item 15).
- D8: existing-customer matching by phone yes, disclosure requires verification.

### Conflicts found inside this document or against the repo
1. **Package name collision.** Section 1 and 2 cite `api/lunex.py` as the current module. Section 5 and 6 place new code under `api/lunex/` (package, blueprint 17.1). A `lunex/` package and a `lunex.py` module can coexist in Python (package takes precedence), but this is confusing and breaks any `import api.lunex` that expects the module. BE must decide the layout before WF-001 starts. Not verified against the repo (not read, per instructions).
2. **Holiday closures task number.** Section 5.9 says French holidays are task WF-035 (B, P2). WF-035 in the summary table is the Milestone A scenario test suite. The table places holidays in WF-037. Tasks JSON follows the table (holidays in WF-037).
3. **Signal re-weighting task number.** Section 5.5 says signals can be re-weighted after the pilot (task WF-037). WF-037 is reminders and holidays. No task exists for re-weighting. Left as an open decision; not created.
4. **Phase ordering.** WF-033 (phase 2) depends on WF-009 (phase 4). WF-014 (phase 2) depends on WF-013, WF-016 (phase 2), and on AI and BE. WF-024 (phase 3) feeds WF-038 (phase 5). Phases follow the table as written.
5. **Missing columns.** value_cents (section 5.3, endpoint body), timeline entries, is_test, is_spam, is_simulated, workspace is_demo, phone_masked and sms_ok are used in the text but missing from the section 6 DB list.
6. **Quote SLA units.** Section 5.9 gives SLA per industry in business days (1 bd, 0.5 bd). Template example in 5.10 uses quote_within_minutes = 540 for all. Conversion from bd to minutes per template (for example garage 0.5 bd) is not stated.
7. **Error code for missing lost reason.** Acceptance criterion 2 says a lead cannot reach lost without a reason. Section 5.3 gives 409 invalid_transition for unlisted transitions but no code for a missing reason. Left as validation error; to confirm.
8. **Requested appointments and capacity.** Section 5.4 says requested does not hold capacity in A ([REC]). Section 5.6 W5 wants capacity checks at booking. Decision needed: whether requested slots can be double-booked until confirmed (current design: yes, re-checked at confirmation).
9. **Dedupe key styles.** Two notify key styles exist (`notify:{event_id}:{recipient}:{channel}` and `notify:lead.qualified:{lead_id}`). Treated as one scheme; to confirm.
10. **Staff visibility.** Section 5.6 W8 makes "staff sees only own and unassigned items" a P1 setting. Section 3 says all members see all items (blueprint). Kept as P1, not in tasks.

## (d) Open decisions for the user or lead

1. **Legal review before launch**: real estate (Hoguet, ALUR, décret 2015-1437, anti-discrimination), home services (2017 dépannage price-information arrêté, callout fee disclosure), gas and emergency numbers in scripts (marked to verify in section 5.11), motorway script for garages, warranty FAQ answer (garage).
2. **Emergency numbers and safety scripts**: owner or legal confirmation before B. Linked to WF-003 and WF-004.
3. **Customer messaging in A**: "Non connecté" entries unless local email is configured (VOX decides).
4. **Requested appointments and capacity** (conflict 8 above).
5. **Quiet hours**: 20:30 to 08:00 is a [REC] default. Confirm it is the right window for all six industries.
6. **Defaults**: greet_known_callers_by_name = false; customer_change_cutoff_hours = 12; callback promise end of business day; stale days per industry (section 5.9 table).
7. **Who may apply a template** (WF-009): proposed owner only.
8. **Signal re-weighting** after pilot: whether it is in scope (no task created; see conflict 3).
9. **Holidays**: whether French public holidays are added in A (manual closures today) or only in B (WF-037).
10. **Round-robin**: keep in A (WF-017 P2) or cut.
11. **Stage label names** for real estate and venues (stage keys fixed; labels from templates).
12. **Notification delivery in A**: in-app and email only if configured. Confirm email provider path with VOX.
13. **WF-034 size**: at the L ceiling for six seeds. Lead may split by business if a single coding agent cannot verify it in one pass.
14. **WF-027 and WF-032 file locations**: depend on FE and ONB decisions (web/src/pages/settings/ does not exist in the blueprint layout as described; FE to confirm).

## Risks and blockers recorded in the document (section 9)
- BE schema, outbox and jobs slipping: WF handlers cannot run. Pure rules can be built first (WF-001, WF-011, WF-013, WF-016, WF-021 and WF-023 pure parts, WF-024 pure part).
- Business-time bugs (DST, closures, midnight close): property-based tests and frozen-clock suite.
- Template facts wrong (prices, legal claims): FAQs suggested, price_type quote blocks prices, safety numbers flagged.
- Notification spam: dedupe, first-overdue-only, digest for non-urgent, quiet hours.
- Scope creep to a workflow builder: closed vocabularies; form only.
