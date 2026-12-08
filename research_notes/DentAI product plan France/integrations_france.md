# France Integration Options for an AI Receptionist (dental first)

Research date: 2026-12-07. About 18 search and fetch calls. Few French vendors publish developer documentation, so most rows below are secondary or unknown. Evidence labels:
- **VERIFIED**: official page read this session.
- **VENDOR CLAIM**: the vendor's own marketing or press, or quoted from it via search.
- **SECONDARY**: comparison sites, third-party blogs, unofficial SDKs.
- **PRIOR NOTE**: carried over from the earlier UK/EU note (`../DentAI product plan Europe UK/integrations_apis.md`) and not re-read.
- **UNKNOWN**: nothing reliable found.

## Booking platforms: Doctolib, Maiia, Keldoc, Rdvmedicaux, Calendovia

### Takeaway
Doctolib has a real Partner API, but its documentation is password-protected and limited to approved partners. Access goes through Doctolib's partnerships team. No self-serve route, fees, rate limits or sandbox details are public. Maiia (Cegedim, which also absorbed RDVmédicaux) and Keldoc (Nehs group) publish no public developer API. Keldoc advertises HL7 SIU, JSON or SOAP connectors for hospital IT systems.

### Cited Findings
**Doctolib**
- A Partner API portal exists at `partner-api.doctolib.com`. Opening the introduction page returns only a password prompt, so none of the documentation is public. — VERIFIED [partner-api.doctolib.com intro](https://partner-api.doctolib.com/documentation/guide/introduction)
- Search-indexed text from that portal says the Partner API lets **approved partners** "connect their systems to Doctolib services". Partners can view and manage some appointment-booking resources: calendars, patients, reservations, appointments and visit reasons, exchanged as JSON. Testing in the reference docs requires authentication credentials. — SECONDARY (search snippet of the official portal; not readable directly) [partner-api.doctolib.com](https://partner-api.doctolib.com/documentation/guide/introduction)
- Doctolib publishes **0 APIs** on data.gouv.fr (one dataset only). There is no open public API. — VERIFIED [data.gouv.fr Doctolib SAS](https://www.data.gouv.fr/organizations/doctolib-sas/dataservices)
- Doctolib's 2019 general terms say the agenda service can include, as an option and under specific conditions, a connector to other medical software. The German subscriber contract says an interface to another practice software is allowed only if that vendor is a Doctolib partner. — VENDOR CLAIM (legal docs, dated) [Doctolib CGU 2019](https://res.cloudinary.com/doctolib/image/upload/v1559560433/CGU_3_juin_2019_1_thphlk.pdf); PRIOR NOTE [Abonnentenvertrag](https://res.cloudinary.com/doctolib/image/upload/v1559560487/Abonnentenvertrag_3juni2019_1_zc75aj.pdf)
- Doctolib Pro markets a "connecteur logiciel métier" that syncs the agenda and patient data with the practice's existing software. — SECONDARY [lonasante Doctolib Pro review](https://www.lonasante.com/?p=11708)
- Weclever Dental and Doctolib announced a partnership in December 2024 for real-time exchange of patient and appointment data, with buttons to switch between the two tools. — VENDOR CLAIM via search snippet (the press release page returned 403) [BusinessWire FR, Dec 2024](https://www.businesswire.com/news/home/20241215049580/fr)
- A third-party integrator, NextMotion, lists "a Doctolib Pro account with API access enabled" as a prerequisite, which suggests access is enabled per account. — SECONDARY [NextMotion blog](https://www.nextmotion.net/blog/integration-doctolib-logiciel-clinique-esthetique)
- Comparison sites claim Doctolib's API connects it to "dozens" of third-party publishers or "most" practice software (LGOs). — SECONDARY, unquantified [Pabau Maiia vs Doctolib](https://pabau.com/fr/blog/maiia-vs-doctolib/)
- An unofficial Chrome extension, "Doctolib → Google Calendar (by Calmedi)", copies a Doctolib agenda to Google Calendar. This shows that third parties currently work around the absence of an open API. — SECONDARY [Chrome Web Store](https://chromewebstore.google.com/detail/doctolib-%E2%86%92-google-calenda/bfpcofmeihkoepggfcafjadkhmenlflb)

**Maiia (Cegedim Santé) and RDVmédicaux**
- Docavenue and RDVmédicaux were merged into Maiia (Cegedim). — VENDOR CLAIM [Cegedim press kit](https://www.cegedim.fr/Communique/DP%20Docavenue%20et%20RDVm%C3%A9dicaux%20deviennent%20Maiia.pdf)
- No public Maiia developer API documentation was found. Comparison sites describe the Maiia agenda as natively synced with Cegedim practice software, and less open than Doctolib for practices outside the Cegedim ecosystem. — SECONDARY [Pabau Maiia vs Doctolib](https://pabau.com/fr/blog/maiia-vs-doctolib/)
- Maiia is sold on quote. — SECONDARY [Pabau](https://pabau.com/fr/blog/maiia-vs-doctolib-2/)

**Keldoc (Nehs group)**
- Keldoc offers HL7 SIU, JSON or SOAP web-service connectors for patient record systems (DPI) such as M-Crossway, Orbis, Axigate, DxPlanning and Mediboard. — SECONDARY [lonasante Keldoc](https://www.lonasante.com/keldoc/)
- A community Node SDK (`@rimiti/keldoc-js-sdk`, not by Keldoc) wraps a Keldoc API with agendas, appointments, availabilities, available slots, motives, patients, specialties and webhook configuration. It shows that a partner API exists, but its coverage and current status are unverified. — SECONDARY [GitHub rimiti/keldoc-js-sdk](https://github.com/rimiti/keldoc-js-sdk)
- In 2021, Doctolib, Keldoc and Maiia were the three platforms chosen for national COVID vaccination booking. — SECONDARY (trade press) [Le Quotidien du Médecin](https://medecine-generale.lequotidiendumedecin.fr/sante-societe/e-sante/vaccination-doctolib-keldoc-et-maiia-vont-gerer-les-rdv-grand-public)

**Calendovia**
- Nothing found in this session. — UNKNOWN

### Inferences
- In France, the booking platform (mostly Doctolib) often owns the dental agenda, not the practice software. A receptionist that writes directly into Doctolib needs Doctolib partner status. That is a business-development track with unknown fees and timeline, not an engineering task.
- Short-term fallbacks: (a) send the patient the practice's Doctolib booking link by SMS; (b) write into the practice software where it has an API and let its existing Doctolib connector sync; (c) take a callback request for staff to book. Scraping Doctolib or driving it through browser automation would likely breach Doctolib's terms. Avoid it.

### Gaps
- Doctolib Partner API auth, sandbox, webhooks, rate limits, eligibility and pricing are all behind a password.
- Maiia and Keldoc partner contacts and terms. Calendovia was not researched.
- Whether Doctolib accepts AI-receptionist vendors as partners. Doctolib sells its own AI phone assistant, which would be a competitive conflict. This was not verified this session; check it.

## French dental practice software (logiciels dentaires)

### Takeaway
LOGOSw (about 45%) and Julie (about 20%) dominate by secondary estimates. Neither publishes a developer API. Julie has some partner integrations (it is now Henry Schein One). Weclever Dental (cloud) has a confirmed Doctolib partnership. Veasy (ex-Visiodent, now in Orisha/Cegedim per conflicting sources) and Desmos have built-in online booking but no public API was found.

### Cited Findings
- **Market share:** LOGOSw is about 45% of the French dental software market, an estimate derived from GIE SESAM-Vitale electronic claim (FSE) volumes via clempo.fr. Julie (Henry Schein One) is about 20% (unsourced third-party analysis) and is aiming for 30% within five years with JULiA. Veasy is about 4%. WeClever, Matisse and Visiodent are "third-tier". — SECONDARY [Tandem Health, France dental PMS](https://tandemhealth.ai/resources/knowledge/most-widely-used-dental-practice-management-software-in-france)
- Other comparisons call Julie "the most widespread" and an "institution", without figures. — SECONDARY [lafabriquedunet](https://www.lafabriquedunet.fr/logiciels/tech/logiciel-dentaire); [lonasante](https://www.lonasante.com/?p=18599)
- **Ownership conflict:** Tandem says LOGOSw is "Imagex", while the brief assumes Cegedim/Logos. Another source names the publisher "Logos Informatique". Visiodent is said to have been part of Cegedim Santé since February 2024, while Tandem labels Veasy "Orisha". Check these on official pages before outreach. — SECONDARY [Tandem](https://tandemhealth.ai/resources/knowledge/most-widely-used-dental-practice-management-software-in-france); [hackceleration](https://hackceleration.com/fr/labs/meilleur/logiciel-cabinet-dentaire)
- **Julie:** Henry Schein One lists Julie on a page that also carries "API Exchange security enhancements" messaging (HS1's US partner programme). No Julie-specific developer docs were found. Allisone (dental AI) lists Julie as a partner integration. — SECONDARY / VENDOR CLAIM [HS1 Julie page](https://www.henryscheinone.com/products/julie); [Allisone integrations](https://en.allisone.ai/integrations/julie)
- **Weclever Dental:** 100% cloud, about €68 excl. VAT per practitioner per month. Doctolib partnership for real-time patient and appointment sync (December 2024). — SECONDARY / VENDOR CLAIM [lonasante](https://www.lonasante.com/?p=18599); [BusinessWire](https://www.businesswire.com/news/home/20241215049580/fr)
- **Veasy:** integrated online booking, so Doctolib is not required. — SECONDARY [search summary, lonasante](https://www.lonasante.com/?p=18599)
- **Desmos (Orisha Care):** 100% web software for dentists and dental centres. No API information found. — SECONDARY [lafabriquedunet](https://www.lafabriquedunet.fr/logiciels/tech/logiciel-dentaire)
- **Tandem Health** (Swedish AI scribe) lists French PMS integrations, which shows that AI vendors do get partner access to some French dental and vet software. — SECONDARY [Tandem Vetup integration](https://tandemhealth.ai/product/integrations/vetup)
- Trophy/Carestream (a dental imaging vendor in France), Dentalpro and Hellodoc: nothing found this session. — UNKNOWN

### Inferences
- No French dental practice software offers self-serve booking APIs. Integration means a partnership. Priority targets: **Julie/HS1** (about 20% share, and HS1 already runs partner API programmes in the US and UK via Dentally), **LOGOSw** (about 45%, on-premises, so probably a local agent or bridge is needed), and **Weclever** (cloud, startup-friendly, already partners with Doctolib).
- Cloud vendors (Weclever, Desmos, Veasy) are more likely to say yes to an API partnership than on-premises Windows software (LOGOSw, older Julie installs).

### Gaps
- Official partner programme pages for Julie, LOGOSw, Weclever, Veasy and Desmos. Verified market shares (would need the SESAM-Vitale FSE data or a paid study).

## Interoperability frameworks (ANS, Ségur, INS, DMP, MSSanté)

### Takeaway
There **is** a French national standard for appointment APIs: the ANS CI-SIS **"Gestion d'Agendas Partagés" (GAP)** volet, v3.0.0, validated and published 29 April 2024, built on FHIR R4 (Appointment, Slot, Schedule, PractitionerRole). The SAS (Service d'Accès aux Soins) slot aggregator requires agenda vendors to expose slots using it. Vendors are not otherwise required to implement it, so it is not a universal plug-in route. INS, DMP/Mon espace santé and MSSanté are largely irrelevant to a booking-only receptionist.

### Cited Findings
- GAP volet scope: managing resources (people, places, objects) and their availability, agenda consultation and synchronisation, and appointment booking. Version 3.0.0, status "Validé". Consultation ran 10/11–10/12/2023 and it was published 29/04/2024. The implementation guide is at `interop.esante.gouv.fr/ig/fhir/gap/`. — VERIFIED [ANS GAP volet](https://esante.gouv.fr/volet-gestion-dagendas-partages)
- The GAP implementation guide is based on FHIR R4. It defines actors such as a *Déclarant RDV* (requests create or update from an *Agenda Manager*), and uses FR Core Slot and Schedule profiles. — SECONDARY (official IG URLs surfaced in search) [GAP IG CapabilityStatement DeclarantRDV](https://interop.esante.gouv.fr/ig/fhir/gap/3.0.0-ballot/CapabilityStatement-GAP-DeclarantRDV.json.html)
- The SAS framing document says agenda vendors declare slots to the SAS aggregator in line with the CI-SIS GAP volet. Slot types include public slots, patient-base slots and SAS-dedicated slots. The aggregator opened on 14 April 2022, with interfacing agreements offered to vendors. — SECONDARY (official ANS PDFs surfaced in search) [SAS cadrage agrégateur éditeur](https://esante.gouv.fr/sites/default/files/media/document/SAS_DOC_GT_Cadrage-agregateur_EDITEUR%20V1.3.pdf); [SAS opening session 2022](https://industriels.esante.gouv.fr/sites/default/files/media/document/SAS_Session-Ouverture-Generalisation-Agregateur_20220414.pdf)
- SAS FHIR CapabilityStatements exist for agenda managers (for example `SAS-GestionnaireAgenda-RDVpsindiv`). — SECONDARY [SAS IG 1.1.0](https://interop.esante.gouv.fr/ig/fhir/sas/1.1.0/CapabilityStatement-SAS-GestionnaireAgenda-RDVpsindiv.html)
- Version numbering is inconsistent across documents: SAS sheets cite GAP V2.0, Mon espace santé material cites V2.1, and the ANS page says 3.0.0. — SECONDARY [G_NIUS Mon Espace Santé deck](https://gnius.esante.gouv.fr/sites/default/files/2024-02/Support%20Mon%20Espace%20Sant%C3%A9.pdf)
- No public list of SAS-connected booking vendors was found. — UNKNOWN

### Inferences
- **Relevance for a receptionist that only books:** GAP/FHIR is the one standard worth designing around. Model the internal booking interface on FHIR Slot/Appointment so a GAP-speaking vendor plugs in with little extra work. SAS concerns GP and urgent unscheduled care, not dentists, so it does not oblige dental software to expose GAP.
- **INS** is only needed if DentAi stores or exchanges identified health data with other providers. A receptionist that books does not need INS qualification, but storing patient identity plus appointment reason is still health data. That raises **HDS hosting** (French health data hosting certification) and GDPR obligations. Those are outside this note's scope but flagged.
- **DMP / Mon espace santé / MSSanté:** not needed for booking. MSSanté only matters if you send clinical messages to clinicians.
- **Ségur du numérique** funding waves reference software for DMP, MSSanté, INS and e-prescription. No evidence was found that Ségur requires GAP in dental software. This is an inference from absence, not verified.

### Gaps
- Whether any dental software or Doctolib exposes GAP outside SAS. The current Ségur dental-wave requirements were not read.

## Generic calendars and connectors (France-relevant details only)

### Takeaway
See the UK note for Google, Microsoft and Cal.com detail. For France, the relevant point is EU data residency. Cal.eu is now restricted to the Organizations plan (from 1 November 2026). Cronofy has a German (DE) data centre. Health data still triggers HDS hosting obligations, which none of these general tools certify by default (not verified here).

### Cited Findings
- Cal.eu keeps data in the EU. From 1 November 2026 it is for Organizations plans only, and individual accounts move to US-hosted Cal.com. — PRIOR NOTE (VERIFIED there) [Cal.com Europe](https://cal.com/europe/)
- Cronofy has a DE data centre (`api-de.cronofy.com`). — PRIOR NOTE (VERIFIED there) [Cronofy data centers](https://docs.cronofy.com/developers/temporal-grid/data-centers/index.md)
- French consumer booking tools (Koalendar, Agendize, meetergo) market to dentists as generic online scheduling. Their APIs were not researched. — SECONDARY [Koalendar dentistes](https://koalendar.com/fr/logiciel-prise-rendez-vous-pour/dentistes); [Agendize partners](https://www.agendize.com/en/partenaires)

### Inferences
- For French dental practices without Doctolib (or with an agenda only in their practice software), a Google or Microsoft 365 calendar is rarely the source of truth. Generic calendars suit new segments (salons, artisans) better than dentists.

### Gaps
- HDS certification status of Cal.eu, Cronofy, Google Workspace and Microsoft 365 for French health data.

## Other French segments (vets, salons, artisans)

### Takeaway
Provet Cloud (documented REST API, partner-gated; see the UK note) is the only verified-API option among vet software used in France. Vetup is reported to have an API but it is undocumented publicly. Planity (the salon leader) has no public developer API. Nothing was found for Obat, Tolteck or Batappli.

### Cited Findings
- Provet Cloud is sold in France. Its API is OAuth2 and partner-approved, with appointment create and online-booking client endpoints. — PRIOR NOTE [Provet developers](https://developers.provetcloud.com/restapi/); [Capterra FR Provet](https://www.capterra.fr/software/137569/provet-cloud)
- Vetup connects to Calypso and I-CAD in France. One comparison lists "API" as a strength. Tandem Health describes a Vetup integration. — SECONDARY [hackceleration vet comparison](https://hackceleration.com/fr/labs/meilleur/logiciel-veterinaire); [Tandem Vetup](https://tandemhealth.ai/product/integrations/vetup)
- Vétocom and GMVet: listed in directories, no API information found. — UNKNOWN [lafabriquedunet Vétocom](https://www.lafabriquedunet.fr/logiciel/vetocom)
- Planity: no official developer documentation found. One directory lists "full API access" on some plan, without detail. — SECONDARY [logiciels.pro Planity](https://www.logiciels.pro/planity/)
- Kiute: not researched. — UNKNOWN
- Obat (online quoting and invoicing for building trades): no API or developer portal found. Tolteck and Batappli: nothing found. — UNKNOWN [independant.io Obat](https://independant.io/avis/obat/)

### Inferences
- French artisan software is quoting and invoicing tools, not scheduling tools. For artisans, a receptionist should capture leads into a calendar (Google/M365) or a CRM rather than integrate with the software.

### Gaps
- Vetup, Planity and Kiute partner programmes. Obat, Tolteck and Batappli API existence.

---

## Integration matrix (France)

Key: Avail = read free slots; Cr = create; Rs = reschedule; Cx = cancel; Pt = patient lookup/create; WH = webhooks; Sbx = sandbox; Access = partnership, approval or paid plan.

| System | Avail | Cr | Rs | Cx | Pt | WH | Sbx | Auth | Rate limit | Access / cost | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Doctolib Partner API | Likely (calendars, reservations) | Likely | ? | ? | Patients resource | ? | ? | Credentials (docs password-protected) | ? | **Approved partners only**; fee unknown | VERIFIED (exists, gated); scope SECONDARY |
| Maiia (Cegedim; incl. ex-RDVmédicaux) | ? | ? | ? | ? | ? | ? | ? | ? | ? | No public API; native Cegedim sync | SECONDARY / UNKNOWN |
| Keldoc (Nehs) | Y (per unofficial SDK) | Y | ? | ? | Y | Webhook config (SDK) | ? | ? | ? | Contact vendor; HL7 SIU, JSON or SOAP connectors | SECONDARY |
| Calendovia | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | UNKNOWN |
| LOGOSw (~45% share) | ? | ? | ? | ? | ? | ? | ? | ? | ? | No public API; on-premises | UNKNOWN |
| Julie / JULiA (HS1, ~20%) | ? | ? | ? | ? | ? | ? | ? | ? | ? | Partner integrations exist (Allisone) | SECONDARY |
| Weclever Dental | Via Doctolib sync | ? | ? | ? | ? | ? | ? | ? | ? | Doctolib partner; own API unknown | VENDOR CLAIM |
| Veasy (ex-Visiodent, ~4%) | Own online booking | ? | ? | ? | ? | ? | ? | ? | ? | ? | SECONDARY |
| Desmos (Orisha) | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | UNKNOWN |
| Trophy/Carestream, Dentalpro, Hellodoc | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | UNKNOWN |
| ANS CI-SIS GAP (FHIR R4) | Slot/Schedule | Appointment | Update | Update | Not in scope | ? | ANS test platform (FHIR validator for SAS RDV) | Per implementation | n/a | Free standard; used by SAS aggregator | VERIFIED (volet page) / SECONDARY (IG) |
| Cal.eu | Y | Y | Y | Y | Attendees | Y | Test keys | API key / OAuth | 120/min | Organizations plan from 1 Nov 2026 | PRIOR NOTE |
| Google / M365 | freeBusy / getSchedule | Y | Y | Y | n/a | Y | n/a | OAuth | Quotas | Self-serve (HDS question open) | PRIOR NOTE |
| Provet Cloud (vet) | Not documented | Y | ? | Y (active=0) | Y | Y | Via partner manager | OAuth2 | ? | Partner approval | PRIOR NOTE |
| Vetup / Vétocom / GMVet | ? | ? | ? | ? | ? | ? | ? | ? | ? | Vetup "API" claimed | SECONDARY / UNKNOWN |
| Planity / Kiute (salons) | ? | ? | ? | ? | ? | ? | ? | ? | ? | No public API | SECONDARY / UNKNOWN |
| Obat / Tolteck / Batappli | ? | ? | ? | ? | ? | ? | ? | ? | ? | No API found | UNKNOWN |

## Overall Inferences
- France is a **partnership market**. No dental practice software or booking platform found offers a self-serve booking API. The critical path is business development with Doctolib (the agenda owner for many practices), then HS1/Julie and Weclever.
- Design the internal booking adapter around the **FHIR GAP model** (Slot, Schedule, Appointment). It is the national standard and matches what vendors exposing slots to SAS already implement.
- Launch fallback for France: book via the practice's Doctolib link sent by SMS, or a callback ticket for staff. Plan HDS-certified hosting for any stored patient and appointment data.

## Remaining Gaps
- Doctolib partner terms. Official partner pages for the French dental software. Verified market shares. HDS status of the calendar tools. Calendovia, Kiute, Tolteck and Batappli were not researched beyond one search.
