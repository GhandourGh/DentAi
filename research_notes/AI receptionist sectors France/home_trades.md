# AI receptionist for urgent / on-site home trades in France (plumbers, electricians, HVAC/heat pumps, locksmiths, appliance repair, roofers, pest control, glaziers, solar)

Research date: 7 Dec 2026. Evidence labels: **VERIFIED** = official/primary source or an independently stated method; **VENDOR** = claim by a seller (AI receptionist, lead platform, comparison site with a product); **ASSUMPTION** = my inference, not sourced. Budget note: about 17 tool calls; appliance repair, pest control, glaziers and solar got almost no sector-specific evidence (see Gaps).

## 1. Why customers call, what missed calls cost, market size

### Takeaway
Urgent home trades (plumbing leaks, lockouts, heating failure) are phone-driven and found through Google Maps / "24h/24" listings. Most firms are tiny, and owners are often on the job. The problem is real and widely described, but every "% of calls missed" figure I found comes from vendors and is unverified. The best independent data point (JDN, Nov 2026) measured websites, not phone answer rates.

### Cited Findings
- Firms with 10 or fewer employees make up 96% of building-trade companies and about 43% of employees (CAPEB "Emploi" fiche, June 2026, data at 31 Dec 2025). VERIFIED, but taken from a search extract of the PDF, so check the exact wording. — [CAPEB chiffres de l'artisanat](https://www.capeb.fr/les-chiffres-de-lartisanat); [CAPEB fiche <10 salariés](https://www.capeb.fr/www/capeb/media/national/capeb-ds-inf10salaries-v3.pdf)
- CAPEB 2023 key figures: 421,417 building firms with 0–10 employees, **excluding micro-entrepreneurs**. VERIFIED (older edition, different method). — [CAPEB chiffres clés 2023](https://www.capeb.fr/www/capeb/media/document/chiffres-cles-2023-4.pdf)
- INSEE 2019: 124,746 firms in "électricité, plomberie et autres travaux d'installation" (43.2, broad scope). Constructys/URSSAF: 64,457 plumbing-heating *establishments* in 2021. Plumbing is NAF 43.22A, heating/AC is 43.22B, locksmithing is 43.32B (a mixed code with metal joinery). VERIFIED in the search extracts, scope is ambiguous. — [INSEE](https://www.insee.fr/fr/statistiques/4255838); [Metiers BTP / Constructys fiche](https://metiers-btp.fr/wp-content/uploads/2025/03/FT-BAT-Plomberie-Chauffage.pdf); [NAF 43.22](https://www.insee.fr/fr/metadonnees/nafr2/classe/43.22)
- Activity of firms under 10 employees fell 4.8% year on year in Q3 2025 (CAPEB conjoncture), so the sector is under margin pressure. VERIFIED (search extract). — [CAPEB note T3 2025](https://www.capeb.fr/www/capeb/media//vosges/document/note-3-trimestre-2025-pap-v3.pdf)
- JDN column (27 Nov 2026, Yusuf Celik, labelled "Quoralo", vendor status unclear), with a stated method: 96 Google Maps searches (8 trades × 12 cities), 438 independent sites. 97.3% offer no immediate written reply (no chat or booking). No chat on any site. 0 electricians and 0 locksmiths offered online booking. **56.8% of locksmith listings, 38.8% of plumbers and 36.6% of roofers claim "open 24/7"**, and 121 of 123 sites with a 24/7 claim had no immediate written channel. The author says phone answer rates were *not* measured. INDEPENDENT-ISH, method stated. — [JDN](https://journaldunet.com/martech/1558239-artisans-97-des-sites-ne-repondent-jamais-tout-de-suite-a-un-client)
- Missed-call rates in circulation: "25–40% of incoming calls missed", and "40–60% per CAPEB", both on commercial sites. **I could not find the CAPEB primary source, so treat both as unverified vendor claims.** — [search summary incl. mhiaa.fr, mkdigitalparis.com](https://mkdigitalparis.com/blog/ia-artisan-btp-telephone)
- "80% of callers reaching voicemail leave no message, 89% for emergencies" (LockLead, citing BIA/Kelsey, a US study). VENDOR, and from the US. — [productiv-ia.fr](https://productiv-ia.fr/blog/plombier-chauffagiste/standard-secretariat-ia-callbot-plombier-chauffagiste/)
- Sylen's article gives no missed-call percentage, only that a plumber on a job misses "une bonne partie" of calls. VENDOR. — [Sylen](https://sylen.ai/ressources/plombier-chauffagiste-appels-manques-urgences)
- Consumer side: forum and complaint posts describe plumbers who are unreachable, an on-call plumber who "ne décrocha pas", and technicians' numbers going to voicemail. ANECDOTAL. — [Forum Que Choisir](https://forum.quechoisir.org/plombier-iserba-d-astreinte-sur-repondeur-qui-paye-le-plombier-appele-d-urgence-a-sa-place-t345218.html); [Forum Construire](https://www.forumconstruire.com/construire/topic-211389.php); [Test-Achats](https://www.test-achats.be/plainte/plaintes-publiques/litige-avec-un-plombier-suite-/85f7ac9a1f2f116581)
- Habitatpresto's pro blog publishes articles on voicemail messages for builders ("can lose you a job"), which shows the pain is mainstream content. VENDOR. — [Habitatpresto pro](https://www.habitatpresto.com/pro/conseils/pratiques/messagerie-vocale-professionnelle-idees)

### Inferences
- ASSUMPTION: for emergency trades (locksmith, plumbing leak, heating breakdown in winter), a missed call is most likely lost to the next Google result. For planned work (PAC install, roof, solar), the caller is more patient, so a missed call costs less per call but is worth more per job.
- ASSUMPTION: the core user is a solo or 1–5 person firm whose owner is the technician. That fits a €79–149/month solo plan, not €299.

### Gaps
- No verified French measurement of phone answer rates for artisans. No owner-side Reddit threads were found (the search returned none), and Facebook groups were not reachable.
- Exact counts per trade (locksmiths, appliance repair NAF 95.22Z, pest control 81.29A, glaziers 43.34Z, roofers 43.91B) were not retrieved; INSEE Sirene would need to be queried directly.

## 2. Ticket values and value of a new client

### Takeaway
Emergency jobs are €150–600 each. Heat pumps (€9–18k) and boiler replacements (€3–6k) are high-value leads. Annual maintenance contracts (€100–350/year) build recurring relationships. One recovered job a month covers a €79–149 subscription in most of these trades (simple arithmetic, not a measured result).

### Cited Findings
- Plumbing call-out €150–400. Leak €150–450. Hidden-leak detection €200–500. Evening/weekend emergency €300–600 (surcharge up to +50%). Gas boiler replacement €3,000–6,000. Air-to-water PAC installed €10–18k. (Sylen, citing Travaux.com and MesDépanneurs.fr.) VENDOR-cited secondary data. — [Sylen](https://sylen.ai/ressources/plombier-chauffagiste-appels-manques-urgences)
- Average emergency ticket for plumbing/heating about €200–400 (no source given). VENDOR. — [productiv-ia.fr](https://productiv-ia.fr/blog/plombier-chauffagiste/standard-secretariat-ia-callbot-plombier-chauffagiste/)
- Air-to-water PAC: €9,000–13,000 for 100 m² (Hello Watt), €10,000–18,000 on average (Quelle Energie). Consumer energy sites. — [Hello Watt](https://www.hellowatt.fr/pompe-a-chaleur/installation-pompe-chaleur/prix-pompe-a-chaleur); [Quelle Energie](https://www.quelleenergie.fr/prix-travaux/pompe-a-chaleur/pac-air-eau)
- PAC maintenance (4–70 kW) is mandatory every 2 years (décret 2020-912), but a maintenance contract is optional. PAC contracts cost €160–350/yr (Selectra), €200–300 (Hello Watt), €100–300 (Engie). A one-off visit costs €150–300. Boiler annual servicing is mandatory, about €150/yr (ADEME figure via Selectra). — [Selectra](https://climate.selectra.com/fr/renovation-energetique/pompe-a-chaleur/entretien); [Engie](https://particuliers.engie.fr/depannages-services/conseils-equipements-chauffage/conseils-pompe-a-chaleur/pac-hybride-gaz-prix.html); [Selectra/ADEME](https://selectra.info/energie/actualites/marche/pompe-a-chaleur-facture-divisee-par-deux-calcul)
- Heating season roughly 15 Oct – 15 Apr, so call peaks are seasonal (VENDOR). — [Sylen](https://sylen.ai/ressources/plombier-chauffagiste-appels-manques-urgences)

### Inferences
- ASSUMPTION: chauffagistes/PAC installers have the best value per lead (high-ticket installs plus recurring maintenance). Locksmiths and plumbers have the highest call volume and urgency.
- ASSUMPTION: the strongest pitch is "one saved job pays for the year".

### Gaps
- No sourced ticket values found for locksmiths, appliance repair, pest control, glaziers, roofers or solar in this pass.

## 3. Channels and whether booking is needed

### Takeaway
Phone is the main channel. Almost no artisan sites offer chat or booking. For emergencies, structured lead capture (problem, address, urgency, photos), an SMS recap to the artisan and live transfer of real emergencies is what vendors sell, and it fits the workflow better than calendar booking. Booking matters more for maintenance visits and quote appointments.

### Cited Findings
- 2.7% of the 438 sites offer online booking. Electricians and locksmiths: 0. 24% offer only a form. — [JDN](https://journaldunet.com/martech/1558239-artisans-97-des-sites-ne-repondent-jamais-tout-de-suite-a-un-client)
- Iksee's model: answers in 2 rings 24/7, qualifies (problem, urgency, address, time slot), sends an SMS job sheet, live-transfers critical cases (water damage, gas) to your mobile under your rules, logs "no hot water without a leak" for callback, and gives basic advice (shut off the stop valve). No calendar or WhatsApp integration mentioned. VENDOR. — [Iksee plombier](https://www.iksee.fr/metiers/plombier)
- "Répondeur intelligent + SMS callback" (LockLead, Allo) at about €49 TTC/month. The vendor claims the capture rate rises from about 20% (voicemail) to 65–70% (SMS + form). VENDOR. — [productiv-ia.fr](https://productiv-ia.fr/blog/plombier-chauffagiste/standard-secretariat-ia-callbot-plombier-chauffagiste/)
- Setup via "renvoi sur non-réponse" (forward-on-no-answer), with no number change. — [search summary / mon-atelier-pro](https://mon-atelier-pro.fr/guides/secretariat-telephonique-artisan)
- Autilia includes Google/Outlook calendar sync and reminders. Sylen includes a calendar, confirmation/reminder calls, API and webhooks. Neither mentions WhatsApp. VENDOR. — [Autilia tarifs](https://autilia.fr/tarifs); [Sylen](https://sylen.ai/ressources/plombier-chauffagiste-appels-manques-urgences)

### Inferences
- ASSUMPTION: WhatsApp is widely used by French artisans to receive photos from clients, and none of the vendors checked advertise WhatsApp intake. A "call → SMS/WhatsApp link to send photos" flow could be a cheap differentiator. Not verified as demanded.

### Gaps
- No survey data on artisan WhatsApp usage in France.

## 4. Existing spending (outsourced secretarial services, lead platforms, ads)

### Cited Findings
- Human télésecrétariat: about €80–150/month for 30–50 calls, €150–300 medium, €300–500 for 100+ calls, extra €1–3 per call. Efficall €0.50/call + €1/min + €25/month. Named: Préposé, Agaphone, Efficall. VENDOR-compiled. — [productiv-ia.fr](https://productiv-ia.fr/blog/plombier-chauffagiste/standard-secretariat-ia-callbot-plombier-chauffagiste/)
- Secretarial services €0.99–1.50/call, or about €130–450 HT/month for about 100 calls (citing Companeo, Optilib, Agaphone). — [Sylen](https://sylen.ai/ressources/plombier-chauffagiste-appels-manques-urgences)
- Human services often add setup fees, evening/weekend surcharges and minimum commitments. — [Mon Atelier guide](https://mon-atelier-pro.fr/guides/secretariat-telephonique-artisan)
- Companeo: prices are quoted case by case and depend mainly on call volume. — [Companeo](https://www.companeo.com/permanence-telephonique/guide/tarif-permanence-telephonique)
- Habitatpresto: free signup, then a fixed monthly subscription priced by département and trade, plus setup fees (no public price grid found). Reviews are mixed, including artisan complaints of "aucun chantier". — [La Fabrique du Net](https://www.lafabriquedunet.fr/logiciel/habitatpresto); [Custplace](https://fr.custplace.com/devispresto)
- AlloVoisins Pro: €29.99/month cited by a blog (possibly outdated). The CEO says the price varies with activity potential. — [espace-autoentrepreneur](https://espace-autoentrepreneur.com/ruche/article/allovoisins); [Journal des entreprises](https://www.lejournaldesentreprises.com/article/allovoisins-supprime-les-commissions-pour-ses-4-millions-de-membres-1889375)

### Inferences
- ASSUMPTION: artisans already pay for leads (Habitatpresto, AlloVoisins, Google Ads). "Don't waste the leads you already paid for" is a natural pitch.

### Gaps
- "Secrétariat Pro" and "Bureau Virtuel" artisan offers were not verified. No data on what share of artisans use any outsourced answering service.

## 5. Competition

### Takeaway
**This segment is already crowded in France.** At least 10 French vendors sell AI phone answering specifically to artisans/BTP at €39–€299/month, many with per-trade landing pages (plombier, électricien, chauffagiste). Price anchors are low (€39–89 for solo plans), so €79 is mid-market, not premium.

### Cited Findings: (a) vertical AI receptionists for artisans (all VENDOR pricing)
- **Iksee**: €79 TTC/month solo (50 calls), €199 TTC team. 14-day trial. Plumber, electrician and chauffagiste pages. — [iksee.fr](https://www.iksee.fr/metiers/plombier)
- **Autilia**: Solo €49 HT (100 min), Essentiel €89 (300), Premium €129 (500), Équipe €299 (800), Équipe+ €449, Max €649. €0.30/min overage. +€20 for a quotes/invoices "Option gestion". Integrations: Google/Outlook calendar, InterFast, Henrri, Salesforce. Pages for plumbers, electricians, chauffagistes, roofers, chimney sweeps, HVAC. — [autilia.fr/tarifs](https://autilia.fr/tarifs)
- **Mon Atelier ("Camille")**: €89/month for 250 min, €0.30/min after, no setup fee, 14-day trial. — [mon-atelier-pro.fr](https://mon-atelier-pro.fr/guides/secretariat-telephonique-artisan)
- **Sylen**: from €49 HT, also €129 and €329. API/webhooks. EU hosting and DPA. Running a -51% Black Friday promo in Dec 2026. — [sylen.ai](https://sylen.ai/solutions/artisan-btp)
- **Rosa IA**: €39/month after a free beta month. — [rosa-ia.com](https://www.rosa-ia.com/)
- **Goodev**: from €39/month, custom from €149. — [goodev.fr](https://www.goodev.fr/blog/standard-telephonique-ia-artisan-batiment-par-metier/)
- **Vokai**: €299 HT/month, BTP page. — [vokai.fr](https://vokai.fr/agents-vocaux/btp)
- Others with artisan pages (pricing not checked): mhiaa.fr, monartisan.org (plombier), RappelPro, dcroch.com, AInora (Lithuanian, French artisan page), fleeceai.app. — [mhiaa](https://mhiaa.fr/); [monartisan.org](https://monartisan.org/solutions/plombier); [rappelpro](https://www.rappelpro.com/); [dcroch](https://dcroch.com/artisans-services/); [AInora](https://ainora.lt/fr/standard-telephonique-artisans); [fleeceai](https://fleeceai.app/blog/agent-ia-pour-artisans)
- SMS-callback answering machines: **LockLead, Allo (withallo.com)**, about €49 TTC. — [productiv-ia.fr](https://productiv-ia.fr/blog/plombier-chauffagiste/standard-secretariat-ia-callbot-plombier-chauffagiste/)

### (b) Trade management software
- Search results indicate Batappli, Obat and Tolteck have **no native AI phone receptionist**. Batappli.ia and Obat AI are for writing quotes from dictation. AirAgent claims native or Zapier connections to Batappli, Obat, Tolteck and Everwin GX-BTP. (Secondary blogs, VENDOR.) — [Artisan Cockpit on Batappli](https://www.artisan-cockpit.fr/gestion-de-chantier-btp/avis-batappli-2026-prix-fonctionnalites-et-avis-clients/); [lio-app AI tools](https://lio-app.com/blog/outils-ia-artisans-2026/); [chantierflow](https://chantierflow.com/alternative-logiciel-devis-artisan)
- Autilia bundles basic quotes/invoices (+€20), so receptionists are moving into management software, not only the reverse. — [autilia.fr/tarifs](https://autilia.fr/tarifs)

### (c) Generic AI receptionist platforms
- AirAgent, Voxibot, Callsens, Eliocall (€79/150 min, €199/500, €399/1,200), Accueil IA, Fonio, Ringover, Aircall, Volubile, Bouygues Telecom Pro (named on Sylen's comparison pages). — [eliocall top 10](https://eliocall.com/meilleur-standard-telephonique-ia/); [Sylen](https://sylen.ai/ressources/plombier-chauffagiste-appels-manques-urgences); [accueil-ia.fr](https://accueil-ia.fr/standard-telephonique-ia/)
- Callbots generally cost €0.12–0.30/min, or €100 to several hundred €/month (OppyAI via productiv-ia). — [productiv-ia.fr](https://productiv-ia.fr/blog/plombier-chauffagiste/standard-secretariat-ia-callbot-plombier-chauffagiste/)

### (d) Human answering services
- Préposé, Agaphone, Efficall, Optilib, Companeo (broker). See section 4.

### Inferences
- ASSUMPTION: the many SEO-driven "per-trade" pages suggest heavy content competition for the Google keywords. Winning through search will be slow, so direct/local sales will matter more.
- ASSUMPTION: differentiation would have to come from trade-specific depth (emergency triage scripts, DGCCRF-compliant price info, photo intake via WhatsApp/SMS, Paris-local service and onboarding), not from the core feature.

### Gaps
- Pricing pages of Obat/Tolteck/Extrabat/Axonaut/Organilog/Sage Batigest/Costructor were not checked for public APIs or webhooks. Hemea is a renovation marketplace, not management software (ASSUMPTION, not checked).
- No customer counts were disclosed by any vertical vendor checked (Iksee and Autilia make none).

## 6. Liability and regulation

### Takeaway
No certification is needed to answer phones. The main risks are (1) the bot quoting prices in a way that breaks the 2017 price-information arrêté, or helping a predatory "dépannage" firm, and (2) mishandling a gas or safety emergency. Locksmiths and plumbers top the DGCCRF complaint lists, so this sector carries reputational risk.

### Cited Findings
- Arrêté of 24 Jan 2017 (in force 1 Apr 2017, amended 28 Feb 2017) covers repair/maintenance services in the building and home, including plumbing, locksmithing, electricity, heating, etc. Professionals must publish main prices on their website, give a written quote **whatever the amount**, and inform the client of the withdrawal right. Emergencies get no special exemption. VERIFIED (Légifrance / INC). — [Légifrance](https://www.legifrance.gouv.fr/jorf/id/JORFSCTA000033935539); [INC](https://www.inc-conso.fr/content/prestations-de-depannage-de-reparation-et-dentretien-une-meilleure-information-sur-les-prix)
- DGCCRF: locksmithing (923 complaints) and plumbing (694) generate the most complaints in home repair. VERIFIED (DGCCRF page, year not captured). — [DGCCRF dépannage à domicile](https://www.economie.gouv.fr/dgccrf/depannage-domicile-des-pratiques-abusives-onereuses-pour-les-consommateurs)
- DGCCRF consumer fiche on choosing a plumber/locksmith/heating firm (updated 1 Jul 2025); the page returned 403 to my fetch. — [DGCCRF fiche](https://www.economie.gouv.fr/dgccrf/les-fiches-pratiques/plomberie-serrurerie-chauffage-choisir-le-bon-professionnel-pour-un-depannage-domicile); [DREETS fiche 2018 PDF](https://bretagne.dreets.gouv.fr/sites/bretagne.dreets.gouv.fr/IMG/pdf/2018_10_fiche_pratique_dgccrf_depannage-a-domicile.pdf)
- UFC-Que Choisir criticised the limits of the 2017 arrêté. — [Que Choisir](https://www.quechoisir.org/actualite-depannage-a-domicile-les-limites-du-nouvel-arrete-n25960/)
- Gas: the AI should detect keywords (gaz, odeur, fuite), transfer to a human, give safety advice (cut gas, ventilate, call from outside) and point to **Urgence Sécurité Gaz 0 800 47 33 33 (GRDF, 24/7)**. — [productiv-ia.fr](https://productiv-ia.fr/blog/plombier-chauffagiste/standard-secretariat-ia-callbot-plombier-chauffagiste/)
- Heat pumps / RGE: subsidies (MaPrimeRénov', CEE) apply (RGE is needed for those aids per common knowledge, not verified here). This is the artisan's certification, not the receptionist's. — [jechange](https://www.jechange.fr/energie/chauffage/radiateur)

### Inferences
- ASSUMPTION: guardrails needed: never give a firm price unless it comes from the artisan's published grid, always say "devis écrit avant intervention", and hard-route gas, CO or electrical danger to 112/18 or GRDF plus a live transfer. The existing guardrail code maps well to this.
- ASSUMPTION: avoid onboarding "dépannage" call centres that run fake local numbers (the locksmith scam pattern). Vet clients (SIRET, real address).

### Gaps
- Exact current text of DGCCRF guidance on phone price disclosure was not retrieved (403).

## 7. Value without integration, weaknesses, underserved segments

### Cited Findings
- Vendors already deliver value with no integration: forward-on-no-answer, SMS recap, live transfer (Iksee, Autilia "keep your existing quote tool"). — [Iksee](https://www.iksee.fr/metiers/plombier); [Autilia](https://autilia.fr/tarifs)
- Weakness: the AI "ne gère pas une vraie urgence gaz comme un humain", so it must escalate. A human is recommended for disputes, very elderly clients and complex files. — [productiv-ia.fr](https://productiv-ia.fr/blog/plombier-chauffagiste/standard-secretariat-ia-callbot-plombier-chauffagiste/); [mon-atelier-pro](https://mon-atelier-pro.fr/guides/secretariat-telephonique-artisan)
- Most 24/7 claimants (121/123) have no immediate written channel, so web chat and WhatsApp are open. — [JDN](https://journaldunet.com/martech/1558239-artisans-97-des-sites-ne-repondent-jamais-tout-de-suite-a-un-client)

### Inferences
- ASSUMPTION: possible underserved niches are (1) multi-channel (voice + WhatsApp photo intake + web chat), which no checked vendor bundles; (2) heating/PAC installers in the Oct–Apr peak, where a maintenance-contract booking flow fits scheduling; (3) small multi-technician firms (2–10 people) needing dispatch to the on-call technician; (4) appliance repair and pest control, where no vertical vendor pages appeared in searches (absence of evidence only).
- ASSUMPTION: integration simplicity is high. Forwarding plus SMS/email output is enough, and calendar booking (Google) is optional.

## 8. Reaching decision-makers and first five customers

### Cited Findings
- CAPEB has departmental branches (e.g. Bas-Rhin, Vosges, Nord documents exist on capeb.fr) with member circulars, including one on price publicity. A compliance-angled pitch ("conformité affichage des prix + accueil") could fit their channel. — [CAPEB Bas-Rhin circulaire publicité des prix](https://www.capeb.fr/www/capeb/media/bas-rhin/document/Circulaire%20publicit%C3%A9%20des%20prix.pdf)
- Google Maps is the discovery channel. Listings show "24h/24" claims and phone numbers, so prospects can be identified (JDN method: 5 per trade per city). — [JDN](https://journaldunet.com/martech/1558239-artisans-97-des-sites-ne-repondent-jamais-tout-de-suite-a-un-client)

### Inferences
- ASSUMPTION: the fastest route is outbound in Paris/IDF. (1) Call Google Maps "plombier/serrurier 24h/24" listings outside working hours. If they don't answer, that is the pitch ("I called you at 21h; here's what my AI would have captured"). (2) Visit Cedeo / Point P / Rexel trade counters early morning (7–8h) when artisans pick up supplies. (3) CAPEB Paris/IDF member events. (4) French artisan Facebook groups. (5) Partner with lead-platform users ("protect your Habitatpresto spend"). Offer a free 14-day trial (market norm per Iksee and Mon Atelier) plus done-for-you setup.
- ASSUMPTION: Batimat (Paris, biennial) is too costly and broad for a solo founder at the first-five stage.

### Gaps
- No verified data on wholesaler partnership programmes or CAPEB endorsement of AI tools. Facebook groups and Reddit were not searchable in this pass.

## 9. Provisional sub-scores per sector (1–10; higher = more favourable; competition: higher = less competition)

All scores are judgments (ASSUMPTION) built on the cited findings above. Confidence: H/M/L.

| Sector | Competition | Problem & value | Integration simplicity | Regulatory simplicity | Ease of acquiring | Profitability | Code compatibility | Notes |
|---|---|---|---|---|---|---|---|---|
| Plumbers (plombiers) | 3 (H) — most vertical vendors lead with plumber pages | 8 (M) — urgent, €150–600 tickets | 9 (H) — forward + SMS recap | 6 (M) — 2017 arrêté on price info, gas escalation | 6 (M) — many tiny firms, findable on Maps, but saturated pitches | 6 (M) — €49–89 price anchors cap ARPU | 8 (M) — RAG for prices/zones, guardrails, summaries | Biggest, most contested |
| Electricians | 4 (M) | 6 (M) — fewer true emergencies (ASSUMPTION) | 9 (H) | 7 (M) — electrical-danger escalation | 6 (M) | 5 (L) | 8 (M) | 0 online booking found (JDN) |
| Heating / HVAC / PAC (chauffagistes) | 4 (M) — Autilia, Iksee, Sylen target them | 9 (M) — €3–18k installs + €100–350/yr contracts, seasonal winter peaks | 7 (M) — maintenance booking needs a calendar | 6 (M) — gas/CO escalation; RGE is the artisan's concern | 6 (M) | 7 (M) — firms are larger, so €149–299 is plausible | 9 (M) — scheduling + KB fit well | **Best value fit** |
| Locksmiths (serruriers) | 5 (L) — fewer dedicated pages seen | 7 (M) — pure emergency, 56.8% claim 24/7 | 9 (H) | 3 (M) — #1 DGCCRF complaint category, scam-firm risk | 5 (L) — scam-heavy market, trust issues | 6 (L) | 7 (M) | Reputational risk |
| Appliance repair | 7 (L) — no vertical vendors found | 5 (L) — lower tickets (no data) | 8 (L) — booking slots matter | 8 (L) | 5 (L) — fragmented, unknown counts | 4 (L) | 8 (L) | Thin evidence |
| Roofers (couvreurs) | 5 (L) — Autilia page | 6 (L) — storm emergencies + big jobs; 36.6% claim 24/7 | 9 (M) | 8 (L) | 5 (L) | 6 (L) | 8 (L) | Thin evidence |
| Pest control | 7 (L) — none seen | 5 (L) | 8 (L) | 6 (L) — biocide regulations (Certibiocide, not verified here) | 5 (L) | 5 (L) | 8 (L) | Thin evidence |
| Glaziers / solar | 6 (L) | 4–6 (L) | 8 (L) | 7 (L) | 4 (L) | 5 (L) | 7 (L) | Not researched in depth |

### Overall takeaway
The problem is real and the product needs no heavy integration, but French AI receptionists for artisans is a **crowded, price-compressed niche** (at least 10 vendors at €39–299/month, with €79 solo as a direct match: Iksee €79 TTC). The best openings for a solo Paris developer look like (a) heating/PAC installers and multi-tech plumbing-heating SMEs (2–10 staff) on a €149–299 plan with maintenance-visit booking and winter-peak triage; and (b) a multi-channel angle (WhatsApp photo intake + web chat) that the vendors checked don't advertise. Locksmiths carry the most regulatory and reputational risk. Confidence in this ranking: medium-low.
