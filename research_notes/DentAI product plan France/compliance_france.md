# France: Privacy, Health-Data and Regulatory Requirements for an AI Receptionist (Voice and Web Chat) for Dental Practices and Small Businesses

Research date: 7 December 2026. This is not legal advice. It builds on the UK/EU note at `research_notes/DentAI product plan Europe UK/privacy_compliance.md` and reuses its GDPR and EU AI Act findings (Art 50, Annex III 5(d), the Digital Omnibus timeline, DPF). It adds France-specific requirements only.

Labels:
- **[ESTABLISHED]**: stated in law or regulator guidance (cited).
- **[VERIFY]**: inference, secondary source only, or a scope question for a French lawyer, DPO, or medical-device or regulatory expert.
- "(primary text, not re-fetched)": the citation is to the law itself, but the wording was not re-read in this session (Légifrance article pages returned 404 to the fetcher). Check the current version on Légifrance before relying on it.

Method: about 20 searches and fetches. The CNIL référentiel "cabinets médicaux et paramédicaux" (2020) was read in full. The CNIL call-recording page and the ANS HDS page were fetched. The rest comes from search snippets of regulator pages, the ONCD, ARS pages and law-firm or press briefings, labelled as such.

---

## 1. HDS (Code de la santé publique L.1111-8): does the receptionist need HDS-certified hosting? HDS v2, EEA location, certified vendors, US LLM/voice APIs, pseudonymisation

### Takeaway
Yes. Treat HDS as mandatory for the dental product in France. The CNIL's own référentiel for liberal health practices names a "prestataire ... de permanence téléphonique" (a telephone answering service) and online booking platforms. It says such a provider "doit être hébergeur agréé ou certifié" under L.1111-8 when it stores patients' health data on remote servers. Since HDS v2 (in force 16 May 2024, the only valid version from 16 May 2026), certified hosts must store health data in the EEA. Encryption or pseudonymisation does not remove the obligation.

### Cited Findings
- [ESTABLISHED] The CNIL référentiel (adopted July 2020; it applies to liberal health professionals, which covers chirurgiens-dentistes in private practice) says: when the patient software is hosted by a provider ("en général l'éditeur de logiciel, une plateforme de prise de rendez-vous en ligne ou une plateforme de télémédecine"), or when storage of patients' health data is entrusted to a remote provider ("par exemple, un prestataire de sauvegarde ou de permanence téléphonique"), "ce prestataire doit être hébergeur agréé ou certifié ... conformément aux dispositions de l'article L. 1111-8 du code de la santé publique" — [CNIL référentiel cabinets médicaux et paramédicaux (copy hosted by CNOM)](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf); [CNIL announcement](https://cnil.fr/fr/la-cnil-publie-trois-referentiels-pour-le-secteur-de-la-sante)
- [ESTABLISHED] The same référentiel says that any provider processing data for the practitioner (maintenance company, online platform, HDS host) must sign an Art 28 GDPR contract covering: instructions only, staff confidentiality undertakings, security, no sub-processor without prior written authorisation, assistance with patient rights, deletion or return at the end of the contract, audits, its own Art 30.2 register, and notification of incidents "dans les meilleurs délais" — [CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)
- [ESTABLISHED] HDS v2 was approved by arrêté of 26 April 2024 and published in the JO on 16 May 2024. Requirement 28 requires storage within the EEA, including by the host's subcontractors. Requirement 31 requires the host to publish and maintain a map of transfers outside the EEA. Requirement 29 requires the safeguards to be set out in the contract. Previously certified hosts had 24 months, until 16 May 2026, to move to v2 — [ANS press release](https://esante.gouv.fr/espace-presse/publication-au-journal-officiel-du-referentiel-de-certification-hds-souverainete-des-donnees-et-ameliorations-du-referentiel); [CMS Francis Lefebvre](https://cms.law/fr/fra/news-information/nouveau-referentiel-de-certification-des-hebergeurs-de-donnees-de-sante-hds) (secondary)
- [ESTABLISHED] After 16 May 2026, valid HDS certificates attest to v2 only; v1.1 certificates are no longer valid. The ANS counted about 411 certified hosts in May 2026 — [ANS list page / SantExpo May 2026 deck, via search snippet](https://esante.gouv.fr/offres-services/hds/liste-des-hebergeurs-certifies)
- [ESTABLISHED] The ANS HDS page lists six certifiable activities: (1) physical sites; (2) hardware infrastructure; (3) and (4) the platform and application-hosting platform; (5) administering and operating the information system that contains health data; (6) backup. It expects HDS **v2.1** to be published around October 2026 (the accreditation referential v2.1 is dated 12 June 2026). ANS FAQ entries updated 22 Sep and 25 Nov 2026 state that **encrypted or pseudonymised health data remains subject to certification**, and that a host's own subcontractors need not be certified, although certified subcontractors are recommended — [ANS HDS page](https://esante.gouv.fr/produits-services/cybersecurite/hds)
- [ESTABLISHED / secondary] EEA localisation alone does not remove exposure to extra-EU laws such as the US CLOUD Act — [ANS / search snippet](https://esante.gouv.fr/espace-presse/publication-au-journal-officiel-du-referentiel-de-certification-hds-souverainete-des-donnees-et-ameliorations-du-referentiel); [donneespersonnelles.fr](https://www.donneespersonnelles.fr/hebergement-donnees-sante-hds) (secondary)
- [ESTABLISHED, vendor claim] Microsoft says Azure, Dynamics 365 and Microsoft 365 are HDS-certified. Its page does not single out Azure OpenAI — [Microsoft Learn: HDS France](https://learn.microsoft.com/en-us/compliance/regulatory/offering-hds-france)
- [ESTABLISHED, vendor claim] OVHcloud publishes an HDS guarantees page (transfer map required by v2) — [OVHcloud docs](https://docs.ovhcloud.com/es/guides/account-and-service-management/account-information/hds-garanties.md)
- [VERIFY] Status of AWS, Google Cloud, Scaleway, Outscale, Mistral AI, OpenAI, Twilio, Vonage, ElevenLabs, Deepgram and others. The official ANS list is paginated (9 pages). The fetcher saw only page 1, so none of these could be confirmed or ruled out. I found no source saying Mistral AI or OpenAI hold HDS certification for their APIs — [ANS list](https://esante.gouv.fr/offres-services/hds/liste-des-hebergeurs-certifies)
- [ESTABLISHED / press] In April 2026 the State picked Scaleway (Iliad) to replace Microsoft Azure as host of the Health Data Hub. Migration is expected to finish around end-2026 or early 2027 — [Euronews, 24 Apr 2026](https://www.euronews.com/health/2026/04/24/france-moves-public-health-data-from-microsoft-to-french-cloud-provider); [Maddyness](https://www.maddyness.com/2026/04/23/health-data-hub-scaleway-remplace-enfin-microsoft/)
- (primary text, not re-fetched) CSP L.1111-8: any person hosting personal health data collected during prevention, diagnosis, care or medico-social follow-up, on behalf of the persons or bodies that produced or collected it, or of the patient, must be certified when the medium is digital. Hosting without certification is a criminal offence (CSP L.1115-1; reported as 3 years and €45,000) — [Légifrance CSP L.1111-8](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006072665/LEGISCTA000006185225/)

### Inferences
- **REQ-FR-HDS-1 [ESTABLISHED]:** Every component that *stores* French dental tenants' data must run on an HDS-certified host (in the EEA, v2 certificate), and DentAI's contract must flow the HDS clauses through. This covers the database of callers, booking and callback requests, symptoms and reason for visit, transcripts, recordings and logs. Simplest route: deploy the France tenant on an HDS-certified IaaS or PaaS (OVHcloud, Scaleway, Outscale, or Azure France regions; confirm each on the ANS list). DentAI then operates as a client of a certified host for activities 1-4 and 6.
- **REQ-FR-HDS-2 [VERIFY, HDS auditor or counsel]:** Whether DentAI itself needs HDS certification for activity 5 ("administration et exploitation du SI contenant des données de santé"). SaaS editors that operate the application layer on top of a certified IaaS are commonly told they must be certified for activity 5 (or have it covered by the host's managed offer). Get an opinion from an accredited HDS certification body (list on esante.gouv.fr) before signing French clinics. Budget for HDS certification (ISO 27001-based) if required.
- **REQ-FR-HDS-3 [VERIFY, high priority]:** Real-time processing by US LLM, STT and TTS APIs (OpenAI, Anthropic, Deepgram, ElevenLabs and similar) is the hardest point. HDS v2 Req 28 requires *storage* in the EEA. Transient processing by a non-HDS sub-processor that retains data (abuse-monitoring logs, typically about 30 days) likely amounts to hosting or storage outside the HDS scope, and transfer outside the EEA must be mapped and disclosed (Req 31). Defensible options, best first: (a) EU-hosted models on HDS-certified infrastructure (for example Mistral or open-weights models self-hosted on OVHcloud, Scaleway or Outscale; Azure OpenAI in an EU region under Microsoft's HDS scope, if Microsoft confirms that Azure OpenAI is in scope); (b) EU-region endpoints with zero data retention (ZDR) and contractual no-storage, documented as transient processing; (c) US APIs only for tenants that are not health (non-dental small businesses). Counsel must confirm whether (b) is acceptable.
- **REQ-FR-HDS-4 [ESTABLISHED]:** Pseudonymising or encrypting transcripts before sending them to a vendor does **not** exempt that vendor from HDS (ANS FAQ). Use it as a security measure, not as a compliance route.
- **REQ-FR-HDS-5 [ESTABLISHED]:** Publish a sub-processor and transfer map for French health tenants (mirrors HDS Req 31). Clinics will ask for the HDS certificate scope and version (v2).
- For non-health small businesses, HDS does not apply, so the standard GDPR stack from the UK/EU note is sufficient.

### Gaps
- Could not read pages 2-9 of the ANS certified-host list, so vendor-by-vendor HDS status is unconfirmed.
- HDS v2.1 content (expected October 2026) was not read.
- No authoritative ANS statement was found on whether a real-time AI inference API counts as "hébergement".
- SecNumCloud: the SREN law (2024) and its decree restrict sensitive data for State administrations and some operators to sovereign clouds protected from non-EU laws, per press summaries. It does not appear to bind private dental practices, but this was not confirmed from the text — [Euronews](https://www.euronews.com/health/2026/04/24/france-moves-public-health-data-from-microsoft-to-french-cloud-provider) (secondary). [VERIFY]

---

## 2. CNIL: health-professional guidance, the 2020 référentiel, call recording, AI recommendations

### Takeaway
The CNIL référentiel (2020, non-binding but the reference point) sets the legal basis for appointment booking as **legitimate interest**. It limits secretariat access to what the task needs, requires Art 28 contracts and HDS hosting for remote providers, and sets the practice-record retention at 20 years (5 active + 15 archived). The CNIL's call-recording doctrine requires an oral notice at the start of the call, a right to object, a maximum of 6 months for recordings, and no permanent or systematic recording without a legal basis. The CNIL page itself says this doctrine is "obsolète" and being updated.

### Cited Findings
- [ESTABLISHED] The référentiel is adopted under Art 8-I-2-b of the Loi Informatique et Libertés. It is addressed to "professionnels de santé exerçant à titre libéral" and excludes health centres, establishments and CPTS. It "n'a pas de valeur contraignante". Practitioners who deviate from it must justify doing so — [CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)
- [ESTABLISHED] Suggested legal bases: "La prise de rendez-vous: Intérêt légitime". The medical record is a legal obligation. Telemedicine is a legitimate interest — [CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)
- [ESTABLISHED] Secretariat staff may access only what is needed: practice management, in particular "la gestion des rendez-vous", plus some medical information "dans des conditions strictement limitées ... et sous le contrôle du professionnel de santé" — [CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)
- [ESTABLISHED] Retention: practice-management data may be kept 20 years from the last care: 5 years in the active base from the last action on the file, then 15 years archived on a separate medium with equivalent security, then deleted or anonymised. Software vendors are expected to build automatic archiving at the due date — [CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)
- [ESTABLISHED] Patients must be informed under GDPR Arts 12-14, for example by a notice in the waiting room or "un courriel confirmant un rendez-vous". The référentiel also warns that "messageries instantanées ou « chat » doivent être utilisées avec la plus grande précaution" — [CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)
- [ESTABLISHED] AIPD (DPIA) and a DPO: the CNIL considers these "devraient être nécessaires" for group practices sharing an information system above 10,000 patients a year. Under Art 28, the processor must supply what the controller needs for the AIPD — [CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)
- [ESTABLISHED] CNIL call-recording doctrine (page dated 5 May 2009, marked "obsolète et ... en cours de mise à jour"): recording is allowed only for a recognised, proportionate need (training, evaluation, service quality, proof in limited cases). Legal basis: legal obligation or legitimate interest. Callers get an oral message at the start (existence, purpose, right to object) plus a pointer to full information (website or a "mentions légales" key). Right to object on legitimate grounds. Recordings kept **max 6 months**, analysis documents max 1 year. Good practice: buffer recordings deleted within days. "Permanent or systematic" recording is not allowed without a legal text. The page says nothing about AI or transcription — [CNIL: écoute et enregistrement des appels](https://www.cnil.fr/fr/lecoute-et-lenregistrement-des-appels-sur-le-lieu-de-travail)
- [ESTABLISHED] The former simplified norm NS 57 (6-month cap) has had no legal value since 25 May 2018, but it remains doctrine — [CNIL NS 57 / search snippet](https://WWW.cnil.fr/sites/cnil/files/atoms/files/ns57.pdf)
- [ESTABLISHED] CNIL AI recommendations: final recommendations on developing AI systems, including legitimate interest (19 June 2025). Reusing future user conversations of a chatbot to improve the model can rest on legitimate interest only with "garanties fortes". The CNIL published an "IA et santé" sheet (5 March 2026). A CNIL-HAS guide on AI in a care context was consulted on until 16 April 2026 and published as 11 sheets — [CNIL intérêt légitime](https://cnil.fr/fr/recommandations-developpement-ia-interet-legitime); [CNIL IA et santé](https://www.cnil.fr/fr/ia-et-sante-developper-et-evaluer-des-systemes-ia-conformes); [CNIL-HAS guide](https://cnil.fr/fr/node/169212)

### Inferences
- **REQ-FR-CNIL-1 [ESTABLISHED]:** Position DentAI as the clinic's **processor** (sous-traitant) under an Art 28 DPA that mirrors the référentiel's checklist. The clinic is the controller. Legal basis for booking is legitimate interest. Health data falls under the Art 9(2)(h) care exception, as the référentiel frames it [VERIFY with DPO for symptom capture].
- **REQ-FR-CNIL-2 [ESTABLISHED]:** Data minimisation modelled on the "secrétariat" rule. Capture identity, contact details, reason category and urgency flag only. No diagnosis and no free-text medical history beyond what the clinic configures. Do **not** collect the NIR (social security number) by phone.
- **REQ-FR-CNIL-3 [ESTABLISHED]:** The opening message on every call states: AI assistant, practice name (controller), recording or transcription and its purpose, the right to object (with a working no-record path), and where to find the full notice ("appuyez sur 9" or the practice website). Send a privacy link in the booking-confirmation SMS or email.
- **REQ-FR-CNIL-4 [ESTABLISHED as doctrine]:** Audio recordings are off by default. If enabled, keep them **≤ 6 months** (recommended: 30 days). Derived QA or analysis notes: ≤ 1 year. Avoid "systematic" recording of every call unless the purpose is documented in the AIPD (quality, proof of the booking request). [VERIFY] whether storing an AI transcript of every call counts as "systematic recording" in the CNIL's eyes, given the page is obsolete.
- **REQ-FR-CNIL-5 [ESTABLISHED]:** No reuse of French patient transcripts to train or improve models by default. Any such reuse needs a separate purpose, safeguards and, for health data, likely its own legal basis or the research formalities (LIL Arts 72 ff.).
- **REQ-FR-CNIL-6:** Provide an AIPD template for clinics. Not always mandatory for a single practice, but voice AI plus health data plus new technology makes one advisable, and it is required for larger group practices.

### Gaps
- No CNIL page was found specifically on AI voice agents or automated call transcription. The CNIL's 2026 work programme mentions further AI work, not this topic — [CNIL programme 2026](https://cnil.fr/fr/accompagnement-des-professionnels-le-programme-de-travail-de-la-cnil-pour-2026)
- The updated version of the call-recording page (in progress) was not found.

---

## 3. Secret médical / secret professionnel (CSP L.1110-4), dental code of ethics, ONCD positions, communication rules

### Takeaway
Professional secrecy covers all information about the patient and binds everyone working with the practitioner, including secretaries and outsourced providers. A breach is a criminal offence. The ONCD has no published position on AI phone receptionists that I could find. Dental advertising was liberalised by décret 2020-1658 (R.4127-215-1), but communication must stay loyal, honest and non-comparative, without testimonials, and must not treat the profession as a commerce. The receptionist's scripted answers count as the practice's communication.

### Cited Findings
- (primary text, not re-fetched) CSP L.1110-4: every person cared for has the right to respect for private life and secrecy covering all information about them. The secret applies to all professionals and to any person in contact with them through their activities. Breach is punished under Code pénal 226-13 (1 year and €15,000) — [Légifrance CSP](https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006072665/LEGISCTA000006170987/)
- [ESTABLISHED] The CNIL référentiel applies secrecy to the secretariat and to maintenance providers. The latter must access data "dans le respect du secret médical", with encryption so technicians cannot read the data — [CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf)
- [ESTABLISHED / secondary] Décret n° 2020-1658 of 22 Dec 2020 amended the dental code of ethics. R.4127-215 now keeps only the ban on practising the profession "comme un commerce" (the old ban on "tous procédés directs ou indirects de publicité" was removed). The new R.4127-215-1 governs allowed communication: loyal, no comparisons with other practitioners, no third-party testimonials — [MACSF](https://www.macsf.fr/responsabilite-professionnelle/relation-au-patient-et-deontologie/fin-interdiction-publicite-chirurgien-dentiste); [ONCD recommendations 2021](https://www.information-dentaire.fr/wp-content/uploads/2021/05/publicite-recommandations-ordinales-06052021.pdf); [Conseil d'État 6 Nov 2019, n° 420225](https://www.conseil-etat.fr/fr/arianeweb/CE/decision/2019-11-06/420225)
- [ESTABLISHED / secondary] The ONCD updated its communication recommendations (version of 29/03/2023) and announced a further update in La Lettre n° 232 (Sept-Oct 2026), which I could not read — [ONCD La Lettre 232](https://www.ordre-chirurgiens-dentistes.fr/wp-content/uploads/2026/08/ONCD-LA-LETTRE-232_SEPT-OCT-2026.pdf)
- [ESTABLISHED / secondary] ONCD publications discuss AI and digital ethics (La Lettre 2025-2026), and the Council of European Dentists updated its AI resolution in May 2025. None found addresses AI receptionists — [ONCD La Lettre 227](https://www.ordre-chirurgiens-dentistes.fr/wp-content/uploads/2026/01/ONCD-LA-LETTRE-227.pdf); [CED resolution](https://www.cedentists.eu/wp-content/uploads/2025/05/CED-DOC-2025-018-F-FIN.pdf)

### Inferences
- **REQ-FR-SECRET-1 [ESTABLISHED]:** The DPA must include a professional-secrecy clause (L.1110-4 / 226-13). DentAI staff with any access to French health tenants sign confidentiality undertakings. Support access is break-glass only, logged, and the clinic can see it.
- **REQ-FR-SECRET-2 [ESTABLISHED]:** Do not disclose patient information to callers without identity checks. A third party asking "is my mother booked tomorrow?" gets no confirmation. Callback-only flows for anything patient-specific.
- **REQ-FR-ETHIC-1 [ESTABLISHED / secondary]:** Knowledge-base content and the assistant's answers must stay informational: hours, access, accepted cards (carte Vitale, tiers payant), conventionnement sector and fees as factual information. No promotional claims, no comparisons with other dentists, no patient testimonials, no "best implantologist" claims, no discount pushes. Add a "communication rules" lint to the knowledge-base editor for French dental tenants.
- **REQ-FR-ETHIC-2 [VERIFY, ONCD or counsel]:** Whether AI disclosure and the practice's use of an outsourced AI service need mention to the Conseil départemental (télésecrétariat contracts were historically communicable to the Ordre under the general rule that practitioners' professional contracts are communicated). Not confirmed for 2026.

### Gaps
- No ONCD position on AI receptionists or télésecrétariat was found.
- The text of R.4127-201 et seq. was not re-read on Légifrance this session.

---

## 4. Emergency handling: SAMU-Centre 15, dental on-call service, SAS; régulation médicale; MDR Rule 11 / ANSM; AI Act Annex III 5(d) and Art 50

### Takeaway
Out-of-hours dental emergencies (Sundays and public holidays) go through a dental on-call service organised by the departmental Ordre councils and ARS. Regulation is via 15 / SAMU, done by doctors and, in several regions under Art 51 experiments, by dentists at the SAMU. Régulation médicale is a medical act. An AI receptionist must therefore never "regulate". It should signpost (15 or 112 for life-threatening situations, the local dental on-call service for dental emergencies) using fixed rules. Clinical urgency scoring risks both medical-device status under MDR Rule 11 and high-risk status under AI Act Annex III 5(d) ("emergency healthcare patient triage systems").

### Cited Findings
- [ESTABLISHED] Regulation of dental emergencies is normally done by doctors at the SAMU-15. Art 51 experiments integrate dentists into SAMU-Centre 15 regulation on Sundays and public holidays (Centre-Val de Loire by ARS arrêté; Auvergne-Rhône-Alpes in Drôme, Isère, Loire and Rhône from Feb 2022; Nouvelle-Aquitaine in Gironde and Deux-Sèvres). Departmental Ordre councils draw up the on-call rosters — [ARS Centre-Val de Loire cahier des charges](https://www.centre-val-de-loire.ars.sante.fr/media/96764/download?inline); [ARS Nouvelle-Aquitaine](https://www.nouvelle-aquitaine.ars.sante.fr/la-permanence-des-soins-dentaires-en-nouvelle-aquitaine-organisation-et-fonctionnement); [ARS ARA](https://www.auvergne-rhone-alpes.ars.sante.fr/media/107389/download)
- [ESTABLISHED] In Île-de-France the regional Ordre council regulates urgent dental requests on Sundays and public holidays from 8:00 to 16:00. "En cas d'urgence vitale, faites le 15" — [ARS Île-de-France](https://www.iledefrance.ars.sante.fr/permanence-des-soins-dentaires)
- [ESTABLISHED, from the UK/EU note] AI Act Annex III 5(d) lists as high-risk AI "intended to evaluate and classify emergency calls ... or ... emergency healthcare patient triage systems". Annex III obligations are deferred to 2 Dec 2027 by the Digital Omnibus (Reg 2026/1744). Art 50(1) disclosure has applied since 2 Aug 2026 — [AI Act Annex III](https://artificialintelligenceact.eu/annex/3/); [Goodwin](https://www.goodwinlaw.com/en/insights/publications/2026/08/alerts-technology-dpc-eu-ai-act-transparency-obligations-now-in-force)
- (primary text, not re-fetched) EU MDR 2017/745 Annex VIII Rule 11: software intended to provide information used to take decisions for diagnostic or therapeutic purposes is class IIa or higher. MDCG 2019-11 guidance treats software for purely administrative purposes (such as appointment booking) as not a medical device — [EUR-Lex MDR](https://eur-lex.europa.eu/eli/reg/2017/745/oj); [MDCG 2019-11](https://health.ec.europa.eu/document/download/b45335c5-1679-4c71-a91c-fc7a4d37f12b_en)

### Inferences
- **REQ-FR-EMER-1 [ESTABLISHED]:** A hard-coded red-flag script (no model-generated clinical advice). Life-threatening signs (breathing difficulty, major facial swelling reaching the eye or neck, uncontrolled bleeding, major trauma) lead to "Raccrochez et appelez le 15 (ou le 112)". Dental emergencies out of hours lead to the dental on-call number configured per department (the departmental Ordre or ARS number, or "le 15 vous orientera vers le chirurgien-dentiste de garde"). The clinic configures the local number. Never say the AI "évalue" or "régule" urgency.
- **REQ-FR-EMER-2 [VERIFY, medical-device or regulatory expert, ANSM]:** An "urgent" flag that offers the clinic's same-day emergency slot, based on the patient's own statement ("j'ai très mal", "dent cassée"), is probably administrative routing, not triage. Any scoring, ranking or symptom-based recommendation probably is triage. Document the intended purpose as "administrative reception: information, booking and callback requests, signposting to emergency numbers; no medical assessment".
- **REQ-FR-EMER-3 [ESTABLISHED]:** Art 50 AI disclosure at the first interaction, in French ("Bonjour, vous êtes en relation avec l'assistant virtuel du cabinet du Dr X").
- **REQ-FR-EMER-4:** Log every emergency signposting event, so the clinic can audit it.

### Gaps
- The SAS (Service d'accès aux soins) generalisation status in 2026 and its handling of dental demand were not researched in primary sources. [VERIFY]
- SOS Dentaire and other private emergency services were not researched.
- No ANSM statement on administrative AI receptionists was found.

---

## 5. Call recording legality (Code pénal 226-1) and telemarketing / SMS rules

### Takeaway
Under Code pénal 226-1, recording private words without consent is a crime (1 year, €45,000). Consent is presumed when recording is done openly and the parties know and do not object. A clear opening notice plus a right to object therefore makes business call recording lawful in France, unlike Germany's stricter consent model. Transactional SMS (confirmations, reminders) are not prospection. Marketing calls and SMS require opt-in.

### Cited Findings
- [ESTABLISHED / secondary] 226-1: recording words spoken privately or confidentially without the author's consent is an offence (1 year, €45,000). When recording is done "au vu et au su" of the persons without objection, consent is presumed. Case law holds that a conversation purely about professional activity is not covered — [Recordinglaw FR](https://www.recordinglaw.com/fr/france/recording-laws/recording-conversations/); [MACSF](https://www.macsf.fr/responsabilite-professionnelle/cadre-juridique/un-enregistrement-clandestin-peut-il-etre-une-preuve-lors-d-un-proces) (secondary)
- [ESTABLISHED] CNIL doctrine: oral notice at the start and a right to object (see section 2) — [CNIL](https://www.cnil.fr/fr/lecoute-et-lenregistrement-des-appels-sur-le-lieu-de-travail)
- (primary text, not re-fetched) CPCE L.34-5: direct marketing by automated calling machines, fax, email or SMS to individuals requires prior consent. Bloctel (Code de la consommation L.223-1) concerns telephone canvassing, not transactional calls — [Légifrance CPCE L.34-5](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032229442)

### Inferences
- **REQ-FR-REC-1 [ESTABLISHED]:** Open notice before recording or transcription, plus the right to object. If the caller objects ("je ne souhaite pas être enregistré"), the call continues with no stored audio and no retained transcript (structured booking fields only), or transfers to a human or voicemail. Because health conversations are inherently private, do not rely on the "professional conversation" exception.
- **REQ-FR-REC-2 [ESTABLISHED]:** Booking confirmations and reminders by SMS are transactional and allowed. Any recall campaign or promotional message needs prior consent, a STOP mechanism and sender identification. Recall-for-check-up messages are a grey zone [VERIFY]: are they "prospection" or care follow-up? Also check the ethics rules on solicitation (R.4127-215).
- [VERIFY] A 2025 French law was reported to move telephone canvassing to an opt-in regime from August 2026. Not confirmed in this session; relevant only if any outbound marketing calling is ever offered.

### Gaps
- Primary text of 226-1 and the leading Cour de cassation decisions was not fetched.

---

## 6. Data transfers: EU-US DPF, CNIL and health data on US cloud, Health Data Hub precedent

### Takeaway
GDPR transfers to DPF-certified US vendors are lawful (pending CJEU appeal C-703/25 P, per the UK/EU note). For French health data, though, HDS v2 adds EEA storage and a published transfer map. Health-sector buyers and the State are moving away from US hyperscalers: the Health Data Hub chose Scaleway in April 2026. Practically, for French dental tenants, sovereign or EEA-only processing is the market expectation.

### Cited Findings
- [ESTABLISHED] HDS v2 EEA storage and transfer-map requirements (section 1) — [ANS](https://esante.gouv.fr/espace-presse/publication-au-journal-officiel-du-referentiel-de-certification-hds-souverainete-des-donnees-et-ameliorations-du-referentiel)
- [ESTABLISHED / press] Health Data Hub moved from Microsoft Azure to Scaleway (April 2026). In 2020, associations had challenged the Azure hosting before the Conseil d'État — [Euronews](https://www.euronews.com/health/2026/04/24/france-moves-public-health-data-from-microsoft-to-french-cloud-provider); [Le Monde Informatique](https://www.lemondeinformatique.fr/actualites/lire-l-etat-accelere-la-sortie-de-microsoft-azure-du-health-data-hub-99278.html)
- [ESTABLISHED, from the UK/EU note] DPF status depends on CJEU appeal C-703/25 P — [CEPA](https://cepa.org/article/european-court-backs-transatlantic-data-pact-for-now/)

### Inferences
- **REQ-FR-XFER-1:** French health tenants run in an EEA-only processing mode: storage, STT, LLM, TTS and logs. Any non-EEA processing must be listed in the published transfer map and covered by DPF or SCCs plus a transfer impact assessment (TIA).
- **REQ-FR-XFER-2 [VERIFY]:** For a sales advantage, prefer European-owned providers (OVHcloud, Scaleway, Outscale; Mistral or open-weights models) for the dental product. US-owned EU regions are lawful but face CLOUD Act objections from buyers.

### Gaps
- The October 2020 Conseil d'État order and the CNIL's memo on the Health Data Hub were not retrieved in primary form.

---

## 7. Accessibility and human alternative; practical retention

### Takeaway
RGAA is binding on the public sector. The European Accessibility Act (transposed in France, applicable since 28 June 2025) covers specific private services, and micro-enterprises are exempt. A dental receptionist is most likely outside scope, but a human or alternative channel should always be offered. Retention should follow the CNIL référentiel for booking data and the CNIL recording doctrine for audio.

### Cited Findings
- [VERIFY] RGAA and EAA scope were not fetched in this session. EAA private-sector scope (e-commerce, banking, telecoms, transport) and the micro-enterprise exemption are general knowledge and need confirming.
- [ESTABLISHED] Retention anchors: practice data 5 years active + 15 years archived (référentiel); recordings ≤ 6 months; analysis documents ≤ 1 year (CNIL doctrine) — [CNIL référentiel](https://www.conseil-national.medecin.fr/sites/default/files/cnil_referentiel_cabinets_med.pdf); [CNIL recording](https://www.cnil.fr/fr/lecoute-et-lenregistrement-des-appels-sur-le-lieu-de-travail)

### Inferences (recommended defaults, not law)
| Data | Default for FR dental tenants | Basis |
|---|---|---|
| Audio recordings | Off by default; if on, 30 days (max 6 months) | CNIL recording doctrine |
| Full transcripts | 30-90 days, then delete | Minimisation; QA and complaints window |
| Structured booking or callback request | Push to the clinic's practice software, then delete from DentAI after 90 days; the clinic keeps the 20-year file | Référentiel (20 years applies to the patient file held by the clinic) |
| Emergency signposting log | 1 year | Analysis documents ≤ 1 year; audit trail |
| Security and access logs (traces) | 6-12 months [VERIFY] | Référentiel lists "traces" as data; CNIL logging recommendation commonly 6-12 months |
| LLM vendor abuse logs | Zero (ZDR) or disclosed | HDS Req 28/31 |

- **REQ-FR-ACC-1:** "Tapez 0 / dites 'parler à quelqu'un'" leads to transfer to the practice, voicemail, or a guaranteed callback. The web chat has a phone or email fallback. Target WCAG 2.1 AA for the chat widget.

### Gaps
- Logging retention under CNIL "journalisation" recommendations was not fetched.
- RGAA and EAA applicability was not verified from primary sources.

---

## Items needing an expert (summary)
1. **HDS certification body or counsel:** Does DentAI need its own HDS certificate (activity 5)? Is real-time inference by non-HDS or US LLM, STT and TTS APIs lawful for French dental tenants, and with which safeguards? Confirm vendor HDS status on the ANS list.
2. **DPO:** Art 9 condition for symptom capture; AIPD; whether every-call transcription is "systematic recording"; retention defaults.
3. **Regulatory (ANSM or MDR) expert:** "urgent slot" flag vs. triage (MDR Rule 11; AI Act Annex III 5(d)); intended-purpose wording.
4. **ONCD or health-law counsel:** whether answer content complies with R.4127-215 / 215-1; whether télésecrétariat contracts must be disclosed to the Ordre; recall-message solicitation.
5. **Telecom or consumer counsel:** recall SMS as prospection or care; 2026 canvassing opt-in regime.
