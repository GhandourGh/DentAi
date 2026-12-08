# Notes AI (AI receptionist architect)

Main document: `plans/lunex/06-AI-RECEPTIONIST-PLAN.md`. Tasks: `_work/tasks-AI.json` (35).

## (a) Shared interfaces proposed or depended on

**Tool layer (AI owns).** Canonical tools: `check_availability`, `book_appointment`, `find_booking`, `reschedule_appointment`, `cancel_appointment`, `capture_lead`, `request_callback`, `transfer_to_human`, `lookup_knowledge`. Envelope `ToolResult {ok, code, data, speak, must_say, retryable, hint, side_effects, fallback_used, dry_run}`. Entry point `ToolRegistry.execute(name_or_alias, raw_args, ctx) -> ToolResult`; `ToolRegistry.export(provider, runtime_config)`; `compile_agent(runtime_config, channel, language) -> CompiledAgent`.

**Aliases** (wire names): `book_visit` -> `book_appointment`; `create_callback`, `take_message` -> `request_callback`; `transfer_call` -> `transfer_to_human`; `search_knowledge` -> `lookup_knowledge`. `lookup_contact` (VOX) is not a tool: caller recognition is computed before turn 1 and passed in context.

**ToolContext** fields: workspace_id, interaction_id, channel (chat|phone|web_voice|test), language, caller {phone_e164, email, phone_masked}, recognition (none|phone_match|email_match|verified), contact_id, runtime_version_id, turn_index, now_utc, timezone, dry_run, idempotency_key, budget_ms, state.

**Tables AI adds (via BE migrations):** `tool_invocations` (shared with VOX, replaces `voice_tool_invocations`), `offered_slots`, `extractions`; columns on `interactions`: `state_json`, `captured_json`, `needs_human`, `receptionist_version_id`, `config_hash`, `prompt_version`; FTS5 `knowledge_fts`.

**Endpoints AI owns:** `POST /api/v1/public/chat/{link}/conversations`, `POST /api/v1/public/chat/{link}/conversations/{id}/messages` (NDJSON), `POST /api/v1/w/{ws}/receptionist/test-sessions/{sid}/messages` (NDJSON, dry-run), `GET /api/v1/w/{ws}/interactions/{id}/ai-trace`, `POST /api/v1/w/{ws}/interactions/{id}/extract`, `POST /api/v1/w/{ws}/receptionist/evals/run`. NDJSON events: `text`, `tool_start`, `tool_result`, `state`, `rule`, `escalation`, `done`, `error` (old clients ignore unknown types).

**Events AI emits:** `interaction.extracted`, `interaction.escalated`, `knowledge_gap.recorded`, `receptionist.guard_triggered` (metrics only). Domain events (`appointment.booked`, `lead.created`, `task.created`...) come from BE/WF code the tools call.

**Job:** `extract_interaction` (VOX calls it `extract_call`; same job). Schema `ex-1` (plan 06 section 8).

**Eval:** scenario YAML + scripted caller + scorers + thresholds in `receptionist/evals/`; Gate A (local 7B) and Gate B (production) numbers in plan 06 section 11.

## (b) Requests to other workstreams

**BE**
- Engine functions with atomic semantics and idempotency keys: `list_slots(workspace, appointment_type, date_from, date_to, part_of_day, after_time, exclude_appointment_id) -> slots`, `book(...)`, `reschedule(...)` (single transaction releasing the old slot), `cancel(...)`, returning typed conflict codes (`slot_taken`, `outside_rules`, `too_late`). Actor `receptionist` plus `interaction_id` on every write.
- `interactions` columns above, `transcript_segments.event_json`, job runner supporting retries/backoff, outbox, audit with `actor_type=receptionist`.
- A single `tool_invocations` table agreed with VOX (see conflicts).
- Public chat link resolution and 24 h conversation expiry (audit S21).

**WF**
- Confirm signatures: `recognise_caller(workspace, identifiers, stated_name?) -> {level, contact_id?, allowed_actions, context_for_ai}`; `decide_escalation(signals, now, rules, targets, hours) -> {action, target?, script_key?, reason}`; `lead_processor.upsert_from_interaction(interaction, answers, origin in {live, extraction, staff})` with provenance merge `staff > ai_live > ai_extraction` and `needs_review`; `callback_promise(rules, now) -> text/window`; question definitions with ordering, service filter, types.
- Safety scripts and urgent/safety keyword lists per industry (content), FR/EN.
- W13 gap table consumes `knowledge_gap.recorded`.
- Qualification stays deterministic (extraction never returns `qualified`).

**ONB**
- RuntimeConfig rt-2: add `tools.manage_booking` (find/reschedule/cancel), `tools.capture_lead` (always on), `rules.callback_promise`, `rules.safety_scripts`, per-type `customer_change_cutoff_hours`, `opening.begin_message` already implied by rt-1. Until then manage-booking tools are enabled iff `book_appointment` is.
- Test-session creation stays ONB; AI serves the message stream and passes `dry_run=true`.
- Knowledge chunks table published per version so AI can build FTS5; `receptionist.published` event triggers index rebuild.
- Keep inline budget 6 000 characters of structured facts.

**VOX**
- Use `ToolRegistry.execute/export` and `compile_agent`; adopt canonical names or keep aliases; drop `voice_tool_invocations` in favour of the shared table; fallback texts come from `messages.py`.
- Scripted caller driver (VOX-010) should reuse the AI eval caller interface (AI-028) so one scenario set runs on local and Retell.

**FE / UX**
- Render new NDJSON event types; confirmation card built from tool data, not model text; degraded-mode banner; "Simulé" label on transfers; Inbox shows summary headline, facts line and flag chips (`false_confirmation`, `urgent_missed`...).

**SEC**
- Secrets for LLM keys and slot HMAC key; DPA/EU residency review for the hosted model; log masking helper; retention for transcripts, extractions and test interactions (7 days).

**QA**
- CI wiring and reporting for `python -m receptionist.evals`; nightly production-model run; E2E for the widget; voice E2E.

**AUD**
- AUD-004 and AUD-019 are prerequisites (settings module, package move). Chat/lead-draft code should land in `receptionist/` before AI-017.

## (c) Conflicts and contradictions found

- **C1 Tool names differ across plans.** VOX: `book_visit`, `create_callback`, `transfer_call`, `lookup_contact`. ONB rt-1: `take_message`, `search_knowledge`, `transfer_call`. Brief/AI: `book_appointment`, `request_callback`, `transfer_to_human`, `lookup_knowledge`. Proposal: canonical = AI names, aliases keep the others working; lead to decide whether to rename in VOX/ONB docs.
- **C2 Two idempotency tables.** VOX `voice_tool_invocations` vs AI `tool_invocations`. Proposal: one table, owned by AI task AI-004, used by the VOX gateway.
- **C3 Job name.** `extract_call` (VOX, blueprint) vs `extract_interaction` (chat also). Proposal: `extract_interaction`, alias `extract_call`.
- **C4 Extraction and qualification.** Blueprint 17.5 puts `qualified` in extraction output; WF 5.5 makes it deterministic. AI follows WF (disagreement D1).
- **C5 Live lead creation vs post-call only.** Blueprint says post-call; AI adds live `capture_lead` (D2). WF's "one open lead per contact and service" must hold for both origins.
- **C6 rt-1 `tools` block has no manage-booking tools** (find/reschedule/cancel) although WF W9 expects them.
- **C7 Prompt size** 2 500 tokens vs 12 000 characters inline: resolved by ONB's 6 000 character inline limit; AI adopts it.
- **C8 Local model.** Blueprint and repo default `qwen2.5:3b`; the plan requires `qwen2.5:7b` for tool use (installed locally). Needs a memory check on 16 GB with the app running.
- **C9 Voice guardrail coverage.** Guards that read model text cannot run inside Retell-hosted LLM turns (D3). VOX/QA should expect audit-based detection on voice.
- **C10 Blueprint 02 14.4 "test calls never create real records"** is implemented as dry-run with real calendar reads; booking confirmation in tests says "(test)" so owners are not misled.
- **C11 `/readyz` requires Ollama** today (audit); with a hosted model in B and degraded mode, readiness should report model state without failing the whole app (AI-023).

## (d) Open decisions needing the user

1. **Hosted production chat/extraction model and provider** (EU region, DPA). Decide after AI-026/AI-027 evidence; shortlist includes a European option for residency.
2. **May the receptionist reschedule or cancel for a caller identified by phone match plus stated name** (W9 default: yes), or only via manage link? Name-only verification is weak against someone who knows a customer's name. Recommendation: allow reschedule, require manage link or a second factor (email on file confirmation) for cancel in production.
3. **Live lead capture** (D2): accept creating leads during the conversation, or strictly post-call?
4. **Chat widget booking by default or request-only.** The repo has `public_booking`; the AI books directly only when the workspace enables direct booking, otherwise `requested` status. Confirm the default per industry.
5. **Local demo model**: accept `qwen2.5:7b` as the minimum, with visible "modèle local" labelling and longer latencies.
6. **Landing demo**: keep the 24-turn unauthenticated demo on fictional businesses with tools in dry-run, or restrict it to information only?
7. **Existing-customer greeting by name** stays off by default (WF); confirm.
