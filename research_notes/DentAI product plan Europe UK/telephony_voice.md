# Telephony and Voice AI Platforms for a UK/EU AI Receptionist

Access date for all pricing below: 2026-12-07. Prices are in USD as published. GBP/EUR figures are INFERENCE, using approximate rates of 1 USD ~ 0.79 GBP and ~ 0.92 EUR. These rates were not fetched from a live FX source, so re-convert before quoting.
Labels: **[VERIFIED]** = read on the vendor's official docs or pricing page this session. **[VENDOR CLAIM]** = a marketing or performance claim by the vendor. **[THIRD-PARTY]** = a secondary source summarised via search, not opened directly. **[INFERENCE]** = my own calculation or reasoning.

Research budget note: about 18 tool calls. Synthflow, Bland, Vonage, Plivo, Pipecat, AssemblyAI, Gladia, Azure TTS, Cartesia's own pricing page, Gemini Live and OpenAI Realtime pricing pages were NOT opened (see the Gaps under each question).

## 1. UK/EU phone numbers: availability, regulation, forwarding, SIP, porting

### Takeaway
UK geographic numbers are readily available from Twilio for about $3.50/month, but each needs an approved Regulatory Compliance (RC) bundle. Geographic numbers need a UK address, while mobile and toll-free numbers accept any address. The simplest go-live path for a small business is to keep its existing number and set conditional call forwarding (busy, no answer, unreachable) at its carrier to a CPaaS number or SIP trunk that feeds the AI.

### Cited Findings
- [VERIFIED] Twilio UK numbers: local $3.50/mo, mobile $2.50/mo, toll-free $2.70/mo. Inbound $0.0100/min on local and mobile, $0.0798/min on toll-free. Outbound $0.0158/min to UK landlines and $0.0305/min to UK mobiles. BYOC trunking and SIP interface cost $0.0040/min ("Pricing current as of October 2026" on the page) — [Twilio GB voice pricing](https://www.twilio.com/en-us/voice/pricing/gb)
- [VERIFIED] Twilio GB regulatory rules:
  - Local and national (geographic) numbers: the business or individual address "Must be a valid United Kingdom address". Individuals need government ID or a passport plus proof of address (utility bill, tax notice, etc.). Businesses supply name, registration number and an authorised representative ("a senior person in the company who is responsible for Phone Numbers").
  - Mobile and toll-free numbers: the address "May be anywhere in the world".
  - The contact phone number on the bundle cannot be one acquired from a CPaaS such as Twilio.
  - [Twilio GB regulatory guidelines](https://www.twilio.com/en-us/guidelines/gb/regulatory)
- [THIRD-PARTY] More Twilio bundle details:
  - Since 30 Sep 2024, all UK long codes need an approved RC bundle.
  - Review takes up to 2 business days.
  - P.O. Box or virtual addresses are rejected.
  - In Dec 2024 Twilio dropped the emergency-address requirement at bundle creation (an emergency address is still needed for outbound calls) and dropped documents for businesses not registered at Companies House.
  - A Twilio changelog reportedly allows worldwide addresses for UK Local numbers, which conflicts with the live guideline page above.
  - Sources: [Twilio regulatory FAQ](https://www.twilio.com/docs/phone-numbers/regulatory/faq), [Twilio changelog Dec 2024](https://twilio.com/en-us/changelog/increased-digital-verification-for-uk-regulatory-compliance-bund), [Twilio UK KYC article](https://support.twilio.com/hc/en-us/articles/21038555454875-UK-KYC-Regulatory-Framework)
- [VERIFIED] Telnyx's public SIP page shows only US rates when fetched without a country selection:
  - Inbound local from $0.0032/min, outbound from $0.005/min.
  - Voice API/TeXML $0.002/min, call recording $0.002/min.
  - Numbers from "$1.00/number/mo" (country not specified). "Carrier passthrough and taxes vary by destination."
  - UK rates were not shown — [Telnyx elastic SIP pricing](https://telnyx.com/pricing/elastic-sip/gb)
- [VERIFIED] Vapi lists telephony as a passthrough "charged by provider, not Vapi": Twilio inbound $0.008/min, outbound $0.014/min, Vonage $0.00814/min, Telnyx $0.0055/min. Vapi Telephony/SIP is free — [Vapi pricing](https://vapi.ai/pricing)
- [VERIFIED] Retell: "No Charge for Sip Trunking/Custom Telephony". Retell-provided numbers cost $2.00/mo and Retell telephony $0.015/min — [Retell pricing](https://www.retellai.com/pricing)
- [VERIFIED] LiveKit Cloud: third-party SIP is $0.004/min on Ship ($0.003/min on Scale), with 1,000 or 5,000 SIP minutes included. Its own numbers are US only ($1/mo local, $2/mo toll-free) — [LiveKit pricing](https://livekit.com/pricing)
- [VERIFIED] A Twilio GB porting guidelines page exists, but I did not read its content — [Twilio GB porting](https://www.twilio.com/en-us/guidelines/gb/porting)

### Inferences
- [INFERENCE] Recommended onboarding pattern: the customer keeps their BT, Virgin or VoIP number. They set conditional forwarding (on busy, no answer after N rings, unreachable) or time-of-day forwarding on their carrier or hosted PBX to a DentAI-owned UK number or SIP URI. This avoids porting and leaves the clinic in control of rollback.
  - The forwarded leg costs inbound minutes (Twilio local $0.01/min) and may cost the clinic an outbound forwarding charge from its own carrier.
  - Standard GSM supplementary-service codes exist for conditional forwarding (e.g. **61/**62/**67). These are not sourced here, so verify them per carrier.
- [INFERENCE] Buy UK geographic numbers per clinic only when the clinic wants a new local number. One RC bundle per business entity (the clinic) is needed. For a multi-tenant SaaS this means collecting each clinic's KYC, or using DentAI's own bundle if numbers are held by DentAI. Bundle under the clinic for clean ownership and porting.
- [INFERENCE] Caller ID preservation through forwarding varies by carrier. Test that the original CLI reaches the AI so it can look up the patient.

### Gaps
- Ofcom National Telephone Numbering Plan rules (e.g. the geographic-number "local presence" requirement) were not read directly. I relied on Twilio's interpretation.
- UK number prices and KYC rules for Telnyx, Vonage and Plivo were not retrieved.
- EU countries (FR/DE/ES/NL) number KYC was not researched. Germany and France typically need in-area addresses, but this is unverified.
- Porting timelines and costs (UK porting via the losing provider, typically weeks) are unverified.

## 2. Transfers, fallback, voicemail, SMS (UK sender ID), WhatsApp

### Takeaway
All managed platforms support cold transfer to a phone number. Warm transfer and "transfer unanswered → fallback" logic is easiest to own yourself via your telephony provider (Twilio Dial/Conference with action callbacks), especially if you use a custom LLM or custom SIP. UK SMS alphanumeric sender IDs are not centrally registered, but Ofcom's July 2026 rules tighten their verification.

### Cited Findings
- [VERIFIED] Retell's custom-LLM response events can carry `end_call`, `transfer_number` and `digit_to_press` (DTMF), which take effect after the content is spoken. `transfer_number` applies only to Retell or imported numbers: "Custom SIP telephony requires your own transfer logic". The page does not mention warm transfer — [Retell LLM WebSocket docs](https://docs.retellai.com/api-references/llm-websocket)
- [VERIFIED] Retell add-ons: SMS $0.01/msg, Retell SMS $20/mo, Branded Call $0.10/outbound call — [Retell pricing](https://www.retellai.com/pricing)
- [VERIFIED] LiveKit lists "Twilio and WhatsApp connectors" at $0.004/min (Ship) and $0.003/min (Scale), implying WhatsApp voice calls can be routed into agents — [LiveKit pricing](https://livekit.com/pricing)
- [THIRD-PARTY] Ofcom's final statement of 15 July 2026 introduces a new framework for P2P and A2P messaging. Ofcom considered a mandatory centralised sender ID registry and rejected it. It instead requires verification and tighter control of alphanumeric sender IDs, including policies on protected brand IDs, generic IDs and special characters — [Ofcom: new rules to thwart text message scammers](https://www.ofcom.org.uk/phones-and-broadband/scam-calls-and-messages/new-rules-to-thwart-text-message-scammers-and-protect-consumers-and-businesses); [ISPreview, Jul 2026](https://www.ispreview.co.uk/index.php/2026/07/ofcom-introduce-new-uk-rules-to-tackle-mobile-messaging-scams.html); [MEF commentary](https://mobileecosystemforum.com/2026/07/15/ofcoms-new-rules-on-mobile-messaging-scams-raising-standards-while-preserving-a-proportionate-framework/)
- [THIRD-PARTY] The UK's voluntary MEF SMS SenderID Protection Registry (backed by NCSC, UK Finance and Mobile UK) lets organisations register their sender IDs. Ireland's ComReg registry is mandatory (21,569 IDs registered as of 20 Aug 2026) — [MEF registry](https://mobileecosystemforum.com/initiatives/sms-senderid-protection-registry/); [AWS UK registration notes](https://docs.aws.amazon.com/sms-voice/latest/userguide/registrations-uk.md); [ComReg registry](https://www.comreg.ie/sms-sender-id-registry/)

### Inferences
- [INFERENCE] Fallback design, independent of the AI vendor:
  - (a) The AI calls a `transfer` tool, and the backend issues a Twilio `<Dial timeout=20 action=...>` to staff.
  - (b) If there is no answer, return the caller to the AI with context ("the team is busy, can I take a message?") or go to voicemail (`<Record>`).
  - (c) After the call, send an SMS follow-up from an alphanumeric sender ID (e.g. "SmileDent"; one-way only) or a UK long code (two-way).
  - (d) Use a health-check watchdog. If the AI websocket or LLM errors, or exceeds an N-second silence, the TwiML fallback URL routes straight to the clinic's mobile or voicemail.
  - Twilio voice webhooks support a fallback URL, but this was not verified this session.
- [INFERENCE] Warm transfer (AI briefs the staff member, then bridges) needs conference-based orchestration. Vapi and Retell market this, but I did not verify current docs. Plan to build it on Twilio Conference or LiveKit SIP if you use custom telephony.
- [INFERENCE] For Ireland (EU), alphanumeric SMS sender IDs must be registered with ComReg or messages may be blocked or labelled. Budget for this if serving IE clinics.

### Gaps
- Vapi and ElevenLabs warm-transfer docs were not opened.
- WhatsApp Business API pricing (Meta per-conversation or per-message for UK/EU) was not researched.
- Twilio UK SMS prices were not retrieved.
- Exact Ofcom sender-ID obligations for senders, as opposed to aggregators, were not read from the primary statement.

## 3. Latency, barge-in, turn detection, noise

### Takeaway
Independent caller-side benchmarks put managed platforms at roughly 1.3–1.8 s median and over 2 s p95 for some (Retell, Vapi, Bland) over real phone calls. This is far above vendor claims of 500–600 ms. Results depend heavily on endpointing settings, so measure on your own calls.

### Cited Findings
- [THIRD-PARTY] OpenBenchmarks (caller-side, real PSTN calls), via search summaries: Bland, Retell and Vapi exceed 2 s at p95, and Telnyx and ElevenLabs do not. Telnyx median 1,296 ms, Retell the slowest at ~444 ms more (~1,740 ms). The GitHub repo URL returned 404 when fetched, so I could not verify methodology or affiliation. Telnyx, a competitor, publishes summaries of it — [Telnyx latency comparison](https://telnyx.com/resources/voice-ai-agents-compared-latency); [Telnyx latency benchmark](https://telnyx.com/resources/voice-ai-latency-benchmark)
- [THIRD-PARTY] The Cekura agent-layer benchmark reportedly found ElevenLabs had the fastest mean response time (~1.27 s). Another Telnyx-hosted summary cites a Cekura p50 of 1.73 s. The figures are inconsistent across summaries — [Telnyx latency comparison](https://telnyx.com/resources/voice-ai-agents-compared-latency)
- [THIRD-PARTY] Tested Media (Mar 2026) reportedly measured Retell at 680 ms median / 920 ms p95 over 500 production calls. This is unverified and the measurement point is unclear — cited via search summary from [morphllm comparison](https://www.morphllm.com/best-ai-voice-agent-platforms) / [Codebridge benchmark](https://www.codebridge.tech/articles/voice-ai-phone-agents-latency-benchmark)
- [VENDOR CLAIM] Retell says latency is as low as ~600 ms. Vapi targets p50 < 500 ms — [Retell latency article](https://www.retellai.com/learn/voice-ai-latency-benchmarks-comparing-real-time-response-performance)
- [VERIFIED] Retell exposes `responsiveness` and `interruption_sensitivity` (0–1), `reminder_trigger_ms` and `no_interruption_allowed` per response, plus `agent_interrupt`. Newer `response_id`s supersede older ones (barge-in cancels generation) — [Retell LLM WebSocket docs](https://docs.retellai.com/api-references/llm-websocket)
- [VERIFIED] Retell sells "Advanced Denoising" at +$0.005/min — [Retell pricing](https://www.retellai.com/pricing)
- [VERIFIED] Deepgram Flux is a conversational STT model with built-in turn detection (streaming English at $0.0065/min) — [Deepgram pricing](https://deepgram.com/pricing)
- [VERIFIED] Speechmatics Linden 1 ($0.30/hr) "includes turn detection and voice activity detection" — [Speechmatics pricing](https://www.speechmatics.com/pricing)

### Inferences
- [INFERENCE] A custom-LLM round-trip to our FastAPI orchestrator (RAG + triage) adds network and retrieval latency on top of platform latency. Co-locate the orchestrator in the same region as the voice platform's media servers. Stream tokens and keep RAG under ~200 ms, or the turn will exceed 2 s.
- [INFERENCE] In a self-built LiveKit or Pipecat stack you control endpointing (semantic turn-detector models, Flux end-of-turn), which is the largest single latency lever.

### Gaps
- No primary independent benchmark could be opened, because the repo returned 404.
- No UK-originated PSTN latency measurements were found. Most benchmarks are US-based, and EU users routed to US media servers will add RTT.
- No data on noise robustness or UK accent WER was found.

## 4. Languages and accuracy for names, dates, numbers, postcodes

### Takeaway
STT vendors with strong multilingual coverage include Deepgram Nova-3 Multilingual, Speechmatics (55+ languages, UK-headquartered) and ElevenLabs. Accuracy on entities (names, postcodes, phone numbers) is mostly a design problem: confirm-back, spelling flows, DTMF for numbers, keyterm boosting, and structured extraction in the backend.

### Cited Findings
- [VERIFIED] Speechmatics: 55+ languages for all STT models, including real-time. Processing in EU, US or AUS ("does not mention UK") — [Speechmatics pricing](https://www.speechmatics.com/pricing)
- [VERIFIED] Deepgram prices Nova-3 Multilingual separately ($0.0058/min PAYG) and Flux Multilingual ($0.0078/min) — [Deepgram pricing](https://deepgram.com/pricing)
- [VERIFIED] Retell's custom LLM can send `digit_to_press`, i.e. DTMF out. DTMF capture from callers was not checked — [Retell LLM WebSocket docs](https://docs.retellai.com/api-references/llm-websocket)

### Inferences
- [INFERENCE] Recommended techniques:
  - Read back phone numbers digit-grouped.
  - Ask for postcodes using the NATO alphabet and validate them against a UK postcode regex or lookup (e.g. the postcodes.io API).
  - Offer a DTMF fallback for phone and DOB.
  - Use STT keyterm prompting for the clinic's dentist names and treatments.
  - Normalise dates in the backend ("next Tuesday" → ISO) and confirm the weekday plus date back to the caller.
- [INFERENCE] Arabic and Dutch quality varies widely by vendor. Run a per-language test set before committing.

### Gaps
- No independent per-language WER data for UK accents or for FR/DE/ES/NL/AR was retrieved.
- Deepgram's per-model language list and keyterm-prompting docs were not opened.
- AssemblyAI and Gladia were not researched.

## 5. Pricing all-in, concurrency, residency, compliance (decision table + cost model)

### Takeaway
All-in costs range from roughly $0.06–0.08/min for a self-built LiveKit stack to about $0.09–0.14/min for managed platforms (Retell, Vapi, ElevenLabs, Deepgram Voice Agent), before LLM choice. Speech-to-speech options (OpenAI Realtime via Retell) cost $0.35/min. EU data residency is enterprise-gated at most vendors: ElevenLabs is Enterprise only, LiveKit region pinning needs Scale, and Deepgram has an EU endpoint.

### Cited Findings
- [VERIFIED] **Retell** ([pricing](https://www.retellai.com/pricing)):
  - Headline "$0.07–$0.31/min". Voice infra $0.055/min.
  - LLM examples: Claude 4.5 Haiku $0.025, GPT 6.1 Terra $0.032, Gemini 3.1 Flash Lite $0.008, Claude 5.5 Sonnet $0.064; "Custom LLM" option.
  - TTS $0.015/min (Cartesia, Minimax, OpenAI and others); ElevenLabs Flash $0.040; ElevenLabs v3 $0.10.
  - Telephony $0.015/min.
  - Speech-to-speech: GPT Realtime 1.5 $0.345/min, GPT Realtime mini $0.07/min.
  - Add-ons: Knowledge Base +$0.005, PII removal +$0.01.
  - Concurrency: 20 included, then $8/concurrency/mo.
  - Compliance: "SOC 2 certified, HIPAA-ready". Custom DPA and BAA on Enterprise.
  - GDPR, ISO and EU residency not mentioned on the pricing page.
- [VERIFIED] **Vapi** ([pricing](https://vapi.ai/pricing)):
  - Platform $0.05/min.
  - Passthrough: Deepgram $0.0095–0.0099, OpenAI LLM $0.0077–0.0452, ElevenLabs $0.0146–0.0238, Twilio inbound $0.008.
  - Concurrency: 4 included (no package), 10 on Core ($29/mo), 30 on Pro ($999/mo minimum). Extra lines $10 each per month.
  - HIPAA add-on $2,000/mo. Data retention 14–180 days by tier.
  - SOC 2, GDPR and EU residency not on the pricing page.
- [VERIFIED] **ElevenLabs Agents** ([API pricing](https://elevenlabs.io/pricing/api)):
  - $0.08/min, burst $0.16/min. Realtime API is $0.08/min plus LLM tokens.
  - Concurrency tiers 4/6/10/20/30/40.
  - Flash/Turbo TTS $0.04 per 1K chars.
  - SOC 2 on Enterprise. HIPAA (BAA) referenced for Scribe Medical.
- [VERIFIED] **ElevenLabs EU residency**:
  - Enterprise-only, as an isolated EU environment (eu.residency.elevenlabs.io).
  - Custom LLMs or post-call webhooks may process data outside the region.
  - Sources: [ElevenLabs data residency docs](https://elevenlabs.io/docs/overview/administration/data-residency); [EU residency blog](https://elevenlabs.io/blog/introducing-european-data-residency)
- [VERIFIED] **Deepgram** ([pricing](https://deepgram.com/pricing)):
  - Voice Agent API Standard $0.075/min (Growth $0.068), Advanced $0.163/min.
  - Nova-3 streaming $0.0048/min, Flux EN $0.0065/min. Aura-2 TTS $0.030 per 1K chars.
  - 150 concurrent STT streams on PAYG. Voice Agent Growth concurrency is 45 in Europe.
  - Dedicated EU endpoint api.eu.deepgram.com.
- [VERIFIED] **LiveKit Cloud** ([pricing](https://livekit.com/pricing)):
  - Plans: Build $0, Ship $50/mo, Scale $500/mo.
  - Agent sessions $0.01/min after included minutes. SIP $0.004/min (Ship).
  - Inference gateway: Nova-3 $0.0048/min, Cartesia Sonic 3 $0.030/min ($0.0225 on Scale), GPT-5.4 mini $0.0030/min, Gemini 3.1 Flash Lite $0.0010/min.
  - Concurrency 5 (Build), 20 (Ship), up to 600 (Scale).
  - SOC 2 Type II report on Scale and Enterprise. Standard DPA on all plans. BAA on Enterprise. Region pinning on Scale and Enterprise.
- [VERIFIED] **Speechmatics** ([pricing](https://www.speechmatics.com/pricing)):
  - Real-time STT: Melia 1 $0.40/hr (~$0.0067/min), Linden 1 (voice agents) $0.30/hr (~$0.005/min), Enhanced $0.80/hr.
  - TTS $0.011 per 1K chars (first 1M free).
  - 50 concurrent sessions self-serve.
  - SOC 2 Type II, ISO 27001:2022, GDPR, HIPAA. On-prem on Enterprise.
- [VERIFIED] **OpenAI Realtime**: the pricing page fetched did not show Realtime token prices. Via Retell it is $0.345/min (GPT Realtime 1.5) or $0.07/min (mini) — [Retell pricing](https://www.retellai.com/pricing)

### Decision table [INFERENCE, built from the verified figures above]

| Option | Indicative all-in $/min (UK inbound, mid LLM) | ≈ GBP / EUR per min | Bring own LLM/backend | EU residency | Concurrency (entry) | Lock-in | Fit for DentAI |
|---|---|---|---|---|---|---|---|
| Retell (Retell LLM + Cartesia-class TTS + Retell telephony) | 0.055+0.025+0.015+0.015 = **~$0.11** | £0.087 / €0.10 | Yes: Custom LLM WebSocket (Retell connects to our server per call) | Not stated; Enterprise custom DPA | 20 incl., $8/mo each extra | Medium | Strong for fast MVP; custom LLM keeps triage/RAG in FastAPI |
| Retell + Custom LLM + BYO Twilio SIP | 0.055+0.015 TTS+0.01 Twilio + own LLM (~0.005–0.02) = **~$0.085–0.10** | £0.07–0.08 / €0.08–0.09 | Yes | Not stated | 20 | Low–Medium | Strongest managed option for us; assumes the custom LLM slot is not charged |
| Vapi (Deepgram + GPT-class + ElevenLabs + Twilio) | 0.05+0.0097+0.0077–0.045+0.015–0.024+0.008 = **~$0.09–0.14** | £0.07–0.11 / €0.08–0.13 | Yes: OpenAI-compatible custom-llm URL | Not stated | 4 (PAYG), 10 Core | Medium | Good; very low default concurrency, HIPAA add-on $2k/mo |
| ElevenLabs Agents | 0.08 + LLM tokens (~0.005–0.02) + Twilio 0.01 = **~$0.095–0.11** | £0.075–0.09 / €0.09–0.10 | Yes (custom LLM), but it may leave the EU region | EU isolated env, Enterprise only | 4–40 tiers | Medium | Best voices/multilingual; residency needs Enterprise |
| Deepgram Voice Agent API | 0.075 + Twilio 0.01 = **~$0.085** (BYO LLM variants cheaper) | £0.067 / €0.078 | BYO LLM variant | EU endpoint | 45 (Europe, Growth) | Medium | Credible cheaper managed STT+TTS bundle |
| OpenAI Realtime (S2S, via Retell) | **~$0.42** (0.345+0.055+0.015); mini ~$0.14 | £0.33 / €0.39 | Tools only; the model is the brain | n/a | — | High | Too expensive; weak fit with our RAG and triage pipeline |
| LiveKit Cloud Agents + Twilio SIP + Nova-3 + small LLM + Cartesia | 0.01 session + 0.004 SIP + 0.01 Twilio + 0.0048 STT + 0.003–0.02 LLM + 0.03 TTS = **~$0.06–0.08** | £0.05–0.065 / €0.055–0.075 | Full control (Python agent calls FastAPI directly) | Region pinning on Scale ($500/mo) | 20 (Ship) | Low | Best unit economics and control; more engineering |
| Self-hosted LiveKit or Pipecat on EU VM + Speechmatics/Deepgram EU + Speechmatics TTS | ~0.01 Twilio + 0.005–0.007 STT + LLM + TTS (~0.01–0.03) + compute = **~$0.04–0.07** | £0.03–0.055 / €0.04–0.065 | Full | Full (our infra + EU endpoints) | Own scaling | Lowest | Best for GDPR and data control at scale; highest ops burden |

Cost-model notes [INFERENCE]:
- TTS per-minute equivalents assume the agent speaks about 40–50% of call time, roughly 400–600 characters per call-minute. At $0.03 per 1K chars (Aura-2) that is about $0.012–0.018 per call-minute. At ElevenLabs $0.04 per 1K it is about $0.016–0.024.
- Retell and LiveKit quote TTS per minute directly.
- A typical dental receptionist call of ~3 min costs about $0.20–0.40 on managed platforms and about $0.15–0.25 self-built. At 500 calls/clinic/month that is about $100–200 per clinic per month managed.
- Fixed costs: concurrency add-ons, UK number $3.50/mo/clinic, and platform plan fees (Vapi Core $29, LiveKit Ship $50 / Scale $500).
- Retell lists telephony at $0.015/min but its own estimator shows $0.00 for telephony. Treat this as a conflict and confirm with Retell.

### Inferences
- [INFERENCE] Healthcare-adjacent data (dental triage) is UK GDPR special-category health data. Prefer vendors that sign a DPA with UK International Data Transfer Addendum/SCCs, and use EU endpoints (Deepgram EU, Speechmatics EU, ElevenLabs EU env). Disable or short-retain recordings on the platform side and store recordings in our own EU bucket.
- [INFERENCE] Recommended path:
  - MVP: Retell or Vapi with Custom LLM pointing at the existing FastAPI orchestrator, plus BYO Twilio UK numbers via SIP. This gives fastest time to market and keeps triage and RAG logic portable.
  - At scale (>~50k min/month) or for strict residency: migrate to LiveKit Agents (or Pipecat) with the same FastAPI brain, Twilio/Telnyx SIP and EU STT/TTS endpoints.
  - Keeping the "brain" in FastAPI behind a stable interface means changing the voice vendor is a transport swap, not a rewrite.

### Gaps
- Synthflow, Bland, Vonage and Plivo pricing were not retrieved.
- Gemini Live and OpenAI Realtime direct token pricing were not retrieved. The OpenAI pricing page fetched showed ChatGPT plans only.
- Cartesia's own pricing page was not opened; only the LiveKit-resold price is shown.
- Whether Retell charges an LLM fee for Custom LLM was not stated explicitly.
- The GDPR/DPA terms, sub-processor lists and data-region options for Retell and Vapi were not retrieved from their trust or legal pages.
- No live FX rate was used.

## 6. Vendor lock-in: custom LLM / backend integration

### Takeaway
Both Retell and Vapi let us keep our FastAPI orchestrator as the brain. Retell opens a per-call WebSocket to our server with turn events. Vapi calls an OpenAI-compatible `/chat/completions` endpoint we host. ElevenLabs also supports a custom LLM, but that can break EU residency guarantees.

### Cited Findings
- [VERIFIED] Retell's Custom LLM WebSocket:
  - Retell connects to `{our-endpoint}/{call_id}` and sends `update_only` (live transcript and turn-taking), `response_required` and `reminder_required` (with `response_id`), and `ping_pong`.
  - We stream responses with `content_complete`. Newer response_ids supersede old ones.
  - Tool-call events are only for bookkeeping in the transcript (we execute the tools ourselves).
  - Retell recommends its own single-prompt or flow agents because they "get new features first".
  - Source: [Retell LLM WebSocket docs](https://docs.retellai.com/api-references/llm-websocket)
- [THIRD-PARTY / docs via search] Vapi's `"provider": "custom-llm"` setting with a `url` accepts any OpenAI-compatible endpoint (streaming recommended). Vapi appends `/chat/completions` and supports a bearer credential via `/credential` — [Vapi custom LLM docs](https://docs.vapi.ai/customization/custom-llm/using-your-server); [Vapi custom LLM](https://docs.vapi.ai/assistants/custom-llm)
- [VERIFIED] ElevenLabs EU residency docs warn that Custom LLMs requiring out-of-region processing, and post-call webhooks, may process data outside the jurisdiction — [ElevenLabs data residency](https://elevenlabs.io/docs/overview/administration/data-residency)

### Inferences
- [INFERENCE] With Retell's protocol, our server owns turn content and tool execution, so lock-in is mainly in telephony features (transfer, numbers) and voice config. Vapi's OpenAI-compatible approach is more portable: the same endpoint can serve LiveKit or Pipecat via an OpenAI LLM plugin.
- [INFERENCE] Build a thin adapter layer in FastAPI (`/voice/retell-ws`, `/voice/openai-compatible`), with the triage and RAG core shared across them.

### Gaps
- Pipecat's docs and its recent Smart Turn model were not reviewed.
- Hacker News and Reddit practitioner reports were not gathered within the budget.
