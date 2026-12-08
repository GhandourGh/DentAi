# Notes INT

## (a) Shared interfaces proposed
- Envelope `{id: evt_ULID, type, version:int, workspace_id, occurred_at, data:{object, changed[], links}}` plus optional `seq`. Events internal = PII-free (BE rule); INT hydrates at delivery.
- INT-owned tables (created via BE migration framework, BE reviews): `webhook_endpoints(id, workspace_id, url, description, events_json, data_level, schema_version, status, secret_ct, secret_prev_ct, secret_prev_expires_at, consecutive_failures, disabled_reason, source, created_by, created_at)`, `webhook_deliveries(id, workspace_id, endpoint_id, event_id, event_type, status, attempts, next_attempt_at, last_http_status, last_error, replay_of, created_at, delivered_at; UNIQUE(endpoint_id,event_id,replay_of))`, `webhook_attempts(delivery_id, n, at, http_status, latency_ms, response_snippet, error)`, `api_keys(id, workspace_id, prefix, digest, scopes_json, expires_at, last_used_at, revoked_at, ip_allowlist)`, `integration_connections(id, workspace_id, provider, owner_membership_id, status, config_json, last_sync_at, last_error)`, `integration_credentials(connection_id, kind, ciphertext, key_id)` (AAD workspace|connection), `external_busy_blocks(id, workspace_id, connection_id, staff_id, starts_at, ends_at, etag, provider_event_id)`, `calendar_links(appointment_id, connection_id, provider_event_id, etag, state)`, `ics_feed_tokens`.
- Endpoints: `/api/v1/w/{ws}/integrations/webhooks[/{id}[/test|/rotate-secret|/deliveries]]`, `/deliveries/{id}/replay`, `/api/v1/w/{ws}/integrations/api-keys`, `/api/v1/w/{ws}/integrations/{provider}/connect|callback|disconnect`, `/api/v1/ext/*` (API-key auth), `/ics/{token}.ics`.
- Consumers registered in BE registry: `webhooks`, `calendar_export`, `slack`.
- Headers: Standard Webhooks plus `lunex-replay`, `lunex-attempt`.

## (b) Requests to other workstreams
- BE: (R1) hook `extra_busy(workspace, staff, window)` read inside the booking transaction; (R2) outbox events for `lead.qualified|won|lost` (or one `lead.stage_changed` with enough data), `call.completed`, `call.failed`, `human_handover.requested`, `callback.requested`, `task.overdue`, `contact.erased` with ids only; (R3) INT tables migrations slot after 0017; (R4) `updated_at` on leads/appointments for receiver dedupe; (R5) staff entity (`staff_id`) for per-staff calendars.
- WF/VOX: emit the events in R2 with the minimal fields in doc §5.4; WF owns `task.overdue` sweeper.
- SEC: expose `sign_standard_webhook(secrets, id, ts, body)`, SSRF-guarded client, field-encryption API with AAD, `/ext/*` RateLimit policy, delivery-log retention, alert on signature of key misuse.
- FE/UX: build INT-009/010/015/022 pages; ConnectionBadge, Drawer, Banner, CopyButton.
- PRD: decide integration order announcement and who may connect personal calendars.
- ONB: onboarding integrations step stays "later"; no INT dependency.

## (c) Conflicts
- SEC task IDs vs prose: table says SEC-022 field encryption, SEC-023 inbound verification, SEC-024 outbound signing; prose in §5.6/5.12 says SEC-023/025. I use the table.
- UX §6.10 hides Integrations until one works; INT-009 is that moment (A, webhooks). Landing "planned" band must update per connector.
- BE events PII-free vs useful webhooks: resolved by delivery-time hydration; BE should confirm hydrator may read entities directly.
- Appointment status naming (C2 in BE): payload uses BE's final enum.
- `draft-17-DATABASE-SCHEMA.md` absent; outbox shape assumed from 05 §5.5.
- UX lists first P1 set incl. HubSpot; I put HubSpot at P3.

## (d) Open decisions for the user
1. Confirm n8n is never a customer-facing dependency (licence); buy Embed licence only if a customer-programmable workflow editor is wanted.
2. Staff personal calendar connections: allowed for staff role or owner/admin only.
3. Google OAuth verification: start before pilot (needs privacy policy, domain, demo video).
4. Default data level `minimal`: confirm.
5. WhatsApp: channel decision belongs to VOX/PRD; INT postpones.
6. Facts to verify: Google watch channel lifetime/quotas, Zapier public-app requirements, n8n Embed price, WhatsApp France per-message rates, HubSpot listing review.
