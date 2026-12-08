# 07 — Voice and Communication Plan (VOX)

Agent 6 · Voice and Communication Architect · 8 December 2026 · Planning only, no application code changed.

Evidence labels: **[DOC]** vendor or regulator docs (read this session unless marked "prior note"), **[3P]** third party, **[REPO]** seen in this repository, **[REC]** my recommendation, **[VERIFY]** must be confirmed with the vendor, the carrier or a lawyer before launch.

Prior research reused: `research_notes/DentAI product plan France/telephony_france.md` (Dec 2026) and `research_notes/DentAI product plan Europe UK/telephony_voice.md`. I re-checked Retell and Vapi pricing, Retell webhook and custom-function behaviour, Retell EU residency, Vapi EU region, Twilio France regulatory rules, French SMS sender rules and EU email providers on 8 December 2026. A web-search quota cut-off stopped me before checking Telnyx France KYC and Retell's French voice list. Both are marked [VERIFY].

---

## 1. Current implementation assessment

| Area | State | Evidence |
|---|---|---|
| Telephony, phone numbers, forwarding | **None.** No provider SDK, no number tables, no webhook routes | [REPO] `grep retell\|vapi\|twilio` finds nothing in `api/`, `dentai/`, `web/src` (except browser speech in `LunexChat.jsx`); `PRODUCT_STATUS.md:27` says "No provider is connected" |
| Voice | **None for calls.** The public chat demo has *Dictate a message* (browser on-device `SpeechRecognition` with `processLocally`) and *Read reply aloud* (`speechSynthesis`). It is text chat with speech input and output, not a call | [REPO] `web/src/components/LunexChat.jsx:31-117`, `DEMO_GUIDE.md:17` |
| SMS | **None** | [REPO] |
| Email | **Password recovery only.** `ResetMailer` sends over `SMTP_SSL` (implicit TLS, port 465) and refuses to configure itself unless `LUNEX_ORIGIN` is an exact HTTPS origin. Delivery is a FastAPI `BackgroundTask` with no retry and no delivery record. It refuses STARTTLS and plain SMTP, so a local Mailpit sink (plain SMTP on 1025) cannot be used as-is | [REPO] `api/lunex_mail.py`, `api/lunex.py:383-436` |
| Transcripts | Chat transcripts in `conversations` + `messages` (role `user`/`assistant`, text only, no timing). Retention via `transcript_retention` (7–365 days) and the `purge_expired_public_transcripts` job | [REPO] `api/lunex.py:57-64,127-131,1163-1220` |
| Recording | None | [REPO] |
| LLM provider seam | `OllamaProvider` with `extract(transcript, schema)` (structured output, temperature 0) and `stream(messages)`. A good pattern for the post-call extraction | [REPO] `api/lunex.py:1253-1293` |
| Rate limits, signed links, booking transaction | Present and reusable: `rate_limit_hits`, `booking_management` digests, atomic overlap check | [REPO] |
| Readiness | `/readyz` checks build, database and Ollama (`model_ready`) | [REPO] `api/lunex_server.py:33-127` |

**Summary.** VOX starts from zero for voice, telephony and SMS. It reuses the email transport, the chat transcript storage idea, the browser speech code and the extraction provider seam.

## 2. Relevant repository files

| File | Why it matters to VOX |
|---|---|
| `api/lunex_mail.py` | Existing SMTP transport. It becomes one `EmailProvider` implementation (`smtp_tls`). A `smtp_plain_local` variant is added for Mailpit, allowed only on loopback |
| `api/lunex.py` | Router, schema versioning (`SCHEMA_VERSION = 10`), `OllamaProvider`, chat endpoints, retention, rate limit. The blueprint splits it into packages; VOX adds `api/voice/`, `api/telephony/` and `api/messaging/` |
| `api/lunex_server.py` | `/readyz` must report voice and messaging provider readiness and stop requiring Ollama in production mode |
| `web/src/components/LunexChat.jsx` | Browser speech code to reuse for the local voice test |
| `web/src/components/LunexReceptionist.jsx` | Has a "Request a callback" path. The test-call widget is mounted near here by ONB/FE |
| `.env.example` | Gains the VOX variables (names only) |
| `tests/test_lunex_mail.py` | Pattern for testing transport config refusal rules |
| `research_notes/.../telephony_france.md`, `telephony_voice.md` | Prior research: FR numbers, forwarding codes, MAN, SMS sender rules, platform costs |

## 3. Existing functionality to preserve

1. **Password-reset mail rules**: TLS-only in production, exact HTTPS origin, no logging of recipients, payloads or secrets (`api/lunex.py:386-391`). The new `EmailProvider` interface must keep these guarantees, and `tests/test_lunex_mail.py` must keep passing.
2. **Browser on-device speech** in the public chat demo. The local voice test reuses it and does not replace it.
3. **Transcript retention** (7–365 days) and its purge job. Voice transcripts plug into the generalised `retention_policies` (blueprint 17.11).
4. **Signed manage-booking links.** SMS and email confirmations carry them. The key stays in the URL fragment as today.
5. **Atomic booking overlap transaction.** `book_visit` from a call must go through the same transaction.
6. **"No fake buttons" honesty.** `DEMO_GUIDE.md` already says "The demo is text chat, not a phone line." Local voice mode keeps this explicit: the label is "Appel simulé — aucun appel téléphonique".

## 4. Missing functionality

- A provider-neutral voice interface, with normalised call events and tool invocations.
- Provider webhook endpoints (inbound, events, tools) with signature checks, idempotency, timeouts and a speakable fallback.
- Local simulated calls (text and browser voice) driving the **same** tool gateway and ingestion pipeline.
- Retell adapter: agent sync, web test calls, inbound per-call variables, transfers, recordings, reconciliation.
- French number provisioning with KYC (Twilio regulatory bundle), SIP trunk to the voice platform, per-number fallback.
- Forwarding instructions per carrier and forwarding verification.
- SMS: provider interface, mock sink, Twilio alphanumeric sender, sender registration workflow, opt-out list, delivery status.
- Email: provider interface beyond password reset, Mailpit for local, an EU transactional provider for production, bounce suppression.
- Caller-facing templates (FR and EN) with SMS segment control.
- Recording policy: opt-in, disclosure, objection, retention, proxied playback, deletion at the provider.
- Usage and cost per call, latency instrumentation, synthetic canary, kill switch.

## 5. Proposed architecture

### 5.1 Principles

1. **Buy the voice layer, own the business logic** (blueprint decision 3). The voice platform does audio, turn-taking, STT, TTS and the live LLM. Lunex owns the compiled prompt, every tool, every rule, all persistence, extraction, notifications and the record.
2. **Same business logic in both modes.** Tools, rules, extraction, ingestion, templates and notifications are one code path. Only the *transport* differs: a provider adapter in production, a local adapter in development.
3. **Tenant identity never comes from the model.** The workspace is resolved from provider-controlled fields (`agent_id`, `to_number`, `call_id`) on signed requests, never from tool arguments.
4. **Every provider request is signed, idempotent and time-boxed.** The tool budget is 2.5 s with a speakable fallback, and webhooks acknowledge in under 1 s.
5. **Nothing un-connected looks connected.** `GET /api/v1/capabilities/comms` tells the UI what is live, mocked or not connected.

### 5.2 Component view

```mermaid
flowchart LR
  subgraph Callers
    PSTN((Caller phone))
    BR((Browser test))
  end
  subgraph Prod["Production (milestone B)"]
    CAR[Business line<br/>Orange/SFR/Bouygues/Free] -->|conditional forward| TW[Twilio FR number<br/>+ Elastic SIP trunk]
    TW -->|SIP| RT[Retell<br/>STT · LLM · TTS · turn-taking]
    RSDK[retell-client-js-sdk] --> RT
  end
  subgraph Local["Local dev (milestone A)"]
    LUI[VoiceTestCall widget<br/>text or browser speech] --> LP[LocalVoiceProvider<br/>runtime on Ollama]
  end
  PSTN --> CAR
  BR --> RSDK
  BR --> LUI
  subgraph Lunex["Lunex API (one FastAPI app)"]
    VA[Voice adapters<br/>retell · vapi · local] --> GW[Tool gateway<br/>auth · idempotency · 2.5 s]
    VA --> ING[Call event ingestion]
    GW --> TOOLS[AI tool layer<br/>lookup_contact · check_availability<br/>book_visit · create_callback · transfer_call]
    TOOLS --> DOM[(Domain: contacts, interactions,<br/>leads, appointments, tasks)]
    ING --> DOM
    ING --> Q[[jobs: extract_call]]
    DOM --> OUT[[events + notifications outbox]]
    OUT --> MSG[Messaging adapters<br/>sms: mock · twilio<br/>email: mailpit · smtp · scaleway]
  end
  RT -->|inbound · events · tools<br/>X-Retell-Signature| VA
  LP -->|same normalised contract<br/>local HMAC| VA
  MSG --> SMS((SMS)) & EM((Email))
  MSG -.local.-> MP[Mailpit sink]
```

### 5.3 Provider abstraction (Lunex owns the contract)

`api/voice/provider.py`. Only adapters import vendor SDKs.

```python
class VoiceProvider(Protocol):
    key: str                                    # "retell" | "vapi" | "local"
    # --- inbound HTTP from the provider ---
    def verify(self, raw_body: bytes, headers: Mapping[str, str]) -> None   # raises SignatureError
    def parse_event(self, raw_body: bytes) -> CallEvent                     # normalised
    def parse_tool_call(self, raw_body: bytes, tool_name: str) -> ToolInvocation
    def render_tool_result(self, result: ToolResult) -> Response            # provider wire format
    def parse_inbound(self, raw_body: bytes) -> InboundCall | None
    def render_inbound(self, decision: InboundDecision) -> Response
    # --- outbound API calls from Lunex ---
    def sync_agent(self, workspace_id, slot: Literal["draft","live"], compiled: CompiledAgent) -> AgentRef
    def create_web_call(self, agent: AgentRef, metadata: dict) -> WebCallSession   # access token
    def import_number(self, e164: str, sip: SipConfig, agent: AgentRef) -> NumberRef
    def get_call(self, provider_call_id: str) -> CallEvent
    def list_calls(self, since: datetime) -> Iterable[CallEvent]
    def recording_stream(self, provider_call_id: str) -> Iterator[bytes]
    def delete_call_data(self, provider_call_id: str) -> None
```

Normalised models (pydantic):

| Model | Key fields |
|---|---|
| `CallEvent` | `provider`, `provider_call_id`, `type` (`call.started`, `call.ended`, `call.analyzed`, `transfer.started`, `transfer.bridged`, `transfer.failed`), `direction`, `channel` (`phone`/`web`), `from_e164` (nullable when masked), `to_e164`, `forwarded_from_e164`, `agent_ref`, `started_at`, `ended_at`, `duration_s`, `end_reason`, `transcript: list[Segment]`, `recording_ref`, `provider_cost_micros`, `latency: {e2e_p50_ms, e2e_p95_ms, llm_p50_ms, tts_p50_ms}`, `metadata` |
| `Segment` | `speaker` (`caller`, `receptionist`, `staff`, `system`), `text`, `start_ms`, `end_ms`, `event` (tool call or rule hit, optional) |
| `ToolInvocation` | `provider`, `provider_call_id`, `tool`, `args` (validated by the tool's pydantic schema), `idempotency_key` (provider tool-call id if given, otherwise `sha256(call_id, tool, canonical_json(args))`), `call_context` (`agent_ref`, `to_e164`, `from_e164`, `is_web`) |
| `ToolResult` | `ok`, `speak` (short French/English text for the agent), `data` (JSON for the model), `side_effects` (ids created), `fallback_used` |
| `InboundDecision` | `accept`, `dynamic_variables`, `fallback` (`forward_to_business_line`, `voicemail`), `agent_override` |

The AI workstream owns the tool **implementations** and the conversation runtime. VOX owns the gateway that authenticates, resolves the tenant, enforces time and idempotency, and maps the provider wire format.

### 5.4 Execution modes

| Concern | Mode A — Local (`LUNEX_VOICE_MODE=local`) | Mode B — Production (`LUNEX_VOICE_MODE=retell`) |
|---|---|---|
| Who runs the conversation | Lunex conversation runtime (AI-owned) on Ollama, turn by turn | Retell-hosted LLM with Lunex's compiled prompt and tool definitions |
| Audio | None (text), or browser on-device STT/TTS (existing `LunexChat.jsx` code). Optional P2: local `whisper.cpp` server + Piper TTS | Retell (STT, TTS, VAD, barge-in) |
| Telephony | None. Phone page shows "Non connecté (mode local)" | Twilio FR number → Elastic SIP trunk → Retell (imported number) |
| Tools | `LocalVoiceProvider` calls the **same** `/api/v1/voice/local/tools/{name}` gateway, HMAC-signed with `LUNEX_LOCAL_VOICE_SECRET` | Retell custom functions → `/api/v1/voice/retell/tools/{name}` |
| Events | The local provider emits the same `CallEvent`s to `/api/v1/voice/local/events` | Retell webhooks → `/api/v1/voice/retell/events` |
| Transfers | Simulated: the tester picks "Répond" or "Ne répond pas"; the same rule engine and failure path run | Retell warm transfer with whisper |
| SMS | `MockSmsProvider`: rendered SMS delivered to Mailpit as an email (`To: sms+33612345678@sms.lunex.local`, subject `[SMS simulé]`), plus a `notifications_sent` row with `provider='mock'` | Twilio alphanumeric sender |
| Email | Mailpit (`smtp_plain_local`, loopback only) | EU transactional provider (Scaleway TEM recommended, Brevo alternative) |
| Labels | Every surface says "Simulé" or "Mode local" | Real |
| Cost | €0 | See §5.11 |

**Why the production live LLM is not Ollama:** blueprint decision 3 and 17.4 rule out phone calls on a local 3B model. **Why not Retell's Custom-LLM WebSocket in P0:** it would make Lunex host a low-latency streaming WebSocket inside a single uvicorn process, across the Atlantic from Retell's media servers. That adds a network hop to every turn. A Retell-hosted LLM with Lunex tools keeps turns on Retell's side and still keeps business logic in Lunex. The Custom-LLM path stays as an adapter option (`retell_custom_llm`) if the decision gate shows the hosted model ignores rules. [REC]

**Consequence to manage:** the local model (Ollama) and the production model differ, so prompt behaviour can differ even though tools and rules are identical. QA's evals run the same scenario set against both (VOX-010 provides the scripted caller driver).

### 5.5 Call flow, tool calls and idempotency (production)

```mermaid
sequenceDiagram
  autonumber
  participant C as Caller
  participant B as Business line
  participant T as Twilio FR number
  participant R as Retell
  participant L as Lunex API
  participant W as Worker
  C->>B: calls 04 72 …
  B-->>T: no answer 15–20 s → conditional forward
  T->>R: SIP INVITE (elastic trunk, imported number)
  R->>L: POST /voice/retell/inbound (signed)
  L-->>R: dynamic vars (local time, open/closed, known caller name) ≤ 1 s, else agent defaults
  R->>C: disclosure + greeting (live agent of the workspace)
  R->>L: call_started event → ack 200 < 1 s (receipt row), process in worker
  loop each tool call
    R->>L: POST /voice/retell/tools/check_availability {call, args}
    L->>L: verify signature · resolve workspace from call.agent_id/to_number · idempotency lookup
    L-->>R: result ≤ 2.5 s, or speakable fallback + callback task
  end
  R->>L: call_ended (transcript, recording ref) · call_analyzed
  L->>W: enqueue extract_call(interaction)
  W->>W: contact, lead, tasks, state · notifications outbox
  W-->>C: SMS confirmation (alphanumeric sender) with manage link
```

**Tenant resolution order** (tool gateway and ingestion): `voice_agents.provider_agent_id` → `phone_numbers.e164 = to_number` → existing `interactions(provider, provider_call_id)`. If none matches, return 404 and log `voice.unresolved_call`. Tool calls can arrive **before** the `call_started` webhook is processed, because Retell webhooks are non-blocking [DOC]. The gateway therefore get-or-creates the interaction from the tool payload's `call` object.

**Idempotency**

| Request | Key | Store | Behaviour on repeat |
|---|---|---|---|
| Event webhook | `(provider, provider_call_id, event_type)` | `provider_webhook_receipts` unique | 200, no reprocessing. Retell retries up to 3 times on non-2xx within 10 s [DOC] |
| Tool call | provider tool-call id, otherwise `sha256(call_id, tool, canonical args)` | `voice_tool_invocations` unique `(provider, provider_call_id, idempotency_key)` | Return the stored `ToolResult`. Retell custom functions default to `max_retry=0` [DOC]; Lunex sets 0 and relies on this table anyway |
| `book_visit` (business-level) | slot offered in this call + `interaction_id` | appointment row with `interaction_id` | A second booking attempt in the same call for the same slot returns the existing confirmation |
| Interaction | `(provider, provider_call_id)` | `interactions` unique (blueprint 17.3) | Upsert |

**Timeouts**

| Hop | Setting | Value |
|---|---|---|
| Retell → Lunex tool | Retell custom function `timeout_ms` (1–600 s, default 120 s [DOC]) | **4 000 ms** [REC]: above Lunex's own budget so the fallback text always arrives first |
| Lunex tool handler | `asyncio.wait_for` | **2 500 ms** (blueprint). On timeout or error: return the speakable fallback and create a `callback` task in a separate short transaction |
| Retell → Lunex events | Retell timeout 10 s, 3 retries [DOC] | Lunex acks after inserting the receipt (target p95 < 200 ms); processing runs in the worker |
| Retell → Lunex inbound | [VERIFY] timeout not documented in what I read | Lunex answers from an in-memory/DB lookup, target < 300 ms. If it fails, Retell uses the number's bound agent defaults [VERIFY] |
| Vapi (fallback) | `assistant-request` 7.5 s hard; tool `timeoutSeconds` default 20 s [DOC] | Same 2.5 s internal budget |
| Retell "talk while waiting" | Custom function option [DOC] | On for `check_availability` and `book_visit` ("Je regarde l'agenda…") |

**Speakable fallbacks** (FR/EN, owned by AI as content, enforced by VOX gateway): `check_availability` → « Je n'arrive pas à consulter l'agenda pour le moment. Je note votre demande et quelqu'un vous rappelle aujourd'hui. » `book_visit` → the same with "rendez-vous". `transfer_call` → « Je ne peux pas vous transférer maintenant ; je transmets votre demande en urgence. »

### 5.6 Webhook and tool endpoints

| Endpoint | Caller | Auth | Idempotency | Response budget |
|---|---|---|---|---|
| `POST /api/v1/voice/retell/inbound` | Retell (number's inbound webhook) | `X-Retell-Signature` `v=<ms>,d=<hex>`, HMAC-SHA256 over raw body + timestamp with a webhook-badged API key, reject if more than 5 min skew [DOC]. Optional IP allow-list `100.20.5.228` [DOC] | n/a (read-only) | < 300 ms |
| `POST /api/v1/voice/retell/events` | Retell webhooks (`call_started`, `call_ended`, `call_analyzed`, `transfer_*`) [DOC] | Same | receipts table | ack < 1 s |
| `POST /api/v1/voice/retell/tools/{name}` | Retell custom functions (body `{name, call, args}` [DOC]) | `X-Retell-Signature` over the raw body [DOC] + rate limit per call id | tool invocation table | ≤ 2.5 s |
| `POST /api/v1/voice/vapi/{server,tools}` | Vapi (if chosen) | Vapi custom credential: HMAC-SHA256 with timestamp header [DOC], configured explicitly because Vapi signs only when a credential is attached [DOC] | same | same |
| `POST /api/v1/voice/local/{events,tools/{name}}` | `LocalVoiceProvider` in-process client | HMAC-SHA256 with `LUNEX_LOCAL_VOICE_SECRET`; **disabled unless `LUNEX_VOICE_MODE=local`** | same | same |
| `POST /api/v1/telephony/twilio/status` | Twilio (number, bundle, call status callbacks) | `X-Twilio-Signature` (HMAC-SHA1 of URL + sorted params with the auth token) [DOC — standard Twilio scheme, not re-fetched this session] | `(sid, status)` | < 1 s |
| `POST /api/v1/sms/twilio/status` | Twilio message status | same | `(message_sid, status)` | < 1 s |
| `POST /api/v1/sms/twilio/inbound` | Opt-out keywords, if the provider forwards them [VERIFY] | same | `(message_sid)` | < 1 s |
| `POST /api/v1/email/{provider}/events` | Bounce and complaint webhooks | Provider signature or a secret path token | `(provider_message_id, event)` | < 1 s |

Common rules: read the **raw body** before parsing (signatures are over raw bytes [DOC]); constant-time compare; never log bodies or phone numbers unmasked; every route rate-limited through the existing `rate_limit_hits`; secrets come from env via SEC's secrets module; signature failures increment a metric and alert (blueprint 17.10).

### 5.7 Telephony and French numbers

**Topology [REC, matches blueprint 17.4].** The business keeps its published number and sets conditional forwarding to a Lunex-held French geographic number (01–05, same zone as the business where possible) or a 09 number. Lunex buys that number at Twilio and connects it through a Twilio Elastic SIP trunk to Retell as an **imported number**. Retell charges no fee for custom SIP telephony [DOC]. Transfers on imported numbers are supported [DOC]; they are not supported on web calls [DOC].

**Regulatory facts (Twilio France, read 8 Dec 2026) [DOC]:**
- Local (+331–5) and national 09 (+339): voice only. "Automated outbound calling" and sales or telemarketing are prohibited; manual or preview outbound and interpersonal calling are allowed.
- Address in France (no PO box). Businesses must provide: an Extrait K-bis naming the authorised representative, proof of address, the RCS or SIREN/SIRET, a website, and the representative's name and email. End-user identification is required.
- SMS only on mobile numbers (P2P only, A2P prohibited) and on technical-platform +339 sub-ranges. Lunex therefore does **not** send SMS from its call numbers.
- NPV numbers are the type that allows automated outbound calling.

**ARCEP MAN (STIR/SHAKEN) [DOC, prior note]:** forwarded calls may arrive with a masked caller ID. The agent must never depend on caller ID. It confirms the callback number aloud, read back in pairs. A transfer leg from Twilio can only present a number Lunex holds, never the caller's or the business's number without APNF display delegation.

**Number lifecycle**

```mermaid
stateDiagram-v2
  [*] --> kyc_required: owner opens Phone step
  kyc_required --> pending_kyc: SIREN + K-bis + address submitted (Twilio bundle)
  pending_kyc --> kyc_rejected: Twilio rejects
  kyc_rejected --> pending_kyc: resubmit
  pending_kyc --> provisioning: bundle approved
  provisioning --> active: number bought, on trunk, imported into Retell, fallback set
  active --> forwarding_verified: verification succeeds
  active --> suspended: tenant suspended / incident mode (fallback to business line)
  suspended --> active
  forwarding_verified --> released: workspace closed (30-day grace)
  active --> released
```

**Options compared**

| Option | Verdict | Notes |
|---|---|---|
| Twilio FR local number, BYO SIP into Retell | **Default [REC]** | $1.35/month, inbound $0.0100/min, SIP $0.0040/min (prior note [DOC]). Bundle per end business |
| Retell-provided numbers | Not for France [VERIFY] | $2/month, $0.015/min [DOC]; French availability and KYC not confirmed |
| Telnyx FR numbers | Alternative [VERIFY] | France KYC and prices not retrieved (search quota hit). Vapi lists Telnyx at $0.0055/min [DOC] |
| OVHcloud SIP trunk | Sovereignty option, P2 | €4 HT per channel per month (prior note [3P]); identity rules unknown |
| Port the business number in | P2, on request | Geographic and 09 port-ins are possible at Twilio; mobile port-ins paused (prior note) |
| Cloud PBX (Aircall, Ringover…) routes by SIP or external forward | P2 | Not researched |

**Open legal question [VERIFY, legal]:** Lunex holds numbers and assigns them to businesses. Whether that makes Lunex a provider of electronic communications services with ARCEP obligations, or whether Twilio's end-user bundle covers it, must be confirmed by counsel before the pilot.

### 5.8 Call forwarding (French carriers)

Data file `api/telephony/forwarding_fr.json`, versioned, every row marked `verified_on` and `source`. All codes are **[VERIFY]** per carrier before launch (blueprint 13 already says "to-verify").

| Line type | No answer | Busy | Unreachable | All conditional | Cancel | Notes |
|---|---|---|---|---|---|---|
| Mobile (GSM standard: Orange, SFR, Bouygues, Free Mobile) | `**61*<n>#` (timer: `**61*<n>**<s>#`) | `**67*<n>#` | `**62*<n>#` | `**004*<n>#` | `##61#`, `##67#`, `##62#`, `##004#` | Orange mobile no-answer delay is fixed at about 20 s (prior note [3P]). SFR and Bouygues allow up to 30 s; Free 5–20 s |
| Fixed / box (Orange, SFR, Bouygues Bbox, Freebox) | `*61*<n>#` | `*69*<n>#` | — | — | `#61#`, `#69#` | From prior note [3P]. Free accepts `*61*<n>*<seconds>#`. Orange charges €0.111 per activation; Free charges €0.05/min for forwarded calls. Customer-area setup is an alternative |
| Cloud PBX | Product UI | | | | | Step-by-step text per vendor, P2 |

**Blueprint inconsistency:** 03 §13 gives mobile GSM codes (`**61*`, `**67*`, `**62*`), while 04 §17.4 mixes `*61*` with `*67*/*69*`. The data file separates fixed and mobile rows to resolve it.

**Forwarding verification [REC; see Disagreements].** Lunex must not place automated test calls from a local/09 number, because automated outbound calling is prohibited there [DOC]. Default flow:
1. The owner clicks `Vérifier`. Lunex opens a 3-minute window for that number.
2. The UI tells the owner: "Appelez votre numéro professionnel depuis un autre téléphone et ne décrochez pas."
3. Any inbound call to the tenant's Lunex number in the window passes. Ideally the call shows a `forwarded_from` / SIP Diversion matching the business line [VERIFY: whether Retell exposes the Diversion header; Twilio exposes `ForwardedFrom` on its own webhooks]. The call gets a short verification greeting and is tagged `is_test`.
4. `phone_numbers.forwarding_verified_at` is set and `phone.forwarding_verified` is audited.

An optional "Lunex calls you" button, a single user-initiated preview call, is held until Twilio or counsel confirms it counts as "manual or preview" outbound.

### 5.9 STT, TTS and voices

- **STT:** inside Retell. French is supported; multilingual FR+EN agents route to a multilingual pipeline that is less accurate per language than single-language models [DOC]. **[REC]** Publish one agent per primary language (FR) with EN switching only when the owner enables EN; gate-test both settings. Gladia (Paris) and Deepgram Nova-3 FR are the reference alternatives if a self-built path is ever needed (prior note).
- **TTS:** Retell platform voices (Cartesia, MiniMax, Fish, OpenAI, Inworld) cost $0.015/min; ElevenLabs Flash $0.04, Multilingual v2 $0.06, v3/v4 $0.08–0.10 [DOC]. **[REC]** Start with a platform French voice; A/B ElevenLabs Flash in the decision gate; pick on French pronunciation of numbers, addresses and prices.
- **Voice catalogue:** Lunex exposes stable keys (`fr_female_1`, `fr_male_1`, `en_female_1`, `en_male_1`) mapped per provider to voice ids in `api/voice/voices.json`. The persona name (blueprint "Léo") is independent of the voice id. The exact French voice ids come from Retell's list-voices API at implementation time **[VERIFY]**. In local mode the keys map to the browser's installed `fr-FR`/`en-*` voices, and the UI says which local voice it is using.
- **Pronunciation rules (AI prompt content; VOX test scenarios):** phone numbers in pairs; prices "soixante-quinze euros"; times "dix heures trente".

### 5.10 Latency budget

The target is the blueprint gate: caller-perceived turn latency **p50 ≤ 1.2 s, p95 ≤ 2.0 s**. Independent benchmarks put managed platforms at 1.3–1.8 s median, with Retell among the slower (prior note [3P]). Measure, don't trust vendor claims.

| Segment (one turn) | Budget p50 | Owner / lever |
|---|---|---|
| End-of-speech detection (VAD/endpointing) | 300 ms | Retell `responsiveness` / interruption sensitivity [DOC prior note] |
| STT finalisation | 100 ms | Provider |
| LLM time-to-first-token (prompt < 2 500 tokens; Retell bills more above 4 000 [DOC]) | 400 ms | Model choice (GPT-4.1 mini class), compiled prompt size (AI) |
| TTS time-to-first-audio | 150 ms | Voice choice |
| Network + telephony (FR caller → Twilio EU edge → Retell US media) | 250 ms | Retell has no EU region [DOC/3P]; unavoidable for the pilot |
| **Total** | **≈ 1.2 s** | |
| Turn with a tool call | + Lunex tool p50 ≤ 400 ms (read) / ≤ 900 ms (book), p95 ≤ 2.5 s hard | Lunex: in-region DB, no LLM in tools, "talk while waiting" covers the gap |

Instrumentation (VOX-036): store the provider's per-call latency fields and Lunex tool latencies in `interactions.metrics_json`; ops console shows p50/p95 per tenant.

### 5.11 Provider costs — worked example

**Pilot business: 300 calls/month × 3 min = 900 min/month.** Prices are list prices read 8 Dec 2026 [DOC] unless marked. FX 1 USD ≈ €0.88 (prior-note working assumption; re-check).

**Assumptions:** 40 % of calls end with a booking (120 bookings) → 1 confirmation SMS + 1 reminder SMS each = 240 caller SMS, plus 60 staff alert SMS = 300 SMS, all single-segment GSM-7. 5 % of calls are transferred (15 × 2 min to a mobile). Recording off. Knowledge inline (no Retell KB fee).

| Line | Retell (recommended) | Vapi (fallback) |
|---|---|---|
| Platform / voice infra | $0.055/min [DOC] | $0.05/min hosting [DOC] |
| STT | included | Deepgram ≈ $0.0097/min [DOC calculator] |
| LLM (GPT-4.1 mini class) | $0.0128/min [DOC] | ≈ $0.008–0.045/min pass-through [DOC calculator] — take $0.012 |
| TTS | platform voice $0.015/min [DOC] | ElevenLabs ≈ $0.015–0.024/min [DOC calculator] — take $0.020 |
| Voice platform telephony | $0 custom SIP [DOC] | $0 Vapi SIP [DOC] |
| **Voice subtotal per min** | **$0.0828** | **$0.0917** |
| Twilio inbound + SIP per min | $0.0100 + $0.0040 = $0.0140 (prior note [DOC]) | same |
| **All-in per min** | **$0.0968** | **$0.1057** |
| Minutes (900) | $87.12 | $95.13 |
| Number | $1.35 | $1.35 |
| Plan fee | $0 (20 concurrent included [DOC]) | $0 PAYG (4 concurrent; Core $29 for 10 [DOC]) |
| Transfers (15 × 2 min outbound to FR mobile $0.1603/min, prior note) | $4.81 [VERIFY whether Retell also bills its per-minute rate while bridged] | $4.81 |
| SMS 300 × $0.0798 (prior note [DOC]) | $23.94 | $23.94 |
| Email (~700/month; Scaleway TEM €0.25/1 000 after 300 free [DOC]) | ≈ $0.12 | ≈ $0.12 |
| Post-call extraction LLM (≈ 3k in / 0.5k out per call, flash-lite class) | ≈ $0.30 [REC estimate] | ≈ $0.30 |
| **Monthly total** | **≈ $117.6 ≈ €103** | **≈ $125.7 ≈ €111** (≈ $155 on Core) |
| **Per handled call** | **≈ $0.39 ≈ €0.35** | ≈ $0.42 |
| Of which SMS | 20 % | 19 % |

Sensitivities: ElevenLabs Flash instead of a platform voice adds $0.025/min (+$22.50). Advanced denoising adds $0.005/min (+$4.50) [DOC]. GPT-4.1 full instead of mini adds $0.032/min (+$29). Each extra 1-minute average call length adds ≈ $29. Free Mobile forwarding (€0.05/min) is paid by the business, not Lunex.

**Flag to PRD/billing:** the blueprint's overage price of 0,40 €/call (03, usage journey) is close to this ≈ €0.35 cost per call. Overage at that price runs at about 12 % gross margin, below the blueprint's own 50 % alert line.

### 5.12 Call transfers

- **Rules decide, the model asks** (blueprint 17.5). `transfer_call(reason)` goes to the gateway; WF's transfer rules (window, targets, urgency keywords) decide. The tool returns `transferring` with the target, or `unavailable` with a callback path.
- **Production (Retell):** use the Transfer Call tool in **warm** mode with a private whisper to the staff member (« Client urgent : camion pas arrivé, rappel 06 •• 77 03 ») and an optional three-way intro [DOC]. Retell may wait for human detection before whispering [3P, VERIFY]. The destination number is set per call by Lunex (dynamic variable from the rule decision), never chosen by the model. Caller ID on the transfer leg is the Lunex number (MAN).
- **Cold transfer** (P1 option per rule): blind SIP transfer; cheaper and less useful.
- **Failure:** `transfer_cancelled`/`transfer_ended` without bridge [DOC event names] → interaction outcome `transfer_failed`, urgent `callback` task due now, SMS to rule target and owner (blueprint 03). Three failures to one target in a day → Home warning (WF/FE).
- **Local mode:** the test widget asks the tester "Le collaborateur répond ?" (yes/no) and runs the same rule and failure path. Browser web calls cannot transfer at Retell [DOC], so transfer testing before go-live is local-simulated or done on the real number.

### 5.13 SMS confirmations

- **Sender:** a registered **alphanumeric sender per business** (max 11 Latin alphanumeric characters, no special characters since the AF2M charter of 1 March 2026 [3P: Telnyx, LINK Mobility; Vonage gives a different date]). Registration is mandatory for both transactional and marketing traffic [3P]. At Twilio it goes through an LOA [3P support article].
- **One-way:** alphanumeric senders cannot receive replies [DOC prior note], so every SMS ends with a link, never "reply to this SMS".
- **STOP:** LINK Mobility states the new charter requires a `STOP` mention with the provider's shared opt-out short code on **all** alphanumeric traffic, transactional included [3P]. Other sources are silent. **[REC]** Templates reserve a provider-specific footer slot (`{stop_footer}`) switched on per provider config. Lunex keeps its own `sms_optouts` list (workspace + E.164 digest) synchronised from provider opt-out webhooks or lists [VERIFY Twilio mechanism for FR alphanumeric]. Every send checks `contacts.sms_ok` and the opt-out list. Legal confirms the requirement for confirmation-only traffic **[VERIFY, legal]**.
- **Consent:** confirmations are part of the service the caller asked for. The agent still asks « Je vous envoie la confirmation par SMS ? » and records `sms_ok` (AI prompt content, VOX test scenario).
- **Encoding:** templates linted for GSM-7. Accents such as é and è are in GSM-7, but characters like ç (uppercase Ç is in GSM-7, lowercase isn't), œ, ê, â, î and ô force UCS-2 (70 characters per segment). The linter counts segments and blocks templates above 2 segments.
- **Until the sender is approved:** email only, Settings → Téléphone shows "Expéditeur SMS en attente".
- **Provider:** Twilio initially (one vendor with numbers). Alternatives behind the same interface: OVHcloud SMS, Brevo SMS, LINK Mobility. Retell's own SMS ($0.01/msg + $20/month [DOC]) is not suitable for FR alphanumeric traffic [REC].
- **No automated marketing SMS or outbound calls** (blueprint 15).

### 5.14 Email notifications

| Provider | EU | Price | Verdict |
|---|---|---|---|
| **Scaleway Transactional Email** | Whole stack in the EU (France) [DOC] | 300 free, then €0.25 per 1 000; Scale €80/month incl. 100k [DOC] | **Default [REC]** for EU residency and a published price |
| Brevo (French) | EU hosting [3P] | Published transactional rate not confirmed [3P conflicting] | Alternative |
| AWS SES eu-west-3 (Paris), Mailgun EU, Postmark | EU regions available (not re-checked) | — | Alternatives behind the interface |
| Existing SMTP (`lunex_mail.py`) | Depends | — | Kept as `smtp_tls` for self-hosted installs |
| **Mailpit** (local) | Local | Free | Local sink for email and mock SMS |

Requirements: SPF, DKIM, DMARC on the sending domain; click tracking off for security mail; bounce and complaint webhooks → suppression list; `notifications_sent` row per message (blueprint 17.8).

### 5.15 Transcripts and recordings

- **Transcripts:** normalised into `transcript_segments` (BE schema) from `call_ended`. Tool calls and rule hits appear as `system` segments with `event_json`. Lunex is the system of record. After ingestion is confirmed, Lunex asks the provider to delete call data where the API allows it (VOX-033, [VERIFY] Retell delete-call and data-storage settings). Provider retention otherwise follows the vendor default.
- **Recordings:** **off by default** (blueprint 15.2). When the owner opts in:
  - the greeting adds the CNIL-style notice and the right to object (« dites "pas d'enregistrement" »). The CNIL position is that callers must be informed and able to object (blueprint citing CNIL);
  - an objection stops recording for that call (provider capability [VERIFY]; if mid-call stop is not supported, recording is discarded at ingestion and never stored) and sets `contacts.recording_objection`;
  - Lunex stores only `recording_ref` and `recording_expires` (7–90 days, default 30). Playback goes through `GET /api/v1/w/{ws}/interactions/{id}/recording`, which streams from the provider after an RBAC check and writes an audit row. No public provider URLs reach the browser;
  - erasure of a contact deletes the provider recording through the API.
- **Legal review required [VERIFY, legal]:** recording consent mechanics, transcript lawful basis, the Retell US-processing transfer (SCCs), and whether ARCEP/CNIL rules on call recording at work apply to the business's own staff in transfers.

### 5.16 Data residency

Retell does not operate in the EU; its staff answered "No — not currently" to full EU residency (May 2026). The DPA with SCCs is self-signable [DOC/3P]. Vapi has an EU region (`api.eu.vapi.ai`, Frankfurt per community), but only on the **Premier** package (sales-led) [DOC]. Default third-party models may still route to the US unless provider keys are used [3P]. **Neither offers EU residency at pilot cost.** The pilot runs on Retell under SCCs, disclosed in the DPA and sub-processor list (SEC). Re-evaluate Vapi Premier or a self-built EU stack when a customer requires EU-only processing.

## 6. Required changes

1. New packages `api/voice/` (provider interface, adapters, gateway, ingestion, local runtime driver), `api/telephony/` (numbers, KYC, trunk, forwarding), `api/messaging/` (SMS and email providers, templates, delivery job, opt-outs). They are mounted in the same FastAPI app.
2. New tables (via BE's migrations framework): `phone_numbers` (blueprint), `voice_agents`, `provider_webhook_receipts`, `voice_tool_invocations`, `kyc_submissions`, `sms_senders`, `sms_optouts`, `email_suppressions`, `forwarding_checks`. Columns are in the notes file.
3. Extend `lunex_mail.py` into `EmailProvider` without weakening production TLS rules; add the loopback-only plain SMTP variant for Mailpit.
4. `/readyz`: voice provider credentials and webhook secret present in production mode; Ollama required only in local mode.
5. `.env.example` additions (names only): `LUNEX_VOICE_MODE`, `LUNEX_LOCAL_VOICE_SECRET`, `RETELL_API_KEY`, `RETELL_WEBHOOK_KEY`, `RETELL_LLM_MODEL`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_SIP_TRUNK_SID`, `LUNEX_SMS_PROVIDER`, `LUNEX_EMAIL_PROVIDER`, `SCALEWAY_TEM_*`, `LUNEX_MAILPIT_SMTP=localhost:1025`, `LUNEX_PUBLIC_WEBHOOK_BASE`.
6. Dev tooling: a `docker-compose.dev.yml` service for Mailpit (or documented `brew install mailpit`). The decision belongs to AUD/SEC; VOX only needs it to run.
7. Front end: a `VoiceTestCall` widget (local and Retell modes) and a forwarding instructions component. Pages (Receptionist → Test, Settings → Téléphone, onboarding step 6) are owned by ONB/FE and only mount these.

## 7. Dependencies on other agents

| Need | From | Why |
|---|---|---|
| Migrations framework, `interactions`, `transcript_segments`, `contacts`, `tasks`, `events` outbox, `jobs` runner, `notifications_sent`, `audit_log` | BE | VOX writes into these; it does not define them |
| Tool implementations, tool schemas, compiled prompt, conversation runtime (local), `extract_call` job, speakable fallback texts | AI | The gateway dispatches to them; agent sync pushes the compiled prompt |
| Receptionist draft/publish events and versions | ONB | Agent sync on publish; test session uses the draft |
| Phone onboarding UI (KYC upload, carrier picker, verify), receptionist test panel | ONB / FE | Mount VOX components and call VOX endpoints |
| Transfer rules, reminder schedule, notification rules | WF | Transfer decisions and which messages are sent when |
| Secrets handling, webhook signing library conventions, rate limits, DPA, sub-processor list, retention jobs, alerting | SEC | VOX supplies provider facts |
| Eval harness, E2E infra | QA | VOX-010 provides the scripted caller driver |
| Ops console screens | SEC/PRD (whoever owns ops) | VOX exposes metrics and the kill-switch function |
| Billing consumption of usage events | PRD/BE | VOX emits `usage_events` |

## 8. Implementation tasks (summary)

Full detail in `_work/tasks-VOX.json`.

| ID | Title | Pri | MS | Phase | Deps |
|---|---|---|---|---|---|
| VOX-001 | Voice decision-gate kit (20 FR scenarios, scoring, measurement) | P0 | B | 0 | — |
| VOX-002 | Comms mode config and capabilities endpoint | P0 | A | 1 | BE:app skeleton |
| VOX-003 | Voice provider interface and normalised models | P0 | A | 3 | VOX-002 |
| VOX-004 | Voice/telephony schema (agents, numbers, receipts, tool invocations) | P0 | A | 3 | BE:migrations, BE:interactions |
| VOX-005 | Tool gateway (auth, tenant resolution, idempotency, 2.5 s fallback) | P0 | A | 3 | VOX-003, VOX-004, AI:tool layer |
| VOX-006 | Call event ingestion and transcript normalisation | P0 | A | 3 | VOX-003, VOX-004, BE:jobs, AI:extract_call |
| VOX-007 | LocalVoiceProvider: simulated call sessions on Ollama | P0 | A | 3 | VOX-005, VOX-006, AI:runtime |
| VOX-008 | VoiceTestCall widget (local text + browser speech) | P0 | A | 3 | VOX-007, UX:primitives |
| VOX-009 | Optional local speech server (whisper.cpp + Piper) | P3 | A | 5 | VOX-008 |
| VOX-010 | Scripted caller simulator CLI + scenario fixtures | P1 | A | 3 | VOX-007 |
| VOX-011 | Messaging provider interfaces, Mailpit email, mock SMS | P0 | A | 2 | VOX-002 |
| VOX-012 | Caller-facing templates FR/EN + GSM-7 segment linter | P0 | A | 2 | VOX-011 |
| VOX-013 | `send_notification` delivery job (SMS/email) | P0 | A | 2 | VOX-011, BE:outbox, BE:jobs |
| VOX-014 | SMS opt-out list and send guards | P1 | A | 2 | VOX-013 |
| VOX-015 | Simulated transfer path in local mode | P1 | A | 3 | VOX-007, WF:transfer rules |
| VOX-016 | Forwarding instructions data + API | P1 | A | 4 | VOX-004 |
| VOX-017 | Voice catalogue (keys → provider/browser voices) | P1 | A | 4 | VOX-003 |
| VOX-018 | Retell adapter: signatures, event and tool parsing, contract tests | P0 | B | 5 | VOX-003, VOX-001 |
| VOX-019 | Retell agent sync (draft/live) on save and publish | P0 | B | 5 | VOX-018, AI:compiled prompt, ONB:publish |
| VOX-020 | Retell inbound webhook (per-call variables, paused fallback) | P1 | B | 5 | VOX-018, VOX-019 |
| VOX-021 | Browser test call via Retell web call | P0 | B | 5 | VOX-019, VOX-008 |
| VOX-022 | Twilio FR regulatory bundle (KYC) submission and status | P0 | B | 5 | VOX-004, ONB:phone UI |
| VOX-023 | Number purchase, SIP trunk link, Retell import, fallback URL | P0 | B | 5 | VOX-022, VOX-019 |
| VOX-024 | Forwarding verification (owner-initiated inbound window) | P0 | B | 5 | VOX-023, VOX-016 |
| VOX-025 | Retell warm transfer wiring and transfer-failure handling | P0 | B | 5 | VOX-015, VOX-019 |
| VOX-026 | Recording policy: opt-in, disclosure, objection, proxy playback | P1 | B | 5 | VOX-006, SEC:retention |
| VOX-027 | Twilio SMS provider + signed status callbacks | P0 | B | 5 | VOX-013 |
| VOX-028 | Alphanumeric sender registration workflow | P0 | B | 5 | VOX-027 |
| VOX-029 | Production email provider (Scaleway TEM) + bounce suppression | P0 | B | 5 | VOX-011 |
| VOX-030 | Provider call reconciliation job (5-min poll) | P1 | B | 6 | VOX-018, VOX-006 |
| VOX-031 | Call failure taxonomy, failure events and owner alerts | P1 | B | 6 | VOX-006, WF:notification rules |
| VOX-032 | Usage and cost metering per call/SMS | P1 | B | 6 | VOX-006, VOX-013 |
| VOX-033 | Provider-side data minimisation and erasure | P1 | B | 6 | VOX-018, SEC:erasure |
| VOX-034 | Telephony kill switch / suspend → forward to business line | P0 | B | 6 | VOX-023 |
| VOX-035 | Synthetic web-call canary (every 6 h) | P2 | B | 6 | VOX-021 |
| VOX-036 | Latency and tool-timing instrumentation | P1 | B | 6 | VOX-005, VOX-006 |
| VOX-037 | Vapi adapter (fallback provider) | P3 | B | 7 | VOX-018 |
| VOX-038 | Pilot telephony go-live runbook and checklist | P1 | B | 7 | VOX-023..029 |

38 tasks.

## 9. Risks and blockers

| Risk | Impact | Mitigation |
|---|---|---|
| Decision gate fails on latency (p95 > 2 s) for both vendors | Poor caller experience | Tune endpointing, shorter prompt, smaller model, talk-while-waiting; ElevenLabs Agents as third candidate; Custom-LLM path; self-built only after pilot |
| KYC delays (K-bis checks) | Go-live blocked for days | `pending_kyc` state; browser test stays available; start KYC on day 1 of onboarding |
| ARCEP/operator status of Lunex as number holder | Legal blocker | Counsel before pilot (open decision) |
| Automated outbound prohibition | Forwarding checks and health checks as specified in the blueprint would breach number rules | Owner-initiated verification; synthetic **web** calls; inbound anomaly detection |
| Retell US-only processing | GDPR transfer risk, some customers refuse | SCC DPA, disclosure, recording off, provider data deletion after ingestion; Vapi Premier EU or self-built later |
| French SMS STOP/sender rules unclear | Messages blocked or non-compliant | Footer slot, opt-out list, provider confirmation, email fallback |
| Masked caller IDs (MAN) | Contact matching fails | Callback number read back aloud; `phone_masked` |
| Transfer to mobiles costs $0.16/min outbound via Twilio FR | Margin | Transfer budget per tenant; prefer fixed-line targets; measure |
| Retell billing during bridged warm transfer unknown | Cost surprise | [VERIFY] in gate; cap transfer duration (Retell drops out after bridge if supported) |
| Unit economics vs 0,40 €/call overage | Negative/thin margin | Flagged to PRD |
| Local model behaves differently from production model | Demo ≠ production | Same scenarios run on both (VOX-010 + QA evals) |
| Webhook delivery gaps | Missed calls in Inbox | Receipts + 5-min reconciliation (VOX-030) |

**Blockers:** none for milestone A. Milestone B needs: a Lunex legal entity with a Twilio account, Retell and Twilio accounts (user signs up, not agents), counsel answers (ARCEP status, recording, SMS STOP), and a pilot business's K-bis.

## 10. Acceptance criteria

**Milestone A**
1. With `LUNEX_VOICE_MODE=local` and no paid credentials, an owner opens Receptionist → Test, holds a simulated call (text or browser speech), books a real slot, and within 10 s the Inbox shows a `phone`-channel, `is_test` interaction with transcript, summary, lead and appointment.
2. The tool path in local mode is the same HTTP gateway used in production: a test asserts identical `ToolResult` for the same args from `local` and from a Retell-format fixture.
3. A forced 3 s tool delay returns the speakable fallback within 2.6 s and creates exactly one callback task.
4. Replaying the same event or tool request 3 times creates one interaction, one appointment and one task.
5. A booking confirmation SMS and email appear in Mailpit, labelled simulated, with a working manage-booking link; `notifications_sent` rows show `provider='mock'` / `mailpit`.
6. Every comms surface not connected shows "Non connecté" or "Simulé" from `GET /api/v1/capabilities/comms`; no enabled button calls a missing provider.
7. Unsigned or wrongly signed requests to any voice endpoint return 401, and local endpoints return 404 when the mode is not `local`.

**Milestone B**
1. The decision gate report exists with p50/p95 per vendor over 20 FR calls and a signed-off choice.
2. A real call to a pilot business line, forwarded on no answer, reaches the AI, books a visit, and the caller receives an SMS from the registered sender within 60 s of hang-up.
3. A browser test call from Receptionist → Test uses the **draft** agent and never the live one; it is marked `is_test`.
4. Publishing the receptionist updates the live Retell agent within 30 s; the next call uses the new version (`receptionist_version_id` on the interaction).
5. A warm transfer to an answering target bridges with the whisper; to a non-answering target, it yields `transfer_failed`, an urgent task and an SMS to the target and owner within 60 s.
6. Kill switch: within 60 s all affected numbers forward to the business line; restoring requires confirmation.
7. Signature failures, webhook lag > 2 min and reconciliation gaps raise alerts.
8. Per-call cost and latency are visible in ops; the pilot's monthly cost is within ±20 % of §5.11 at the same volume.

## 11. Estimated complexity

Milestone A tasks: about 11–14 developer-days (VOX-002…017). Milestone B: about 22–28 developer-days (VOX-018…038), plus the one-week decision gate (VOX-001, calendar time) and external lead time (KYC, sender registration: days to weeks). One engineer can deliver A in about three weeks alongside AI/BE work.

## 12. Recommended implementation order

1. **A foundation:** VOX-002 → 003 → 004 → 011 (mail/mock SMS can start in parallel once BE's outbox exists).
2. **A call path:** 005 → 006 → 007 → 008, then 015, 010, 012, 013, 014, 016, 017.
3. **B preparation (in parallel with late A):** VOX-001 decision gate as soon as AI's compiled prompt and tools exist; the user opens Retell/Twilio accounts; counsel questions sent.
4. **B integration:** 018 → 019 → 021 → 020; 022 → 023 → 024; 025; 027 → 028; 029.
5. **B operations:** 034 (before any real customer), 030, 031, 036, 032, 033, 026.
6. **Pilot:** 038 runbook, 035 canary; 037 only if the gate picks Vapi or Retell fails.

## 13. Disagreements with the blueprint

1. **Automated forwarding-check calls and daily PSTN health-check calls (03 §12/§13, 04 §17.10 "health check calls each tenant's number once a day").** Twilio prohibits "automated outbound calling" on French local and 09 numbers [DOC]; the blueprint itself excludes automated outbound in 03 §15. **Proposal:** owner-initiated verification (§5.8), synthetic *web* calls for platform health (VOX-035), and a per-tenant inbound-silence anomaly signal. Any automated PSTN check waits for an NPV number or written confirmation from Twilio/counsel.
2. **Endpoint paths.** The blueprint's `/voice/webhooks` and `/voice/tools/:name` become `/api/v1/voice/{provider}/events|inbound|tools/{name}`. This follows the `/api/v1` convention, and each provider has a different signature scheme and payload shape.
3. **"One live agent … via custom LLM" ambiguity.** 17.4 lists Retell's custom LLM as a reason to choose it; 17.5 says to use "the fastest model the voice platform supports". I recommend the **platform-hosted LLM with Lunex tools** for P0 (lower latency, no WebSocket server) and keep Custom-LLM as an adapter option. Not a contradiction of intent, but the implementer needs one choice.
4. **SMS STOP.** The blueprint says alphanumeric SMS are one-way and never mention replies. The 2026 AF2M charter reportedly requires a STOP mention with a shared short code on all alphanumeric traffic [3P]. Templates must reserve room for it.
5. **EU residency (17.11 "check where the voice platform processes audio").** Resolved negatively: Retell processes outside the EU; Vapi EU is Premier-only. The pilot must disclose US processing under SCCs. This is a product/legal decision for the user, not a VOX choice.
6. **Forwarding code inconsistency** between 03 §13 (mobile GSM codes) and 04 §17.4 (mixed). Resolved in the data file with separate fixed and mobile rows.
7. **Overage price 0,40 €/call** vs a modelled cost of ≈ €0.35 per 3-minute call including SMS (§5.11). Flagged to PRD; not a VOX decision.
