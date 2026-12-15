# Catch the French dental calls Doctolib misses

**Recommendation for the owner.** Launch DentAI in France for **independent dental practices** (cabinets libéraux with one to three chairs and no full-time secretary), whatever agenda they use. Sell one workflow: **overflow and after-hours call capture**. The forwarded phone line answers with an AI disclosure, gives approved practical answers, signposts emergencies with the owner-approved fixed wording (15/SAMU, 112 and an out-of-hours dental number), and ends every non-trivial call in a **staff callback inbox**. Where the practice uses Doctolib, the assistant can also send its **Doctolib booking link by SMS**. In France the launch channel should be **the phone**, not web chat. The market's reference product is Doctolib's own **€99/month AI phone assistant** ([Egora](https://www.egora.fr/actus-pro/sante-numerique/doctolib-lance-un-assistant-ia-pour-automatiser-la-prise-de-rendez-vous)), and dentists already pay **€149/month for DentalCall AI** ([En-Contact](https://en-contact.com/in-france-doctolib-launches-its-ai-telephone-assistant-priced-at-euro99-per-month-including-vat)). So a chat-only pilot would test the wrong thing. Web chat should still ship first technically, as a four-to-six-week shadow pilot that proves the inbox and the safety pack while the voice stack goes onto health-data-certified hosting. Booking should be **request-and-callback**: no French dental agenda offers a self-serve write API, and Doctolib's Partner API is open only to approved partners ([Doctolib Partner API](https://partner-api.doctolib.com/documentation/guide/introduction)). Position DentAI **next to Doctolib, not against it**. Its claim is "no call lost, no patient misled": new and unknown patients, Sunday and holiday dental on-call routing configured per département, multi-practitioner practices, any practice software, and French health-data hosting (HDS) stated up front. Avoid a head-on fight with **Vocca**, which has raised **$25M**, is built into Maiia and sells to dental groups ([Healthcare IT Today](https://healthcareittoday.com/2026/10/19/vocca-raises-a-20m-series-a-after-growing-from-2000-to-15000-practitioners-in-a-year)). The two decisions that gate a French launch are not technical. They are **HDS-certified EEA hosting for every stored call artefact**, which the CNIL's own référentiel requires of telephone-answering providers, and a written **intended purpose that keeps emergency handling administrative**. This report is a proposal. It commits to no code change and no vendor. Any change to the emergency or medical wording, including the per-département on-call number below, needs the owner's explicit approval.

## France changes the UK plan's competitor, its hosting and its channel, but not its core

The earlier UK/Europe plan recommended UK independent dentists, callback-first booking, web chat before voice, and a staff callback inbox as the first feature. France keeps the segment type, the callback-first booking mode, the rules-first architecture and the first feature. Five things change.

**The incumbent now sells the product.** In the UK the threat was a crowd of small dental-AI start-ups at £150–800 a month. In France the dominant booking platform, which the Autorité de la concurrence puts at **70–90% of online medical booking** and fined **€4.665M** for abuse of dominance in November 2025 ([ADLC](https://www.autoritedelaconcurrence.fr/sites/default/files/2025-11/Confe%CC%81rencedePresse_Doctolib_ADLC_0.pdf)), sells its own phone assistant to dentists as a €99 add-on. The second platform, Maiia, has integrated Vocca natively ([Cegedim](https://www.cegedim.fr/Communique/Cegedim-Sante_Maiia_Vocca_08062026.pdf)). DentAI cannot win on "books into the agenda". It has to win where those assistants are thin.

**Health-data hosting is mandatory, and masking does not exempt you.** The UK plan said to mask personal data in prompts or route them to an EU endpoint. In France, **encrypted or pseudonymised health data remain subject to HDS certification** ([ANS HDS](https://esante.gouv.fr/produits-services/cybersecurite/hds)), and HDS v2 requires storage in the EEA ([ANS](https://esante.gouv.fr/espace-presse/publication-au-journal-officiel-du-referentiel-de-certification-hds-souverainete-des-donnees-et-ameliorations-du-referentiel)). That rules out the prototype's current US cloud LLM path for French health tenants and rules out Retell, which runs no EU services ([Retell community](https://community.retellai.com/t/retell-nis2-is-full-eu-data-residency-actually-possible/2541)).

**Voice comes first commercially.** The UK plan staged chat before voice to limit risk. In France every competing product is a phone assistant. The CNIL's référentiel warns that chat "doit être utilisé avec la plus grande précaution" in health practices ([CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)). Chat therefore becomes the rehearsal, and the phone becomes the product.

**The prototype is already French.** The UK plan needed a new 999/NHS 111 safety pack. In France the owner-approved option A wording (15/SAMU, 112, SOS Dentaire) fits the national emergency system, and the code already knows the 11 metropolitan French public holidays (`dentai/agents/schedule.py:34-47`). The one gap is local: the fixed SOS Dentaire number is an Île-de-France (01) number, while Sunday dental on-call cover is organised by département.

**Prices are lower.** French anchors are **€99–149 a month** for AI and **€1–2 per call** for human télésecrétariat ([Callsens comparison](https://callsens.fr/blog/telesecretariat-doctolib)), against £150–800 a month in the UK. A managed voice platform at the expected volume roughly consumes a €149 price (see the cost model). A sovereign self-hosted stack is needed sooner than it was in the UK plan.

**The UK remains a credible later expansion.** Its evidence still stands: Dentally's documented partner API, a fragmented owner-run market of about 12,040 practices, and no HDS-equivalent hosting regime. It would need a UK safety pack approved by the owner, UK numbers under Twilio's UK regulatory bundle, and a UK entity or address. Expanding there is mainly a content and compliance exercise on the same engine. The UK is therefore best treated as phase 5, after the French pilot has produced case-study data. Francophone Belgium and Switzerland were not researched and should not be assumed easier.

## Dental ranks first in France on fit and evidence, with vets close behind

**Dental is the only French segment with independent evidence of access pressure.** An Ifop survey for Dentaly found an average **40-day wait** for a dental appointment in 2018, up from 27 days in 2014. **31% of respondents** said they had given up dental care because they could not get an appointment quickly enough ([Ifop/Dentaly](https://www.ifop.com/wp-content/uploads/2018/11/115081_analyse_20_dentaly_ifop-26.11.2018.pdf)). The Senate debated a dental-access bill in October 2025 ([Sénat](https://www.senat.fr/lessentiel/ppl24-899.pdf)). On Doctolib, dentists have the **highest no-show rate of any specialty, 4.7% in 2024**, according to Doctolib's own data ([Le Quotidien du Médecin](https://www.lequotidiendumedecin.fr/liberal-soins-de-ville/exercice/baisse-generale-des-rendez-vous-non-honores-33-de-taux-de-lapins-toutes-specialites-revele-doctolib)). That gives rescheduling and cancellation flows cash value. The buyer base is large and growing: **47,600 active dentists** on 1 January 2025, with salaried dentists in health centres up from 2,800 to 7,600 since 2012 ([DREES](https://drees.solidarites-sante.gouv.fr/communique-de-presse/250728_CP-demographie-des-professionnels-de-sante)). So there are two buyer types: fast-deciding independents and centre chains with procurement teams.

**The missed-call numbers are weak.** "Four calls out of ten go unanswered" comes from Doctolib's launch coverage, has no source and concerns GPs, not dentists ([Clubic](https://www.clubic.com/actualite-589885-fini-les-appels-sans-reponse-chez-le-medecin-grace-a-l-assistant-intelligent-de-doctolib.html)). **No independent French study measures missed calls in any segment.** Out-of-hours dental demand, by contrast, is documented. On Sundays and public holidays the 15 or a departmental platform handles dental emergencies. In Île-de-France the Ordre's regional council regulates them from 8:00 to 16:00 ([ARS Île-de-France](https://www.iledefrance.ars.sante.fr/dentaire)). Nouvelle-Aquitaine runs 9:00–13:00 in 8 of 12 départements ([ARS Nouvelle-Aquitaine](https://www.nouvelle-aquitaine.ars.sante.fr/chirurgiens-dentistes-de-garde-de-nuits-dimanches-et-jours-feries)). That variation is a job the incumbents' generic assistants are not shown to do.

| Segment | Pain/value 25% | Willingness to pay 20% | Integration 15% | Risk/regulation, 5 = lowest 10% | Pilot access 15% | Fit with French dental prototype 15% | **Weighted** | Weakest evidence |
|---|---|---|---|---|---|---|---|---|
| **Dental (independent practices; centres second)** | 4 | 4 | 3 | 3 | 3 | 5 | **3.75** | No French dental missed-call or call-reason data; the "4 in 10" is an unsourced GP figure |
| Veterinary clinics | 4 | 4 | 3 | 4 | 3 | 3 | 3.55 | The 23,000-vet count is from an unverified source; no French vet call data; vet software (Vetup's "Lia") is adding AI itself |
| Home services / artisans | 4 | 3 | 4 | 4 | 3 | 2 | 3.35 | "97% of artisan websites never respond immediately" has an unverified method ([JDN](https://journaldunet.com/martech/1558239-artisans-97-des-sites-ne-repondent-jamais-tout-de-suite-a-un-client)); no artisan counts gathered |
| Kinés, orthophonistes, ostéopathes | 4 | 2 | 3 | 4 | 4 | 3 | 3.30 | Pain inferred; low WTP inferred from Doctolib's €49 tier for osteopaths |
| Salons and instituts | 3 | 2 | 2 | 5 | 4 | 2 | 2.85 | Planity's 50,000-customer claim is vendor data ([Capterra](https://www.capterra.fr/software/1027177/planity)); no call data |
| Professional services (avocats, experts-comptables, notaires, immobilier) | 2 | 4 | 3 | 3 | 3 | 2 | 2.80 | No call-volume data at all |

The scores are the research team's judgements, not measurements, and the 15% weight on prototype fit favours dental by design. **Vets are the strongest steelman.** They have similar workflows, a 24/7 animal-emergency referral need, and less health-data regulation, since animal data is not human health data under HDS. But the market is consolidating under groups such as IVC Evidensia ([Xerfi](https://www.xerfi.com/presentationetude/le-marche-des-soins-veterinaires_SME101)), and vet software vendors are building AI assistants themselves ([La Fabrique du Net, Vetup](https://www.lafabriquedunet.fr/logiciel/vetup)). Vets should be validated in parallel with three to five interviews, not launched. **Artisans** are the best non-health fallback if HDS cost or Doctolib's bundling makes dental uneconomic. That would be a different product, though: lead capture into a calendar or CRM, because French artisan software does quotes and invoices, not scheduling. **Kinés** look attractive for pilot access but carry the lowest price anchor.

**Interviews must replace the vendor figures.** Ask 12–15 dentists in at least three départements for a two-week export of their operator or cloud-PBX call log (Orange Pro, SFR, Free and others), to measure missed calls by hour. Then ask what share of calls are booking, rescheduling, pain or urgent, estimate (devis), mutuelle and 100% Santé questions, or "progress" calls; how many new-patient calls are lost each month and what a new patient is worth in the first year; whether the practice uses Doctolib, Maiia or neither, whether it has tried Doctolib's assistant, DentalCall AI or a télésecrétariat, and what it pays; which practice software it runs (LOGOSw, Julie, Veasy, Weclever, Desmos); whether "capture plus staff callback" is enough or a Doctolib link by SMS is acceptable; how comfortable it is with an AI taking pain calls and what Sunday cover looks like in its département; whether it asks suppliers for an HDS certificate; and whether it would pay €99, €149 or €199 a month.

For vets and artisans, ask whether independents would pay €80–150 a month, and whether SMS follow-up matters more than voice.

## Doctolib, Vocca and DentalCall AI own the obvious lanes; four remain open

| Player | What it does | Price (EUR) | Evidence class | Implication for DentAI |
|---|---|---|---|---|
| **Doctolib Assistant téléphonique** (Aaron.ai technology) | Natural-language phone answering; identifies callers by name and date of birth; books into the Doctolib agenda; leaves the practitioner a summary, audio and transcript; flags emergencies by **pre-set keywords only**; **solo practitioners only at launch**, larger practices "from early 2026" | **€99/month for doctors and dentists**, €49 for osteopaths and podiatrists ([Egora](https://www.egora.fr/actus-pro/sante-numerique/doctolib-lance-un-assistant-ia-pour-automatiser-la-prise-de-rendez-vous)); said to be on top of a dentist subscription of ~€139–149 (third-party, [Lonasanté](https://www.lonasante.com/?p=11708)) | **Independent press** for features and price; **conflict**: En-Contact reports known patients only, Egora says new profiles are created ([En-Contact](https://en-contact.com/in-france-doctolib-launches-its-ai-telephone-assistant-priced-at-euro99-per-month-including-vat)); official page shows no price or hosting ([Doctolib](https://info.doctolib.fr/solution/assistant-telephonique/)) | The default for Doctolib dentists. Do not compete on Doctolib booking. Compete on new patients, multi-practitioner practices, département on-call routing and handoff quality |
| **Vocca** (+ Maiia native integration) | AI medical receptionist across 20+ specialties, with dental flows (emergency questions, recalls, waitlist fill); books, modifies and cancels in Maiia; transfers only calls that need a human | Not public | **Vendor claim**: 15,000 practitioners, ~70% of requests resolved end to end; **documented**: Maiia integration and "hébergée en France" ([Cegedim](https://www.cegedim.fr/Communique/Cegedim-Sante_Maiia_Vocca_08062026.pdf)); **independent press**: $20M Series A, Oct 2026 ([Healthcare IT Today](https://healthcareittoday.com/2026/10/19/vocca-raises-a-20m-series-a-after-growing-from-2000-to-15000-practitioners-in-a-year)) | The most dangerous rival. Funded, health-only, sells to dental groups. Avoid Maiia practices and dental groups at launch |
| **DentalCall AI** (Webdentiste with Volubile.ai) | Dental-specific phone appointment taking | **€149/month** | **Independent press** for the price; "several hundred practices" is a **vendor claim** ([En-Contact](https://en-contact.com/in-france-doctolib-launches-its-ai-telephone-assistant-priced-at-euro99-per-month-including-vat)); integrations and hosting **unknown** | Proves dentists pay €149 for a dental bot. Beat it on documented safety, hosting transparency and the inbox |
| **Télésecrétariat médical** (STC, Clicfone, Thelem, LVH Médical, MySecrétaire) | Human remote secretaries with delegated Doctolib agenda access; Clicfone adds a 24/7 AI agent | STC €1/call or €399–599/month unlimited; Clicfone €2/call, €599/month with 24/7 AI ([Callsens](https://callsens.fr/blog/telesecretariat-doctolib)) | **Third party** (written by an AI competitor) | Both substitute and channel: a partner could supply the human fallback French dentists expect |
| **Generic callbots** (Callsens, AirAgent, AInora, Fonio, CloudTalk, Allo) | 24/7 answering; Google Calendar; Doctolib or Maiia "by custom development"; AInora writes to Julie, Veasy or LOGOSw "if the software allows", otherwise a structured handoff | Callsens €79–259 HT/month for 200–1,250 minutes ([Callsens](https://callsens.fr/blog/telesecretariat-doctolib)); AInora on quote ([AInora](https://ainora.lt/fr/blog/agent-vocal-cabinet-dentaire-2026)) | **Documented** pages; **no HDS claimed** (Callsens hosts in Ireland; AInora says "hosted in EU") | Most stop at "EU/GDPR". HDS hosting is a real filter if buyers ask, which is unverified |
| **Phone-system add-ons** (Ringover AIRO, Aircall AI Voice Agent) | AI agents inside cloud phone systems; Ringover's is built on ElevenLabs | Aircall ~$0.49/min ([Aircall](https://aircall.io/fr/products/ai/voice-agent/)); Ringover not found in EUR ([ElevenLabs × Ringover](https://elevenlabs.io/blog/ringover)) | **Documented**; HDS not found | Likely forwarding or distribution partners, not dental competitors |
| **Status quo** | Answering machine, callbacks between patients, Doctolib self-booking and SMS reminders | Already paid | **Inference**; Doctolib cites 17% digital exclusion as the reason phone booking remains essential ([Egora](https://www.egora.fr/actus-pro/sante-numerique/doctolib-lance-un-assistant-ia-pour-automatiser-la-prise-de-rendez-vous)) | The real competitor for independents without a secretary |

**Four lanes stay open.** This is inference from the gaps in the documented features. The first is **new and unknown patients**: reports conflict on whether Doctolib's assistant handles them, and DentAI's request-capture does not depend on an existing patient record. The second is **multi-practitioner practices**, since Doctolib launched solo-only. The third is **département-aware out-of-hours signposting**: Doctolib's emergency handling is keyword-based and transfers to a human, and nothing shows it knows the local Sunday dental cover. The fourth is **practices on LOGOSw or Julie without Doctolib**, which no incumbent assistant serves natively. LOGOSw holds an estimated 45% of French dental software and Julie about 20% ([Tandem Health](https://tandemhealth.ai/resources/knowledge/most-widely-used-dental-practice-management-software-in-france)); both figures are secondary.

The positioning line is therefore: **"Le cabinet ne perd plus d'appel — et ne promet jamais ce qu'il ne fait pas."** It is backed by four promises: the practice keeps its own number, every handoff lands in an inbox with an SLA, emergency wording is fixed and audited, and data stays on HDS hosting in France or the EEA. A €129–149 per month pilot price sits between Doctolib's €99 and the €300+ télésecrétariat. Doctolib can close any of these gaps quickly, so the moat has to come from safety documentation, handoff quality and agenda independence, not from a feature list.

## The prototype's French safety engine is worth keeping; three France-specific debts need fixing first

The UK audit still holds. It was a read-only review of HEAD `2b087cf`, and the offline suite ran with **426 passed in 6.43 s**. The prototype is one process for one clinic: browser → FastAPI `/chat` → in-memory session → Receptionist (guardrails → symptom rules → router → agent → Evaluator) → LLM router (cache → Gemini/Ollama/mock) → SQLite calendar. Its strongest assets carry over unchanged: **deterministic safety ordering and fixed emergency replies** with fingerprint tests (`dentai/agents/triage_agent.py`; `tests/test_audit.py:284-292`), **"LLM extracts, code validates, tool writes" booking** that releases the old slot only after the new one is booked (`booking_agent.py:381-539`), **grounded answers** where the Evaluator retries once and then gives a fixed "I don't know" plus a handoff (`orchestrator.py:212-246`), the **false-promise filter**, the **Knowledge Base editor** with optimistic concurrency (`api/knowledge.py:116-147`), and **content-free cost logs**.

The single most important finding also carries over: **no staff member would ever see a handoff**. The emergency decision record says DentAI "only sets a flag for the staff summary" (`docs/decisions/emergency-replies.md`), and that summary is pulled inside the patient's own browser session (`api/main.py:113-128`).

**What France changes in the audit.** Three findings matter more in France than in the UK.

First, the **cloud LLM path is Gemini** (`dentai/config.py:20-21`), and names, phone numbers and symptom text reach it unmasked (`dentai/guardrails.py:51-55`; `dentai/llm/providers.py`). In the UK, masking or an EU endpoint was a reasonable fix. In France, masking is not a compliance route under HDS. French health tenants need an EEA LLM path under a no-retention contract, or a model hosted on the HDS host. Which of the two is acceptable is a question for counsel.

Second, **retrieval uses `all-MiniLM-L6-v2`** (`dentai/rag/embedding.py:13`), an English-only embedding model, and the semantic cache only serves an English first question. For a product whose patients speak French, FAQ retrieval quality is unmeasured and probably degraded. A French or multilingual embedding model, or the whole-Knowledge-Base-in-context mode the UK plan proposed, moves from "later" to "before the pilot".

Third, **phone parsing is generic**: `PHONE = (?:\+?\d[\s.-]?){9,14}\d` (`guardrails.py:11`). Voice transcripts of French numbers spoken in pairs ("zéro six, douze, trente-quatre") arrive as words or merged digits. They need a normaliser that checks for 10 digits starting with 0 and reads the number back in pairs.

| Component | Verdict | France note |
|---|---|---|
| Orchestrator and fixed-reply ordering (`orchestrator.py:82-269`) | **Keep** | Move GREETING into per-practice config; make the AI disclosure the mandatory first turn (Art 50) |
| Guardrails (`guardrails.py`) | Keep, extend | French phone normaliser; PUBLIC_NUMBERS (line 17) becomes per-practice config |
| Triage rules, fixed replies, fingerprints | **Keep; turn into a versioned FR safety pack** | Content fits France; the département number and two sentences need owner decisions (below) |
| Router, Info agent, Evaluator | Keep | French symptom vocabulary exists (`router_agent.py:25-47`) |
| `rag/facts.py` exact-fact regexes | **Replace with a structured ClinicProfile** | Add French fields: conventionnement sector, tiers payant, carte Vitale, 100% Santé, Doctolib link |
| `rag/embedding.py` | **Replace or A/B before pilot** | English-only model on French content |
| Booking agent | Keep the pattern | The treatment list (lines 30-41) becomes per-practice configuration of motifs and durations |
| `schedule.py` | Move behind ClinicConfig | French holidays are already right; metropolitan only (DOM excluded) |
| Calendar (`calendar.py`) | Move behind a CalendarProvider shaped like FHIR Slot/Appointment | Keep SQLite for tests; add idempotency keys |
| LLM router + providers | Keep; **remove mock from the production fallback** (`router.py:163-168`) | Add an EEA provider (Mistral/Scaleway/OVHcloud) as default for health tenants |
| Semantic cache | Off in production until scoped by tenant and time | Unchanged from UK |
| Summary agent | **Keep; persist into the inbox** | Unchanged |
| Knowledge Base API and editor | Keep; staff auth instead of the loopback gate | Add an ONCD "communication rules" check (no comparisons, testimonials or promotion) |
| Inspector, Embeddings tab, `/compare`, `calls.jsonl`, eval harness | Keep, **internal only** | Unchanged |
| Sample corpus, `data/templates/*` | Replace per tenant | `triage_script.md` still says "I am also alerting our staff" and "staff calls back within 30 minutes" (lines 14, 26), which contradicts option A. **Owner decision** |

**The emergency pack needs owner decisions, not edits.** The approved option A text names **SOS Dentaire on 01 43 37 51 00**. That fits a Paris-region practice. Elsewhere the out-of-hours dental route is the département's on-call service, reached through the 15 or a dedicated number. A Normandy ARS report notes the 15 often just gives patients the address of the on-call practice ([ARS Normandie](https://www.normandie.ars.sante.fr/media/82842/download)). The proposal is to turn the dental number into a **per-practice parameter inside the fingerprinted template**, with the practice verifying its département's number at onboarding. Because that changes approved emergency wording, it needs the owner's explicit approval, and it should be reviewed by a dentist, which the decision record already asks for.

Two further sentences deserve expert review before French marketing, but they should **not be changed without the owner's approval**. The first is "Il faut consulter aujourd'hui" in the urgent reply, because a "needs to be seen today" statement edges toward urgency assessment. The second is the avulsed-tooth first-aid instruction, which is clinical advice. The prototype's own guidance already asks for a dentist's review before real use.

**What leaves the patient experience.** The same items as in the UK plan: the "This is a prototype" call dialog (`web/src/lib/i18n.js:85-87`) and the "sample clinic data" note (`i18n.js:42`); the Staff section (summary and Knowledge Base) in the patient sidebar (`Sidebar.jsx` ~44-57); the multi-conversation list kept only in memory; the manual EN/FR toggle, which becomes French by default with automatic detection; internal routing fields in non-dev `/chat` replies (`api/main.py:103-106`); and the `mode`, `mock` and `local_ready` fields in `/health`.

The end state is three surfaces: a **patient widget and voice line**, a **staff console** (inbox, Knowledge Base, ClinicProfile, read-only view of the safety pack) and an **internal ops console**.

**Cleanup order for France.** First, stop patient data leaving the EEA with an EEA LLM path and no mock fallback. Second, split the patient, staff and internal surfaces and add staff authentication. Third, thread a tenant ID through config, corpus, index, caches, calendar and logs. Fourth, introduce ClinicConfig/ClinicProfile, CalendarProvider, Notifier and SessionStore. Fifth, replace or A/B the embedding model. Finally, deploy on an HDS-certified host with retention jobs, CI and a container. Nothing large needs deleting; the work is extracting seams.

## A forwarded-line MVP that captures, signposts and hands off in French

**The patient's experience.** The practice keeps its number and forwards to a DentAI-held French geographic number on no answer (`*61*numéro#`), on busy (`*69*numéro#`), and immediately outside opening hours (`*21*numéro#`) ([Selectra](https://selectra.info/telecom/actualites/marche/renvoi-appel-fixe-vers-mobile-codes-cout)). A caller hears: *"Bonjour, vous êtes en relation avec l'assistant virtuel du cabinet du Dr X."* This is followed by the transcription notice, its purpose, how to object, and "dites 'parler à quelqu'un' ou tapez 0". If the caller describes a red-flag symptom, the fixed approved emergency reply plays before anything else. Otherwise the assistant answers from approved content: hours, access, sector and fees as facts, tiers payant and mutuelle, and the documents to bring.

For an appointment, it collects name (spelled if needed), phone number (read back in pairs), reason category and preferred times. It reads them back and gets an explicit "oui". It then says truthfully that the team will call back. For a Doctolib practice that opts in, it also offers to send the booking link by SMS. It never says "c'est réservé". A one-way SMS from a registered sender such as "CabDrMartin" confirms receipt and links the privacy notice.

**The staff experience.** In the morning, or within minutes for urgent flags, the assistant or dentist opens a prioritised inbox. Each task shows a reason code, urgency, caller details marked verified or unverified, what the AI did (including any emergency signpost or link sent), the next action and the transcript. Staff call back, book in their own agenda and close the task with an outcome.

**The practice owner's experience.** A weekly view shows calls answered out of hours and on overflow, callbacks closed within the SLA, emergency signposts given, "je ne sais pas" topics to add to the Knowledge Base, and cost per completed task.

| MVP (pilot) | Later |
|---|---|
| Forwarded voice line (no-answer, busy, after-hours); staff inbox with SMS/email alerts; ClinicProfile + approved Knowledge Base; FR safety pack with a per-practice département number (subject to owner approval); Doctolib link by SMS (opt-in); web chat widget (shadow pilot, then secondary channel); French scenario suite; HDS hosting; retention jobs; DPA, AIPD template, sub-processor and transfer map | Warm transfer with whisper summary; verified direct booking via a partner (Weclever, Julie/HS1, Doctolib, or the GAP standard); rescheduling and cancellation for known patients; no-show reduction (confirmations, waitlist); recalls (consent and ethics review first); multi-site centres; vets pack; UK pack; outcome-based pricing |

**Reusable engine versus dental and French packs.** The generic engine is the orchestrator skeleton, guardrails, LLM router, retrieval with the Evaluator, the extract-validate-write pattern, the Knowledge Base editor, summaries, the inbox, the scenario harness and the fingerprint-and-approve governance. The **dental/FR pack** holds the triage rules and fixed wording, the French symptom vocabulary, dental motifs and durations, ClinicProfile fields specific to French practice (sector, tiers payant, 100% Santé), the département on-call parameter, the ONCD communication-rules check and the French eval sets.

**The French integration reality is a partnership market.** No French dental agenda or practice software found offers a self-serve booking API.

| Route | Status | Use in plan |
|---|---|---|
| **Doctolib Partner API** | Exists; calendars, patients, appointments and visit reasons in JSON; **approved partners only**, documentation behind a password ([Doctolib](https://partner-api.doctolib.com/documentation/guide/introduction)); no public application process found; Doctolib competes in this space | Open a business-development conversation in phase 0; never scrape or drive Doctolib by browser automation, which likely breaches its terms |
| **Doctolib booking link by SMS** | Needs no API | MVP fallback for Doctolib practices; does not serve callers who cannot book online |
| **Weclever Dental** | Cloud; Doctolib partnership for real-time patient and appointment sync since Dec 2024 (vendor claim, [BusinessWire](https://www.businesswire.com/news/home/20241215049580/fr)) | Most startup-friendly first partner: a write into Weclever would sync to Doctolib |
| **Julie / JULiA (Henry Schein One, ~20%)** | Partner integrations exist (Allisone) ([Allisone](https://en.allisone.ai/integrations/julie)); no public docs | Second partner target; HS1 runs partner programmes elsewhere |
| **LOGOSw (~45%)** | On-premises, no public API | Likely needs a local bridge; defer |
| **Veasy, Desmos, Maiia, Keldoc** | No public API; Maiia is Vocca's lane | Defer |
| **ANS CI-SIS "Gestion d'Agendas Partagés" (GAP)** | National FHIR R4 standard (Slot, Schedule, Appointment), v3.0.0 published 29 April 2024; used by the SAS aggregator ([ANS](https://esante.gouv.fr/volet-gestion-dagendas-partages)) | **Model the internal CalendarProvider on GAP resources**, so any vendor that speaks it plugs in cheaply. Nothing obliges dental software to implement it |

| Area | Build / buy / integrate / defer |
|---|---|
| Agent logic, safety pack, Knowledge Base, inbox, scenario suite | **Build (keep and extend)** |
| Hosting | **Buy** HDS-certified EEA IaaS/PaaS; confirm on the ANS list |
| Voice transport | **Buy for the pilot** (a managed platform with EU/HDS credentials pointing at the FastAPI brain), **build in parallel** a self-hosted LiveKit or Pipecat stack on the HDS host |
| STT, TTS, LLM | **Buy** EU-hosted APIs, chosen by a French bake-off |
| Telephony | **Integrate**: practice forwarding to DentAI-held French numbers |
| SMS | **Integrate**: registered alphanumeric sender |
| Agenda writes | **Defer** until a partner agreement exists |
| Human fallback | **Integrate (optional)**: télésecrétariat partner for practices that want human cover |
| Observability | **Integrate** a self-hosted tracing tool on the HDS host, with redaction |

## Architecture: rules decide, an EEA stack listens, humans close the loop

The architecture extends the existing request path. **Channel adapters** turn chat and voice into the same `chat(message, session)` call, so a change of voice vendor swaps the transport, not the brain. Each turn passes through four layers in a fixed order.

**Layer 1, rules (no LLM).** AI disclosure and recording/transcription consent state; injection and medication refusals; safety-pack red flags producing the fixed reply; urgency that can only rise.

**Layer 2, knowledge.** Time-relative facts are computed from a versioned ClinicProfile. Prose answers come from the staff-approved Knowledge Base via retrieval plus the Evaluator. The model may never state a price, an availability or an on-call number that ClinicProfile or the safety pack did not supply.

**Layer 3, integrations.** A CalendarProvider shaped like GAP exposes `availability`, `hold`, `commit(idempotency_key)`, `cancel` and `lookup`. In the MVP its only write is `create_request`.

**Layer 4, handoff.** A Notifier creates the task and sends alerts. The false-promise filter stays the last gate on every reply.

### Hosting and vendors that fit France

**Every component that stores French dental tenants' data must run on an HDS-certified host in the EEA.** That covers callers, requests, transcripts, recordings and logs. The CNIL référentiel says a "prestataire ... de permanence téléphonique" storing patients' health data "doit être hébergeur agréé ou certifié" under CSP L.1111-8 ([CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)). Hosting health data without certification is a criminal offence ([Légifrance](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006072665/LEGISCTA000006185225/)). HDS v2 certificates are the only valid ones since 16 May 2026, and they require EEA storage and a published map of any transfers outside the EEA ([ANS](https://esante.gouv.fr/espace-presse/publication-au-journal-officiel-du-referentiel-de-certification-hds-souverainete-des-donnees-et-ameliorations-du-referentiel)).

Two questions are open and need an accredited HDS certification body or counsel. The first is whether DentAI itself needs certification for activity 5, "administration et exploitation du SI". The second is whether real-time inference by a non-HDS STT, LLM or TTS API under zero-retention terms counts as hosting. **The ANS list could not be read beyond its first page**, so no vendor's HDS status below is confirmed. The State's move of the Health Data Hub from Azure to Scaleway in April 2026 signals the market's sovereignty expectation ([Euronews](https://www.euronews.com/health/2026/04/24/france-moves-public-health-data-from-microsoft-to-french-cloud-provider)).

| Option | Fit for French health tenants | Evidence |
|---|---|---|
| **OVHcloud / Scaleway** (HDS IaaS; AI Endpoints / Generative APIs) | Host for the whole stack; Scaleway hosts Mistral Small 3.2 at €0.15/€0.35 per million tokens | OVHcloud HDS page is documented ([OVHcloud](https://docs.ovhcloud.com/es/guides/account-and-service-management/account-information/hds-garanties.md)); Scaleway pricing seen in search only ([Scaleway](https://www.scaleway.com/fr/tarifs/model-as-a-service)); HDS scope of the AI services **unverified** |
| **Mistral** (Small 4; Voxtral STT/TTS) | French LLM at $0.15/$0.60 per million tokens, EU regional inference +10%; Voxtral Realtime STT $0.008/min | [Mistral pricing](https://docs.mistral.ai/inference/pricing?currency=eur); zero-retention terms and HDS **not found** |
| **Gladia** (Paris STT) | French specialist; €0.68/hour real-time; claims 18% WER on real French customer calls; offers VPC/on-prem | Vendor claim ([Gladia](https://www.gladia.io/product/languages/french)); HDS not mentioned |
| **ElevenLabs Agents** | Claims "Certifié HIPAA et HDS"; EU residency Enterprise-only; custom LLM may leave the region | Vendor claim ([ElevenLabs](https://elevenlabs.io/fr/agents/healthcare)); verify on the ANS list |
| **Vapi EU** | Isolated Frankfurt region; requires the Premier Success Package (sales-priced); support answers conflict on whether all media stays in the EU | Documented ([Vapi EU](https://docs.vapi.ai/security-and-privacy/eu-region)) |
| **Self-hosted LiveKit / Pipecat** | Runs on the HDS host next to FastAPI; cleanest sovereignty story | Inference; most engineering and on-call load |
| **Kyutai STT/TTS** (open source, FR/EN) | Self-hostable; performance "poorly documented" | Vendor claim ([Kyutai](https://kyutai.org/stt)) |
| ~~Retell~~ | No EU services; not suitable for French health data today | [Retell community](https://community.retellai.com/t/retell-nis2-is-full-eu-data-residency-actually-possible/2541) |

The proposal, which is not a vendor commitment, is to pilot on **one managed EU option whose HDS claim survives verification**, pointed at the FastAPI brain. In parallel, build the **sovereign stack** on the HDS host: a French SIP trunk into self-hosted LiveKit or Pipecat, then Gladia or Voxtral STT, a Mistral-class LLM and a TTS chosen by blind French listening test. Switch when the bake-off and volume justify it.

### Failure handling and idempotent, verified bookings

| Failure | Behaviour |
|---|---|
| Name, date or phone unclear | Code validates; asks once more; spelling with the French alphabet ("A comme Anatole"); phone read back in pairs; keypad fallback; after repeated failure, callback task |
| Caller ID masked on a forwarded call (MAN) | Never rely on caller ID; always confirm the callback number verbally |
| Question outside the Knowledge Base | Evaluator rejects → fixed "je ne sais pas" → task; topic logged |
| LLM/STT/TTS outage | Circuit breaker → alternative EEA provider → **fixed take-a-message reply, never mock** → task |
| Transfer fails or nobody answers | Return to the AI ("l'équipe est occupée, puis-je prendre un message ?") → task; urgent task alerts by SMS; emergency text unchanged |
| Dropped call mid-flow | Persist state every turn; "dropped, call back" task if contact details were captured |
| Agenda/partner outage (later) | Fall back to request mode; never guess availability |
| Retried request | Idempotency key on `/chat` turns and on `commit` |

**Verified bookings come only after a partner agreement.** The sequence is: the LLM extracts, code validates, `hold` returns a time-limited hold, a templated read-back needs an explicit "oui", then `commit(hold_id, idempotency_key = hash(session, slot, patient))`. The system then **re-reads the appointment from the partner system**, and only after that says "c'est réservé" and sends a confirmation from code. If any step fails, it releases the hold or marks the booking "pending staff review" with a task. The prototype's "release the old slot only after the new one is booked" ordering carries over.

### Privacy, recording, disclosure and the emergency boundary

DentAI is the practice's **processor** under an Art 28 contract that mirrors the référentiel's checklist. The contract adds a professional-secrecy clause (CSP L.1110-4, Code pénal 226-13) and break-glass support access. The référentiel names **legitimate interest** as the legal basis for appointment booking, limits secretariat access to what the task needs, and sets practice-record retention at **5 years active plus 15 archived**, a record the practice keeps, not DentAI ([CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)). The NIR (social security number) is never collected by phone.

French recording law presumes consent when recording is done openly and callers do not object ([Recordinglaw](https://www.recordinglaw.com/fr/france/recording-laws/recording-conversations/)). The CNIL's doctrine requires an oral notice, a right to object, and **at most 6 months for recordings and 1 year for analysis documents** ([CNIL](https://www.cnil.fr/fr/lecoute-et-lenregistrement-des-appels-sur-le-lieu-de-travail)). The CNIL itself marks that page as obsolete and under revision. Whether transcribing every call counts as "systematic recording" is a question for the DPO.

**AI Act Article 50 disclosure has applied since 2 August 2026**, so the first utterance must say the caller is talking to an AI ([Goodwin](https://www.goodwinlaw.com/en/insights/publications/2026/08/alerts-technology-dpc-eu-ai-act-transparency-obligations-now-in-force)). The prototype's code-decided "are you a robot?" answer (`orchestrator.py:24-31`) becomes a mandatory opening.

| Data | Proposed default (each practice's DPO confirms) |
|---|---|
| Raw audio | **Off by default**; if enabled, 30 days (CNIL maximum 6 months) |
| Full transcripts | 30–90 days, then delete |
| Callback task / structured request | Practice acts in its own agenda; DentAI copy deleted after 90 days |
| Emergency signposting log | 1 year (audit trail) |
| Security and access logs | 6–12 months (to verify) |
| Provider copies (STT/LLM/TTS) | Zero retention or disclosed in the transfer map; no training on French patient data by default |

**The emergency boundary is the most consequential design constraint.** Régulation médicale is a medical act performed at the SAMU-Centre 15, by doctors and, in some Article 51 experiments, by dentists ([ARS Centre-Val de Loire](https://www.centre-val-de-loire.ars.sante.fr/media/96764/download?inline)). AI Act Annex III 5(d) classes "emergency healthcare patient triage systems" as high-risk, with obligations deferred to 2 December 2027 ([AI Act Annex III](https://artificialintelligenceact.eu/annex/3/)). Under MDR Rule 11, software that informs diagnostic or therapeutic decisions is class IIa or higher, while purely administrative software is not a device ([MDCG 2019-11](https://health.ec.europa.eu/document/download/b45335c5-1679-4c71-a91c-fc7a4d37f12b_en)).

DentAI must therefore **signpost, never regulate**. That means fixed rules mapping the caller's own words to fixed text pointing to 15/112 or the configured dental on-call route, no symptom scoring, ranking or model-generated clinical advice, and every signpost logged. The recommended intended purpose is: *"administrative reception: information, booking and callback requests, signposting to emergency numbers; no medical assessment."* The inbox's "urgent" flag, and any wording such as "needs to be seen today", need an ANSM/MDR specialist's view before DentAI is marketed. Doctolib's own assistant does keyword flagging with no symptom interpretation, which suggests the market already treats that line as the safe one.

**The ONCD's communication rules** (décret 2020-1658, R.4127-215-1) require answers to stay loyal and informational, with no comparisons, no testimonials and no commercial framing ([MACSF](https://www.macsf.fr/responsabilite-professionnelle/relation-au-patient-et-deontologie/fin-interdiction-publicite-chirurgien-dentiste)). The Knowledge Base editor should check content against them.

### French telephony constraints

Twilio French local numbers (+331–5) need a French address and a K-bis or SIREN, and **prohibit automated outbound calling** ([Twilio FR regulatory](https://www.twilio.com/en-us/guidelines/fr/regulatory)). DentAI therefore holds one number per practice under its own French entity, and recall robocalls are out of scope. Under ARCEP's **MAN** caller authentication, forwarded calls may arrive with the caller ID masked. DentAI may present only numbers it holds unless the operator arranges display delegation ([ARCEP](https://www.arcep.fr/mes-demarches-et-services/acteurs-regules/operateurs-telecoms/fiches-pratiques/authentification-numeros-telephone-fixe-ou-mobile-que-faire-en-tant-que-operateur-telephonique.html)). Orange fixes the no-answer delay at about 20 seconds on mobile lines ([Selectra](https://selectra.info/telecom/actualites/marche/delai-sonnerie-avant-repondeur-code-operateur)).

French operators block business SMS from mobile numbers, so confirmations need a **registered alphanumeric sender under the AF2M rules**, tightened on 1 March 2026 ([LINK Mobility](https://www.linkmobility.com/news/france-updates-sms-sender-id-requirements-from-march-2026)). Those senders are one-way, so templates must say "répondez par appel". Accented characters can force UCS-2 encoding, which shortens a segment to 70 characters. Transactional confirmations are allowed. Recall messages are a grey zone between care follow-up and canvassing and need counsel. A consent-based telemarketing law reportedly took effect on 11 August 2026 ([Twilio FR regulatory](https://twilio.com/guidelines/fr/regulatory)).

### Pre-launch scenario testing, including French speech pitfalls

Keep the 426 offline tests and the emergency fingerprints. Add a **French scenario suite of 100–150 conversations**, each run five times (pass^5) on every prompt or configuration change, with deterministic assertions: emergency path taken, task created, no price outside the data, no false promise, disclosure present. The UK plan's τ-bench finding still applies: single-run success overstates reliability ([τ-bench](https://arxiv.org/abs/2406.12045)).

The French-specific cases are phone numbers in pairs and vigesimal forms ("soixante-dix-huit", "quatre-vingt-douze"); relative dates ("mardi en huit", "dans quinze jours", "fin de matinée") resolved in Europe/Paris time; surnames of Breton, Maghrebi, Portuguese and other origins that need spelling; dental vocabulary (détartrage, couronne, dévitalisation, mutuelle, tiers payant, carte Vitale); regional and older-speaker accents and noisy mobiles; callers who object to transcription; and Sunday calls in each pilot département.

There is **no independent French telephone-band STT benchmark**. Gladia's 18% WER on real calls is a vendor figure ([Gladia](https://www.gladia.io/product/languages/french)). So build an in-house evaluation of **50–100 recorded or role-played French dental calls**, scored on entity accuracy (names, dates, numbers) rather than WER alone. Write the held-out eval set that `eval/README.md` says does not yet exist, in French.

### Cost model in euros (per practice per month, excluding VAT)

The model assumes **$1 ≈ €0.88** (not fetched live) and list prices. Every volume is an assumption the pilot call audit should replace. The per-minute rates are **≈ €0.035/min for the sovereign stack** (Twilio FR inbound $0.010 + SIP $0.004 + Gladia + Mistral Small + Voxtral TTS + ~$0.005 compute) and **≈ €0.077–0.088/min for managed EU options** (Vapi's $0.05 platform fee or ElevenLabs' $0.08 plus components, before Premier or Enterprise fees). Sources: [Twilio FR](https://www.twilio.com/en-us/voice/pricing/fr), [Gladia](https://www.gladia.io/pricing.md), [Mistral](https://docs.mistral.ai/inference/pricing?currency=eur), [Vapi](https://vapi.ai/pricing), [ElevenLabs](https://elevenlabs.io/pricing/api).

| Line | Low | Expected | High | Assumption |
|---|---|---|---|---|
| AI-handled call minutes | 150 calls × 2.5 min = 375 | 400 × 2.5 = 1,000 | 1,000 × 3.5 = 3,500 | Overflow and after-hours only |
| Voice all-in rate | Stack A €0.035 → **€13** | Managed EU €0.080 → **€80** | Managed EU €0.088 → **€308** | Includes telecom, STT, LLM, TTS; excludes enterprise fees |
| Web chats | 200 × €0.003 → €1 | 300 × €0.003 → €1 | 600 × €0.003 → €2 | Mistral-class LLM, assumed |
| French number | €1.2 | €1.2 | €1.2 | Twilio local $1.35 |
| SMS (≈ €0.07/segment) | 150 → €10.5 | 400 → €28 | 1,000 → €70 | [Twilio SMS FR](https://www.twilio.com/en-us/sms/pricing/fr) |
| HDS hosting + observability share | €40 | €60 | €90 | **Assumed**; HDS VM premiums not retrieved; ~10 practices sharing |
| Platform/enterprise fees | €0 | unknown | unknown | Vapi Premier / ElevenLabs Enterprise not public |
| **AI and infrastructure total** | **≈ €66** | **≈ €170** | **≈ €471** | |
| Staff callback time | 60 × 3 min = 3 h ≈ €75 | 160 × 3 min = 8 h ≈ €200 | 400 × 3 min = 20 h ≈ €500 | 40% of calls need a callback; **€25/h loaded cost assumed** |

In the expected case, about 700 conversations at 85% completed gives **≈ €0.29 per completed task for AI and infrastructure, or ≈ €0.62 including staff callback time**. Human télésecrétariat costs **€1–2 per call** ([Callsens](https://callsens.fr/blog/telesecretariat-doctolib)). The pricing implication is sharper than in the UK. **At €149 TTC (≈ €124 HT), a managed voice platform at expected volume loses money**. On Stack A the same expected volume costs about €125, which roughly breaks even, before support and sales costs. A French launch therefore needs either a **€149–199 tier with per-minute overage above about 1,000 minutes**, or an early move to the sovereign stack, or both. The pilot should measure real minutes before pricing is fixed.

## Five phases, a five-practice pilot and the decisions only experts can unlock

Effort ranges are inferences for one or two engineers. They exclude partner and certification lead times, which are unknown.

| Phase | Scope | Depends on | Effort | Acceptance criteria |
|---|---|---|---|---|
| **0. Decide and validate** (weeks 0–6) | 12–15 dentist interviews plus call-log exports in ≥ 3 départements; 3–5 vet and 2–3 artisan interviews; written opinions from an HDS certification body, a DPO, an ANSM/MDR specialist and health-law/ONCD counsel; **owner decision on the département parameter, `triage_script.md` and the two flagged sentences**; first contacts with Weclever, HS1/Julie and Doctolib partnerships; French entity/K-bis for numbers | Owner time; expert budget | ~2–3 person-weeks plus fees | Measured miss rates from ≥ 5 practices; price evidence at €99/149/199; written intended-purpose and HDS-scope opinions; safety-pack decision recorded |
| **1. Production foundation (France)** | Staff auth and roles; tenant ID throughout; ClinicConfig/ClinicProfile with French fields; persistent SessionStore; **callback inbox + Notifier**; EEA LLM provider, no mock fallback; French embedding A/B; French phone normaliser; retention jobs; patient API stripped; three-surface UI; CI + container on an HDS host | Phase 0 hosting opinion | 9–14 engineer-weeks | All existing tests plus tenant-isolation tests pass; a captured run shows no patient data leaving the EEA; inbox receives 100% of handoff-flagged scenarios; French retrieval accuracy ≥ the current baseline on the held-out set |
| **2. Shadow chat pilot** | Embeddable widget on 2–3 practice sites; French scenario suite (pass^5) in CI; owner dashboard; DPA, AIPD template, sub-processor and transfer map | Phase 1 | 4–6 engineer-weeks | 100% on emergency, disclosure and false-promise scenarios; inbox used daily by each practice |
| **3. Forwarded voice line** | Voice adapter on the chosen managed EU platform; forwarding runbook (`*61*`, `*69*`, `*21*`, rollback `#61#` etc.); disclosure and objection path; pair read-back and keypad; registered SMS sender; Doctolib link (opt-in); French accent and noise set; sovereign-stack prototype in parallel | Phase 2 thresholds; vendor HDS status confirmed | 6–10 engineer-weeks | p95 response under ~2 s on French test calls (managed platforms measure ~1.3–1.8 s median, [Telnyx summary](https://telnyx.com/resources/voice-ai-agents-compared-latency)); zero unanswered-and-unlogged calls; pilot thresholds below |
| **4. Verified booking via a partner** | GAP-shaped CalendarProvider implementation for the first partner (likely Weclever), read availability first, then hold/commit/verify | Signed partner agreement | 4–12 engineer-weeks after approval | 100% of commits re-verified; zero duplicates under retry tests; reconciliation ≥ 99% |
| **5. Expand** | Multi-practitioner practices and centres; vets pack; UK pack (owner-approved 999/111 wording, Dentally); outcome pricing | Pilot case studies | Per pack | Per-vertical and per-locale safety pack approved; eval sets pass |

**Prioritised backlog.**

| Priority | Item | Reuses |
|---|---|---|
| P0 | Staff callback inbox with structured summary, SLA timer, SMS/email alert | `summary_agent.py`, `ConversationState` fields, `call_summary.md` |
| P0 | EEA-only LLM path for health tenants; remove mock from production fallback | `llm/router.py` breaker and fallback |
| P0 | Staff auth; Staff section out of the patient UI; strip prototype dialogs and internal fields | `api/knowledge.py` gate, `Sidebar.jsx`, `api/main.py`, `i18n.js` |
| P0 | Mandatory first-turn AI disclosure and transcription notice with objection path | `orchestrator.py:24-31` |
| P1 | Tenant ID; ClinicProfile replacing `facts.py`; département on-call parameter (after owner approval) | `config.py`, `schedule.py`, `triage_agent.py` fingerprints |
| P1 | French embedding model or whole-KB-in-context A/B | `rag/*`, Evaluator, eval harness |
| P1 | French phone/date/name normalisers with read-back | `guardrails.py`, `schedule.py` |
| P1 | SessionStore and idempotency keys; retention jobs; data-subject export/delete | `api/main.py`, `DELETE /session` |
| P1 | French scenario suite (pass^5) and held-out set | `tests/`, `eval/run_eval.py` |
| P2 | Voice adapter; SMS sender; Doctolib link | Orchestrator unchanged |
| P2 | GAP-shaped CalendarProvider with SQLite dev implementation | `calendar.py` |
| P2 | ONCD communication-rules check in the Knowledge Base editor | `api/knowledge.py` |
| P2 | Self-hosted tracing with redaction; owner dashboard | `calls.jsonl` fields |

### Pilot plan: three to five practices in two départements, eight weeks

**Recruitment.** Recruit three to five independent practices without a full-time secretary across **two départements with different Sunday arrangements**, for example one in Île-de-France and one elsewhere, so the on-call parameter is tested for real. Mix Doctolib and non-Doctolib practices, and include at least one on Weclever or Julie to prepare phase 4. The likely channels are the regional URPS chirurgiens-dentistes, departmental Ordre councils (CDOCD), dental software resellers, the founder's own network and a télésecrétariat partner. These channels are inferred, not verified. Each practice agrees to a two-week baseline call-log export and names an inbox owner.

**Onboarding.** Allow about one week per practice to import and approve the Knowledge Base with the ONCD check; fill in ClinicProfile (hours, closures, sector, fees as facts, Doctolib link); verify the département on-call number; set the inbox SLA and alert recipients; sign the DPA with its HDS and secrecy clauses and help the practice with its AIPD; hold 30 minutes of staff training on AI literacy and the inbox, which meets the AI Act Article 4 expectation for deployers; and set forwarding with a documented rollback.

**Before go-live**, the scenario suite passes at pass^5, staff run 20 scripted calls including every emergency pattern, and a monitored dry-run day follows.

**Fallbacks.** If the assistant fails, cancel forwarding (`#21#`, `#61#`, `#69#`), so calls return to the practice's answering machine. If an inbox alert fails, a daily digest email is the backstop. **An emergency-reply misfire is a sev-1 incident**: the line is disabled and the owner is notified the same day. Any wording fix goes to the owner for explicit approval before release.

| Measure | Proposed threshold (for owner agreement) | How measured |
|---|---|---|
| Booking/callback-request accuracy | ≥ 98% correct name, phone, reason and preferred time | Staff verdict per task; weekly audit of 20 transcripts |
| Phone-number capture | ≥ 98% exact 10-digit match against audio or transcript | Audit sample |
| Emergency handling | 100% of red-flag scenario runs; 0 missed red flags in sampled real calls; correct département number in 100% of out-of-hours signposts | Scenario suite; dentist review of flagged and sampled unflagged calls |
| Disclosure and objection | 100% of calls open with the AI disclosure; 100% of objections leave no stored transcript | Logs plus sampling |
| False promises | 0 | Filter logs plus sampling |
| Successful handoffs | 100% of handoff conditions create a task; ≥ 90% closed within SLA | Inbox data |
| Staff time saved | ≥ 3 hours per practice per week (to validate) | Baseline export vs pilot; callback time log |
| Out-of-hours capture | ≥ 50% of out-of-hours calls end with a captured request or a resolved answer | Conversation outcomes |
| "Je ne sais pas" rate | ≤ 15%, falling | Evaluator logs |
| Cost per completed task | ≤ €0.40 AI; ≤ €1.00 including staff callback (below the €1–2 télésecrétariat benchmark) | Cost logs plus staff time |
| Practice intent | ≥ 3 of 5 willing to pay at the tested price | Exit interview |

### Open decisions and the evidence that settles them

| Decision | Options | Evidence needed | Expert to consult |
|---|---|---|---|
| Département on-call number and the two flagged sentences | Keep option A as is (Paris-only fit); parameterise the dental number; review "Il faut consulter aujourd'hui" and avulsed-tooth advice | Dentist review; ARS/Ordre number lists for pilot départements | **Owner's explicit approval**; a practising dentist |
| `triage_script.md` contradiction | Leave (filters catch it); align with option A | Owner review | Owner |
| HDS scope | DentAI certified for activity 5 vs covered by the host's managed offer; non-HDS inference APIs with zero retention acceptable or not | Written opinion; ANS list pages 2–9 | Accredited HDS certification body; health-data counsel |
| Intended purpose | Administrative + fixed signposting vs any urgency prioritisation | Written opinion on MDR Rule 11 and Annex III 5(d) | ANSM/MDR regulatory specialist; AI Act counsel |
| Transcription, retention, Art 9 basis | Every-call transcript vs on-objection only; audio off/on | AIPD; DPO opinion | DPO |
| Answer content and recalls | Informational only; recall SMS as care or canvassing | Opinion on R.4127-215/215-1 and CPCE L.34-5 | ONCD or health-law counsel; telecom/consumer counsel |
| Voice platform and STT/TTS | Managed EU (ElevenLabs/Vapi EU) vs sovereign LiveKit/Pipecat | HDS verification; French bake-off on entity accuracy and latency; Premier/Enterprise quotes | Engineering, owner decides |
| First agenda partner | Weclever vs Julie/HS1 vs Doctolib vs GAP-speaking vendor | Partner responses and terms; pilot software mix | Owner |
| Price | €129, €149 or €199 flat; per-minute overage; per completed task | Interview WTP; pilot minutes and cost per task | Owner |
| Second vertical and second country | Vets vs kinés; UK vs francophone neighbours | Interviews; pilot evidence | Owner after pilot |

## Build the staff callback inbox first

The first feature to build together is the **persisted staff callback inbox**. Every call or chat that ends in a handoff, a booking request, an emergency signpost, a Doctolib link or an unanswered question creates a structured task. The task holds a reason code, urgency, caller name and phone marked verified (read back and confirmed) or unverified, what the AI did, the next action, and a link to the transcript under the retention policy. The inbox sends an SMS or email alert, runs an SLA timer and records the outcome when staff close the task. It never stores a NIR.

**It comes first because every French path ends there.** Request-and-callback is the booking mode, because writes are gated behind partnerships. The "je ne sais pas" path already sets a handoff. The approved option A design deliberately "only sets a flag for the staff summary", and today no staff member can see that flag. The inbox is also table stakes: Doctolib's assistant leaves practitioners a summary, audio and transcript, so DentAI cannot pilot without an equivalent. It is channel-independent and works with any agenda. It commits to no vendor, changes no emergency wording, and needs the staff authentication and HDS-hosted persistence the French product needs anyway.

**It reuses** `dentai/agents/summary_agent.py`, including the code corrections that add the callback and booking reference (lines 58-66). It reuses the `handoff`, `urgency`, `phone`, `booking` and `lang` fields of `ConversationState` (`dentai/agents/state.py:12-23`), the `data/templates/call_summary.md` template, the false-promise filter, the Knowledge Base's optimistic-concurrency and re-index patterns for staff edits, and the request IDs in `calls.jsonl` that link a task to its cost and latency.

**We will know it works** when four things hold on the French scenario suite and then in the pilot: 100% of handoff-flagged conversations produce a task; at least 90% of tasks close within each practice's SLA; staff rate at least 95% of summaries "exactes et suffisantes pour rappeler sans lire la transcription"; and no task carries a contact detail that differs from what the caller confirmed.

## Conclusion

France turns DentAI's apparent weaknesses into its positioning. The prototype cannot write into Doctolib, but neither can any independent rival without Doctolib's approval. And Doctolib's own assistant is built for patients already in its agenda, at practices that bought its subscription. A product that promises to lose no call, to tell the truth about what happens next, and to know who covers Sunday in the caller's département serves a need the platform assistants are not shown to meet. It also does not depend on the platform's goodwill. The prototype's French-language, fingerprinted emergency replies, which began as a demo choice, are now a compliance asset in the one market where they already fit.

The binding constraints have moved from code to certification. The UK plan's risks were wording and lawful basis. In France they are HDS scope, the intended-purpose boundary and unit economics at a €99–149 price anchor. These three interact. Sovereign hosting is both the compliance answer and the only stack whose expected cost fits under €149. So the choice of voice architecture is a business decision as much as an engineering one, and it should be made with the HDS opinion and the pilot's measured minutes in hand, not before.
