# Privacy, Data-Protection and Regulatory Requirements: AI Receptionist (Voice + Web Chat), UK and EU

Research date: 7 December 2026. Not legal advice. Labels used throughout:
- **[ESTABLISHED]**: stated in legislation or regulator guidance (cited).
- **[VERIFY]**: inference, secondary source only, conflicting sources, or a scope question that a lawyer, DPO or Clinical Safety Officer (CSO) must confirm.
- "(primary text, not re-fetched)" means the citation is to the law itself but the wording was not re-read in this session; check before relying on exact wording.

Method note: about 15 searches/fetches. Primary sources fetched in full: SI 2018/356 regs 3-4, AI Act Article 50 and Annex III, gov.uk DUAA change summary. Much else is from search snippets of regulator pages or law-firm briefings (secondary).

---

## 1. UK GDPR / DPA 2018 / Data (Use and Access) Act 2025; EU GDPR; roles, DPAs, transfers, DPIAs

### Takeaway
The clinic or business is the controller and the AI receptionist vendor is a processor (Art 28 contract, sub-processor list with notice/objection, transfer mechanism for every non-UK/EU sub-processor, DPIA support). The DUAA 2025 is now largely in force (main data-protection changes from about 5 Feb 2026). It eases some rules (recognised legitimate interests, automated decision-making, cookies, "reasonable and proportionate" subject access searches) and adds a duty to handle complaints. It does not change the processor model.

### Cited Findings
- [ESTABLISHED] DUAA received Royal Assent 19 June 2025. Commencement in stages: No.1 Regs (SI 2025/904) brought provisions into force 20 Aug 2025; most Part 2 measures from 1 Dec 2025; the main Part 5 data-protection changes from about 5 Feb 2026. Sources conflict on whether the date is 5 or 6 Feb 2026 — [gov.uk commencement plan](https://www.gov.uk/guidance/data-use-and-access-act-2025-plans-for-commencement); [SI 2025/904](https://www.legislation.gov.uk/uksi/2025/904/made); [Kennedys 2026 (secondary)](https://www.kennedyslaw.com/en/thought-leadership/article/2026/the-data-use-and-access-act-2025-commencement-dates-and-planned-guidance-for-2026)
- [ESTABLISHED] The ICO says all DUAA provisions affecting data protection law and PECR are now in force — [ICO DUAA page](https://ico.org.uk/about-the-ico/what-we-do/legislation-we-cover/data-use-and-access-act-2025/)
- [ESTABLISHED] DUAA changes in the gov.uk summary:
  - a new "recognised legitimate interests" lawful basis (for example crime prevention, safeguarding, emergencies)
  - a more permissive regime for solely automated decisions, with safeguards: inform the person, let them make representations and challenge, human intervention
  - a new duty for organisations to handle data-protection complaints (for example an electronic complaint form, telling people the outcome)
  - subject access: a "stop the clock" rule and "reasonable and proportionate searches"
  - some storage/access technologies (cookies) allowed without consent in low-risk cases
  - simplified international transfer rules

  Source: [gov.uk DUAA data protection changes](https://www.gov.uk/guidance/data-use-and-access-act-2025-data-protection-and-privacy-changes)
- [ESTABLISHED] Processor contracts must meet UK/EU GDPR Art 28. Required terms: act only on documented instructions, confidentiality, security (Art 32), sub-processors only with prior authorisation (general authorisation needs notice of changes and a right to object), assist with data-subject rights and DPIAs, delete or return data at end, audits. (primary text, not re-fetched) — [EU GDPR Art 28, EUR-Lex](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- [ESTABLISHED] A DPIA is required for processing likely to be high risk. Special category data makes that more likely, and Art 35(3)(b) names large-scale special category processing — [ICO: When do we need a DPIA?](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/data-protection-impact-assessments-dpias/when-do-we-need-to-do-a-dpia)
- [ESTABLISHED] EU-US Data Privacy Framework: on 3 Sep 2025 the EU General Court dismissed the Latombe challenge (T-553/23). An appeal to the CJEU (C-703/25 P) is pending. I found no ruling as of this research — [IAPP](https://iapp.org/news/a/european-general-court-dismisses-latombe-challenge-upholds-eu-us-data-privacy-framework); [WilmerHale (secondary)](https://www.wilmerhale.com/en/insights/blogs/wilmerhale-privacy-and-cybersecurity-law-blog/20251201-european-court-of-justice-to-review-challenge-to-eu-us-data-privacy-framework)
- [ESTABLISHED] UK-US data bridge (UK Extension to the DPF): in effect since 12 Oct 2023 under the Data Protection (Adequacy) (United States of America) Regulations 2023. It covers only US organisations that are DPF-certified and have opted into the UK Extension — [ICO](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/adequacy-regulations/how-does-the-uk-extension-to-the-eu-us-data-privacy-framework-work); [gov.uk factsheet](https://www.gov.uk/government/publications/uk-us-data-bridge-supporting-documents/uk-us-data-bridge-factsheet-for-uk-organisations)
- [ESTABLISHED] Other UK transfer tools are the IDTA or the UK Addendum to the EU SCCs. EU transfers use the 2021 SCCs (Decision 2021/914). (primary text, not re-fetched) — [ICO international transfers](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/); [EU SCCs](https://eur-lex.europa.eu/eli/dec_impl/2021/914/oj)

### Inferences (product requirements)
- REQ-DP-1 [ESTABLISHED]: Publish a standard processor DPA, Art 28 / UK GDPR compliant, for both UK and EU customers.
- REQ-DP-2 [ESTABLISHED]: Keep a public sub-processor list (LLM, STT, TTS, telephony, SMS, email, hosting, error logging) with 30 days' notice of changes and a right to object.
- REQ-DP-3 [ESTABLISHED]: For each US sub-processor, record the transfer mechanism: DPF certification (and the UK Extension for UK data) as primary, plus SCCs/IDTA as a fallback. The DPF fallback is advisable because of the pending CJEU appeal; confirming the right approach is a [VERIFY] for counsel.
- REQ-DP-4 [ESTABLISHED]: Ship a DPIA template the customer (controller) can complete. Health-sector tenants will almost certainly need a DPIA, and the vendor must assist (Art 28(3)(f)).
- REQ-DP-5 [ESTABLISHED]: Give customers tooling for the new UK complaints duty and DSARs: export all recordings, transcripts and messages for a phone number or email; delete them; log the action.
- REQ-DP-6 [VERIFY]: Is automatic booking or refusal of an appointment a "significant decision" under the new UK Art 22A-D or EU Art 22? Probably not for routine booking. Urgent-care routing, however, could be argued to have a "similarly significant" effect. Always offer a human route. DPO to confirm.
- REQ-DP-7 [VERIFY]: Vendor as controller for its own purposes (model improvement, analytics on customer data) changes the role analysis. Default: no training on customer data, written into the DPA.

### Gaps
- Exact DUAA Part 5 commencement date (5 vs 6 Feb 2026) and the date the complaints duty takes effect were not confirmed from the statutory instrument text.
- The status of the EU adequacy decision for the UK (renewed in 2025 after DUAA) was not checked this session. Counsel should confirm the EU-to-UK flow if a UK vendor serves EU clinics.

---

## 2. Special category (health) data; NHS DSPT; Caldicott; CQC; GDC; DTAC; DCB0129/0160; MHRA SaMD

### Takeaway
Dental and other healthcare calls routinely contain health data (symptoms, pain, swelling, medication), so an Art 9 condition is needed. For clinics, the usual route is Art 9(2)(h) plus DPA 2018 Sch 1 para 2, but whether booking admin counts as "provision of health care" needs DPO confirmation. NHS practices will expect suppliers to show DSPT "Standards Met" status. DCB0129 scope and MHRA device status hinge on the product's intended purpose. Keep the intended purpose strictly administrative, with fixed emergency signposting rather than clinical prioritisation, and get a CSO opinion.

### Cited Findings
- [ESTABLISHED] Processing special category data needs both an Art 6 lawful basis and a separate Art 9 condition. Art 9(2)(h) (health or social care) pairs with DPA 2018 Sch 1 condition 2. A condition does not apply if the purpose can reasonably be achieved by less intrusive means — [ICO special category rules](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/special-category-data/what-are-the-rules-on-special-category-data/); [ICO conditions](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/special-category-data/what-are-the-conditions-for-processing/)
- [ESTABLISHED] The ICO warns that analytics can infer special category data from ordinary inputs — [ICO special category guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/a-guide-to-lawful-basis/special-category-data)
- [ESTABLISHED] Organisations that access or process NHS patient data are contractually required (NHS standard contract / framework) to complete the DSPT. NHS terms require suppliers to submit and maintain DSPT "Standards Met", which is checked at contract start and renewal — [DPO Centre (secondary)](https://www.dpocentre.com/?p=24021); [CLCH FOI (NHS trust)](https://clch.nhs.uk/about-us/foi/foi-requests/foi202526296)
- [ESTABLISHED / secondary] DSPT v9 (2026-27) puts dentists in Category 3, with a tailored subset of the National Data Guardian standards. Large IT suppliers (50+ staff and £10m+ turnover) are Category 2 and need an independent audit, due by 30 June 2027 — [NHI guide (secondary)](https://nhimg.org/nhs-data-security-and-protection-toolkit-guide); [DSPT news](https://www.dsptoolkit.nhs.uk/News/169)
- [ESTABLISHED] NHS dental practices must appoint a DPO (as public authorities for NHS work). The BDA warns about misleading vendor emails on DSPT and DPO — [BDA](https://www.bda.org/news-and-opinion/news/misleading-emails-about-data-protection-officer-requirements/)
- [ESTABLISHED] DCB0129 applies to manufacturers of health IT and DCB0160 to deploying organisations. Current versions are DCB0129 v4.2 and DCB0160 v3.2 (2018), and both are under national review. NHS England offers an applicability tool — [NHS England: digital clinical safety assurance](https://www.england.nhs.uk/long-read/digital-clinical-safety-assurance/); [NHS England national review](https://www.england.nhs.uk/long-read/national-review-of-clinical-risk-management-standardsdcb0129-and-dcb0160-supporting-information/); [DTAC](https://transform.england.nhs.uk/key-tools-and-info/digital-technology-assessment-criteria-dtac)
- [ESTABLISHED] DTAC is NHS England's baseline for digital health technologies: clinical safety (DCB0129), data protection, technical security, interoperability, usability/accessibility — [DTAC](https://transform.england.nhs.uk/key-tools-and-info/digital-technology-assessment-criteria-dtac)
- [ESTABLISHED] MHRA: device status depends on the intended purpose, and a poorly defined intended purpose is a serious failure — [MHRA: crafting an intended purpose for SaMD](https://www.gov.uk/government/publications/crafting-an-intended-purpose-in-the-context-of-software-as-a-medical-device-samd/crafting-an-intended-purpose-in-the-context-of-software-as-a-medical-device-samd)
- [ESTABLISHED] The MHRA symptom-checker appendix lists software that matches symptoms to conditions or gives match likelihoods as potentially devices. Sources disagree on whether it also lists software that "only signposts the user to suitable care e.g. see your GP, go to A&E" as an example of a device or a non-device. Symptom checkers are class I unless they "allow direct diagnosis" (class IIa) — [MHRA Appendix 1 symptom checkers](https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/1103566/Appendix_1_-_symptom_checkers.pdf); [MHRA stand-alone software guidance](https://www.gov.uk/government/publications/medical-devices-software-applications-apps)
- [ESTABLISHED] An IPEM advice note says software that merely stores, archives or transfers data is not a medical device — [IPEM Feb 2024](https://www.ipem.ac.uk/media/hvaav3fn/advice-note-on-software-in-a-medical-context-feb-2024-final.pdf)
- [ESTABLISHED] GDC: no AI-specific confidentiality guidance found. The GDC joined other UK health regulators in a statement pledging high-level principles for AI regulation, including informing the public about AI's role in their care (Sept 2026). It commissioned a 2024 rapid evidence assessment — [Dentistry.co.uk, 17 Sep 2026 (secondary)](https://dentistry.co.uk/2026/09/17/gdc-to-develop-rules-for-ethical-ai-use-in-healthcare/); [GDC REA](https://www.gdc-uk.org/itineris/research/detail/report/ai-dental-service-rapid-evidence-assessment)
- [ESTABLISHED] The BDA warns that generic AI tools raise confidentiality and GDPR risks — [BDA AI in dental practice](https://bda.org/advice/your-dental-business/data-and-privacy/using-artificial-intelligence-ai-in-dental-practice/)
- [ESTABLISHED / secondary] NHS England guidance on ambient AI scribes (April 2025) makes a DPIA mandatory and expects it to cover audio, transcripts, accuracy, and vendor reuse for training (clinical context, by analogy) — [Mondaq commentary](https://www.mondaq.com/article/1656576)

### Inferences (product requirements)
- REQ-HC-1 [VERIFY]: Lawful basis for health tenants. Art 6(1)(b)/(f) plus Art 9(2)(h) with DPA Sch 1 para 2 (the condition needs a duty of confidentiality, which clinics have). Whether booking and symptom capture count as "provision of health care" needs DPO sign-off. The alternative, explicit consent, is fragile on voice calls.
- REQ-HC-2 [ESTABLISHED]: Data minimisation. Capture only what the booking needs (reason category, urgency flag). Avoid free-text clinical detail beyond what the clinic asks for. Treat every transcript from health/vet tenants as special category: encryption, access control, short retention.
- REQ-HC-3 [ESTABLISHED for NHS-contracted customers]: Plan for DSPT Standards Met (likely Category 3/4 as an SME supplier; [VERIFY] category with NHS England). Also Cyber Essentials (Plus), a DTAC pack, and a DCB0129 clinical safety case if any NHS buyer asks.
- REQ-HC-4 [VERIFY, CSO required]: DCB0129 applicability. A tool that captures symptoms and signposts urgent cases plausibly is "health IT" that could cause harm (for example a missed emergency). Run NHS England's applicability tool and appoint or contract a registered CSO; a hazard log is cheap insurance.
- REQ-HC-5 [VERIFY, regulatory specialist required]: MHRA SaMD. Keep the intended purpose as "administrative appointment booking and message taking; does not diagnose, triage or prioritise clinically". Emergency handling should be a fixed, rule-based script: red-flag keywords lead to "call 999 / NHS 111 / the clinic's emergency line", not model-generated clinical advice. Do not output likely conditions or clinical priority scores. Moving towards urgency scoring that changes clinical prioritisation is the step most likely to make it a medical device (Class I/IIa under UK MDR 2002). EU MDR Rule 11 is stricter.
- REQ-HC-6 [ESTABLISHED principle]: Caldicott principles (justify purpose, use only when necessary, minimum necessary, need-to-know access, comply with law, the duty to share can be as important as the duty to protect, inform patients) map onto the controls above. The National Data Guardian principles were not re-fetched; see the [Caldicott principles, gov.uk](https://www.gov.uk/government/publications/the-caldicott-principles).
- REQ-HC-7 [VERIFY]: CQC. No AI-receptionist-specific CQC guidance found. CQC will assess the clinic (not the vendor) under the "safe" and "well-led" key questions, including information governance. Give clinics evidence packs.

### Gaps
- I could not confirm the current version of the MHRA symptom-checker appendix, or whether pure signposting is classed as a device. This matters a lot.
- No 2026 NHS statement found that puts booking or receptionist software in or out of DCB0129 scope.
- No GDC-specific AI guidance found; the GDC is developing principles (Sept 2026).
- Did not check Scotland, Wales or NI equivalents (the DSPT is England-only).
- EU MDR Rule 11 treatment of triage software was not researched this session.

---

## 3. Call recording and transcription (UK and EU variations, notices, retention, rights)

### Takeaway
In the UK, a business can lawfully record calls on its own system under SI 2018/356 if it makes "all reasonable efforts" to inform users that calls may be intercepted. UK GDPR transparency (Art 13) applies as well. So play a notice at the start of every call. Germany is the strictest: recording or transcribing without all parties' consent risks a criminal offence under §201 StGB, so German deployments need consent captured before recording begins, plus a no-record fallback.

### Cited Findings
- [ESTABLISHED] UK: the Investigatory Powers (Interception by Businesses etc. for Monitoring and Record-keeping Purposes) Regulations 2018 (SI 2018/356), made under IPA 2016 s.46(2), replaced the 2000 Lawful Business Practice Regulations. Interception is authorised only if (among other conditions) "the system controller has made all reasonable efforts to inform every person who may use the telecommunication system... that communications transmitted by means of that system may be intercepted" (reg 4(1)(c)), and it must be for monitoring or record-keeping relevant to the business's activities (reg 4(1)(a)) — [SI 2018/356 reg 4](https://www.legislation.gov.uk/uksi/2018/356/regulation/4/made); [reg 3](https://www.legislation.gov.uk/uksi/2018/356/regulation/3/made); [Explanatory Memorandum](https://assets.publishing.service.gov.uk/media/5a82eb20e5274a2e8ab5a035/Investigatory_Powers__Interception_by_Businesses_etc__for_Monitoring_and_Record-Keeping_Purposes__Regulations_2018_-_EM.pdf)
- [ESTABLISHED] Ofcom does not regulate data protection; the ICO does — [Ofcom](https://www.ofcom.org.uk/complaints/complain-about-phones-or-internet-services/other/data-protection)
- [ESTABLISHED / secondary] Germany: recording the spoken word without the consent of all participants is an offence under §201 StGB (up to 3 years or a fine), and being a participant is no defence. Vendors and commentators say AI processing and transcription are caught and recommend disclosure and consent at the very start of the call — [Scheja & Partners](https://scheja-partners.de/en/insights/trends-takeaways/recording-phone-conversations-the-social-media-trend-with-legal-risks/); [IT-Recht Kanzlei](https://www.it-recht-kanzlei.de/ki-telefonsupport-datenschutz.html); vendor sources [Famulor](https://www.famulor.io/blog/recording-phone-calls-legal-guide-for-the-dach-region-ai-usage), [Mercury.ai](https://mercury.ai/en/blog/ki-telefonassistent-dsgvo-konform)
- [VERIFY] One vendor claims the BfDI regards storing AI-generated call summaries as not "call recording". This was not verified against BfDI publications — [Mixvoip FAQ](https://www.mixvoip.com/faq/compliance/how-does-mixvoip-interpret-the-current-situation-of-using-ai-to-summarize-phone-calls/)

### Inferences (product requirements)
- REQ-REC-1 [ESTABLISHED]: Default greeting in all markets, played before substantive conversation: AI disclosure, recording/transcription notice, the controller's identity, and where to find the privacy notice. It also satisfies the AI Act Art 50 timing (section 4).
- REQ-REC-2 [ESTABLISHED for DE; VERIFY for other EU]: Per-tenant "consent mode". The caller must say yes or press a key before recording and transcript storage start. If they decline, the call continues without stored audio (ephemeral STT only, no retained transcript) or transfers to a human or voicemail. Whether even ephemeral streaming STT counts as "recording" under §201 needs German counsel [VERIFY].
- REQ-REC-3 [VERIFY]: France, Spain, Italy, Netherlands and others generally allow business recording with prior information and a right to object; the CNIL has guidance on telephone recording. Not researched this session, so a per-country legal check is needed before launch.
- REQ-REC-4 [ESTABLISHED]: Recordings and transcripts are personal data, so the right of access and erasure applies. Build per-caller search, export and delete. The DUAA "reasonable and proportionate searches" rule helps, but exports still need to be possible.
- REQ-REC-5: Separate retention for audio and text, configurable per tenant (see section 7).

### Gaps
- No ICO call-recording guidance page was retrieved. ICO guidance on monitoring is mostly employee-focused.
- France (Code pénal art. 226-1, CNIL guidance) and other member states were not verified.

---

## 4. AI-specific: EU AI Act, high-risk scope, UK approach, AI disclosure

### Takeaway
EU AI Act Article 50(1) (tell people they are interacting with AI, unless obvious) has applied since 2 August 2026. The Digital Omnibus (Reg (EU) 2026/1744) did not postpone it; it deferred only the Art 50(2) watermarking duty and the high-risk deadlines. A receptionist is not high-risk unless it evaluates or classifies emergency calls for dispatch or acts as an "emergency healthcare patient triage system" (Annex III 5(d)), so keep emergency handling to signposting. The UK has no AI statute; disclosure flows from UK GDPR transparency and fairness, and from consumer protection law.

### Cited Findings
- [ESTABLISHED] Art 50(1): providers must ensure AI systems "intended to interact directly with natural persons" are designed so people "are informed that they are interacting with an AI system", unless obvious. Art 50(5): information must be "clear and distinguishable" and given "at the latest at the time of the first interaction" — [AI Act Art 50](https://artificialintelligenceact.eu/article/50/) (unofficial consolidation; official: [EUR-Lex Reg 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj))
- [ESTABLISHED / secondary] Digital Omnibus on AI: Reg (EU) 2026/1744, published in the OJ 24 Jul 2026, in force 27 Jul 2026. Art 50(1), (3) and (4) applied from 2 Aug 2026. Art 50(2) watermarking moved to 2 Dec 2026 (sources disagree whether only for systems already on the market). Annex III high-risk obligations moved to 2 Dec 2027, and product-embedded high-risk to 2 Aug 2028. Fines for transparency breaches are up to €15m or 3% of turnover. The Commission's final transparency guidelines were published 20 Jul 2026 — [Goodwin, Aug 2026](https://www.goodwinlaw.com/en/insights/publications/2026/08/alerts-technology-dpc-eu-ai-act-transparency-obligations-now-in-force); [CMS](https://cms.law/en/gbr/publication/digital-omnibus-on-ai-adjusted-timelines-and-transitional-provisions-explained); [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/); [Ropes & Gray](https://www.ropesgray.com/en/insights/viewpoints/2026/08/102nfqm/you-talkin-to-me-operationalising-the-eu-ai-acts-transparency-obligations)
- [ESTABLISHED] Annex III 5(d) is high-risk: "AI systems intended to evaluate and classify emergency calls by natural persons or to be used to dispatch, or to establish priority in the dispatching of, emergency first response services, including by police, firefighters and medical aid, as well as of emergency healthcare patient triage systems." — [AI Act Annex III](https://artificialintelligenceact.eu/annex/3/)
- [ESTABLISHED] If an AI system is a medical device requiring notified-body assessment (EU MDR class IIa or higher), it is high-risk via Art 6(1)/Annex I, now deferred to Aug 2028 by the Omnibus — [CMS](https://cms.law/en/gbr/publication/digital-omnibus-on-ai-adjusted-timelines-and-transitional-provisions-explained) (secondary)
- [ESTABLISHED] The ICO's Guidance on AI and data protection covers fairness, transparency, accuracy and DPIAs for AI — [ICO AI guidance 2.0 PDF](https://ico.org.uk/media/for-organisations/uk-gdpr-guidance-and-resources/artificial-intelligence/guidance-on-ai-and-data-protection-2-0.pdf)

### Inferences (product requirements)
- REQ-AI-1 [ESTABLISHED for EU]: The first utterance and the first chat message must say it is an AI assistant. "Obvious" should not be relied on for natural-sounding voices. Do not let tenants disable this in the EU. In the UK, keep it on by default as fairness/transparency best practice [VERIFY: no UK statute mandates it].
- REQ-AI-2 [ESTABLISHED]: Do not build emergency call classification or dispatch, or clinical triage prioritisation. Hard-code: "If this is an emergency, hang up and call 999/112." That keeps the product outside Annex III 5(d). [VERIFY]: whether flagging "urgent dental pain" for a same-day slot is "emergency healthcare patient triage" (most likely not if no clinical prioritisation is applied, but the Commission's high-risk guidelines should be checked).
- REQ-AI-3: Under the AI Act, the vendor is the provider and the clinic is the deployer. Art 4 AI literacy (in force since Feb 2025) applies to both; give deployers short staff guidance.
- REQ-AI-4 [VERIFY]: Synthetic voice output may be "generated audio" under Art 50(2) (machine-readable marking from 2 Dec 2026). Commentary suggests real-time conversational output may be treated differently. Check the Commission guidelines and the Code of Practice on marking.

### Gaps
- The Commission's July 2026 transparency guidelines were not read directly.
- The UK DSIT white-paper principles and any 2026 UK AI bill status were not researched this session.

---

## 5. ePrivacy / PECR for SMS and email; consumer law for booking confirmations

### Takeaway
Service messages (booking confirmations, reminders, the details a caller asked for) are not direct marketing, so they need no marketing consent. Promotional follow-ups ("book your hygiene visit", reviews with offers) are marketing and need consent or the soft opt-in under PECR reg 22 and its EU equivalents. Keep marketing off by default and separate from transactional sends.

### Cited Findings
- [ESTABLISHED] PECR reg 22: unsolicited marketing by electronic mail (including SMS) to individuals needs prior consent, or the soft opt-in (details obtained in the course of a sale or negotiation of a sale, similar products, a chance to opt out at collection and in every message). (primary text, not re-fetched) — [PECR 2003 reg 22](https://www.legislation.gov.uk/uksi/2003/2426/regulation/22); [ICO electronic mail marketing](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guide-to-pecr/electronic-and-telephone-marketing/electronic-mail-marketing/)
- [ESTABLISHED] The ICO says DUAA provisions affecting PECR are in force — [ICO DUAA page](https://ico.org.uk/about-the-ico/what-we-do/legislation-we-cover/data-use-and-access-act-2025/). Secondary sources report that DUAA raises PECR fines to UK GDPR levels (up to £17.5m or 4%) [VERIFY].

### Inferences (product requirements)
- REQ-MSG-1: Two message classes in the data model, "transactional" and "marketing". Marketing needs a recorded consent or soft-opt-in basis per contact and an opt-out (STOP) in every message.
- REQ-MSG-2 [VERIFY]: Is the soft opt-in available to NHS-funded dental care, given there is no "sale"? Treat it as unavailable; use consent.
- REQ-MSG-3 [VERIFY]: Consumer law. Off-premises/distance contract rules (UK Consumer Contracts Regulations 2013 / DMCCA 2024; EU Consumer Rights Directive) may apply when a booking forms a paid service contract by phone. Deposits, cancellation fees and the 14-day cancellation right for services need checking per vertical (salons and home services especially). Not researched.

### Gaps
- DMCCA 2024 subscription and drip-pricing rules and their effect on deposits were not researched.

---

## 6. Data residency and processor choices (US LLM, voice vendors, ZDR, EU hosting)

### Takeaway
No UK or EU law forces data localisation for this use case. US vendors are lawful with DPF certification (plus the UK Extension) or SCCs/IDTA and a transfer risk assessment. For health tenants, the defensible architecture is EU/UK-region hosting, vendors with zero-data-retention / no-training terms, and a complete sub-processor map. NHS buyers often prefer UK hosting.

### Cited Findings
- [ESTABLISHED] UK-US transfers to DPF-certified US organisations that opted into the UK Extension need no IDTA — [ICO](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/adequacy-regulations/how-does-the-uk-extension-to-the-eu-us-data-privacy-framework-work)
- [ESTABLISHED] The DPF's survival depends on the pending CJEU appeal C-703/25 P; the CJEU struck down its predecessors twice (Schrems I/II) — [CEPA](https://cepa.org/article/european-court-backs-transatlantic-data-pact-for-now/); [heise](https://heise.de/-10965203)

### Inferences (product requirements)
- REQ-RES-1: Store at rest in the UK region for UK tenants and the EU region (for example Frankfurt or Dublin) for EU tenants, with no cross-tenant-region replication.
- REQ-RES-2: For each LLM, STT and TTS vendor, record DPF status, whether its UK Extension opt-in is checked on dataprivacyframework.gov, SCCs in its DPA, regional processing availability, retention defaults, ZDR eligibility, and the no-training clause. Vendor-specific ZDR and regional terms were not researched here [VERIFY with each vendor's current DPA].
- REQ-RES-3 [VERIFY]: A transfer risk assessment (TRA/TIA) is needed for any non-DPF US vendor.
- REQ-RES-4: Abuse-monitoring logs at LLM providers (often about 30 days by default unless ZDR is approved) count as retention. Disclose them in the sub-processor list and the DPIA.

### Gaps
- Current vendor terms (OpenAI, Anthropic, Google, Deepgram, ElevenLabs, Twilio and others) were not checked; these change often.

---

## 7. Practical retention policy (recommendations, not law)

### Takeaway
GDPR sets no fixed periods; storage limitation requires "no longer than necessary" (Art 5(1)(e)). The figures below are design defaults for a product, configurable per tenant, and must be validated by each controller's DPO. Health records rules (for example the NHS Records Management Code) may require booking-related clinical information to sit in the clinic's patient record, not in the AI vendor's store.

### Recommendations [VERIFY with DPO; all are inferences]
| Data | Default | Rationale |
|---|---|---|
| Raw call audio | Off by default for health/vet; otherwise 30 days (max 90) | Highest sensitivity; needed only for QA or disputes |
| Transcripts (full) | 30-90 days, then delete or redact | QA and complaints window |
| Structured booking record / message summary | Pushed to the clinic PMS; vendor copy kept 90 days | Clinic is the system of record |
| Operational logs (no content) | 12 months | Security and audit |
| Security / audit logs of access | 12-24 months | Accountability; DSPT expectations |
| LLM/STT provider copies | Zero (ZDR) or the provider minimum (about 30 days); no training | Minimisation |
| Backups | Purge on rotation of 35 days or less | Erasure requests honoured on backup expiry, documented |
| Marketing consent records | Life of consent + 2 years [VERIFY] | Proof of consent |
| End of contract | Return/export, then delete within 30 days, with a certificate | Art 28(3)(g) |

- [ESTABLISHED] The storage limitation principle is Art 5(1)(e) UK/EU GDPR (primary text, not re-fetched) — [EUR-Lex GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj)

### Gaps
- The NHS Records Management Code retention periods for appointment and booking data were not checked.

---

## 8. Veterinary (RCVS), legal (SRA), accessibility (Equality Act, human option)

### Takeaway
The RCVS (April 2026 advice) applies its existing Code to AI: client and animal confidentiality, DPA 2018 compliance, and no wholly delegated professional or clinical decisions. Animal health data is not special category unless it reveals the owner's health, but it is confidential. Law firms face SRA confidentiality and privilege risks, so default to no recording and minimal content for legal tenants. For accessibility, a human or alternative channel should always be available.

### Cited Findings
- [ESTABLISHED] RCVS: the Code does not mention AI but its principles apply. The Standards Committee agreed AI advice in April 2026: maintain client confidentiality and DPA/UK GDPR rights, and do not wholly delegate professional or clinical decision-making to AI. Lay staff using AI must keep confidentiality — [RCVS AI advice](https://www.rcvs.org.uk/veterinary-professionals/conduct-and-guidance/resources-and-updates/using-artificial-intelligence-ai-in-practice-advice-for-the-profession); [RCVS spring 2026 update](https://www.rcvs.org.uk/veterinary-professionals/conduct-and-guidance/resources-and-updates/standards-and-advice-spring-2026-update)
- [ESTABLISHED] RCVS confidentiality: do not disclose client or animal information to third parties without consent, unless animal welfare or the public interest requires it — [RCVS Code](https://www.rcvs.org.uk/veterinary-professionals/conduct-and-guidance/code-of-professional-conduct-for-veterinary-surgeons)
- [ESTABLISHED] DUAA s.79 (legal professional privilege in relation to data protection) commenced in stages in Sept/Nov 2025 — [gov.uk commencement plan](https://www.gov.uk/guidance/data-use-and-access-act-2025-plans-for-commencement)

### Inferences (product requirements)
- REQ-VET-1: Vet tenants get the same confidentiality controls as health tenants. Emergency script: "If your animal is in immediate danger, call [clinic emergency / out-of-hours provider]". No clinical advice about animals.
- REQ-LEGAL-1 [VERIFY, SRA specialist]: SRA Code para 6.3 (confidentiality) and the duty of privilege. A third-party AI vendor processing client communications is generally acceptable with appropriate contracts (as with outsourced reception), but recording intake calls with potential clients may capture privileged information. Default for legal tenants: record off, no LLM training, UK/EU hosting, conflict-check data minimised. SRA guidance was not fetched this session.
- REQ-ACC-1 [VERIFY, Equality Act 2010 ss.20, 29 duty to make reasonable adjustments for service providers]: Always offer "press 0 / say 'person' to reach a human or leave a message". Provide a text/web chat alternative for deaf or hard-of-hearing callers, support Relay UK, and keep speech pacing adjustable. The EU Accessibility Act (applying from 28 June 2025) covers some e-commerce and consumer banking services; whether it covers SME booking chat widgets [VERIFY]; microenterprises providing services are exempt.
- REQ-ACC-2 (overlaps with automated-decision safeguards): A human route also meets the DUAA/GDPR safeguard expectations for automated decisions.

### Gaps
- SRA guidance on AI and confidentiality, Equality Act case law on automated phone systems, and the scope of the European Accessibility Act were not fetched this session.
- No legal requirements were found specific to salons or home services beyond general GDPR, PECR and consumer law (none researched in depth).

---

## Consolidated "must confirm with an expert" list
1. DPO: Art 9 condition for symptom capture in booking calls (9(2)(h) vs explicit consent); DPIA sign-off; retention defaults.
2. Clinical Safety Officer: DCB0129 applicability and hazard log; emergency signposting script.
3. MHRA / regulatory specialist: confirm the receptionist is not SaMD under UK MDR 2002 and EU MDR Rule 11, given its intended purpose and the emergency signposting.
4. EU AI Act counsel: Annex III 5(d) boundary for urgent-appointment flags; Art 50(2) for synthetic voice.
5. German counsel: §201 StGB consent flow; whether streaming STT without storage is "recording"; Works Council issues for clinic staff monitoring.
6. Per-country EU counsel (FR, ES, IT, NL, IE): call recording and transcription notice and consent rules.
7. Transfer counsel: DPF reliance vs SCCs/IDTA fallback pending CJEU C-703/25 P; EU-UK adequacy status for a UK-based vendor.
8. NHS IG: DSPT category for the vendor; whether NHS dental contracts require supplier DSPT.
9. SRA specialist: privilege and confidentiality for law-firm tenants.
10. Consumer-law counsel: booking deposits and cancellation rights for salons and home services (UK CCR 2013 / DMCCA 2024; EU CRD).
