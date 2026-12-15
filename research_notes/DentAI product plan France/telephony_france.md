# Telephony and French-Language Voice AI for an AI Receptionist in France (dental practices first)

Scope: France-specific additions to the earlier UK/EU note (`../DentAI product plan Europe UK/telephony_voice.md`). Generic platform comparisons, Retell/Vapi/LiveKit base pricing and the custom-LLM integration detail are NOT repeated here; they are referenced where needed.

Labels: **[VERIFIED]** = read on the official vendor or regulator page in this session (Dec 2026). **[VENDOR CLAIM]** = a vendor's own marketing or benchmark. **[SEARCH SNIPPET]** = seen in a search summary of an official page, page not opened in full. **[THIRD-PARTY]** = press, community or aggregator. **[INFERENCE]** = my reasoning.

FX: no live rate was fetched. For conversions I use **1 USD ≈ €0.88** as a working assumption [INFERENCE]; re-check before quoting customers. Vendor prices are shown in their native currency first.

---

## 1. French phone numbers, identity rules, forwarding, SIP trunks, caller-ID authentication (MAN) and SMS sender rules

### Takeaway
DentAI does not need to replace the practice's number. The practice keeps its Orange/SFR/Bouygues/Free line and sets conditional forwarding (no answer `*61*`, busy `*69*`) to a French geographic (01–05) or 09 number that DentAI holds at Twilio (or OVHcloud). Getting French numbers at Twilio needs a French business address and a K-bis/SIREN. Inbound AI answering is an allowed use, but automated outbound calling is prohibited on standard local/09 numbers. The MAN (STIR/SHAKEN-based caller authentication, generalised from Oct 2024) means some forwarded calls may arrive with the caller ID masked. DentAI also cannot present the practice's own number on outbound calls without formal display delegation. SMS to patients must use a registered alphanumeric sender (AF2M process, tighter rules from 1 March 2026) because French operators block A2P SMS from mobile numbers.

### Cited Findings

**Numbering and number availability (Twilio)**
- [VERIFIED] Twilio France has these number types:
  - Local (+331 to +335): voice only, no SMS.
  - Mobile (+336, +3373–3378): voice and SMS.
  - National/"polyvalent" (+339).
  - Verified Polyvalent Numbers (NPV).
  - Source: [Twilio France regulatory guidelines](https://www.twilio.com/en-us/guidelines/fr/regulatory)
- [VERIFIED] Twilio's requirements for Local (+331–5) numbers:
  - Address must be in France. "a PO Box is not acceptable where a local address is required."
  - Businesses must provide an Extrait K-bis showing the authorised representative, proof of local address, the RCS or SIREN/SIRET number, a website, and the representative's name and email.
  - Individuals must provide ID and proof of a French address.
  - Source: [Twilio France regulatory](https://www.twilio.com/en-us/guidelines/fr/regulatory)
- [VERIFIED] Allowed and prohibited uses on Twilio Local and National (+339) numbers:
  - Allowed: "Manual or preview outbound calling" and "dial-based interpersonal communication".
  - Prohibited: emergency services, "automated outbound calling", and sales/telemarketing.
  - Source: [Twilio France regulatory](https://www.twilio.com/en-us/guidelines/fr/regulatory)
- [VERIFIED] Twilio Mobile (06/07) numbers are for "one natural person reaching one individual at a time". A2P messaging, automated outbound calling, one-way traffic and M2M are prohibited. NPV numbers are the type that allows automated outbound calling and telemarketing, as long as inbound is enabled. Certain +339 technical sub-ranges (+3393903, +3393920, +3393924) allow A2P SMS and inbound two-way calling — [Twilio France regulatory](https://www.twilio.com/en-us/guidelines/fr/regulatory)
- [SEARCH SNIPPET] Twilio porting and telemarketing:
  - Geographic (+331–5) and +339 numbers can be ported in; port-ins of mobile numbers (+336/+337) are "currently paused".
  - A new French telemarketing law requiring prior consent takes effect 11 August 2026.
  - Sources: [Twilio France porting](https://twilio.com/guidelines/fr/porting); [Twilio France regulatory](https://twilio.com/guidelines/fr/regulatory)
- [VERIFIED] OVHcloud sells geographic (local) and national (non-geographic) numbers in France, Belgium, Switzerland and the UK as part of its SIP trunk / VoIP offers — [OVHcloud SIP trunk (search summary)](https://www.ovhcloud.com/fr/phone/sip-trunk/). OVHcloud's identity requirements were not retrieved.
- Telnyx and Vonage France number rules were not retrieved (see Gaps).

**Forwarding from the practice's existing line (renvoi d'appel)**
- [THIRD-PARTY] Fixed-line forwarding codes (Orange, SFR, Bouygues Bbox, Freebox):

  | Forwarding type | Activate | Deactivate |
  |---|---|---|
  | Immediate | `*21*numéro#` | `#21#` |
  | On no answer | `*61*numéro#` | `#61#` |
  | On busy | `*69*numéro#` | `#69#` |

  - Free accepts a delay of 5–20 s: `*61*numéro*secondes#`.
  - Forwarding can also be set from the operator's customer area.
  - Source: [Selectra, renvoi fixe](https://selectra.info/telecom/actualites/marche/renvoi-appel-fixe-vers-mobile-codes-cout)
- [THIRD-PARTY] Who pays for a forwarded call:
  - The forwarded leg is a second call, billed to the line holder (the practice), not the caller. It is free if the plan includes calls to that destination.
  - Free charges €0.05/min for any forwarded call on a Freebox.
  - Orange charges €0.111 TTC per activation.
  - Source: [Selectra](https://selectra.info/telecom/actualites/marche/renvoi-appel-fixe-vers-mobile-codes-cout)
- [THIRD-PARTY] No-answer delay on mobile lines:
  - Orange: fixed at 20 s and not modifiable ("la commande est acceptée mais non prise en compte").
  - SFR/RED and Bouygues: up to 30 s.
  - Free: 5–20 s.
  - Sources: [Selectra, délai sonnerie](https://selectra.info/telecom/actualites/marche/delai-sonnerie-avant-repondeur-code-operateur); [Orange community](https://communaute.orange.fr/t5/utiliser-mon-mobile/Augmenter-le-nombre-de-sonnerie-avant-le-transfert-vers/m-p/139259)
- [VERIFIED/vendor docs exist] ElevenLabs publishes a French-language guide on forwarding calls to its AI reception numbers — [ElevenLabs call forwarding (FR)](https://elevenlabs.io/docs/fr/reception-ai/phone-numbers/call-forwarding)
- Cloud PBX forwarding rules (Ringover, Aircall, Keyyo, OnOff) were not retrieved (see Gaps).

**SIP trunking**
- [VERIFIED] Twilio France inbound connectivity:
  - SIP interface and BYOC trunking: $0.0040/min in each direction.
  - SIP REFER (transfer): $0.10 per refer.
  - Source: [Twilio Voice pricing France](https://www.twilio.com/en-us/voice/pricing/fr)
- [SEARCH SNIPPET] OVHcloud SIP Trunk:
  - Setup fee €9.99 HT; €4 HT/month (€4.80 TTC) per simultaneous channel; per-second billing.
  - A "Carrier SIP Trunk" offer gives volume-tiered rates with a fixed monthly fee.
  - Source: [OVHcloud SIP trunk](https://www.ovhcloud.com/fr/phone/sip-trunk/); [OVHcloud Carrier SIP Trunk](https://www.ovhcloud.com/fr/phone/carrier-sip-trunk/). A direct fetch of the page did not render the price table, so this is unconfirmed.

**ARCEP caller-ID authentication (MAN)**
- [VERIFIED] What the MAN is and when it applies:
  - It is based on STIR/SHAKEN. Operators get certificates from the APNF, sign their customers' calls, and are responsible for the legitimacy of the caller number.
  - Legal basis: the Naegelen law of 24 July 2020; obligations in force since 25 July 2023.
  - Source: [ARCEP fiche opérateurs](https://www.arcep.fr/mes-demarches-et-services/acteurs-regules/operateurs-telecoms/fiches-pratiques/authentification-numeros-telephone-fixe-ou-mobile-que-faire-en-tant-que-operateur-telephonique.html)
- [VERIFIED] Rollout dates:
  - Progressive generalisation began in October 2024.
  - From 1 January 2026, French mobile numbers on calls from abroad that cannot be authenticated must be masked.
  - On 29 January 2026, ARCEP opened an administrative investigation of all number-holding operators about spoofing (Decision n° 2026-0113-RDPI).
  - Source: [ARCEP communiqué 29/01/2026](https://www.arcep.fr/actualites/actualites-et-communiques/detail/n/protection-des-consommateurs-290126.html)
- [VERIFIED] Attestation levels and what happens to failing calls:
  - Level A is required. Levels B and C are "insufficient".
  - Transit and terminating operators must cut calls that lack authentication; B/C calls are being phased out under sector rules.
  - Calls presenting a French mobile number may be masked instead of cut.
  - Unauthenticated calls from abroad presenting French fixed numbers (01–05, 09) must be cut; there is no masking option.
  - Source: [ARCEP fiche](https://www.arcep.fr/mes-demarches-et-services/acteurs-regules/operateurs-telecoms/fiches-pratiques/authentification-numeros-telephone-fixe-ou-mobile-que-faire-en-tant-que-operateur-telephonique.html)
- [VERIFIED] Presenting numbers you do not hold:
  - The originating operator must ensure the customer is the number's assignee or has its explicit prior authorisation.
  - Customers may present only numbers on an operator-enforced authorised list.
  - Display delegation goes through an APNF inter-operator process.
  - Mobile numbers cannot be presented from fixed-line systems, and the updated numbering plan bans delegating mobile numbers for display.
  - Source: [ARCEP fiche](https://www.arcep.fr/mes-demarches-et-services/acteurs-regules/operateurs-telecoms/fiches-pratiques/authentification-numeros-telephone-fixe-ou-mobile-que-faire-en-tant-que-operateur-telephonique.html)
- [VERIFIED] Forwarding: if forwarding or equipment prevents passing on authentication data, ARCEP recommends the operator mask the caller ID, keep the original signature, document the technical reasons, and inform ARCEP — [ARCEP fiche](https://www.arcep.fr/mes-demarches-et-services/acteurs-regules/operateurs-telecoms/fiches-pratiques/authentification-numeros-telephone-fixe-ou-mobile-que-faire-en-tant-que-operateur-telephonique.html)
- [VERIFIED] Call centres may be assigned NPV numbers in the 01–05 or 09 ranges. For telemarketing, the number must belong to the client, and one number cannot serve several clients at the same time — [ARCEP fiche](https://www.arcep.fr/mes-demarches-et-services/acteurs-regules/operateurs-telecoms/fiches-pratiques/authentification-numeros-telephone-fixe-ou-mobile-que-faire-en-tant-que-operateur-telephonique.html)
- [VERIFIED] ARCEP's MAN page has no rule specific to 09 VoIP numbers; they are treated as fixed numbers — same source.

**SMS sender rules and price**
- [THIRD-PARTY/aggregator support pages] Sender types in France:
  - All French mobile operators contractually prohibit A2P from mobile numbers, so businesses must use an alphanumeric sender ID or a short code — [Twilio support (search summary)](https://support.twilio.com/hc/en-us/articles/223133827-Limitations-on-sending-SMS-to-French-mobile-numbers)
  - Alphanumeric senders must follow the AF2M Business Messaging Charter — [Vonage France SMS](https://api.support.vonage.com/hc/en-us/articles/204017483-France-SMS-Features-and-Restrictions)
- [THIRD-PARTY] Sender registration:
  - Registration is via an LOA submitted through AF2M, with templates and website — [Twilio: register alphanumeric sender ID in France](https://support.twilio.com/hc/en-us/articles/36973882933787-How-to-Register-an-Alphanumeric-Sender-ID-in-France)
  - From 1 March 2026, rules are tightened and special characters are banned — [LINK Mobility](https://www.linkmobility.com/news/france-updates-sms-sender-id-requirements-from-march-2026)
  - Conflict: Telnyx, Sinch and OpenMarket pages say "no registration required". These look outdated — [Telnyx France SMS](https://support.telnyx.com/en/articles/6531603-france)
- [VERIFIED] Twilio SMS prices for France:
  - Outbound: $0.0798 per segment (≈ €0.070) for both international long codes and alphanumeric senders.
  - Inbound: $0.0075 per segment.
  - Alphanumeric senders are one-way: no replies.
  - Source: [Twilio SMS pricing France](https://www.twilio.com/en-us/sms/pricing/fr)

### Inferences
- [INFERENCE] Recommended topology for v1:
  - The practice keeps its number. It sets `*61*` (no answer) and `*69*` (busy) to a DentAI-held French geographic number (ideally in the practice's own zone, e.g. 01 for Île-de-France, so the forwarded leg stays within "appels vers fixes" in most pro plans) or an 09 number.
  - For out-of-hours, the practice sets `*21*` (immediate) or a schedule in its cloud PBX.
  - Expect a no-answer delay of ~20 s on Orange.
- [INFERENCE] Number ownership. DentAI (a French entity or a French address with K-bis) would own a pool of numbers, one per practice. This is simpler than collecting a K-bis from every practice. If a practice wants the AI to be its main published number, port its geographic number into Twilio or OVHcloud instead.
- [INFERENCE] MAN impact on inbound. Caller ID on a forwarded call may be masked when the practice's operator cannot pass on the signature. The agent must not depend on caller ID to identify the patient. It should always confirm the call-back number verbally, read back in pairs ("zéro six, douze, trente-quatre…").
- [INFERENCE] MAN impact on outbound. Call-backs and transfers from Twilio may only present a number DentAI holds; presenting the practice's number needs APNF display delegation via the operator. A warm transfer back to the practice should use SIP REFER or a bridged dial to the practice's direct line. Recall-reminder robocalls should not run on standard local/09 numbers, because "automated outbound calling" is prohibited there; they need NPV numbers.
- [INFERENCE] SMS. Use a registered alphanumeric sender per practice (e.g. "CabDrMartin") for confirmations. Because these senders are one-way, any reply path must say "répondez par appel" or use a link. Budget about €0.07 per SMS segment at Twilio. French accents can force UCS-2 encoding and shorten segments to 70 characters, so keep templates in GSM-7 where possible.

### Gaps
- Telnyx and Vonage France number prices and KYC rules were not retrieved. The Telnyx public pricing page shows no France rows; its pricing API or sales would be needed.
- OVHcloud SIP trunk per-minute rates and number identity requirements were not confirmed; the page did not render.
- Keyyo, Ringover, Aircall and OnOff forwarding features (conditional forwarding to external numbers, cost per forwarded minute) were not researched.
- Whether Twilio is itself an MAN-signing operator for French numbers, and what attestation level its French-CLI calls get, was not found. Ask Twilio before relying on outbound calls from French numbers.
- I did not verify whether Twilio's +339 numbers are the same as ARCEP's "09" VoIP range in every sub-range.

---

## 2. Costs: inbound per minute, number fees, SMS (France)

### Takeaway
On Twilio France, a forwarded inbound call costs about $0.010/min plus $1.35/month per local number. If calls come in over SIP/BYOC, add $0.004/min. OVHcloud is the main French alternative, at €4 HT per channel per month on its SIP trunk. SMS to French mobiles is about $0.08 per segment at Twilio. Telecom is therefore a small part of the per-minute cost (≈ €0.01–0.015/min). Speech, TTS and platform fees dominate.

### Cited Findings
- [VERIFIED] Twilio France voice prices:
  - Local number: $1.35/month.
  - Inbound to a local number: $0.0100/min.
  - Inbound via browser/app, SIP interface or BYOC: $0.0040/min.
  - Outbound to French fixed lines: $0.0187/min.
  - Outbound to French mobiles from domestic carriers: $0.1603/min ($0.0404 when calling from the EEA).
  - Prices on the page are in "$", presumably USD.
  - Source: [Twilio Voice pricing France](https://www.twilio.com/en-us/voice/pricing/fr)
- [VERIFIED] Twilio's France voice pricing page does not list prices for mobile, national (+339) or toll-free numbers — same source.
- [VERIFIED] Twilio SMS to France: $0.0798 per segment outbound, $0.0075 inbound — [Twilio SMS pricing France](https://www.twilio.com/en-us/sms/pricing/fr)
- [VERIFIED] Telnyx publishes no France-specific prices on its public page. Its generic "local numbers from $1/month" and "SMS from $0.004/part" are not France rates — [Telnyx numbers pricing](https://telnyx.com/pricing/numbers/fr)
- [SEARCH SNIPPET] OVHcloud SIP Trunk: €9.99 HT setup, €4 HT/month per channel, per-second billing — [OVHcloud SIP trunk](https://www.ovhcloud.com/fr/phone/sip-trunk/)
- [THIRD-PARTY] The practice pays for the forwarded leg: €0 if included in its plan; €0.05/min on Freebox — [Selectra](https://selectra.info/telecom/actualites/marche/renvoi-appel-fixe-vers-mobile-codes-cout)

### Inferences
- [INFERENCE] Telecom per inbound minute on Twilio ≈ $0.010 PSTN (+ $0.004 if handed to a SIP platform such as LiveKit, Vapi or Retell over BYOC) ≈ **€0.009–0.012/min**.
- [INFERENCE] Fixed telecom cost per practice ≈ €1.2/month for the number plus SMS. At 150 SMS per month (confirmations and reminders), that is ≈ €10.5/month in SMS, which can be more than the number cost. Price SMS into the subscription.
- [INFERENCE] OVHcloud's per-channel pricing (€4/channel/month) fits a pooled trunk. For ~10 concurrent calls across many practices it costs ≈ €40/month plus minutes. It keeps the telco in France, which helps the "souveraineté" sales story. Twilio is easier to automate per practice.

### Gaps
- Vonage France prices, Telnyx France per-minute and number prices, OVHcloud per-minute inbound and outbound rates, and Twilio +339 and mobile number monthly fees were not retrieved.

---

## 3. French speech recognition and TTS quality

### Takeaway
There is no neutral, telephony-grade French benchmark covering all the main vendors. The available numbers are vendor-published or come from read-speech sets.
- Gladia (Paris) is the French specialist. It reports 18% WER on real customer French calls and 4.4% on FLEURS read speech.
- Deepgram Nova-3 French, Voxtral and Kyutai's FR/EN streaming STT are credible alternatives.
- For TTS, ElevenLabs, Cartesia, Voxtral TTS and Kyutai TTS all support French, but no independent French TTS comparison was found.

Plan a DentAI in-house eval of 50–100 recorded French dental calls. Score entity accuracy on names, dates and phone numbers in pairs, not just WER.

### Cited Findings
- [VENDOR CLAIM] Gladia French WER: 18% on real customer audio (human-annotated), 8.7% on Common Voice accented speech, 4.4% on FLEURS read speech. It reports GDPR, HIPAA, SOC 2 Type 2 and ISO 27001, and offers cloud, VPC, on-prem and air-gapped deployment. HDS is not mentioned — [Gladia French page](https://www.gladia.io/product/languages/french)
- [VENDOR CLAIM] Gladia Solaria-3:
  - Claims #1 across English and core European languages versus AssemblyAI, ElevenLabs, Deepgram, Mistral and Speechmatics.
  - Claims an 18% relative French WER reduction versus Solaria-1.
  - Sources: [Gladia Solaria-3](https://www.gladia.io/solaria-3); [Gladia European languages blog](https://www.gladia.io/blog/european-language-speech-to-text-evaluating-coverage-and-accuracy)
- [VERIFIED via pricing page summary] Gladia pricing:
  - Self-serve real-time: €0.68/hour (≈ €0.0113/min).
  - Async: Solaria-3 €0.16/hour; Solaria-1 €0.27/hour.
  - Page dated 2026-11-03.
  - Sources: [Gladia pricing](https://www.gladia.io/pricing.md); [usagepricing record of Oct 2026 euro repricing](https://www.usagepricing.com/blueprint/activity/gladia-2026-10-15-self-serve-euro-repricing)
  - Sources disagree on whether Solaria-3 is real-time or async-only.
- [VENDOR CLAIM] Deepgram Nova-3 French:
  - French streaming WER improved about 14.26% (relative) versus Nova-2; no absolute WER is given.
  - Nova-3 Multilingual later improved streaming mean WER by about 21%.
  - Sources: [Deepgram: Nova-3 adds French](https://deepgram.com/learn/deepgram-expands-nova-3-with-spanish-french-and-portuguese-support); [Deepgram multilingual WER update](https://deepgram.com/blog/nova-3-multilingual-major-wer-improvements-across-languages.md)
  - Its benchmark page claims 13.44% streaming WER (multilingual, 20 languages) versus 18.45% for the best competitor, with no French breakout — [Deepgram benchmarks](https://www.deepgram.com/benchmarks)
- [VERIFIED] Mistral Voxtral: Voxtral Mini Transcribe Realtime 3 costs $0.008/min. Voxtral Mini TTS 3 costs $13 per million characters (≈ $0.013 per 1K chars) — [Mistral API pricing](https://docs.mistral.ai/inference/pricing?currency=eur)
  - Conflict: another Mistral page lists TTS at $0.016 per 1K chars — [Mistral pricing](https://mistral.ai/pricing/api/)
- [VENDOR CLAIM] Kyutai (Paris non-profit lab):
  - Open-sourced Unmute plus Kyutai STT `stt-1b-en_fr` (English/French, ~500 ms delay, built-in semantic VAD) and Kyutai TTS (English/French, streams text in).
  - Unmute wraps any text LLM through vLLM or OpenRouter.
  - Sources: [Kyutai STT](https://kyutai.org/stt); [Kyutai TTS/Unmute open source](https://kyutai.org/2025/07/03/tts-unmute-open-source.html); [Kyutai Unmute](https://kyutai.org/2025/05/22/unmute.html)
  - [THIRD-PARTY] TTS latency ~450–750 ms on L40S — [Mintlify Unmute docs](https://www.mintlify.com/kyutai-labs/unmute). French press says performance is still "poorly documented" — [Frenchweb](https://www.frenchweb.fr/apres-moshi-kyutai-lance-unmute-la-voix-libre-des-ia/454954)
- [VERIFIED] Open ASR Leaderboard (Hugging Face):
  - Has a multilingual track that scores French on FLEURS, MLS and CoVoST-2, ranked by WER, with RTFx for speed.
  - These are read or clean speech sets, not 8 kHz telephone audio.
  - Current French figures were not extracted.
  - Sources: [Open ASR Leaderboard paper](https://arxiv.org/html/2510.06961v3); [leaderboard constants](https://huggingface.co/spaces/hf-audio/open_asr_leaderboard/blob/main/constants.py)
- [THIRD-PARTY] Independent benchmarks lack French:
  - Artificial Analysis' streaming STT benchmark (June 2026) is English-focused, with no Nova-3 French — [Artificial Analysis](https://artificialanalysis.ai/ja/articles/new-streaming-speech-to-text-benchmark-aa-wer-streaming)
  - AssemblyAI's benchmark covers French-accented English, not French — [AssemblyAI benchmarks](https://www.assemblyai.com/benchmarks)
  - A 2025 paper benchmarks large multilingual models on Québec French; this is useful for accents, but it is not metropolitan French — [arXiv 2508.21193](https://arxiv.org/html/2508.21193v1)
- [VENDOR CLAIM] ElevenLabs says its agents work "dans plus de 90 langues" — [ElevenLabs FR healthcare](https://elevenlabs.io/fr/agents/healthcare). No French TTS quality benchmark was found for ElevenLabs or Cartesia.

### Inferences
- [INFERENCE] French-specific accuracy risks for a dental receptionist:
  1. **Phone numbers** are spoken in pairs ("zéro six, douze, trente-quatre, cinquante-six, soixante-dix-huit"), with vigesimal forms (soixante-dix, quatre-vingt-douze). STT may output words or merged digits. Normalise in FastAPI: parse pairs, validate 10 digits starting with 0, and read back in pairs.
  2. **Dates** come as "le mardi 3", "dans quinze jours", "fin de matinée". Resolve relative dates server-side, with the Europe/Paris timezone.
  3. **Surnames** (Breton, Maghrebi, Portuguese and other origins) need spelling. Ask "pouvez-vous l'épeler ?" and support the French spelling alphabet ("A comme Anatole").
  4. **Regional and older-speaker accents** and noisy mobiles.

  Use keyterm or custom-vocabulary features (Deepgram keyterm prompting, Gladia custom vocabulary) for the practice's dentist names and dental terms (détartrage, couronne, dévitalisation, mutuelle, tiers payant, carte Vitale).
- [INFERENCE] Shortlist for a bake-off:
  - STT: Gladia real-time (French specialist, French company, ≈ €0.011/min); Deepgram Nova-3 FR (≈ $0.0048/min, EU endpoint); Voxtral Realtime ($0.008/min, EU inference option); Kyutai stt-1b-en_fr (self-host, sovereignty).
  - TTS: ElevenLabs Flash (best French voices by reputation, not verified); Cartesia; Voxtral TTS (cheap, EU); Kyutai TTS (self-host).

### Gaps
- No independent French WER figures on telephone-band audio for Deepgram, Gladia, Speechmatics, AssemblyAI, Azure or Google.
- Speechmatics, AssemblyAI, Azure and Google French accuracy and pricing were not refreshed in this round; Speechmatics pricing is in the UK/EU note.
- No French TTS MOS or preference benchmark was found.
- I did not find any measurement of digit-pair or name accuracy in French.

---

## 4. Platforms for French: language support, EU/HDS hosting, custom LLM

### Takeaway
For France, residency and HDS matter more than in the UK.
- **Retell**: no EU hosting today. Weak fit for French health data.
- **Vapi**: has a real EU region (Frankfurt; `api.eu.vapi.ai`, `sip.eu.vapi.ai`), but it requires the "Premier Success Package" (sales-priced).
- **ElevenLabs Agents**: claims HIPAA and **HDS** certification and EU data residency. EU residency is Enterprise-only, per the UK/EU note.
- **Self-hosted LiveKit or Pipecat on an HDS-certified French host**: the cleanest path to sovereignty, and it keeps the FastAPI orchestrator as the brain.

### Cited Findings
- [THIRD-PARTY: Retell community/docs via search] Retell "does not currently operate services within the EU", and full EU data residency is not supported or planned — [Retell community: NIS2 and EU residency](https://community.retellai.com/t/retell-nis2-is-full-eu-data-residency-actually-possible/2541); [Retell community: data residency](https://community.retellai.com/t/data-residency-eu-canada-etc/3818.md)
- [VERIFIED] Vapi EU region:
  - Separate isolated environment at `dashboard.eu.vapi.ai`, `api.eu.vapi.ai`, `sip.eu.vapi.ai`.
  - Webhooks and tool calls come from six fixed EU IPs.
  - "EU access requires the Premier Success Package."
  - Source: [Vapi EU region docs](https://docs.vapi.ai/security-and-privacy/eu-region)
  - [THIRD-PARTY] Vapi support answers conflict on whether all media and orchestration stays in the EU, and recommend BYO provider keys — [Vapi support thread](https://support.vapi.ai/t/33109014/eu-vs-us-data-storage-processing)
- [VENDOR CLAIM] ElevenLabs Agents:
  - Claims "Certifié HIPAA et HDS", SOC 2, ISO 27001, RGPD, PCI DSS.
  - Data residency options in the US, Europe and India.
  - Source: [ElevenLabs FR healthcare agents](https://elevenlabs.io/fr/agents/healthcare)
  - The UK/EU note recorded that EU residency is Enterprise-only and that custom LLMs may leave the region.
- [THIRD-PARTY] A French dental-AI guide states that call recordings and summaries are health data, so HDS hosting is "obligatoire". It lists the French dental practice software Julie, Veasy and LOGOSw as integration targets — [AInora guide (FR)](https://ainora.lt/fr/blog/agent-vocal-cabinet-dentaire-2026)
- [THIRD-PARTY] Dental AI receptionists marketed in French: CloudTalk (dental AI answering), JustCall listicles — [CloudTalk dentaire](https://www.cloudtalk.io/fr/service-de-repondeur-ia-dentaire/); [JustCall](https://justcall.io/fr/blog/meilleurs-receptionnistes-ia-cabinets-dentaires.html)
- [VENDOR CLAIM] OVHcloud AI Endpoints:
  - Runs on OVHcloud's European infrastructure; launched from the Gravelines datacenter.
  - Its catalogue includes Gladia Solaria-3 STT, Whisper and NVIDIA Riva TTS, as well as Mistral, Llama, Qwen and gpt-oss LLMs.
  - Sources: [OVHcloud AI Endpoints launch](https://corporate.ovhcloud.com/en/newsroom/news/ai-endpoints/); [AI Endpoints catalogue](https://www.ovhcloud.com/en/public-cloud/ai-endpoints/catalog/)
- [VENDOR CLAIM] Kyutai Unmute is open source and accepts any text LLM through vLLM or OpenRouter, so it could sit in front of our FastAPI brain — [Kyutai Unmute](https://kyutai.org/2025/05/22/unmute.html)

### Inferences
- [INFERENCE] Under the Code de la santé publique (art. L.1111-8), hosting health data on behalf of practices requires an HDS-certified host. DentAI stores triage notes, transcripts and recordings, so the storage and processing layer should be on an HDS host (OVHcloud, Scaleway or Outscale are the usual French choices; their certification scope was not verified in this round), or recordings should be disabled. Retell (US-only) is therefore a poor fit for France. Vapi EU or ElevenLabs (with HDS claim and Enterprise EU residency) are the managed options. LiveKit or Pipecat self-hosted on an HDS host is the sovereign option.
- [INFERENCE] The custom-LLM approach from the UK/EU note still applies: Vapi uses an OpenAI-compatible `custom-llm` URL; LiveKit and Pipecat call FastAPI directly. In France, the FastAPI orchestrator plus LLM should run on the same HDS host as the voice pipeline. This avoids the "custom LLM leaves the EU region" caveat that applies to ElevenLabs.
- [INFERENCE] French CPaaS and call-centre vendors (Ringover, Aircall, Diabolocom, Allo, Keyyo) could be distribution or forwarding partners rather than the AI stack. I found nothing on their AI-agent APIs.

### Gaps
- No primary information was found on Allo, Ringover AI, Diabolocom, Keyyo or OnOff AI agents, HDS status or APIs.
- The HDS certificate scope (which services and sites) for OVHcloud Public Cloud and AI Endpoints, Scaleway Generative APIs, ElevenLabs, Gladia and LiveKit Cloud was not verified on the official ANS HDS list. This must be checked at esante.gouv.fr.
- Retell's French language quality was not researched.
- Vapi Premier package pricing is not public.

---

## 5. French/EU LLM options for low latency and sovereignty

### Takeaway
Mistral Small 4 ($0.15 input / $0.60 output per million tokens; +10% for EU regional inference) and Ministral 3 8B/14B ($0.15–0.20 per million tokens) are cheap, French-native options from a French company. At voice-agent token volumes they cost well under €0.005 per call-minute. Scaleway hosts Mistral Small 3.2 in the EU at €0.15/€0.35 per million tokens. On every option the LLM is a rounding error in the per-minute cost. Choose it on latency, French quality and the hosting and DPA story.

### Cited Findings
- [VERIFIED] Mistral API (USD per million tokens):
  - Mistral Small 4: $0.15 input / $0.60 output.
  - Ministral 3: 14B $0.20/$0.20; 8B $0.15/$0.15; 3B $0.10/$0.10.
  - Mistral Large 4: $0.70 input, $0.07 cached, $2.10 output.
  - "Choose global or EU inference endpoints for supported models", with "Regional inference (+10%)".
  - Zero data retention is not mentioned on the page.
  - Source: [Mistral API pricing](https://docs.mistral.ai/inference/pricing?currency=eur)
- [SEARCH SNIPPET] Mistral Medium 3.5: $1.50 input / $7.50 output (cached input $0.15) — [Mistral pricing docs](https://docs.mistral.ai/inference/pricing)
- [SEARCH SNIPPET] Scaleway Generative APIs (EUR per million tokens):
  - mistral-small-3.2-24b-instruct: €0.15 input / €0.35 output.
  - mistral-medium-3.5-128b: €1.50 / €7.50.
  - Pay-per-token, OpenAI-compatible; free tier of 1M tokens (per the FAQ).
  - Sources: [Scaleway Model-as-a-Service pricing](https://www.scaleway.com/fr/tarifs/model-as-a-service); [Scaleway Generative APIs](https://www.scaleway.com/en/generative-apis/). The direct page fetch returned 403.
- [VERIFIED/VENDOR] OVHcloud AI Endpoints is billed per token and hosted in European OVHcloud datacenters. Per-model EUR prices were not visible in the catalogue fetch — [OVHcloud AI Endpoints billing doc](https://docs.ovhcloud.com/en/guides/public-cloud/ai-machine-learning/ai-endpoints-billing); [catalogue](https://www.ovhcloud.com/en/public-cloud/ai-endpoints/catalog/)
- [VERIFIED, from UK/EU note] US-lab LLMs through voice platforms:
  - Via Retell: Gemini 3.1 Flash Lite $0.008/min; Claude 4.5 Haiku $0.025/min; GPT 6.1 Terra $0.032/min.
  - LiveKit inference gateway: Gemini 3.1 Flash Lite $0.0010/min; GPT-5.4 mini $0.0030/min.
  - Sources: [Retell pricing](https://www.retellai.com/pricing); [LiveKit pricing](https://livekit.com/pricing)

### Inferences
- [INFERENCE] Token maths for a receptionist call-minute: about 4 LLM turns per minute × ~3,000 input tokens (system prompt + practice knowledge base + history) + ~60 output tokens per turn ≈ 12k input + 240 output tokens per minute.
  - Mistral Small 4 EU (+10%): 12k × $0.165/M + 240 × $0.66/M ≈ **$0.0021/min (≈ €0.0019)**. Prompt caching or a shorter context lowers this further.
  - Scaleway Mistral Small 3.2: ≈ **€0.0019/min**.
  - Mistral Medium 3.5: ≈ $0.020/min.
  - Claude/GPT/Gemini via EU regions would cost roughly $0.001–0.03/min depending on tier. No EU-region prices were retrieved this round.
- [INFERENCE] For a French dental receptionist, Mistral Small 4 (EU endpoint) or Scaleway-hosted Mistral Small are the default sovereignty pick. Run the A/B in the eval harness against a Gemini Flash-class or Claude Haiku-class model, on French intent and triage accuracy and on time-to-first-token. The harness exists already (Critic and plan eval in the repo).
- [INFERENCE] Health-data processing by the LLM provider needs a DPA, and HDS if any data is stored. Mistral's EU endpoint plus a no-retention agreement, or a model running on an HDS-certified host, is the cleanest story.

### Gaps
- Mistral's zero-data-retention terms and HDS status were not found.
- OVHcloud AI Endpoints per-model EUR prices were not visible.
- Scaleway's HDS scope for Generative APIs was not confirmed.
- Time-to-first-token latency for Mistral Small 4 EU versus Scaleway versus OVHcloud was not measured or found.
- EU-region pricing for Gemini (Vertex europe-west9 Paris), Azure OpenAI (France Central) and Claude (Bedrock/Vertex EU) was not retrieved.

---

## 6. All-in per-minute cost for a French call: candidate stacks and decision table

### Takeaway
A forwarded French call handled by a self-hosted LiveKit or Pipecat stack on a French HDS host, with Gladia or Deepgram STT, Mistral Small and Voxtral or ElevenLabs TTS, costs about **€0.03–0.06/min** in variable cost. Managed platforms with EU options (Vapi EU, ElevenLabs Agents) cost about **€0.08–0.10/min** plus enterprise or EU fees. A typical 3-minute call costs about **€0.10–0.30**. At 400 calls per practice per month that is about **€40–120 per practice per month**, before SMS (~€10) and fixed fees.

### Cited Findings (inputs; all figures from sections above or the UK/EU note)
- Twilio FR inbound $0.010/min; SIP/BYOC $0.004/min; local number $1.35/month — [Twilio FR voice pricing](https://www.twilio.com/en-us/voice/pricing/fr)
- STT:
  - Gladia RT €0.68/hour = €0.0113/min — [Gladia pricing](https://www.gladia.io/pricing.md)
  - Deepgram Nova-3 streaming $0.0048/min — [Deepgram pricing](https://deepgram.com/pricing) (UK/EU note)
  - Voxtral Realtime $0.008/min — [Mistral pricing](https://docs.mistral.ai/inference/pricing?currency=eur)
- TTS:
  - Voxtral TTS $13 per million characters — [Mistral pricing](https://docs.mistral.ai/inference/pricing?currency=eur)
  - ElevenLabs Flash $0.04 per 1K characters; Cartesia Sonic 3 via LiveKit $0.030/min — UK/EU note
- LLM: Mistral Small 4 $0.15/$0.60 per million tokens, +10% EU — [Mistral pricing](https://docs.mistral.ai/inference/pricing?currency=eur)
- Platforms:
  - Vapi $0.05/min platform; EU needs the Premier package — [Vapi pricing](https://vapi.ai/pricing); [Vapi EU](https://docs.vapi.ai/security-and-privacy/eu-region)
  - ElevenLabs Agents $0.08/min — [ElevenLabs API pricing](https://elevenlabs.io/pricing/api)
  - LiveKit Cloud agent session $0.01/min, SIP $0.004/min — [LiveKit pricing](https://livekit.com/pricing)
- SMS FR $0.0798 per segment — [Twilio SMS FR](https://www.twilio.com/en-us/sms/pricing/fr)

### Decision table [INFERENCE, computed from the figures above; TTS assumes ~500 characters spoken per call-minute; LLM assumes ~12k input / 240 output tokens per minute]

| Stack | Per-minute build-up (USD) | All-in $/min | ≈ €/min | EU / HDS story | Keeps FastAPI brain | Main risks | Fit |
|---|---|---|---|---|---|---|---|
| **A. Sovereign self-host**: Twilio FR (or OVHcloud SIP) → LiveKit/Pipecat on an HDS VM (OVHcloud/Scaleway) + Gladia RT + Mistral Small 4 EU + Voxtral TTS | 0.010 PSTN + 0.004 SIP + 0.0129 Gladia + 0.0021 LLM + 0.0065 Voxtral TTS + ~0.005 compute | **~$0.040** | **~€0.035** | Strongest: all processing in France/EU, HDS host possible | Yes, natively | Most engineering; Voxtral TTS French quality untested; ops/on-call | Target architecture at scale |
| **A′. Same, with Deepgram Nova-3 EU + ElevenLabs Flash TTS** | 0.014 telco + 0.0048 STT + 0.0021 LLM + 0.020 TTS + 0.005 compute | **~$0.046** | **~€0.04** | Good (Deepgram EU endpoint; ElevenLabs EU residency is Enterprise) | Yes | Two US vendors in the path | Best-voice variant |
| **B. LiveKit Cloud** (managed media) + Twilio SIP + Gladia/Deepgram + Mistral + Cartesia (LiveKit gateway) | 0.010 + 0.004 + 0.01 session + 0.005–0.013 STT + 0.002 LLM + 0.030 TTS | **~$0.061–0.069** | **~€0.054–0.061** | Region pinning only on Scale ($500/month); HDS not verified | Yes | Platform fees | Fast path to self-host semantics |
| **C. Vapi EU** + custom LLM (FastAPI → Mistral) + Deepgram + ElevenLabs + Twilio BYO | 0.05 + 0.0097 + 0.015–0.024 + 0.010 + 0.002 | **~$0.087–0.096** + Premier package | **~€0.077–0.085** + fee | EU region (Frankfurt); HDS not stated | Yes (OpenAI-compatible URL) | Premier pricing unknown; conflicting support answers on EU processing | Managed MVP option for France |
| **D. ElevenLabs Agents** (HDS claim) + Twilio FR | 0.08 + ~0.002–0.01 LLM + 0.010 | **~$0.092–0.10** | **~€0.081–0.088** | Claims HDS; EU residency Enterprise-only; custom LLM may leave region | Partial (custom LLM) | Enterprise gating; HDS claim needs ANS-list verification | Fast managed MVP if HDS holds up |
| ~~Retell~~ | ~$0.10–0.11 (UK note) | — | ~€0.09–0.10 | No EU hosting | Yes | Non-starter for French health data today | Not recommended for France |

Per-practice monthly illustration [INFERENCE]: 400 calls × 2.5 min = 1,000 min.
- Stack A ≈ €35 + number €1.2 + SMS 150 × €0.07 ≈ €10.5 → **≈ €47/month**.
- Stack C/D ≈ €80–88 + €1.2 + €10.5 → **≈ €92–100/month**, plus platform or enterprise fees.

### Inferences
- [INFERENCE] Recommended France path:
  1. **Pilot (1–5 practices)**: Stack D (ElevenLabs, HDS claim) or Stack C (Vapi EU), both pointing at the FastAPI brain. Verify each vendor's HDS certificate on the ANS list before any real patient data.
  2. **In parallel**, build Stack A on an HDS-certified French host with Gladia + Mistral Small + a French TTS chosen by blind listening test.
  3. Move to Stack A once volume justifies it; ≈ €0.04 vs €0.08/min halves variable cost.
- [INFERENCE] Telecom (≈ €0.012/min) and the LLM (≈ €0.002/min) are minor. TTS choice and platform fee drive the cost. The ElevenLabs-versus-Voxtral/Kyutai TTS decision alone moves cost by ~€0.012/min.
- [INFERENCE] Sales angle for France: "numéro conservé (renvoi), données hébergées en France (HDS), IA française (Mistral/Gladia)".

### Gaps
- The figures are list prices. Volume discounts, VAT (20%, not included), Vapi Premier and ElevenLabs Enterprise fees, and HDS hosting premiums (HDS VMs cost more than standard ones) are not included.
- Compute cost per concurrent call for self-hosting (~€0.005/min) is an assumption, not measured.
- There is no live EUR/USD rate; €0.88 per USD is an assumption.
