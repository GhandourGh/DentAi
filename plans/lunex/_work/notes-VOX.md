# VOX notes (extracted from 07-VOICE-COMMUNICATION-PLAN.md)

Scope of this extraction: the 38 tasks in section 8 summary table. The plan says "Full detail in _work/tasks-VOX.json", but it contains no per-task detail beyond that table and sections 5 to 10. Fields are therefore filled from the table plus the matching sections. Where the plan is silent, the field is "" or []. `complexity` is "" for every task because the plan gives only milestone totals: A about 11 to 14 developer-days (VOX-002 to 017), B about 22 to 28 developer-days (VOX-018 to 038), plus a one-week decision gate (VOX-001).

## (a) Shared interfaces

### Provider contract (`api/voice/provider.py`, VOX-003)
- `VoiceProvider` Protocol, key in {retell, vapi, local}. Inbound: `verify(raw_body, headers)`, `parse_event`, `parse_tool_call(raw_body, tool_name)`, `render_tool_result`, `parse_inbound`, `render_inbound`. Outbound: `sync_agent(workspace_id, slot draft|live, compiled)`, `create_web_call(agent, metadata)`, `import_number(e164, sip, agent)`, `get_call`, `list_calls(since)`, `recording_stream`, `delete_call_data`.
- `CallEvent`: provider, provider_call_id, type (call.started, call.ended, call.analyzed, transfer.started, transfer.bridged, transfer.failed), direction, channel (phone|web), from_e164 (nullable), to_e164, forwarded_from_e164, agent_ref, started_at, ended_at, duration_s, end_reason, transcript: list[Segment], recording_ref, provider_cost_micros, latency {e2e_p50_ms, e2e_p95_ms, llm_p50_ms, tts_p50_ms}, metadata.
- `Segment`: speaker (caller|receptionist|staff|system), text, start_ms, end_ms, event (optional).
- `ToolInvocation`: provider, provider_call_id, tool, args (validated by tool schema), idempotency_key, call_context {agent_ref, to_e164, from_e164, is_web}.
- `ToolResult`: ok, speak, data, side_effects, fallback_used.
- `InboundDecision`: accept, dynamic_variables, fallback (forward_to_business_line | voicemail), agent_override.

### Routes (all under /api/v1)
- GET /capabilities/comms (VOX-002)
- POST /voice/retell/inbound (VOX-020); POST /voice/retell/events (VOX-006); POST /voice/retell/tools/{name} (VOX-005)
- POST /voice/local/events and /voice/local/tools/{name} (VOX-005, VOX-006); disabled unless LUNEX_VOICE_MODE=local
- POST /voice/vapi/{server,tools} (VOX-037; path shown as written in the plan)
- POST /telephony/twilio/status (VOX-023)
- POST /sms/twilio/status and /sms/twilio/inbound (VOX-027)
- POST /email/{provider}/events (VOX-029)
- GET /w/{ws}/interactions/{id}/recording (VOX-026)
- Forwarding data API (VOX-016) and forwarding verification (VOX-024): no path in the plan.

### Tables (owned by VOX, created via BE migrations)
voice_agents, phone_numbers, provider_webhook_receipts (unique provider, provider_call_id, event_type), voice_tool_invocations (unique provider, provider_call_id, idempotency_key), kyc_submissions, sms_senders, sms_optouts (workspace + E.164 digest), email_suppressions, forwarding_checks.

### Columns and tables VOX reads or writes (owned by BE or others)
- interactions: unique (provider, provider_call_id); is_test; channel phone; outcome including transfer_failed; receptionist_version_id; metrics_json; recording_ref; recording_expires.
- contacts: sms_ok; recording_objection.
- transcript_segments, tasks (callback, urgent), notifications_sent (provider values 'mock', 'mailpit', Twilio/Scaleway), audit_log, usage_events, rate_limit_hits (existing).

### Events and identifiers
- Outbox events: phone.forwarding_verified (audited), voice.unresolved_call (logged), receipts keyed by (provider, provider_call_id, event_type).
- Phone number states: kyc_required, pending_kyc, kyc_rejected, provisioning, active, forwarding_verified, suspended, released.
- Mock SMS address: sms+33612345678@sms.lunex.local, subject "[SMS simulé]".

### Env variable names (VOX-002, section 6.5)
LUNEX_VOICE_MODE, LUNEX_LOCAL_VOICE_SECRET, RETELL_API_KEY, RETELL_WEBHOOK_KEY, RETELL_LLM_MODEL, TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_SIP_TRUNK_SID, LUNEX_SMS_PROVIDER, LUNEX_EMAIL_PROVIDER, SCALEWAY_TEM_*, LUNEX_MAILPIT_SMTP=localhost:1025, LUNEX_PUBLIC_WEBHOOK_BASE.

### Timeouts and idempotency (section 5.5)
- Tool handler 2500 ms. Retell tool timeout 4000 ms. Retell events ack under 1 s. Inbound under 300 ms target (1 s budget).
- Tool calls: idempotency key is the provider tool-call id, else sha256(call_id, tool, canonical args).

### Fixed strings
- "Appel simulé — aucun appel téléphonique"; "Mode local"; "Non connecté"; "Simulé"; "Expéditeur SMS en attente"; "Le collaborateur répond ?"; "Appelez votre numéro professionnel depuis un autre téléphone et ne décrochez pas."
- Speakable fallbacks (AI owns content, VOX enforces): check_availability, book_visit, transfer_call (section 5.5).

## (b) Requests to other workstreams

- **BE:** migrations framework; app skeleton; interactions (with the columns above); transcript_segments; contacts (sms_ok, recording_objection); tasks; events outbox; jobs runner; notifications_sent; audit_log; usage_events; rate_limit_hits (existing); API package split (section 6.1: api/voice, api/telephony, api/messaging).
- **AI:** tool layer and tool implementations (VOX-005); compiled prompt (VOX-019); conversation runtime on Ollama (VOX-007); extract_call job (VOX-006); speakable fallback texts (VOX-005).
- **ONB / FE:** publish event for Retell live sync (VOX-019); phone onboarding UI with KYC upload, carrier picker and verify button (VOX-022, VOX-024); mount VoiceTestCall on Receptionist → Test (VOX-008); mount forwarding instructions on Settings → Téléphone and onboarding step 6 (VOX-016); Home warning for three transfer failures to one target (VOX-025).
- **UX:** primitives for VoiceTestCall (VOX-008).
- **WF:** transfer rules (VOX-015, VOX-025); notification rules (VOX-031); reminder schedule.
- **SEC:** secrets handling and webhook signing conventions; rate limits; DPA and sub-processor list (Retell US processing, Twilio, Scaleway); retention (VOX-026); erasure (VOX-033); alerting (VOX-031); ops console screens and kill-switch UI (VOX-034).
- **AUD / SEC:** the docker-compose.dev.yml Mailpit service (section 6.6). VOX needs it to run VOX-011 locally, but the plan assigns the decision to AUD/SEC.
- **QA:** eval harness and E2E infrastructure. VOX-010 provides the scripted caller driver.
- **PRD / BE:** billing consumption of usage_events (VOX-032). Blueprint overage price flagged to PRD (section 13 item 7).
- **Lead to resolve:** section 6 item 4 (/readyz voice and messaging readiness, and Ollama required only in local mode) has no explicit task in the table. VOX-002 is used as the nearest fit.

## (c) Conflicts and contradictions

1. **VOX-009 priority:** section 5.4 says "Optional P2"; the summary table says P3. Table value (P3) used.
2. **Section 13 disagreements with the blueprint** (kept as written in the plan): automated PSTN checks vs Twilio's prohibition on automated outbound (VOX-024, VOX-035 use owner-initiated or web calls instead); endpoint paths `/voice/webhooks` becomes `/api/v1/voice/{provider}/...`; Retell custom LLM vs platform-hosted LLM (VOX-019 assumes platform-hosted for P0); SMS STOP footer requirement (VOX-012, VOX-014); EU residency (Retell processes outside the EU, VOX-026/033 rely on SCCs); forwarding codes inconsistent between blueprint 03 §13 and 04 §17.4 (VOX-016 data file resolves it); overage price 0,40 €/call vs modelled ~€0.35 cost (VOX-032).
3. **Repository vs plan:** `api/lunex_mail.py` refuses plain SMTP and STARTTLS, so the planned Mailpit sink on plain SMTP 1025 cannot be used as-is (section 4 of the plan). VOX-011 adds a loopback-only plain variant. This changes the transport guard, so tests/test_lunex_mail.py must keep passing.
4. **Summary table vs detail:** section 8 says full detail is in tasks-VOX.json, which the plan does not contain. Per-task objectives, details and definitions of done are derived from the table and sections 5 to 10 and are thinner than a full task list would be.
5. **VOX-001 sequencing:** the table gives phase 0 with no dependencies, but section 12 says the gate runs once AI's compiled prompt and tools exist. Table value kept.
6. **VOX-020 title:** "paused fallback" is not defined anywhere in the plan. Interpreted as the inbound fallback decision (forward_to_business_line or voicemail). Needs confirmation.
7. **VOX-038 dependencies:** the plan writes "VOX-023..029"; expanded to individual IDs (including VOX-026 recording policy).
8. **Latency acks:** section 5.5 gives ack target p95 under 200 ms; section 5.6 gives a response budget of under 1 s for events. Both are recorded in VOX-006 details; the stricter one is the target.
9. **Blueprint 03 §13 and 04 §17.4** mobile vs fixed forwarding codes: see item 2.

## (d) Open decisions for the user

1. Decision-gate winner among Retell, Vapi and ElevenLabs Agents (VOX-001).
2. Legal: whether Lunex as number holder is a provider of electronic communications services with ARCEP obligations (section 5.7); recording consent mechanics and transcript lawful basis (5.15); SMS STOP requirement for confirmation-only traffic (5.13); SCCs for Retell US processing (5.16).
3. Whether customers accept US processing under SCCs, or require EU-only processing (section 5.16).
4. Recording default (off in the plan) and whether to offer it at all (VOX-026).
5. Whether to include the "Lunex calls you" preview call (held pending Twilio or counsel).
6. Whether Retell exposes the SIP Diversion header for forwarding verification (VOX-024, [VERIFY]).
7. Whether mid-call recording stop is supported, or recordings are discarded at ingestion instead (VOX-026, [VERIFY]).
8. Overage price 0,40 €/call vs modelled cost (PRD).
9. Cold transfer as a P1 rule option, or warm only (5.12).
10. Local speech server: build it (VOX-009, P3 in table, P2 in 5.4) or skip.
11. Unverified vendor facts: Telnyx France KYC and prices; Retell French voice ids; Retell-provided numbers in France; Retell inbound timeout; Retell transfer billing while bridged; Retell delete-call API.
12. Vendor accounts: Lunex legal entity, Twilio and Retell accounts, pilot K-bis (blockers for milestone B, section 9). The user signs up, not agents.
