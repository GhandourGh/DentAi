# Integration APIs for an AI Receptionist (UK & Europe): Booking, PMS, Calendars, CRMs, Help Desks

Research date: 2026-12-07. Research budget was limited (~28 search/fetch calls) for a very broad scope, so evidence levels are labelled for every row:

- **VERIFIED**: official developer doc page read during this session.
- **SECONDARY**: from search snippets or third-party API catalogues (apis.io, supergood.ai, apitracker, rollout, nirmitee, forum posts). Treat as a lead only.
- **PRIOR (not re-read)**: from the researcher's background knowledge of the official docs. The URL is given, but the page was not fetched this session, so recheck it before relying on it.
- **UNKNOWN**: nothing reliable found.

Matrix key: Avail = read free slots; Create / Resched / Cancel = booking writes; Cust = customer/patient lookup and create; WH = webhooks; Sbx = sandbox or test environment.

---

## 1. Starting points: Cal.com and Open Dental

### Takeaway
Cal.com has a usable self-serve API v2 (slots, bookings and webhooks via API keys, 120 req/min). Its EU-hosted region (api.cal.eu) still exists, but from 1 November 2026 it is limited to paid Organizations plans. Open Dental's API is mature (slots, appointments, patients, per-office Customer Keys) and billed per location per month, but its customer base is overwhelmingly US, so it has little UK/EU relevance.

### Cited Findings
**Cal.com**
- Auth: API keys sent as a Bearer token (test keys `cal_`, live keys `cal_live_`). OAuth ("Continue with Cal.com") is required to be listed as an official App Store partner. Platform OAuth client credentials and managed-user tokens are deprecated. — VERIFIED [Cal.com API v2 intro](https://cal.com/docs/api-reference/v2/introduction)
- Rate limit: 120 req/min per API key by default. It can be raised to about 200, and higher limits are available for an extra charge through support. — VERIFIED [Cal.com API v2 intro](https://cal.com/docs/api-reference/v2/introduction)
- Plan gating: the Teams plan covers all endpoints except those prefixed "Platform" and "Orgs". Organizations covers more. New Platform signups are no longer offered, and Platform users are directed to "coss.com Scheduling". — VERIFIED [Cal.com API v2 intro](https://cal.com/docs/api-reference/v2/introduction)
- Slots endpoint: `GET /v2/slots`, Bearer token plus a `cal-api-version` header. — SECONDARY (docs URL seen in search) [Cal.com slots reference](https://cal.com/docs/api-reference/v2/slots/get-available-time-slots-for-an-event-type)
- Bookings create, reschedule and cancel, plus webhooks, exist in API v2. — PRIOR (not re-read) [Cal.com API v2 reference](https://cal.com/docs/api-reference/v2)
- EU region: Cal.eu stores and processes all data within EU borders. From 1 November, past Teams accounts get a free upgrade to Organizations and stay in Europe. Individual accounts must migrate to Cal.com, which is hosted in the US. — VERIFIED [Cal.com Europe page](https://cal.com/europe/)
- A cal.eu account and API key work only on `api.cal.eu`, which serves the same endpoints. — SECONDARY [notes.nicolasdeville.com](https://notes.nicolasdeville.com/apps/cal-eu)
- A third-party review claimed that "Cal.eu shuts down 1 Nov 2026". This is **contradicted** by Cal.com's own page, which describes a restriction to Organizations, not a shutdown. — [meetergo review](https://meetergo.com/en/magazine/cal-com-eu-hosting) vs [Cal.com Europe](https://cal.com/europe/)
- Self-hosting is via "Cal.diy", the MIT community edition, reportedly without team scheduling, routing or workflows. — SECONDARY [search summary of meetergo/Cal.com sources](https://meetergo.com/en/magazine/cal-com-review)

**Open Dental**
- The developer needs a Developer Key (from the Developer Portal or Vendor Relations), and each office needs its own Customer Key. — SECONDARY (official page URL surfaced in search) [Open Dental API Developer Setup](https://www.opendental.com/site/apisetup.html)
- Pricing is per location. Organisations serving many practices should contact support. — SECONDARY [Open Dental API Permissions](https://www.opendental.com/site/apipermissions.html)
- Billed per office per month while the customer key is enabled. Reportedly, reads are free and write tiers cost $15, $30 or $35 per location per month. — SECONDARY, unconfirmed [nirmitee.io](https://nirmitee.io/healthcare-interoperability/open-dental-api-integration/); [apis.io says the fee is not publicly published](https://apis.io/plans/opendental/opendental-plans-pricing/)
- An Appointments Slots endpoint returns open times by provider or operatory. — SECONDARY [nirmitee.io](https://nirmitee.io/healthcare-interoperability/open-dental-api-integration/)
- The official API intro page URLs tried (`/site/apidocs.html`, `/site/apiintroduction.html`) returned 404. Use [API Implementation](https://opendental.com/site/apiimplementation.html) and the [Open Dental API PDF](https://www.opendental.com/resources/OpenDentalAPI.pdf) instead.

### Inferences
- Cal.com is the most practical "generic booking layer" for verticals without an open PMS. To get EU residency, the customer (or DentAi, as the account holder) needs an Organizations plan on cal.eu, or must self-host Cal.diy and accept its reduced features.
- Open Dental is a poor UK/EU anchor. Treat it only as a US reference design.

### Gaps
- Cal.com Organizations plan price on cal.eu, and webhook payload signing details, were not read.
- Open Dental's current API price list and its non-US install base are not confirmed.

---

## 2. UK/EU dental PMS and booking layers

### Takeaway
In the UK, **Dentally (Henry Schein One)** is the only major PMS with a documented, modern partner API that covers availability, appointment create/edit/cancel and patients, plus a sandbox. Access requires approval by the Dentally Partnerships team. **Software of Excellence EXACT** has a cloud-relayed partner API (OAuth client credentials, QA environment, marketplace subscription), but it **states it is not currently accepting new partners**. No credible public UK vendor market-share data was found.

### Cited Findings
**Dentally (HS1, UK cloud PMS)**
- v1 endpoints: `GET /v1/appointments/availability` (with `start_time`, `finish_time`, `practitioner_ids[]`, `duration`) returns free slots. `POST /v1/appointments` creates, `PUT/PATCH` edits (reschedule), and setting `state` to `Cancelled` cancels. Patients support list/search (`query`), get, create and edit. A `User-Agent` header is required. Sandbox: `api.sandbox.dentally.co`. Production: `api.dentally.co`. — VERIFIED [Dentally v1 developer docs](https://developer.dentally.co/)
- Dentally's v1 page says it is **not recommended** to build new integrations on v1, and points to the NexGen APIs. — VERIFIED [developer.dentally.co](https://developer.dentally.co/)
- NexGen: partners apply through an approval process. The Partnerships team provisions per-app credentials and scopes, and sandbox credentials are requested from them. Practices give Practice IDs for bulk subscription. v1/NexGen parity is targeted for the end of 2026, then v1 heads to deprecation. Contract version is `2026-01-01`. — VERIFIED [Dentally NexGen docs](https://docs.api.dentally.com/)
- Webhooks, rate limits and fees were not found on the pages read. A CORS example shows `X-OAuth-Scopes` (OAuth-style scopes). — VERIFIED (absence on pages read) [developer.dentally.co](https://developer.dentally.co/)
- Dentally API access is only for approved integration partners. — SECONDARY [search summary referencing dentally.com/integrations](https://www.dentally.com/integrations)
- Unified.to lists a Dentally integration in beta. — SECONDARY [unified.to/integrations/dentally](https://unified.to/integrations/dentally)

**Software of Excellence EXACT (HS1; on-prem PMS widely used in the UK)**
- The API relays to on-prem customer servers "as if it was a cloud-native API". Auth is OAuth 2.0 client credentials with scopes such as `appointment.list`, using a JWT bearer token. QA and production are separate (QA hosts simulated practices). Practices must subscribe to your app via the marketplace. 503 means the customer server is unreachable. Some endpoints require a minimum EXACT version. **"New partners are not currently being accepted."** Appointment, patient and webhook endpoint details and rate limits are not on the intro page. — VERIFIED [EXACT API docs](https://api.ex.softwareofexcellence.com/docs/)
- EXACT's own online booking module lets the practice choose which slots are shown online. — SECONDARY [SOE online booking page](https://softwareofexcellence.com/en-ie/solutions/patient-experience/online-booking)
- Birdeye has an EXACT integration that pulls patient names, emails and phones. — SECONDARY [Birdeye](https://birdeye.com/uk/integration/exactsoftwareofexcellence/)

**Others (R4/Carestream, Pearl, Aerona, Xdent, Dentr, Practice Plan)**
- No official API documentation was found for Carestream R4, Aerona, Xdent, Dentr or Practice Plan in this session. — UNKNOWN
- "Pearl" search results were for **Pearl (US dental AI, hellopearl.com)**, an authorised HS1 API Exchange vendor for Dentrix/Dentrix Ascend. That is not the UK "Pearl Dental Software" PMS. Do not conflate them. — SECONDARY [Pearl press release](https://hellopearl.com/news/pearl-joins-henry-schein-one-api-exchange-as-an-authorized-integration-vendor)

**EU dental**
- Dampsoft (DE): the DS-Win ↔ jameda online-booking interface syncs free and booked slots. Dampsoft also has its own online appointment module. The competitor samedi connects to Dampsoft. No public developer API was found. — SECONDARY [zm-online](https://www.zm-online.de/news/detail/frischer-wind-fuer-das-online-terminmanagement); [Pabau samedi vs Doctolib](https://pabau.com/de/blog/samedi-vs-doctolib/)
- Doctolib's subscriber contract allows an interface to another practice software only if the vendor is a Doctolib partner. — SECONDARY [Doctolib Abonnentenvertrag PDF](https://res.cloudinary.com/doctolib/image/upload/v1559560487/Abonnentenvertrag_3juni2019_1_zc75aj.pdf)
- CGM (Z1/Germany), Julie and Logos (France) and Exquise (NL): no API information found. — UNKNOWN

**Market share**
- No source gave UK vendor shares for Dentally, EXACT, R4 or Pearl. Market-size estimates conflict (USD 186M vs 135.13M for 2024). — SECONDARY [Grand View Research](https://www.grandviewresearch.com/horizon/outlook/cloud-based-dental-practice-management-software-market/uk); [Data Bridge](https://www.databridgemarketresearch.com/nucleus/u.k.-dental-practice-management-software-market)
- Dentally is "among the most widely cited cloud-native" UK PMS. This is a weak, non-quantitative claim. — SECONDARY [tandemhealth.ai](https://tandemhealth.ai/resources/knowledge/most-used-dental-practice-management-software-uk)

### Inferences
- The UK dental go-to-market should start with Dentally (NexGen partner application) as the first write integration. EXACT is the other big HS1 UK system, but it is closed to new partners, so practices on EXACT/R4 would need a fallback: a callback queue, the practice's own online booking links, or a human confirming the booking.
- In DACH, the booking layer (Doctolib, jameda, samedi) is often the integration point rather than the PMS, and partner status gates it.

### Gaps
- Dentally NexGen webhook, rate-limit and fee specifics. EXACT endpoint list. R4, Aerona, Xdent, Pearl Dental Software (UK) and Dentr API existence. Credible UK market shares (would need a paid report or HS1 disclosures).

---

## 3. Veterinary

### Takeaway
Both major cloud vet PMS (ezyVet/IDEXX and Provet Cloud/Nordhealth) have real REST APIs with OAuth, but production access goes through a partner programme. Vetstoria (online booking) integrates with ezyVet through the "API Partner" mechanism.

### Cited Findings
- Provet Cloud: `POST appointment/` creates appointments. There are `onlinebookingclient/` and `onlinebookingpatient/` endpoints for new clients, a `send_appointment_confirmation` endpoint, and sync via `modified__gte`. Cancelled appointments stay with `active=0`. Auth is OAuth 2.0 (linked page). No free-slot endpoint is described on the booking how-to page. — VERIFIED [Provet appointments how-to](https://developers.provetcloud.com/restapi/howto_appointments.html)
- Provet webhooks exist (nav link and a third-party catalogue). Test and production access are reportedly enabled via a Partner Development Manager, and applications are approved per integration. — SECONDARY [supergood.ai](https://supergood.ai/docs/provet-cloud-api); [Cyclr](https://cyclr.com/integrate/provet-cloud); [Provet permissions list](https://developers.provetcloud.com/restapi/permissions.html)
- ezyVet: the practice enables it under Admin > Integration > API Partner, which produces a client ID and secret with selectable scopes. There is an API Partner Application Form. — SECONDARY [ezyVet Vetstoria docs](https://docs.ezyvet.com/see-all-integrations/appointments-and-telemedicine/vetstoria/configure-the-vetstoria-integration); [ezyVet become a partner](https://ezyvet.com/become-a-partner)
- Vetstoria reads ezyVet live availability and writes bookings back. Capterra lists it from $249/month. — SECONDARY [Vetstoria](https://www.vetstoria.com/integrations/ezyvet/); [Capterra](https://www.capterra.com/compare/99977-162603/ezyVet-Cloud-Vet-Software-vs-Online-Booking)
- RxWorks, Teleos and Merlin: no API information found. — UNKNOWN

### Inferences
- For vets, plan on ezyVet and Provet partner applications. Provet (Nordic/UK) is the most developer-documented option.

### Gaps
- Provet and ezyVet rate limits, sandbox details and partner fees. Vetstoria's own API. UK vet PMS share (RxWorks, Teleos, Merlin, VetIT).

---

## 4. Home services

### Takeaway
ServiceM8 has the clearest self-serve developer platform (OAuth public apps and webhooks). simPRO and Commusoft (UK) have APIs gated by partnership. Jobber has a public GraphQL API with an app marketplace, but its docs could not be fetched (403). Nothing was verified for Tradify, Fergus or Housecall Pro.

### Cited Findings
- ServiceM8: OAuth 2.0 (authorization_code and refresh_token grants, 3600 s tokens). Webhooks are only for public OAuth apps, which must complete a challenge. Failed deliveries are retried for up to 72 h. Narrower scopes can unlock a higher rate limit. — SECONDARY (official doc URLs surfaced in search) [ServiceM8 auth](https://developer.servicem8.com/docs/authentication); [ServiceM8 webhooks overview](https://developer.servicem8.com/docs/webhooks-overview)
- ServiceM8 rate limits are reportedly 180/min and 20,000/day per app/account pair. — SECONDARY [ServiceM8 community](https://community.servicem8.com/t/the-new-api-throttling/770); [rollout.com](https://rollout.com/integration-guides/service-m8/api-essentials)
- simPRO: REST API with OAuth 2.0. Partner apps need engagement with simPRO's API team. Hard 10 req/s limit, and webhooks are narrow. — SECONDARY [supergood.ai simPRO](https://supergood.ai/api-report-card/simpro)
- Commusoft (UK): REST API (jobs, customers, quotes). Access is reportedly gated by tier or partnership. — SECONDARY [apis.io Commusoft](https://apis.io/providers/commusoft/); [supergood.ai](https://supergood.ai/docs/commusoft-api)
- Jobber: GraphQL API with OAuth, an App Marketplace, and query-cost rate limiting. — PRIOR (not re-read; docs returned 403) [Jobber developer docs](https://developer.getjobber.com/docs/)
- Housecall Pro lists an "Open API" among its integrations. The plan tier was not found. — SECONDARY [Capterra compare](https://capterra.com/compare/140363-149651/HouseCall-Pro-vs-Commusoft)
- Tradify and Fergus: no API details found. — UNKNOWN

### Inferences
- Trades scheduling is mostly "jobs/visits assigned to technicians", not slot booking. An AI receptionist will more often create a lead or request and a callback than book a fixed slot.

### Gaps
- Jobber rate-limit numbers. Tradify, Fergus and Housecall Pro API access. UK trades software share.

---

## 5. Salons and spas

### Takeaway
UK salon leaders are partner-gated. Phorest requires emailing for API access and uses basic auth. Fresha has no public booking-write API, only a read-oriented MCP and BI connector. Booksy has a partner API (RSA key pair to JWT). SimplyBook.me has an open API with tight limits.

### Cited Findings
- Phorest: email api-requests@phorest.com with your account number. Basic auth (`global/{email}` plus an API password). EU and US gateways. Appointments and bookings APIs, including availability checks. — SECONDARY [Phorest API use cases (support)](https://support.phorest.com/hc/en-us/articles/360018509380-Phorest-API-Common-Use-Cases); [apis.io Phorest](https://apis.io/providers/phorest/); official reference [developer.phorest.com](https://developer.phorest.com/reference/getappointments)
- Fresha: no public merchant write API was found, only a BI data connector. A public MCP server powers its Claude and ChatGPT marketplace integrations. — SECONDARY [apitracker Fresha guide](https://apitracker.io/guides/fresha-integration-options); [CX Network](https://www.cxnetwork.com/cx-experience/articles/fresha-goes-conversational-with-native-claude-and-chatgpt-integration-for-beauty-bookings); [Fresha partner network blog](https://www.fresha.com/blog/fresha-partner-network-ai-search-booking-integrations)
- Booksy: partner-facing public API documented at docs.booksy.com, with RSA key pairs exchanged for short-lived JWTs. — SECONDARY [apis.io Booksy](https://apis.io/providers/booksy/)
- SimplyBook.me: reportedly 5,000 requests/day, 5/s and 2 parallel on shared servers, and 25k/day on enterprise. — SECONDARY (forum) [SimplyBook tech-support](https://tech-support.simplybook.me/t/1263-how-can-i-get-all-available-time-slots-for-months-with-5000-api-calls-per-day-limit/1263)
- Square Appointments: Bookings API is GA (availability search, create, update and cancel bookings, customers, webhooks, sandbox, OAuth). — PRIOR (not re-read) [Square Bookings API GA blog](https://developer.squareup.com/blog/build-with-bookings-api-now-generally-available/)
- Timely, Treatwell and Shedul (Fresha's former name): nothing found. — UNKNOWN

### Gaps
- Phorest partner fees and rate limits. Timely and Treatwell API status. UK salon share.

---

## 6. Professional services and calendars

### Takeaway
Clio has a documented API with a separate EU host and low rate limits (50/min at peak). Microsoft Bookings is reachable via Graph with application permissions. Google Calendar and Calendly are self-serve. LEAP (UK law) has no public developer information.

### Cited Findings
- Clio: default 50 req/min at peak, higher off-peak. 429 responses include Retry-After. No custom increases. A separate Platform doc says 3 req/s. — VERIFIED-ish (official URL in search) [Clio rate limits](https://docs.developers.clio.com/api-docs/clio-manage/rate-limits/); [Clio Platform rate limits](https://docs.developers.clio.com/api-docs/clio-platform/rate-limits/)
- Clio EU host `eu.app.clio.com`. — SECONDARY [jentic Clio EU](https://jentic.com/apis/eu.app.clio.com/clio-api-europe.md)
- LEAP: no developer API information found. — UNKNOWN
- Microsoft Bookings via Graph: `POST /solutions/bookingBusinesses/{id}/getStaffAvailability` (application permissions only). Application permissions for Bookings customers and appointments are on v1.0. Business-rule validation differs under app permissions. Developers report "unknownError" problems. — SECONDARY (official URLs) [Graph getStaffAvailability](https://learn.microsoft.com/en-us/graph/api/bookingbusiness-getstaffavailability); [MS dev blog](https://devblogs.microsoft.com/microsoft365dev/application-permissions-for-bookings-apis-in-microsoft-graph-now-available-on-v1/); [Tech Community thread](https://techcommunity.microsoft.com/discussions/officegraph/the-endpoint-getstaffavailability-returning-unknown-error/3602887)
- Google Calendar API: free/busy query, event CRUD, push notifications (watch channels), and per-project and per-user quotas. A sensitive scope requires OAuth app verification. — PRIOR (not re-read) [Google Calendar quotas](https://developers.google.com/workspace/calendar/api/guides/quotas)
- Calendly API v2: available times, scheduling links, webhooks on paid plans. — PRIOR (not re-read) [Calendly developer](https://developer.calendly.com/)

---

## 7. Unified / aggregator APIs

### Takeaway
UK-relevant calendar aggregation is well served: **Cronofy** has UK and DE data centres, and Nylas has an EU region. Dental PMS aggregators (Kolla, NexHealth, Sikka) are US-focused, with no confirmed UK PMS coverage. Unified.to lists Dentally and Provet in beta.

### Cited Findings
- Cronofy data centres: AU, CA, **DE (api-de.cronofy.com)**, SG, **UK (api-uk.cronofy.com)** and US. — VERIFIED [Cronofy data centers](https://docs.cronofy.com/developers/temporal-grid/data-centers/index.md)
- Kolla names Eaglesoft, Open Dental and Dentrix. No Dentally or SOE coverage was found. — SECONDARY [Kolla PMS API](https://www.getkolla.com/solutions/pms-api); [Newo help](https://help.newo.ai/en/articles/12898029-kolla)
- Unified.to: Dentally (beta) and Provet Cloud (beta, OAuth/API key). — SECONDARY [unified.to Dentally](https://unified.to/integrations/dentally); [unified.to Provet](https://unified.to/integrations/provetcloud)
- Nylas offers EU data residency (it publishes guidance on evaluating EU residency). — SECONDARY [Nylas blog](https://www.nylas.com/?p=49882)
- NexHealth Synchronizer is US-only, as the brief states. Merge covers CRM, ticketing and HRIS, not PMS. — PRIOR (not re-read) [Merge docs](https://docs.merge.dev/)

---

## 8. CRMs and help desks (callback queues, shared inbox)

### Takeaway
All four have mature, self-serve APIs. HubSpot and Zendesk offer EU data residency. These are low-risk integrations for callback tickets and tasks. None of the details below were re-read this session.

### Cited Findings (all PRIOR, not re-read)
- HubSpot: CRM v3 objects (contacts, tasks, tickets, calls), webhooks via public apps, OAuth or private-app tokens, an EU data centre, and burst limits by tier. — [HubSpot API usage guidelines](https://developers.hubspot.com/docs/api/usage-details)
- Zendesk: Tickets and Users APIs, webhooks and triggers, plan-dependent rate limits, an EU data-locality add-on. — [Zendesk rate limits](https://developer.zendesk.com/api-reference/introduction/rate-limits/)
- Front: Core API (conversations, contacts, comments), OAuth or API token, plan-based rate limits, webhooks. — [Front dev docs](https://dev.frontapp.com/)
- Help Scout: Mailbox API 2.0 (conversations, customers), OAuth2, webhooks. — [Help Scout developers](https://developer.helpscout.com/mailbox-api/)

---

## Integration matrix (summary)

| System | Region | Avail | Create | Resched | Cancel | Cust lookup/create | WH | Sbx | Auth | Rate limit | Prod access | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Cal.com v2 | Global; EU at api.cal.eu (Orgs plan from 1 Nov 2026) | Y (/v2/slots) | Y | Y | Y | Attendees only | Y | Test keys | API key Bearer; OAuth for App Store | 120/min (to ~200; more for a fee) | Self-serve; plan-gated endpoints | VERIFIED (auth, limits, EU); rest PRIOR |
| Open Dental | US-centric | Y (Slots) | Y | Y | Y (break) | Y | Subscriptions (PRIOR) | Test DB (PRIOR) | Developer Key + Customer Key | Unknown | Per-location monthly fee (maybe $15–35, unconfirmed) | SECONDARY |
| Dentally (HS1) | UK, AU, CA | Y | Y | Y (PATCH) | Y (state) | Y/Y | Unknown | Y (sandbox) | OAuth scopes / partner creds | Unknown | Partner approval; v1 discouraged, use NexGen | VERIFIED |
| SOE EXACT (HS1) | UK/IE/AU/NZ, on-prem | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown | QA env | OAuth2 client credentials | Unknown | Contract + marketplace; **no new partners** | VERIFIED |
| R4, Aerona, Xdent, Pearl (UK), Dentr | UK | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | UNKNOWN |
| Dampsoft / CGM / Julie / Logos / Exquise | DE/FR/NL | ? | ? | ? | ? | ? | ? | ? | ? | ? | Booking-platform partnerships (jameda, samedi) | UNKNOWN / SECONDARY |
| Provet Cloud | Nordics/UK/EU | Not documented | Y | Unclear | Via active=0 | Y (online-booking client/patient) | Y | Test env via PDM | OAuth2 | Unknown | Partner approval | VERIFIED (booking) / SECONDARY |
| ezyVet (IDEXX) | NZ/UK/US | Y (via Vetstoria) | Y | ? | ? | Y | ? | ? | OAuth client credentials per practice | ? | API Partner application | SECONDARY |
| ServiceM8 | AU/UK | Jobs (no slots) | Y | Y | Y | Y | Y (OAuth apps) | Dev account (PRIOR) | API key / OAuth2 | ~180/min, 20k/day | Public app review (PRIOR) | SECONDARY |
| Jobber | NA/UK | Requests/visits | Y | Y | Y | Y | Y | Dev test accounts | OAuth, GraphQL | Query-cost | Marketplace (PRIOR) | PRIOR |
| simPRO | AU/UK | Schedules | Y | Y | Y | Y | Narrow | ? | OAuth2 | 10 req/s | Partner engagement | SECONDARY |
| Commusoft | UK | ? | Y | ? | ? | Y | ? | ? | ? | ? | Gated / partnership | SECONDARY |
| Tradify / Fergus / Housecall Pro | ANZ/UK/US | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | UNKNOWN |
| Phorest | IE/UK | Y | Y | Y | Y | Y | ? | ? | Basic auth | ? | Email request; partner-only | SECONDARY |
| Fresha | UK/global | Marketplace MCP read | No public write API | No | No | No | No | No | n/a | n/a | Partner only | SECONDARY |
| Booksy | PL/UK/US | ? | ? | ? | ? | ? | ? | ? | RSA key pair to JWT | ? | Partner API | SECONDARY |
| SimplyBook.me | EU | Y | Y | Y | Y | Y | Callbacks (PRIOR) | n/a | Token login | 5k/day, 5/s | Self-serve | SECONDARY |
| Square Appointments | UK/IE/FR/ES/US | Y | Y | Y | Y | Y | Y | Y | OAuth | Unpublished | Self-serve; seller plan needed | PRIOR |
| Timely / Treatwell | ANZ-UK / EU | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | UNKNOWN |
| Clio | US/CA/EU (eu.app.clio.com) | Calendar entries | Y | Y | Y | Contacts Y | Y (PRIOR) | Dev account (PRIOR) | OAuth2 | 50/min peak; no increases | Self-serve; App Directory optional | VERIFIED (limits) |
| LEAP | UK/AU | ? | ? | ? | ? | ? | ? | ? | ? | ? | ? | UNKNOWN |
| MS Bookings (Graph) | Global (tenant region) | getStaffAvailability | Y | Y | Y | Customers Y | Graph change notifications (PRIOR) | Dev tenant | Entra app permissions | Graph throttling | Tenant admin consent | SECONDARY |
| Google Calendar | Global | freeBusy | Y | Y | Y | n/a | Push channels | n/a | OAuth | Quotas | OAuth verification for sensitive scopes | PRIOR |
| Calendly | Global | Y | Scheduling links | ? | Y | Invitees | Y (paid) | n/a | OAuth/PAT | ? | Paid plan for webhooks (PRIOR) | PRIOR |
| Cronofy | UK + DE DCs | Y (Availability API) | Y (events) | Y | Y | n/a | Y | Y | OAuth | ? | Paid plans | VERIFIED (DCs) |
| Kolla / NexHealth / Sikka | US | n/a for UK PMS | | | | | | | | | | SECONDARY |
| HubSpot / Zendesk / Front / Help Scout | EU options for HubSpot and Zendesk | n/a | Tickets/tasks Y | | | Y | Y | Dev accounts | OAuth/tokens | Tiered | Self-serve | PRIOR |

### Overall Inferences
- Only a handful of UK/EU vertical systems give **verified, partner-approved write access to availability and bookings**: Dentally, Provet, likely Phorest, ezyVet, ServiceM8 and Jobber. Most others are closed or unknown, so the product needs a strong non-integrated fallback: a callback ticket in HubSpot, Zendesk or Front, an SMS booking link, or a booking request a human confirms.
- Partnerships are the critical path. Dentally NexGen, ezyVet, Provet and Phorest all require applications, and EXACT is closed to new partners.

### Gaps (cross-cutting)
- Many rows rely on secondary sources because of the call budget. Before committing to any integration, re-read: Jobber, Square, Google, Calendly, HubSpot, Zendesk, Front, Help Scout, Cal.com bookings and webhooks, Phorest (developer.phorest.com/llms.txt), and Provet authentication and webhooks.
- No credible vendor market-share data was found for UK dental, vet, salon or trades software.
