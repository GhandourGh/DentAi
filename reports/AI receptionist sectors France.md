# Test movers first, before building voice

**Test small French moving companies first, with one narrow job: capture every quote request and book the estimate visit.** Treat this as the best hypothesis, not a proven market. Movers score **67 out of 100**, the next four sectors sit within four points of each other behind them, and no sector in France is free of AI receptionist competition. This week, do not build anything: call about 40 movers, talk to owners, and ask three of them to commit to a paid pilot at **€149 a month excluding VAT**. That price is close to the floor once your own time is counted at €40 an hour. If movers say no, the same quote-capture product can be offered to wedding venues and pool builders. Funeral services, which looked like the obvious gem, already has AI and human answering offers and needs more care than a solo developer should take on first. Nothing in the research shows another country is clearly better, so stay in France, where you can sell face to face (Belgium and Switzerland were not studied).

## This week: spend nothing but time

**Your prototype has no telephone, SMS or staff inbox today**, so any phone product means new work. The cheapest test comes before that work and answers the question no source could: do these owners lose jobs on the phone? No independent French missed-call figure was found for movers, venues or funeral firms.

| Day | Action | What it tells you |
|---|---|---|
| 1 | List 40 independent movers in Île-de-France from Google Maps and the business register | Whether you can find enough prospects |
| 2–3 | Call each one twice at busy times (about 8:30, 12:30, 18:00). Note: person, voicemail, nobody, or already a bot. Say who you are if someone answers. Do not record | The share of calls that go unanswered |
| 4–5 | Visit or phone owners, starting with those who missed you. Ask how many quote requests come by phone, who answers, what one job is worth, and what they pay for leads or answering today | Whether the pain costs money |
| 5 | Offer the pilot: €149 a month, first month refunded if it captures nothing useful | Whether they will pay |
| Week 2 | For one or two willing firms, have them forward unanswered calls to **you** for a week. Answer as the firm's assistant, fill in a quote form by hand, text it to the owner | Real call volume and the questions callers ask |

**Continue only if at least 10 of 40 firms miss a call, at least 5 owners say missed calls cost them jobs, and at least 3 commit to paying.** These thresholds are my judgement, not an industry standard. Doing the first week by hand needs the owner's written agreement, because you will be handling their callers' personal details. To bill anyone, and to rent a French phone number from Twilio, you need a registered business with the matching documents ([Twilio France rules](https://www.twilio.com/en-us/guidelines/fr/regulatory)).

## No sector is empty, so win one narrow job

**Generic French AI receptionists are plentiful and cheap.** [Callsens](https://www.callsens.fr/blog/secretariat-externalise) charges €79 for 200 minutes and has sector pages for many trades. [Fonio](https://www.fonio.ai/fr/tarifs) offers 1,000 minutes for €99 on annual billing, and [Eliocall](https://eliocall.com/meilleur-standard-telephonique-ia/) starts at €79 for 150 minutes. A price table published by a competitor lists plans such as Tala and Natalia at about €99 for 700–800 minutes, with extra minutes around €0.20 ([AInora](https://ainora.lt/fr/combien-coute-agent-vocal-ia)). [Ringover](https://www.ringover.fr/agent-vocal-ia) sells a €100 AI agent inside its phone system, [Allo](https://www.withallo.com/fr/produit/standard-telephonique-ia) bundles one per user from €32, and [Fonixia](https://fonixia.fr/) lists about 200 ready-made professions from €49. You will not win on price or features.

**Human answering services are the other substitute.** Published rates run from about **€0.60 to €2.50 per call, or €39 to €300 a month** ([Honax](https://honax.fr/fr/ressources/secretariat-telephonique-externalise-prix), itself a vendor). That is the spend you are trying to replace.

The table below separates the other two kinds of competitor for the sectors that matter. "Not mentioned" means the pages read did not say it, not that it does not exist.

| Sector | Direct sector-specific rivals | Industry software, AI and API | Value without integration? | Opening and weakness |
|---|---|---|---|---|
| Movers | [AInora](https://ainora.lt/fr/accueil-telephonique-demenageurs): 24/7 French answering, move details, estimate visits in Google Calendar, price not shown. [ElevenLabs](https://elevenlabs.io/fr/ai-answering-service/movers) has a sector page | [LINA CRM](https://linaio.com/): 24/7 text chatbot and photo volume estimate; no phone answering or API mentioned. [DemCRM](https://demcrm.com/): €79, AI volume estimate; no phone answering or API mentioned | Yes: collect details, book a visit, send a summary | Small independents without a secretary. Software is adding AI, so the gap can close |
| Wedding venues | Only a generic [ElevenLabs page](https://elevenlabs.io/fr/ai-answering-service/wedding-industry) found | [Parvis](https://parvis.events/): venue CRM at €99, gathers calls, WhatsApp and email; no AI answering or API mentioned. Also [NeoVenue](https://neovenue.fr/), [Univents](https://univents.app/fr/lieu-de-reception) | Yes: capture date, guests, budget; book a visit | Owners busy during weekend events. Few calls per venue |
| Funeral | [Appellia](https://appellia.fr/en/standard-telephonique-ia-pompes-funebres) has a funeral AI page (answers only missed calls; read from a search summary only). [Fonixia](https://fonixia.fr/) covers funeral firms. Humans: [IPContact](https://www.ipcontactgroup.com/permanence-telephonique-pompes-funebres/), night cover for the City of Paris funeral service since 2012 | Simplifia, Funetec and others ([comparison](https://hackceleration.com/fr/labs/meilleur/logiciel-pompes-funebres)). Simplifia's [autumn 2026 release](https://blog.simplifiaforbusiness.com/nouveaut%C3%A9s-simplifia-les-6-fonctionnalit%C3%A9s-de-la-rentr%C3%A9e-2026-en-vid%C3%A9o) mentions no call handling or API | Yes: take the first details, reach the person on call | Overflow behind the human team. Trust is the barrier |
| Pet grooming | Generic [SchedulingKit page](https://schedulingkit.com/fr/ai-receptionist/pet-grooming) | Booksy or Planity at about €25–80 ([agency blog](https://comdewouf.fr/rdv-toiletteur-en-ligne-reservation)); Planity has [no public API](https://supergood.ai/api-report-card/planity) | Yes: take requests or send the booking link | Hands busy. Low prices cap what you can charge |
| Pool builders | Generic [SchedulingKit page](https://schedulingkit.com/fr/ai-receptionist/pool-cleaning); no French search was run | Not researched | Probably: quote request and site visit | Largely unknown |

**The sectors you might expect are the most contested.** At least ten vendors sell AI answering to artisans, including [Iksee](https://www.iksee.fr/metiers/plombier) (€79 including VAT) and [Autilia](https://autilia.fr/tarifs) (from €49). Garages face [Diago, part-owned by the main trade body Mobilians](https://journalauto.com/services/mobilians-entre-au-capital-de-diago-une-premiere-pour-lorganisation-professionnelle/). Driving schools have [VOKAI](https://vokai.fr/agents-vocaux/auto-ecole), with links to several planning tools, and [AuxilIA](https://www.auxilia-connect.fr/blog/agent-ia-auto-ecole). Co-ownership managers (syndics) have [Joe AI](https://monimmeuble.com/actualite/gestion-des-appels-en-copropriete-joe-ai-traitera-80-des-demandes-dici-2027) at €150–600 with software integrations, and restaurants have [Zenchef's own voice add-on](https://www.zenchef.com/call-ai) at about €99.

## 37 sectors ranked: movers lead narrowly

Each sector was re-scored from 1 to 10 on one scale; the researchers' own scores were not averaged. The weights are competition 20%, problem and customer value 20%, integration 15%, regulation 15%, ease of finding customers 15%, profit 10% and fit with your code 5%. For competition, higher means less: **2** means a crowd of vendors, a funded specialist or software that already answers calls; **3–4** means sector-specific voice products or a software pilot; **5** means generic sector pages plus a substitute, or a sector not searched; **6**, the ceiling, means a targeted search found only generic pages. Unknown sectors do not get extra credit for being unknown.

In the table, C is competition, V value, I integration, R regulation, A acquisition, P profit and K code fit. **Every score is a judgement, and anything within about five points is a tie.**

| # | Sector | C | V | I | R | A | P | K | Score | Confidence | Main reason |
|--|--|--|--|--|--|--|--|--|--|--|--|
| 1 | Moving companies | 5 | 7 | 8 | 8 | 6 | 6 | 8 | **67.0** | Low-medium | Jobs worth hundreds to thousands; simple intake |
| 2 | Wedding and reception venues | 6 | 5 | 8 | 9 | 5 | 6 | 8 | **65.0** | Low | Little rivalry; few calls |
| 3 | Funeral services | 5 | 7 | 8 | 6 | 5 | 8 | 7 | **64.0** | Medium | High value; already covered, sensitive |
| 4 | Pet grooming | 6 | 5 | 7 | 9 | 7 | 3 | 8 | **63.5** | Medium-low | Cannot answer while working; thin budgets |
| 5 | Pool builders and maintenance | 5 | 5 | 8 | 9 | 5 | 6 | 8 | **63.0** | Low | Seasonal quotes; mostly assumption |
| 6 | Roofers | 5 | 6 | 8 | 7 | 5 | 6 | 8 | **62.0** | Low | Large jobs; artisan vendors nearby |
| 7 | Body shops | 5 | 6 | 7 | 8 | 5 | 6 | 7 | **61.5** | Low-medium | Insurer-driven work |
| 8 | Heating and heat pumps | 3 | 8 | 7 | 6 | 6 | 7 | 8 | **61.5** | Medium | Strong value; crowded |
| 9 | Appliance repair | 5 | 5 | 8 | 8 | 5 | 4 | 8 | **59.5** | Low | Small tickets |
| 10 | Cleaning and home services | 5 | 5 | 8 | 7 | 6 | 4 | 8 | **59.5** | Low | Price-sensitive |
| 11 | Tourism activities and leisure rental | 5 | 5 | 7 | 9 | 5 | 4 | 8 | **59.5** | Low | Short season |
| 12 | Independent garages | 2 | 7 | 7 | 8 | 6 | 6 | 7 | **59.0** | Medium | Diago and generic rivals |
| 13 | Wine estates | 5 | 4 | 8 | 9 | 5 | 4 | 8 | **59.0** | Very low | Few, small bookings |
| 14 | Electricians | 3 | 6 | 8 | 7 | 6 | 5 | 8 | **58.5** | Medium | Artisan crowd |
| 15 | Driving schools | 3 | 6 | 6 | 7 | 7 | 6 | 8 | **58.0** | Medium | Specialists; exam-place shortage |
| 16 | Pest control | 5 | 5 | 8 | 6 | 5 | 5 | 8 | **57.5** | Very low | Barely researched |
| 17 | Plumbers | 2 | 8 | 8 | 6 | 5 | 5 | 8 | **57.5** | Medium-high | Most crowded trade |
| 18 | Glaziers | 5 | 5 | 8 | 7 | 4 | 5 | 7 | **57.0** | Very low | Barely researched |
| 19 | Real estate agencies | 3 | 7 | 6 | 7 | 5 | 6 | 8 | **57.0** | Medium | Many rivals; listing sync wanted |
| 20 | B&Bs and gîtes | 5 | 4 | 7 | 9 | 5 | 3 | 7 | **56.0** | Low | Too small to pay |
| 21 | Beauty institutes | 4 | 5 | 5 | 8 | 7 | 4 | 7 | **55.5** | Medium-low | Online booking, closed software |
| 22 | Campings | 4 | 7 | 4 | 8 | 5 | 5 | 6 | **55.5** | Low-medium | [Software vendor piloting a callbot](https://www.septeo.com/en/articles/chatbot-callbot-ia-usecase-camping) |
| 23 | Vets | 4 | 7 | 4 | 6 | 4 | 7 | 7 | **53.5** | Medium | Triage liability, software |
| 24 | Fitness studios | 5 | 3 | 6 | 9 | 5 | 4 | 6 | **53.0** | Low | Booking is in apps |
| 25 | Locksmiths | 4 | 7 | 8 | 3 | 4 | 5 | 7 | **53.0** | Medium | [Top complaint category](https://www.economie.gouv.fr/dgccrf/depannage-domicile-des-pratiques-abusives-onereuses-pour-les-consommateurs) |
| 26 | Equipment rental | 5 | 5 | 4 | 8 | 4 | 5 | 6 | **52.0** | Low | Needs stock data |
| 27 | Independent hotels | 3 | 6 | 4 | 8 | 4 | 6 | 6 | **51.0** | Medium | Hotel software has voice partners |
| 28 | Car rental | 5 | 5 | 4 | 8 | 4 | 4 | 5 | **50.5** | Low | Needs fleet data |
| 29 | Hair salons | 3 | 4 | 4 | 9 | 7 | 3 | 7 | **50.5** | Medium | Thin margins |
| 30 | Accountants and insurance brokers | 3 | 5 | 7 | 5 | 4 | 6 | 8 | **50.0** | Medium | Targeted already; advice risk |
| 31 | Hearing-aid and optical shops | 5 | 5 | 6 | 4 | 3 | 6 | 6 | **48.5** | Low | Health data, chains |
| 32 | Property managers and syndics | 2 | 8 | 4 | 5 | 3 | 7 | 6 | **48.0** | Medium | Joe AI, integrations |
| 33 | Barbershops | 3 | 3 | 4 | 9 | 7 | 2 | 7 | **47.5** | Low | Cheap, quick bookings |
| 34 | Towing | 4 | 5 | 6 | 6 | 3 | 4 | 6 | **47.5** | Very low | Insurers control calls |
| 35 | Restaurants | 2 | 5 | 3 | 9 | 5 | 4 | 5 | **46.0** | Medium | Built into booking software |
| 36 | Solar and energy renovation | 4 | 5 | 7 | 3 | 3 | 5 | 7 | **46.0** | Low | Fraud-tainted sector |
| 37 | Lawyers and notaries | 3 | 5 | 6 | 3 | 3 | 6 | 6 | **43.0** | Low | Secrecy and liability |

**The ranking depends on what you value.** Movers stay first with equal weights, with more weight on competition, or with more weight on value. Weighting value more lifts funeral to second and heating to third. If you already know a heating contractor who will pay, that real customer outweighs a two-point scoring gap.

**Funeral services deserves its doubts.** The market is attractive on paper: **648,000 deaths in 2025** ([INSEE](https://www.insee.fr/fr/statistiques/9071848)), about [10,300 authorised funeral sites](https://www.maire-info.com/imprimer2.php?param=30416), and an average funeral cost of about €4,700 in a [secondary source](https://www.decodeur-ia.com/articles/ia-pompes-funebres-hommage-devis-griefbot-donnees-defunts-2026). But operators advertise 24-hour lines, specialist human call centres already filter night calls, and at least two AI vendors address the sector. Two large groups handle [close to a third of funerals](https://questions.assemblee-nationale.fr/dyn/17/questions/QANR5L17QE12626). The caller is often newly bereaved, and a misheard address or a failed wake-up call at 3 a.m. harms a family and the operator's reputation. No voice product from a funeral software vendor was found, but Simplifia, which [reports over 1,000 funeral clients](https://hackceleration.com/fr/labs/meilleur/logiciel-pompes-funebres), could add one.

## What callers want in the five strongest sectors

**(S) marks a sourced fact; (A) marks my assumption.** No willingness-to-pay data was found for any of these sectors.

| Question | Movers | Venues | Funeral | Grooming | Pool builders |
|---|---|---|---|---|---|
| Why they call | Quote, date, access (A) | Date, price, visit (A) | A death, quote, ceremony details (A) | Book, move, price (A) | Quote, opening, breakdown (A) |
| If missed | Caller tries the next firm (vendor claim) | Couple contacts another venue (A) | Family calls another operator (A) | Client rebooks or leaves (A) | Quote goes elsewhere (A) |
| Value per customer | €500–1,200 local, €2,500–5,000 long distance (S, [Selectra](https://selectra.info/demenagement/barometre)) | Several thousand euros (A) | About €4,700 revenue (secondary) | About €50 a visit (A) | Large for builds, small for upkeep (A) |
| Number and size | About [1,200–1,600 firms](https://selectra.info/demenagement/barometre) (S) | Unknown | About 10,300 sites (S) | [6,000–7,000, mostly independent](https://bpifrance-creation.fr/entrepreneur/actualites/toilettage-animalier-marche-qui-se-fait-beau) (S) | Unknown |
| Who answers | Owner or office; crews are out (A) | Owner, busy at events (A) | Director or staff on rota (A) | Groomer, mid-job (A) | Owner on site (A) |
| Current spend | Lead platforms, ads (A) | Wedding directories (A) | Human night answering (S for Paris) | Booking software (S) | Unknown |
| Main channel | Phone and web forms (A) | Web forms, email, phone (A) | Phone (A) | Phone, online booking, messages (A) | Phone (A) |
| Booking or lead capture | Lead plus estimate visit | Lead plus visit | Details plus live handover | Booking | Lead plus site visit |
| How to reach owners | Call, visit, Google Maps | Wedding fairs, venue directories | Official operator list, trade press | Walk in | Call before spring |

## €149 is the floor once your time counts

**Phone and AI costs are small until a customer talks a lot.** I model **€0.09 per call minute** on a managed voice platform. That adds the [Retell](https://www.retellai.com/pricing) platform fee (taken to include speech-to-text) and voice ($0.07), [Twilio](https://www.twilio.com/en-us/voice/pricing/fr) telephony ($0.014), and about €0.008 of language-model use estimated from the token counts in your own call log, plus a 10% margin. I assume $1 = €0.88. Running the voice stack yourself would cost about €0.05. Add a number at about €1.19 a month, one [SMS at €0.07](https://www.twilio.com/en-us/sms/pricing/fr) per call, and [Stripe card and billing fees](https://stripe.com/fr/pricing) of 2.2% of the VAT-inclusive price plus €0.25. Shared fixed costs (hosting, tools, an insurance allowance) are **assumed at €150 a month**; insurance was not priced.

**Your time is charged at an assumed €40 an hour**, with onboarding spread over 12 months. All call volumes and hours below are assumptions to replace with pilot data.

| Sector | Calls per month (low / medium / high) | Minutes per call | Onboarding hours | Support and upkeep hours a month | Time cost per month |
|---|---|---|---|---|---|
| Movers | 40 / 120 / 300 | 3 | 4 | 1 | €53 |
| Venues | 20 / 60 / 150 | 3 | 5 | 1 | €57 |
| Funeral | 40 / 120 / 300 | 2.5 | 8 | 2 | €107 |
| Grooming | 40 / 120 / 250 | 2 | 3 | 1 | €50 |
| Pool builders | 40 / 120 / 300 | 2.5 | 4 | 1 | €53 |

Each price cell shows **monthly profit per customer in euros before your time / after your time**. A negative number is a loss. Hosting and other fixed costs come out afterwards.

| Sector and volume | Direct cost | €79 | €99 | €149 | €199 | €299 |
|---|---|---|---|---|---|---|
| Movers low | 15 | 62 / 9 | 81 / 28 | 130 / 77 | 179 / 125 | 276 / 223 |
| Movers medium | 42 | 35 / −19 | 54 / 1 | 103 / 49 | 152 / 98 | 249 / 196 |
| Movers high | 103 | −27 / −80 | −7 / −60 | 42 / −12 | 90 / 37 | 188 / 134 |
| Venues low | 8 | 69 / 12 | 88 / 31 | 137 / 80 | 186 / 129 | 283 / 226 |
| Venues medium | 22 | 55 / −2 | 75 / 18 | 123 / 67 | 172 / 115 | 269 / 213 |
| Venues high | 52 | 24 / −32 | 44 / −13 | 93 / 36 | 141 / 85 | 239 / 182 |
| Funeral low | 13 | 64 / −43 | 83 / −24 | 132 / 25 | 181 / 74 | 278 / 171 |
| Funeral medium | 37 | 40 / −67 | 60 / −47 | 108 / 2 | 157 / 50 | 254 / 148 |
| Funeral high | 90 | −13 / −120 | 6 / −100 | 55 / −52 | 104 / −3 | 201 / 94 |
| Grooming low | 11 | 65 / 15 | 85 / 35 | 134 / 84 | 182 / 132 | 280 / 230 |
| Grooming medium | 31 | 45 / −5 | 65 / 15 | 114 / 64 | 162 / 112 | 260 / 210 |
| Grooming high | 64 | 13 / −37 | 32 / −18 | 81 / 31 | 130 / 80 | 227 / 177 |
| Pool low | 13 | 64 / 10 | 83 / 30 | 132 / 78 | 181 / 127 | 278 / 225 |
| Pool medium | 37 | 40 / −13 | 60 / 6 | 108 / 55 | 157 / 104 | 254 / 201 |
| Pool high | 90 | −13 / −66 | 6 / −47 | 55 / 2 | 104 / 50 | 201 / 148 |

The next table gives break-even at medium volume. The first figure is the customers needed to cover fixed costs **plus €2,000 a month of cash for you**, before social charges and tax. The second is the customers needed to cover fixed costs when your hours are paid at €40.

| Sector (medium volume) | €79 | €99 | €149 | €199 | €299 |
|---|---|---|---|---|---|
| Movers | 63 / never | 40 / 185 | 21 / 4 | 15 / 2 | 9 / 1 |
| Venues | 40 / never | 29 / 9 | 18 / 3 | 13 / 2 | 8 / 1 |
| Funeral | 54 / never | 37 / never | 20 / 97 | 14 / 3 | 9 / 2 |
| Grooming | 48 / never | 34 / 11 | 19 / 3 | 14 / 2 | 9 / 1 |
| Pool builders | 54 / never | 37 / 25 | 20 / 3 | 14 / 2 | 9 / 1 |

**You need minute limits.** Without them a busy customer on a €79 or €99 plan earns you almost nothing or loses you money. Sell **€149 with 300 minutes and €199 with 600 minutes, then €0.30 a minute**, with a warning before the limit instead of cutting calls off. This is less generous than the cheap generic plans, so the sector-specific setup must justify it. Funeral needs at least €199 because of its support load. Grooming earns a worthwhile margin only from €149, which groomers paying €25–80 for software are unlikely to accept (A). The tables also leave out sales time: ten hours to win a customer is €400, about four months of a medium mover's profit before support time at €149.

## Movers first, venues second, funeral only behind a human

Your request broke off at "Realistic…", so I assumed the items wanted after core and excluded features were pricing, first five customers, risks, code changes and a 30-day plan.

| | 1. Movers | 2. Wedding venues | 3. Funeral services |
|---|---|---|---|
| Ideal customer | Independent, 1–3 trucks, no full-time secretary, Île-de-France | Independent château, domaine or hall with the owner running enquiries and visits | Family firm, 1–3 sites, own staff on night rota, no outside call centre |
| Problem | Quote calls arrive while the owner is on a job | Date enquiries go unanswered during events | Overflow and night calls wake or overload a small team |
| Positioning | "Every missed call becomes a ready-to-price request" | "Every couple gets an answer and a visit slot, in French or English" | "Your team answers first; we catch what they cannot" |
| Core MVP | Forward on no-answer; say it is an AI; collect addresses, floors, lift, rooms, date; book estimate visit; text and email summary; urgent transfer; simple inbox | Same base; collect date, guests, budget; answer from the venue's own documents; book a visit | Same base; ring the team first; minimal details; live transfer to the person on call with retries and confirmation |
| Leave out | Price quotes, photo volume estimates, CRM links, outbound sales calls | Confirming a date, contracts, deposits, CRM sync | Any price promise, cause of death or medical details, condolence improvisation, advice, software integration |
| Price | €149 (300 min), €199 (600 min) | €149 (300 min) | €199–249 plus €300 setup |
| First five | Call audit, visit those who missed you, paid pilot, ask each for one referral | Visit venues near Paris, wedding fairs, pilot with a visit-request report | Daytime visits to independents from the official operator list; one trusted reference before any other |
| Main risks | Small market; summer peak and quiet winter (A); web leads may matter more than phone; AInora and CRM chatbots | Too few calls to prove value in a week; a venue CRM adds AI | Harm to bereaved callers; slow trust; existing cover; software vendor adds voice |
| Extra code work | Move-details form and visit calendar | Date and visit logic; French and English search | Escalation chain, human-first routing, approved wording and heavy testing |

US funeral products list at about [$199 a month plus setup](https://www.capterra.com/p/10050270/FuneralWiseAI/), which suggests but does not prove what French operators would pay. French funeral quotes must follow a [regulated written form](https://www.economie.gouv.fr/dgccrf/les-fiches-pratiques/les-prestations-funeraires-vous-avez-droit-un-devis-ecrit-detaille-et), so the assistant should never give a price as binding. **Do not "mystery call" funeral or emergency night lines**: you would wake someone on duty for a real family. Ask owners in daylight. For driving schools, which just miss this list, note that some [refuse new pupils for lack of exam places](https://questions.assemblee-nationale.fr/q17/17-12428QE.htm), which weakens the "more enrolments" pitch.

**All three need the same changes to your code.** The audit of the repository found that about half is a reusable receptionist engine: guardrails, answering from documents, extract-then-check booking, summaries and the document editor. Remove the dental triage and treatment lists and keep the pattern of fixed rules deciding urgency. Add a phone channel through a managed voice platform, SMS and email alerts, a stored staff inbox, logins, a separate setup per customer and saved sessions. Replace the English-only search model, and mask personal details before they go to the model provider. **Speed is the hidden problem:** in your call log, the median model times for the checked-answer path add up to about **3.7 seconds**, too slow for a phone call, so the answer checker should run after the call or only on risky replies. The strong model's configured price also doubles on 1 January 2027. I estimate two to three weeks of focused work for a first version (A).

The legal load for movers and venues is light. Callers must be [told they are talking to an AI](https://commission.europa.eu/news-and-media/news/safer-and-more-transparent-ai-2026-08-02_en), personal data rules apply to recordings and summaries, and marketing calls to consumers need [prior consent](https://www.economie.gouv.fr/dgccrf/les-fiches-pratiques/demarchage-telephonique-professionnels-mettez-vous-en-conformite-avec-la-reglementation), so keep the product inbound. Ask the phone provider whether transferring a live call to the owner's mobile is allowed on your number type, because Twilio restricts automated outbound calling.

### A 30-day plan with stop rules

Run this for **one sector at a time**. It starts in December, when holidays and the movers' quiet season make call volumes low, so treat paid commitments as the main signal.

| Days | Action | Movers: continue if | Venues: continue if | Funeral: continue if |
|---|---|---|---|---|
| 1–5 | Audit and owner talks | 10 of 40 miss a call; 5 owners report lost jobs | 5 of 15 owners say enquiries slip | 15 owner talks; 5 name a night or overflow gap |
| 6–10 | Paid offer; manual overflow week | 3 paid commitments | 3 paid commitments | 2 paid commitments |
| 11–20 | Build the smallest phone version | Test calls reply in under 2 seconds; no invented price | Same, and no date confirmed by the assistant | Same, and 100% of test handovers reach a person |
| 21–30 | Live pilot on missed calls only | 70% of calls give usable details; each firm confirms one job it would likely have lost; 2 keep paying | 70% usable; 2 visits booked per venue; 2 keep paying | No complaint, no failed handover; 2 keep paying |

**If a sector fails at day 10, stop and move to the next without building.** Venues come after movers, then pool builders before the spring season, which share the same quote-and-visit product. Move to funeral only if you find an operator willing to co-design it.

## Conclusion

The useful change of view is that **your market is a job, not an industry**. Movers, venues, pool builders and roofers all need the same thing: answer when the owner cannot, collect what is needed to price the work, and book a visit. Build that once, with the sector's questions held in configuration, and the choice of sector becomes cheap to reverse. A choice that depends on integrations, health rules or round-the-clock safety does not.

The evidence is thinnest exactly where it matters most: how many calls are missed and what owners will pay. A week of phone calls and visits will teach you more than further desk research, and three paid commitments are worth more than any score in this report. No code was changed and no vendor was signed up to produce it.
