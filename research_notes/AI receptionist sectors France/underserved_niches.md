# Less obvious, underserved niches in France for an AI phone receptionist (solo Paris developer, €79–299/month)

Research date: 7 Dec 2026. Budget: ~17 tool calls (web search + fetch). Most competitor pages found are vendor marketing; these are labelled "vendor claim". Anything not sourced is labelled "assumption" or listed under Gaps. Where I found little information about competitors, I lowered confidence; I did not treat missing information as proof that a niche is empty.

Labels used: VERIFIED = official or independent source; VENDOR = a vendor's claim about itself or its market; ASSUMPTION = my reasoning, no source.

## Q1. Which candidate niches survive the first screen, and which were dropped?

### Takeaway
Funeral services (pompes funèbres) is clearly the strongest less-obvious niche: calls come 24/7 and are urgent, each customer is worth several thousand euros, the businesses are family-run, and there are about 10,000 of them. The US already has funeral-specific AI receptionists, but I found none for France. Next come seasonal and multilingual leisure businesses (campings, tourism activity and rental operators, wedding/reception venues) and piscinistes. Accountants, insurance brokers and lawyers are already targeted by generic French voice-AI vendors, and most other candidates fail on value or channel.

### Cited Findings
- Kept, ranked (scores in Q5): (1) pompes funèbres, (2) campings / outdoor hospitality, (3) tourism activities and leisure rental (boats, kayaks, bikes, jet-skis, guided activities), (4) wedding and reception venues (salles de réception, domaines) including wine-estate tasting bookings, (5) piscinistes (pool build and maintenance), (6) opticians and especially audioprothésistes, conditional on the health-data question, (7) experts-comptables / courtiers, kept only as crowded reference points. Reasoning is in Q2–Q5.
- Towing/dépannage: dropped. A large share of breakdown calls go through insurer and assistance platforms that run their own 24/7 lines (e.g., [La Banque Postale assistance 24/7](https://www.labanquepostale.fr/particulier/accompagner/actualites-et-conseils/actus/assistance-depannage.html); [Groupama](https://www.groupama.fr/assurance-auto/conseils/assistance-depannage/)). Motorway towing is regulated, with a prefectoral price cap ([auto-max comparison, figure unverified](https://auto-max.fr/depannage-voiture-24h-24/)). The dépanneur therefore often isn't the first number called. It is also close to "garages", which another researcher covers.
- Solar / rénovation énergétique installers: dropped. The sector is shaped by fraud. Telephone canvassing for energy renovation and renewables has been banned since 26 July 2020; the 30 June 2025 law (n° 2025-594) extended the ban to email, SMS and social networks from 1 July 2025; from 11 Aug 2026 unsolicited canvassing is banned in all sectors without prior consent ([Selectra](https://selectra.info/energie/actualites/renovation-energetique/demarchage-telephonique-travaux-11-aout-2026-deja-interdit-2020); [ANIL](https://www.anil.org/aj-loi-lutte-fraude-aides-publiqus-renovation-energetique/); [LCP](https://lcp.fr/actualites/demarchage-telephonique-vers-l-interdiction-du-demarchage-sans-consentement-prealable-a)). Selectra cites fines of €75k for a person and €375k for a company. Inbound answering is legal, but any outbound or follow-up feature is legally risky, and the sector's reputation is poor (ASSUMPTION). I did not verify whether the implementing decree has been published.
- Notaries and lawyers: dropped. Professional secrecy and liability risk, generic vendors already target them ([CloudTalk law-firm page](https://www.cloudtalk.io/fr/cabinet-avocat-service-de-repondeur-ia/)), and buying is slow (ASSUMPTION).
- Translation agencies, photographers, coworking, architects, kitchen/bathroom showrooms: dropped (ASSUMPTION, not researched in depth). Demand mostly arrives by email or web form, or call volume per business is too low to pay €79+/month.
- Computer/phone repair shops: dropped (ASSUMPTION). Low ticket (often under €100), owners are in the shop and answer themselves, and many shops belong to franchise networks.
- B2B equipment maintenance (elevators, forklifts): dropped (ASSUMPTION). Dominated by large groups with their own call centres; service contracts and SLAs bring procurement and liability.
- Private schools and crèches: dropped (ASSUMPTION). Data on children and parents, municipal/CAF procurement for crèches, low inbound volume outside enrolment season.
- Taxi/VTC: dropped (ASSUMPTION). Bookings go through apps and central dispatch (G7 etc.); the few independents who take phone bookings have small margins.
- Chimney sweeps (ramoneurs): borderline, dropped as primary (ASSUMPTION). Demand peaks in autumn and the ticket is low (roughly €50–90 per sweep, unverified), but they could be an add-on segment alongside piscinistes and paysagistes.
- Private tutoring and language schools: borderline. Plausible demand (parents calling in Sept and Jan), but no niche-specific sources found in this pass, and the large platforms (Acadomia, Complétude) handle their own calls (ASSUMPTION). Confidence is low.

### Inferences
- The candidates that survive share three traits: (a) callers phone instead of using a web form (emotion, urgency, older or foreign callers), (b) the owner is busy elsewhere (on the road, on a site, at a ceremony, on the water), and (c) each booking is worth a lot or demand is seasonal.

### Gaps
- Tutoring/language schools, ramoneurs and paysagistes got only a light check. Paysagistes have a JustCall FR page ([JustCall](https://justcall.io/fr/blog/permanences-telephoniques-ia-paysagistes.html)), so generic vendors do target them.

## Q2. Niche-by-niche economics: why customers call, what a missed call costs, value per customer, counts, and whether owners answer themselves

### Takeaway
Funeral services has the best verified economics: about 648,000 deaths per year in France, an average funeral cost of about €4,700, and about 10,000 authorised operators. The leisure niches have plausible economics but only assumption-level numbers.

### Cited Findings
**Pompes funèbres**
- Deaths: 647,818 in 2025 (+1.0%), final INSEE figure ([INSEE Focus](https://www.insee.fr/fr/statistiques/9071848)). An earlier provisional INSEE estimate was 651,000 ([INSEE](https://www.insee.fr/fr/statistiques/8731718)).
- Number of operators: at end 2024, about 10,300 authorised funeral structures, made up of 9,788 private companies and 502 municipal régies ([Maire-info](https://www.maire-info.com/imprimer2.php?param=30416)). Two other figures conflict with this: "4,400 entreprises" in a 2026 article with no source ([Décodeur IA](https://www.decodeur-ia.com/articles/ia-pompes-funebres-hommage-devis-griefbot-donnees-defunts-2026)), and about 4,000 on an unsourced commercial site. The 10,300 figure most likely counts authorisations (habilitations), often one per establishment, while the 4,000–4,400 figures likely count companies (ASSUMPTION). The official list of authorised operators is published twice a year on data.gouv.fr ([Assemblée nationale written question](https://questions.assemblee-nationale.fr/dyn/17/questions/QANR5L17QE12626)), so it can serve as a lead list.
- Concentration: a deputy's written question says two large operators handle close to a third of funerals ([Assemblée nationale](https://questions.assemblee-nationale.fr/dyn/17/questions/QANR5L17QE12626)), a parliamentary claim. The rest of the market is independents and networks such as Roc Eclerc, PFG/OGF and Le Choix Funéraire (names from my general knowledge, unverified).
- Value per customer: average cost €4,730 (burial €5,044, cremation €4,434) ([Décodeur IA, citing liaisonfuneraire.fr](https://www.decodeur-ia.com/articles/ia-pompes-funebres-hommage-devis-griefbot-donnees-defunts-2026)), secondary source. Deaths per operator: 648k / ~10k habilitations ≈ 65 per habilitation per year on average (my arithmetic).
- Why people call: a death at home or in a nursing home, including at night, triggers a call to arrange transport of the body (ASSUMPTION based on common practice; US vendors describe the same "first call" problem ([Ovox / Stork](https://www.stork.ai/en/ovox-funeral-homes), [Moneypenny funeral answering](https://moneypenny.com/us/funeral-home-answering-service/))). French operators advertise "permanence téléphonique 24h/24, 7j/7" ([Mappy listing](https://fr.mappy.com/poi/58f2deb60351d136889d4f3d)). Daytime calls: quotes, prices (the regulated model devis applies ([DGCCRF](https://www.economie.gouv.fr/dgccrf/les-fiches-pratiques/les-prestations-funeraires-vous-avez-droit-un-devis-ecrit-detaille-et))), ceremony times, visits to the funeral parlour (chambre funéraire), monuments (marbrerie), pre-arranged funeral contracts (contrats obsèques).
- Cost of a missed call: the family calls the next operator, and that operator very likely wins the whole funeral, about €4–5k (ASSUMPTION, but the mechanism is clear). Families can change operator, yet the first operator usually keeps the job.
- Do owners answer themselves? In small independents the night line is typically forwarded to the director's or an employee's mobile, by rota (ASSUMPTION). The French funeral collective agreement (convention collective) covers on-call duties ([fiche-paie, CCN 0759](https://fiche-paie.fr/convention-collective/pompes-funebres-0759/texte/kalitext000038551232)); I did not check the exact rules.
- AI already in use: Ad Vitam (Paris, no physical agency) uses AI for call transcription, data extraction and adviser assistance, and says AI should not replace the funeral adviser ([France Num](https://www.francenum.gouv.fr/guides-et-conseils/intelligence-artificielle/automatisation-et-optimisation-des-processus/comment-2), from the search snippet; the full page did not load). The 2026 article says AI is already "répondre au téléphone à 3 heures du matin" in French funeral homes, without naming anyone ([Décodeur IA](https://www.decodeur-ia.com/articles/ia-pompes-funebres-hommage-devis-griefbot-donnees-defunts-2026)).

**Campings / outdoor hospitality**
- Campings get booking calls, arrival questions (key box, opening hours, motorhome access) and multilingual callers ([Famulor holiday-parks blog, VENDOR](https://www.famulor.io/fr/blog/ai-voice-agent-for-vacation-rentals-and-holiday-parks)). Septeo, a camping-software vendor, has published a case study of Camping La Civelle combining a chatbot and an AI callbot ([Septeo](https://www.septeo.com/en/articles/chatbot-callbot-ia-usecase-camping)).
- Gaps: number of French campings (roughly 7,500–8,000 classified sites per Atout France/INSEE from my memory, NOT verified in this pass); average booking value (ASSUMPTION: €300–1,500 per stay).

**Tourism activities and leisure rental (boats, kayaks, bikes, jet-ski, canyoning, guided tours)**
- No niche-specific French sources found. ASSUMPTION: owners are on the water or on the trail during peak hours; callers ask about weather, availability, age/weight limits and prices; many are foreign tourists; season runs April–September. Value per booking is roughly €30–300. Seasonal businesses may cancel in winter.

**Wedding and reception venues / domaines / wine tastings**
- ElevenLabs has a wedding-industry answering page ([ElevenLabs](https://elevenlabs.io/fr/ai-answering-service/wedding-industry)); My AI Front Desk (US) sells a "wine tasting rooms" receptionist with tasting booking and event inquiries ([Frontdesk](https://www.myaifrontdesk.com/industries/wine-tasting-rooms)). The French wine body CNAOC discussed AI in 2025 mainly for admin and sales, and noted a strong training need ([Réussir Vigne](https://www.reussir.fr/vigne/le-congres-2025-de-la-cnaoc-explore-le-potentiel-de-lia-pour-la-filiere-vin)).
- ASSUMPTION: a venue booking is worth €3k–15k+, couples call to check dates and prices and to book visits, and the venue owner is often busy running events at weekends. The number of calls per venue is low but each is worth a lot.

**Piscinistes**
- Schedulingkit sells a pool-cleaning AI receptionist ([Schedulingkit](https://schedulingkit.com/fr/ai-receptionist/pool-cleaning), VENDOR); I found nothing French-specific. ASSUMPTION: calls cluster in the spring season (opening pools, quotes for new builds at €20k–50k+), and installers are on site. France has one of the largest private pool stocks in Europe (number unverified here; FPP figures not fetched).

**Opticians / audioprothésistes**
- I found no AI receptionist specific to optics or hearing aids; only generic healthcare voice agents (CloudTalk, ElevenLabs, JustCall) ([JustCall health voice agents](https://justcall.io/fr/blog/agents-vocaux-ia-sante.html)). JustCall's claim of a 25–30% drop in no-shows is VENDOR. ASSUMPTION: hearing-aid fittings are high value (around €1,000–2,000+ per ear before reimbursement), appointment-driven and aimed at older callers who prefer the phone. Many shops belong to chains (Afflelou, Krys, Amplifon, Audika) that buy centrally.

**Experts-comptables / courtiers**
- Already explicitly targeted in French by Fonio ([Fonio experts-comptables](https://www.fonio.ai/fr/assistant-telephonique-ia/assistant-telephonique-ia-experts-comptables/)), Skipcall ([Skipcall](https://skipcall.io/solutions/expertise-comptable)), ElevenLabs ([ElevenLabs accountants](https://elevenlabs.io/fr/ai-answering-service/accountants)), Famulor; and for brokers by Ainora ([Ainora courtiers](https://ainora.lt/fr/accueil-telephonique-courtiers-assurance)) and CloudTalk (claims intake, renewals) ([CloudTalk](https://www.cloudtalk.io/fr/assurance-service-de-repondeur-ia/)). A Belgian accountants' blog: "L'IA peut filtrer. L'expert-comptable, lui, écoute, comprend et assume." ([OECCBB blog](https://blog.oeccbb.be/fr/article/et-si-en-cette-periode-dementielle-nos-cabinets-disposaient-dun-agent-vocal-telephonique-/32488)).

### Inferences
- Funeral is the only kept niche where every link of the value chain (urgency, 24/7, high value, a customer won or lost on one call, many independent owners) is backed by verified or near-verified data. One extra funeral per year (~€4.7k revenue) pays for a €199/month subscription about two times over (my arithmetic; margin on a funeral not verified).
- The leisure niches (campings, activities, venues) are attractive mainly because multilingual answering is a real differentiator against a solo owner. They are seasonal, though, which means winter churn.

### Gaps
- No French survey of missed-call rates for any of these niches. No verified counts for campings, piscinistes, activity operators, venues or audioprothésistes in this pass.
- Funeral margins and on-call staffing costs not verified.

## Q3. Competition: vertical AI receptionists, management software, generic platforms, answering services

### Takeaway
In the US, funeral homes already have several vertical AI receptionists at $150–350/month. In France I found no funeral-specific AI receptionist, only generic tools (ElevenLabs, AirAgent mentioned in a vendor blog, Fonio). The French funeral-software vendors (Simplifia, Funetec, Twist, Carbone14, Gesmemori) do not advertise AI phone answering, as far as I found. Camping already has a vertical software vendor experimenting with a callbot (Septeo), so the gap there is smaller. Generic French and European platforms (Fonio, CloudTalk, Aircall, Allo, ElevenLabs, Famulor, JustCall, Ainora) publish SEO pages for almost every vertical, so "no vertical competitor" mostly means no deep domain product, not no competition.

### Cited Findings
**Funeral, US (shows that buyers pay for this)**
- FuneralWiseAI: $745 setup + $199/month ([Capterra](https://www.capterra.com/p/10050270/FuneralWiseAI/), VENDOR listing). Another product listed at $349/month per home, no contract, 14-day pilot. AI answering for funeral homes estimated at about $150–350/month list price ([Carly blog, VENDOR](https://www.usecarly.com/blog/funeral-home-answering-service/)). Human after-hours answering services at $200–500/month ([Trillet, VENDOR](https://trillet.ai/blogs/white-label-ai-for-funeral-homes)). Others: Ovox ([Stork](https://www.stork.ai/en/ovox-funeral-homes)), My AI Front Desk funeral and cremation pages ([Frontdesk](https://www.myaifrontdesk.com/industries-we-serve/funeral-homes)), Goodcall ([Goodcall](https://www.goodcall.com/answering-services/funeral-service)), Moneypenny human service ([Moneypenny](https://moneypenny.com/us/funeral-home-answering-service/)), NextPhone positioning against ASD answering service ([NextPhone](https://www.getnextphone.com/blog/asd-answering-service-alternative)).

**Funeral, France**
- ElevenLabs has a French-language funeral-directors page ([ElevenLabs FR](https://elevenlabs.io/fr/ai-answering-service/directors)), part of a generic page series (the same page exists in PT/PL).
- A vendor blog (Voicebot IA, May 2026) suggests AirAgent (French, free tier of 25 calls/month) as configurable for funeral homes ([Voicebot IA](https://voicebot-ia.com/blog/voicebot-funeraire-delicatesse/)); VENDOR/affiliate content.
- Funeral software vendors in France: Simplifia (claims 1,200+ funeral home clients; quotes on request, "à trois chiffres par point de vente" per month), Funetec (cloud, documents and quotes), Twist Funéraire, Carbone14, Funeral Manager (Belgian), Gesmemori, Osiris ([Hackceleration comparison](https://hackceleration.com/fr/labs/meilleur/logiciel-pompes-funebres); [Appvizer](https://www.appvizer.fr/biens/maison-funeraire); [Décodeur IA](https://www.decodeur-ia.com/articles/ia-pompes-funebres-hommage-devis-griefbot-donnees-defunts-2026)). The 2026 article counts "une dizaine d'éditeurs spécialisés". I found no evidence that any of them include AI phone answering or open APIs; I did not check their sites directly. That is a gap, not proof of absence.
- Human answering: generic French permanence téléphonique services exist; I found no published funeral-specific night-answering rates in France.
- French voice-AI startups that could enter: Fonio (Austrian, entered France in April 2026, SMBs) ([ITR News](https://itrnews.com/articles/209537/fonio-debarque-en-france-lassistant-vocal-ia-qui-veut-decrocher-les-appels-manques-des-pme.html)); Reecall (Lyon, raised €3.5M in 2026, white-label voice platform) ([Maddyness](https://www.maddyness.com/2026/09/24/reecall-cette-startup-dia-vocale-qui-a-tape-dans-loeil-de-founders-future-et-francis-nappez-blablacar/)). A white-label platform such as Reecall could let funeral software vendors add a voice agent quickly (ASSUMPTION).

**Campings**
- Septeo (camping management software) published the La Civelle chatbot + callbot case ([Septeo](https://www.septeo.com/en/articles/chatbot-callbot-ia-usecase-camping)). US: Insider Perks + Campspot AI phone reservations ([Modern Campground](https://moderncampground.com/usa/campspot-and-insider-perks-launch-ai-powered-24-7-phone-reservation-system-for-campgrounds)). Famulor has an FR page for holiday parks, multilingual, SIP trunk or new number ([Famulor](https://www.famulor.io/fr/blog/ai-voice-agent-for-vacation-rentals-and-holiday-parks)). Fonio's hotel assistant sends SMS confirmations in FR/EN/DE/ES ([Fonio hotels](https://www.fonio.ai/fr/assistant-telephonique-ia/assistant-telephonique-hotels)).
- French camping booking/PMS tools (Ctoutvert, Thelis, Inaxel, Septeo/Elloha, etc.) are from my memory and NOT verified here. Real-time booking requires integration with them; a no-integration version would answer FAQs and take booking requests.

**Wedding venues / wine**
- Generic only: ElevenLabs wedding page, My AI Front Desk wine tasting (US), Zenchef AI Concierge (restaurants; dedicated phone number with call forwarding) ([Zenchef help](https://help.zenchef.com/hc/en-gb/articles/32270919614493-Zenchef-s-AI-Concierge-Overview-and-Setup)). I found no French vertical.

**Piscinistes / paysagistes**
- Generic: Schedulingkit pool cleaning, JustCall paysagistes FR page, ElevenLabs contractors, Ainora BTP ([Ainora](https://ainora.lt/fr/accueil-telephonique-entreprises-btp)), Famulor trade services.

**Generic price anchors (France)**
- Allo AI standard from €32/user/month ([Allo](https://www.withallo.com/fr/produit/standard-telephonique-ia)); generic AI phone secretariat at €49–150/month vs €100–400+/month for a human service ([CloudTalk guide, VENDOR](https://www.cloudtalk.io/fr/blog/meilleur-secretariat-telephonique-pour-entrepreneurs/)); JustCall AI at $0.99/min or $99/100 min, $249/300 min ([JustCall](https://justcall.io/fr/blog/agent-vocal-ia.html)); voice-agent platform cost €0.10–0.30/min ([Décodeur IA](https://www.decodeur-ia.com/articles/ia-pompes-funebres-hommage-devis-griefbot-donnees-defunts-2026)).

### Inferences
- The US funeral pricing ($199–349/month plus setup) suggests French funeral operators could accept €149–249/month. It also confirms the use case is real and not a speculative idea.
- The defensible edge in funeral is not the technology but domain-specific behaviour: compassionate scripts, first-call data capture (name of the deceased, place, whether a doctor has signed the death certificate, family contact), immediate escalation to the director on call by call/SMS, and the regulated quote rules. Generic vendors don't do this out of the box (ASSUMPTION).
- Risk: if Simplifia (1,200+ clients) adds a voice agent, it could take the market quickly. Partnering with or integrating into Simplifia is both an opportunity and a threat.

### Gaps
- I did not check Simplifia/Funetec/Twist websites for any AI phone module or public API.
- No French reviews or forum threads from funeral directors about missed night calls found in this pass (forums like funeraire-info.fr / Résonance funéraire not checked).
- Camping PMS APIs not verified.

## Q4. Regulation, liability, integration and first customers

### Takeaway
None of the kept niches requires certification to answer calls. The main legal points are the AI Act disclosure duty (Art. 50), GDPR, the funeral sector's regulated quote, and the health-data risk for opticians and audioprothésistes. All kept niches can get value without integration: answer, capture structured details, escalate by SMS or call transfer, and send a summary. Real-time booking matters only for campings and activities.

### Cited Findings
- AI Act Article 50 transparency obligations have applied since 2 Aug 2026 according to a 2026 article ([Décodeur IA](https://www.decodeur-ia.com/articles/ia-pompes-funebres-hommage-devis-griefbot-donnees-defunts-2026)). Practically, the agent must say it is an AI (ASSUMPTION about scope: Art. 50(1) covers AI systems that interact with people).
- Funeral: operators need a prefectoral authorisation (habilitation) ([Service-public](https://entreprendre.service-public.gouv.fr/vosdroits/F36830?lang=fr)). The model quote is mandatory and must be detailed and written ([DGCCRF](https://www.economie.gouv.fr/dgccrf/les-fiches-pratiques/les-prestations-funeraires-vous-avez-droit-un-devis-ecrit-detaille-et)). The DGCCRF checked about 550–600 operators in 2024–2025 ([economie.gouv.fr](https://www.economie.gouv.fr/node/3242642)). Implication: the AI should not quote binding prices by phone; it should give indicative ranges only if the operator approves them, or capture the request and promise a written quote (ASSUMPTION). Families also have the legal right to choose their operator freely.
- Funeral, sensitive data: the caller gives data about a deceased person (GDPR doesn't protect the dead per se, but the family's data is covered) and possibly the cause of death (ASSUMPTION; health data on the deceased is a grey zone, so the agent should avoid collecting it).
- Opticians/audioprothésistes: hearing-test or prescription details are health data under GDPR Art. 9 (ASSUMPTION); France's HDS hosting certification applies to hosting health data for care. If the agent only books appointments, health-data exposure is minimal, but there is still procurement risk with chains.
- Insurance brokers: the ORIAS/ACPR rules on duty to advise (devoir de conseil) and claims handling were not researched. Simply answering and routing calls is likely low-risk, but anything that looks like advice is risky (ASSUMPTION).
- Solar: banned canvassing channels as in Q1; drop.
- Integration: funeral needs none (forward the line out of hours or when unanswered; SMS/call the director on call; email/WhatsApp summary). Venues, piscinistes and activity operators can start with FAQ answers plus visit/quote request capture plus Google Calendar booking. Campings need PMS availability for real bookings; without it, the value is FAQ plus multilingual answering plus capturing requests (ASSUMPTION).
- First five customers (ASSUMPTION-based plan): funeral — use the data.gouv.fr list of authorised operators ([source of the list's existence](https://questions.assemblee-nationale.fr/dyn/17/questions/QANR5L17QE12626)), filter for independents in Île-de-France, test-call them at night to show the gap ("mystery call" audit), offer a free 14-day pilot (the US vendors use the same pilot model). Use trade bodies/media (UPFP, FFPF, CPFM; Résonance and Funéraire Info magazines; the Funéraire Paris trade show, held every two years in November) — names from my memory, NOT verified in this pass. Campings/activities: regional campsite federations and tourist offices, cold outreach in February–March before the season. Venues: venue directories, wedding fairs.

### Inferences
- Funeral has the simplest no-integration value of any niche: the minimum product is "never miss a first call, and wake the right person". The developer's existing stack (RAG knowledge base, guardrails, summaries, French, admin UI) already covers this; the work is scripts, an escalation chain and tone.
- Strict guardrails (no binding prices, no medical or legal statements, always disclose AI and offer a human) fit the existing guardrail module.

### Gaps
- No legal opinion on whether a funeral AI receptionist taking first-call details raises specific CGCT or consumer-code issues. No check of the convention collective's on-call rules.

## Q5. Provisional scores (1–10, higher = better for the developer) with confidence

### Takeaway
Funeral services scores highest overall (about 7.9 average) with medium confidence. Campings and wedding/reception venues follow, with low-to-medium confidence. Accountants and brokers score low on competition. Run a fast validation with 15–20 funeral operators before building anything vertical-specific.

### Cited Findings
Scores are provisional judgements based on the evidence cited in Q1–Q4; they are not measured data.

| Niche | Competition (higher = less) | Problem & value | Integration simplicity | Regulatory simplicity | Ease of acquisition | Profitability | Code compatibility | Confidence |
|---|---|---|---|---|---|---|---|---|
| Pompes funèbres | 7 | 9 | 9 | 7 | 7 | 8 | 8 | Medium |
| Campings | 5 | 7 | 5 | 8 | 6 | 6 | 7 | Low–medium |
| Tourism activities / leisure rental | 7 | 6 | 7 | 9 | 5 | 5 | 8 | Low |
| Wedding/reception venues, domaines | 7 | 7 | 8 | 9 | 6 | 6 | 8 | Low |
| Piscinistes | 6 | 6 | 8 | 9 | 6 | 6 | 8 | Low |
| Audioprothésistes / opticians | 6 | 7 | 6 | 5 | 4 | 7 | 7 | Low |
| Experts-comptables / courtiers (reference) | 3 | 6 | 7 | 5 | 5 | 6 | 8 | Medium |

Reasons:
- **Funeral.** Competition 7: US vertical vendors exist and generic FR pages exist (ElevenLabs FR, AirAgent via a blog), but I found no French vertical product; Simplifia could enter. Value 9: €4.7k average per funeral, 24/7 urgency, a lost call is a lost customer. Integration 9: call forwarding plus SMS escalation is enough. Regulation 7: regulated quotes, AI Act disclosure, sensitive tone, but no certification. Acquisition 7: an official public list of operators, a tight trade community, a clear pitch; but a conservative, trust-based sector. Profitability 8: can bear €149–249/month (US price anchor), night-time call volume is probably modest so per-minute costs stay low. Code 8: RAG FAQ, summaries, guardrails and admin UI reuse directly; needs an on-call escalation chain.
- **Campings.** Competition 5: Septeo (sector software) is already piloting a callbot; Famulor targets the segment. Value 7: multilingual demand, peak-season overload. Integration 5: real bookings need a PMS. Regulation 8. Acquisition 6: concentrated sales window. Profitability 6: seasonal churn. Code 7: needs multilingual voice.
- **Tourism activities.** Value and profitability are lower per business (small tickets, short season); competition score reflects that I found no vertical, which also reflects low information. Low confidence.
- **Venues.** Value per booking is high but call volume is low; mostly lead capture and visit booking; no French vertical found (low information).
- **Piscinistes.** Seasonal quote demand; overlaps with home-services tools that other researchers cover; generic US vendor only.
- **Audio/optics.** High-value fittings and phone-loving older customers, but health-data ambiguity and chain procurement drag the score down.
- **Accountants/brokers.** Already targeted by Fonio, Skipcall, CloudTalk, Ainora, ElevenLabs in French; regulated advice risks.

### Inferences
- Recommended next step (ASSUMPTION): mystery-call 30 independent funeral operators in Île-de-France after 20:00 and on Sunday, and record how many answer, go to voicemail, or reach an external call centre. This gives the missing French evidence on missed calls in about one evening, and a sales hook.
- Secondary bet for spring 2027: a multilingual FAQ/booking-request agent for campings and activity operators, sold in February–March.

### Gaps
- Scores rest on vendor pages and assumptions for every niche except funeral's demand side. No owner forum or complaint evidence was collected for any niche in this pass (forums not reached within the tool budget).
- Belgium, Switzerland and Quebec were not researched separately. Funeral operators there are likely similar (ASSUMPTION), and Funeral Manager is a Belgian vendor ([Appvizer](https://www.appvizer.fr/biens/maison-funeraire/funeral-manager)).
