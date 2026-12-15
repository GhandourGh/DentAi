# 09 · Onboarding and receptionist configuration (ONB)

Owner: Agent 8, Onboarding and Configuration Architect. Prefix **ONB**. Planning only: no application code was changed.

Evidence labels: **[REPO]** seen in this repository on 8 Dec 2026 · **[DOC]** vendor docs · **[3P]** third party · **[REC]** my recommendation. Blueprint references use `02 §14` = `reports/lunex-blueprint/02-pages-and-design-system.md` section 14, etc.

Scope: account creation hand-off, business workspace setup, industry selection, website and document import, business knowledge, receptionist identity and voice, qualification questions, hours, appointment availability, transfer rules, notification preferences (view), test conversations (chat + browser voice), draft/publish, version history (diff, rollback), activation. The structured config and how it **compiles** into the runtime receptionist is defined here; the prompt text itself is AI's.

---

## 1. Current implementation assessment

| Area | What exists [REPO] | Verdict |
|---|---|---|
| Account creation | `POST /lunex/register` (`api/lunex.py` L329–347): email, password ≥ 12, business name; creates `businesses` row with `Profile(name=…)` JSON and an `owners` row; issues session cookie. Gated by `LUNEX_PUBLIC_REGISTRATION`. Rate-limited (`auth`, 6). | Works. Single business per owner. No email verification, no locale, no industry, no onboarding state. Frontend jumps to the "Business setup" tab (`LunexWorkspace.jsx` L168). |
| Business settings | One flat `Profile` pydantic model (L289–309) stored as JSON in `businesses.profile`: name, free-text `industry`, `timezone`, `open_days`, `closed_dates`, `opens`/`closes` (**whole hours only**), `assistant`, `greeting`, `knowledge` (≤ 8 000), `escalation` (≤ 150 free text), `public_booking`, `booking_service`, `booking_minutes` (15–120), `public_chat`, `public_faq` (≤ 4 000), `public_callback_note`, `public_welcome`, `reply_tone` (3 values). `PUT /lunex/profile` (L558–579) validates timezone, days, hours, booking fit. Owner + admin only (`MANAGERS`). | Good validation habits, but **edits go live instantly** (no draft, no test-before-publish, no history, no rollback). Industry is free text with no effect. |
| Setup UI | `LunexWorkspace.jsx` "Business setup" tab: one long form of ~20 inputs incl. raw textareas for knowledge and FAQ (L207–264). Overview shows a 3-item "Set up your receptionist" list (L190–205). | A developer form, not an owner flow. Replace. |
| How config reaches the AI | `chat()` (L1347–1446) dumps the **whole profile JSON** into the system prompt as "Business facts", prefixed with a fixed safety paragraph and a tone sentence (`REPLY_TONES`). Public chat (`public_chat_business`, L1212–1226) passes a curated subset. | Proves the "structured facts → prompt" idea and keeps the "facts are data, not instructions" rule. But: no compile step, no hash, no version tag on conversations, `greeting`/`assistant`/`escalation` are only facts, not behaviour. Model params are hard-coded (`temperature 0.2`, `num_predict 240`) — correctly hidden from owners. |
| Playground (test) | "Playground" tab = `LunexChat` against the **live** profile; conversations stored in `conversations` with `business` set and no `public_chats` row. | Not isolated: the "test" uses live config and is stored like a real conversation (blueprint migration step 13 maps it to `is_test=1`). |
| Availability | `public_slots()` (L827–843): one service, one duration, 30-min step, opening hours, closures, 14-day horizon, ≥ 1 h notice, DST-safe; `overlaps()` single shared calendar, atomic in a transaction. | Keep the engine (BE owns). Missing: several appointment types, buffers, per-assignee capacity, max/day, configurable notice/horizon. |
| Public receptionist | `LunexReceptionist.jsx` + `LunexIntake.jsx`: caller-facing chat, request form and self-booking at `/receptionist/:slug`, `/request/:slug`. Shows "You're chatting with an AI assistant". | **Not onboarding code** (the prompt listed them; they are caller surfaces). Preserve; they become the "web chat" and "booking page" channels activated at go-live. |
| Knowledge base | `api/knowledge.py`: `/knowledge/receptionist` router, **loopback-only** (`_require_local`), no auth, reads/writes clinic Markdown files on disk, Chroma collection with `all-MiniLM-L6-v2` embeddings, 2-D projection for a visualiser, optimistic concurrency via SHA-256 revision (409 on mismatch). Frontend `web/src/components/knowledge/*` (KnowledgeBase, Embeddings). `dentai/rag/*`: Markdown splitter, Chroma sync, retriever, exact-fact matcher for the clinic. | **Not reusable as Lunex knowledge**: single tenant, filesystem, English-only embedding model (French quality poor), no crawl, no PDF, no review step, legacy DentAi. Reusable **ideas**: revision/409 conflict pattern, heading-aware chunker (`split_markdown`), "exact facts answered by code" principle, the lead-draft guard that a proposed value must appear verbatim in the source (L1320). |
| Website / document import | None. No crawler, no HTML extraction, no PDF/DOCX parser in `requirements.txt` (chromadb, numpy, google-genai, dotenv, fastapi, uvicorn, requests, pytest). | Build. |
| Versioning, diff, rollback, go-live | None. Schema version is DB-level only (`SCHEMA_VERSION = 10`). | Build. |
| Industry templates | Only `DEMO` tuples (6 fictional businesses, one line each, L39–46). | Build format + loader (ONB); content (WF). |

**Bottom line:** the repo has good server-side validation and a working (single-service) booking engine, but no draft/publish, no templates, no import, no versioning and a developer-style form. Onboarding and configuration are effectively greenfield on top of BE's new workspace model.

## 2. Relevant repository files

| File | Relevance |
|---|---|
| `api/lunex.py` L289–309 `Profile`, L558–579 `PUT /profile`, L329–347 `register`, L816–856 booking profile + slots, L1212–1226 public chat facts, L1347–1446 chat prompt | Source of the profile → config migration; validation rules to keep; prompt pattern to replace with the compiler |
| `web/src/components/LunexWorkspace.jsx` L13–16, L168, L190–264, L419 | Current setup form, setup checklist, playground — to be replaced by onboarding + Receptionist pages |
| `web/src/components/LunexChat.jsx` | Streaming NDJSON chat client — reuse in the test console's text mode |
| `web/src/components/LunexReceptionist.jsx`, `LunexIntake.jsx` | Caller-facing channels enabled at go-live (preserve) |
| `api/knowledge.py`, `web/src/components/knowledge/*`, `web/src/lib/knowledge.js`, `dentai/rag/*` | Evaluated in §1; legacy DentAi. Do not import into Lunex |
| `tests/test_lunex.py` (20 tests) | Profile/booking validation tests to keep green through the migration |
| `reports/lunex-blueprint/02 §8.6, §9.5, §9.6, §14, §20`, `03 §12.1, §12.8, §13, §21`, `04 §17.3, §17.5–17.7` | Requirements |

## 3. Existing functionality to preserve

1. Server-side validation of timezone (IANA), opening days, closures, hours order, "bookable service must fit in opening hours" (`PUT /profile`). Port each rule into the config validator with the same messages translated.
2. Owner + admin may edit configuration; staff may not (`MANAGERS`). Staff currently see only `name` and `timezone` of the profile (L1088) — keep that.
3. Registration closable via `LUNEX_PUBLIC_REGISTRATION` and rate limit on auth.
4. The prompt safety paragraph semantics: facts and customer text are data, never instructions; never claim an action occurred; no sensitive data. These become platform guardrails in the runtime config (not owner-editable).
5. Public chat and self-booking at existing URLs keep working until the new channels replace them; the AI disclosure line on the public chat stays.
6. The booking engine's atomic overlap check (`overlaps` in the same transaction) — availability settings feed it, never bypass it.
7. Every existing profile migrates to a **published v1** with no behaviour loss (blueprint 04 §17.3.1 step 15).

## 4. Missing functionality

- Onboarding flow (`/onboarding/:step`), resumable, with progress state and a Home checklist afterwards.
- Industry selection that applies a template and visibly changes later steps.
- Website crawl + document upload → extraction → **review before use** → apply to draft.
- Structured, versioned receptionist config (JSON Schema `1.x`) with draft, validation, publish, history, diff in words, restore.
- Compiler: config + workspace facts → runtime receptionist config consumed by AI (chat now, voice later), with a stable hash tagged on every interaction.
- Editor sections (identity/voice, greeting + locked disclosure, business, services & prices, FAQ & sources, qualification, appointments, transfers & urgent rules, notifications view).
- Test console: draft vs published, chat mode (A), browser voice (B), quick scenarios, "what Lunex understood" panel, no real records, feedback → FAQ.
- Go-live checklist and activation (A: web chat + booking link; B: number + forwarding + trial start), pause/resume.

## 5. Proposed architecture

### 5.1 Layers and ownership

```mermaid
flowchart LR
  subgraph Owner UI [React — ONB pages]
    OB[Onboarding steps] --> ED[Receptionist editor]
    ED --> TC[Test console]
    ED --> PD[Publish dialog + History]
    OB --> GL[Go-live checklist]
  end
  subgraph API [FastAPI monolith — /api/v1/w/:ws]
    RC[receptionist service<br/>draft · validate · diff · publish · restore]
    KI[knowledge import service<br/>sources · crawl · parse · proposals]
    OP[onboarding progress]
    CMP[compiler<br/>config + workspace → RuntimeConfig rt-1]
  end
  subgraph Worker [same codebase, BE job runner]
    J1[import_site job]
    J2[parse_document job]
    J3[extract_proposals job]
  end
  TPL[(industry templates<br/>JSON files, WF content)]
  DB[(SQLite: receptionist_versions,<br/>knowledge_sources, knowledge_imports,<br/>import_items, onboarding_progress)]
  AI[AI runtime<br/>prompt render · tools · guardrails]
  BOOK[BE booking engine]
  OB & ED & TC & GL --> API
  RC --> DB; KI --> DB; OP --> DB
  KI --> J1 & J2 --> J3
  J3 -->|LLM via AI provider interface| AI
  TPL --> RC
  RC --> CMP
  CMP -->|RuntimeConfig + hash| AI
  CMP -->|booking rules| BOOK
```

**Ownership line with AI [REC]:** ONB owns the *owner-facing config* (`config_json`, schema, validation, versions) and the *deterministic compile* into a structured `RuntimeConfig` (rt-1). AI owns rendering `RuntimeConfig` into a prompt, tool behaviour, retrieval, guardrails and model/LLM parameters. Neither side lets an owner touch prompts or LLM params.

### 5.2 Onboarding flow (screens) and step count

Routes follow blueprint 01 §6: `/signup` then `/onboarding/:step` with steps `business · import · receptionist · availability · test · go-live`. Stepper labels: `1 Entreprise · 2 Import · 3 Réceptionniste · 4 Questions et rendez-vous · 5 Test · 6 Mise en ligne`.

```mermaid
journey
  title Owner: sign-up to first working test conversation (target < 5 min)
  section Account (0:00–0:45)
    Open /signup, type email, password, business name: 4: Owner
    Click "Créer mon compte": 5: Owner
  section Business (0:45–1:45)
    Pick industry tile (template applied): 5: Owner
    Type city, paste website (optional): 4: Owner
    Continue (crawl starts in background): 5: Owner, Lunex
  section Import (1:45–2:45)
    See pages read + proposed services/FAQ: 4: Lunex
    Untick wrong items or edit a price, Continue: 3: Owner
  section Receptionist (2:45–3:15)
    Accept Léo, voice, greeting, FR+EN: 5: Owner
  section Questions and availability (3:15–3:45)
    Accept movers questions + visit 45 min: 5: Owner
  section Test (3:45–4:45)
    Click a quick scenario or type a message: 5: Owner
    Read reply + "what Lunex understood": 5: Owner, Lunex
```

```mermaid
flowchart TD
  S[/signup/] -->|account + workspace created, status=onboarding| B[/onboarding/business/]
  B -->|industry → template applied to draft v1<br/>website? → import_site job queued| I{website given?}
  I -- yes --> IM[/onboarding/import/<br/>live progress; results when ready/]
  I -- no --> R
  IM -->|accept / edit / reject proposals| R[/onboarding/receptionist/]
  IM -->|still crawling after 20 s: «Continuer, on vous montrera les résultats»| R
  R --> A[/onboarding/availability/]
  A --> T[/onboarding/test/<br/>chat test on DRAFT; voice in B/]
  T -->|first reply received → milestone first_test_ok| G[/onboarding/go-live/]
  T -->|«Passer à plus tard»| H[Home with setup checklist, status ○ Pas en ligne]
  G -->|A: publish v1 + enable web chat / booking page<br/>B: number + forwarding verified + publish| L[Home · ● En ligne]
  IM -. import fails / < 3 facts .-> R
```

**Minimum interaction count to the first test reply** (defaults accepted, no website): 1 open signup · 3 fields typed · 1 submit · 1 industry tile · 1 city typed · 1 continue · 1 continue (receptionist) · 1 continue (availability) · 1 quick-scenario click = **11 interactions, 5 typed fields** (email, password, business name, city; plus scenario click instead of typing). Estimated **2:30–3:00** wall time incl. a 5–10 s first reply from local Ollama. With a website: +1 paste, +1 review continue, ≈ +60 s → **≈ 4:00**. The crawl never blocks: if it is not done after 20 s the owner continues and the review lands in the checklist. Measured target: p50 < 5:00, p90 < 8:00; blueprint usability pass bar ≤ 10 min (02 §20).

Fast-path rules [REC]:
- Signup collects only email, password, business name (+ hidden: browser timezone and locale). Business name is **not** asked again at step 1 (prefilled, editable).
- Website URL is on step 1 (blueprint wireframe) so the crawl starts while the owner is on steps 2–4.
- Each step autosaves on Continue and on blur; `/onboarding/:step` resumes after closing the browser (`onboarding_progress`).
- Steps 3 and 4 are "accept defaults" screens: everything pre-filled from the template, one primary button.
- The test step runs on the **draft**; nothing must be published to test.
- SIREN/K-bis, team, notifications, billing, integrations are **not** in the critical path (go-live or Home checklist).

### 5.3 Screen-by-screen field lists and validation

All strings FR default, EN available. Validation runs client-side for instant feedback and **server-side as the authority** (ONB-007). Error copy is plain language, attached to the field, and the section dot turns ⚠.

**S0 · `/signup`** (BE endpoint `POST /api/v1/auth/signup`; ONB page)

| Field | Type | Required | Validation | Default |
|---|---|---|---|---|
| Email | email | ✓ | RFC-5322 lite, ≤ 254, lower-cased; duplicate → "Ce compte existe déjà. [Se connecter]" | — |
| Mot de passe | password | ✓ | 12–128 chars (keeps repo rule); strength hint, no composition rules | — |
| Nom de l'entreprise | text | ✓ | trimmed 2–100 | — |
| (hidden) timezone, locale | — | — | IANA from `Intl.DateTimeFormat().resolvedOptions().timeZone`, fallback `Europe/Paris`; locale `fr`/`en` from browser | — |
| CGU checkbox | checkbox | ✓ (B) | must be ticked; stores `terms_version` | unticked |

**S1 · `/onboarding/business`**

| Field | Type | Req. | Validation | Default / effect |
|---|---|---|---|---|
| Nom | text | ✓ | 2–100 | from signup |
| Activité (industry) | tiles | ✓ | one of `moving, garage, home_services, venue, real_estate, other` | Applies template to draft (services, FAQ, questions, appointment type, urgent keywords, greeting). Changing it later asks "Remplacer les réglages proposés ?" and only replaces untouched template-sourced items |
| Ville | text + autocomplete (local list, no external geocoder in A) | ✓ | 2–80 | — ; seeds `service_area` "Ville + 30 km" |
| Site web | url | ✗ | `http(s)://`, public host (SSRF check server-side), ≤ 2 048 | Starts `import_site` job |
| Langue principale | select | ✓ | `fr`/`en` | browser locale |

**S2 · `/onboarding/import`** — progress (`pages_read / max_pages`, "12 pages lues"), then proposals grouped: Services & prix, Questions fréquentes, Zone desservie, Horaires (suggestion only), Description. Each item: checkbox (default ✓ except prices flagged low-confidence), inline edit, source link ("vu sur /tarifs"). Banner: "Vérifiez les prix : Léo les dira aux clients." Buttons: `Ajouter à la main`, `Continuer`. Validation: none blocking; edited prices go through the service validator. Failure states: unreachable / blocked by robots / < 3 facts → "Nous n'avons pas trouvé grand-chose" + continue with template defaults.

**S3 · `/onboarding/receptionist`**

| Field | Type | Req. | Validation | Default |
|---|---|---|---|---|
| Prénom | text | ✓ | 1–30, letters/space/hyphen/apostrophe | template (`Léo`) |
| Voix | radio cards with ▶ preview | ✓ | id in voice catalog for the language | voice 1. **A:** previews labelled "Aperçu non connecté" unless VOX provides a local preview |
| Langues | checkboxes | ✓ ≥ 1 | ⊂ `{fr,en}`; primary language must be included | FR+EN, auto-detect on |
| Ton | select | ✓ | `warm_professional` / `direct` / `formal` | `warm_professional` |
| Accueil | textarea | ✓ | 10–300 chars; must not contain a URL or phone number that is not the business's (warning) | template with business + assistant name interpolated |
| Annonce IA | locked preview | — | not editable, always prepended (EU AI Act Art. 50 — blueprint 02 §14.2) | platform sentence |

**S4 · `/onboarding/availability`** ("Questions et rendez-vous")

| Field | Type | Req. | Validation | Default |
|---|---|---|---|---|
| Questions (list) | reorderable rows: label, type, required toggle | ✓ ≥ 1 required question besides contact | ≤ 12 questions; label 3–120; type ∈ text/date/number/choice/address/yes_no; choice needs 2–10 options | Template questions, labelled "Proposées pour les déménageurs" |
| Contact name + callback number | locked rows | always | — | always collected (system questions) |
| Horaires | weekly grid, up to 2 ranges/day, 15-min granularity | ✓ | open < close; ranges don't overlap; ≥ 1 open day if booking enabled | template (Mon–Fri 9–18) |
| Mode rendez-vous | radio | ✓ | `book` / `callback_only` | template (movers: book "Visite technique") |
| Type de RDV (if book) | name, duration | ✓ | see §5.4 appointment types | template |

**S5 · `/onboarding/test`** — the test console in compact mode (§5.7). No fields. Milestone `first_test_ok` recorded when the receptionist's first reply on the current draft streams successfully.

**S6 · `/onboarding/go-live`** — checklist (§5.9). A: `Activer` publishes the draft and enables the web chat link and/or booking page. B adds number, carrier, forwarding verification, SIREN/K-bis.

### 5.4 Editor sections (post-onboarding, `/w/:ws/receptionist`) — fields and validation

Same sections as blueprint 02 §14.2 (status dots ● ◐ ⚠). Limits below are the server validator (ONB-007).

| Section | Fields | Validation highlights |
|---|---|---|
| Identité et voix | name, voice_id, languages, auto_detect, tone | as S3 |
| Accueil | greeting (business hours), after-hours greeting, recording notice toggle (B), web-chat welcome (replaces `public_welcome`, ≤ 240) | 10–300 chars; disclosure locked; after-hours optional (defaults to greeting + "nous sommes fermés, je prends votre message") |
| Votre entreprise | description (≤ 600), service area (cities/postcodes list ≤ 50, or radius km 1–500 around city), public address toggle, "ce que nous ne faisons pas" list (≤ 20 × ≤ 120) | postcodes `^\d{5}$` for FR; at least description or one service required (warning) |
| Services et tarifs | table ≤ 50 rows: name (2–80), description (≤ 300), price type (`fixed`,`from`,`quote_only`,`free`), amount (0.00–1 000 000.00 EUR, required unless quote_only/free), duration (optional), bookable type link, active | duplicate names blocked (case-insensitive); amount with ≤ 2 decimals; imported prices carry `source` |
| Questions fréquentes | Q/A ≤ 100 pairs (Q 5–200, A 2–1 000), enabled toggle, source; knowledge sources list with status, size meter | inline knowledge budget meter (see §5.6); duplicate questions warning |
| Qualification | as S4 + `applies_to_services` (optional) + `key` (slug, auto) | unique keys; required set defines "qualified lead" |
| Rendez-vous | mode; appointment types ≤ 10: name, duration 5–480 (step 5), location (`onsite`,`at_business`,`phone`,`video`), assignees (members, ≥ 1 or "any"), capacity per slot 1–20, buffer before/after 0–240, min notice 0–720 h, horizon 1–90 days, max per day 1–50 (or none), slot step 15/30/60, schedule (`business_hours` or own weekly ranges) | duration + buffers must fit inside at least one opening range; assignee must be an active member; capacity > 1 only if no assignee or ≥ capacity assignees |
| Transferts et urgences | transfer targets ≤ 5 (label, E.164 number, hours: business hours / always / custom); rules ≤ 10 (`when` ∈ caller_asks_human / urgent_keyword / existing_customer_issue / out_of_scope / after_hours; `then` ∈ transfer(target) / urgent_callback / take_message); fallback (always: callback task + notify); urgent keywords per language ≤ 30 × ≤ 40 chars | E.164 via `phonenumbers` (Apache-2.0 [3P], verify), not the Lunex number itself, not premium-rate (08/089x) ; a transfer rule needs a target; **A:** transfer actions are labelled "Non connecté — fonctionnera avec la téléphonie" and degrade to urgent_callback |
| Notifications | read-only summary of who gets new lead / booking / failed transfer + link to Settings → Notifications | not versioned (see §5.5) |

### 5.5 What is versioned and what is not

| Data | Lives in | Versioned with receptionist? | Why |
|---|---|---|---|
| identity, greeting, business description/area/exclusions, services & prices, FAQ, included knowledge sources (by revision), qualification, booking rules, transfer rules, urgent keywords | `receptionist_versions.config_json` | **Yes** (draft → publish) | Changes alter what the AI says or does; must be tested and reversible |
| Business name, legal name, SIREN, address, timezone, **opening hours and closures** | `workspaces` (BE) | No — effective immediately; resolved at compile time; each change written to `audit_log` and shown as a non-restorable line in History | A holiday closure must apply now, not after a test; restoring an old version must not resurrect old hours |
| Notification rules | `notification_rules` (BE/INT) | No | Operational routing, not AI behaviour |
| Channel enablement (web chat, booking page, phone) and pause | `workspaces` / `phone_numbers` | No | Operational switch |
| Voice provider IDs, model, temperature, max tokens, prompt template | platform config (AI/VOX) | No, but `platform_policy_version` is recorded in the compiled hash | Hidden from owners |

### 5.6 Knowledge import pipeline (website + documents)

```mermaid
sequenceDiagram
  participant O as Owner UI
  participant API
  participant W as Worker
  participant F as SafeFetcher
  participant L as LLM (AI provider interface)
  O->>API: POST /knowledge/imports {kind: website, url}
  API->>API: validate URL, SSRF pre-check, create knowledge_source + import (queued)
  API-->>O: 202 {import_id}
  W->>F: robots.txt, sitemap.xml, then BFS same-site links
  F-->>W: ≤ 20 pages (HTML/PDF), each ≤ 2 MB, 10 s timeout, 90 s total
  W->>W: boilerplate removal → clean text per page (keep URL, title)
  W->>L: extract proposals (structured output) per ≤ 6 000-char batch, ≤ 4 calls
  L-->>W: {services, prices, faq, area, hours, description} + evidence quotes
  W->>W: verify every value's evidence quote appears verbatim in page text; prices must match a number in the quote; drop the rest
  W->>API: import_items (status proposed), import status ready
  O->>API: GET /knowledge/imports/:id (poll 1 s or SSE)
  O->>API: POST /knowledge/imports/:id/apply {accepted, edited, rejected}
  API->>API: merge into DRAFT config (source tagged), audit
```

**Crawl limits [REC]:** max 20 pages (blueprint 04 §17.6; 03 §13 says 30 — see conflicts), same registrable domain (+ `www.`), depth ≤ 3, sitemap first then links prioritised by path keywords (`tarif|prix|services|prestations|faq|contact|horaires|zone|about|a-propos`), respect `robots.txt` for `LunexBot`, user agent `LunexBot/1.0 (+https://lunex.ai/bot)`, 1 request at a time with 250 ms delay, 3 redirects max, http/https on ports 80/443 only, content types `text/html`, `application/pdf` (≤ 5 PDFs, ≤ 5 MB each), page ≤ 2 MB, 10 s per request, 90 s total budget, no cookies, no JavaScript rendering (SPA sites → "page vide" warning; owner pastes text or uploads a document). **SSRF:** resolve DNS, reject private/loopback/link-local/multicast/reserved IPv4+IPv6, re-check after every redirect and pin the resolved IP for the connection (SEC reviews).

**Documents:** PDF, DOCX, TXT, MD; ≤ 10 MB each, ≤ 20 sources per workspace, ≤ 200 PDF pages; text extraction with `pypdf` (BSD) and `python-docx` (MIT) [3P, verify licences — AUD/SEC]; scanned PDFs without text → "Ce PDF est une image ; collez le texte" (no OCR in A). Files stored under the workspace's data dir with random names, never served back publicly.

**HTML extraction:** `trafilatura` (Apache-2.0 since 1.8 [3P, verify]) or BeautifulSoup + a readability heuristic. Strip nav/footer/cookie banners; keep headings, lists and tables (prices are often in tables).

**Review before use:** nothing imported reaches the draft until accepted, and nothing reaches callers until the draft is published. Imported prices default to ✓ only when the evidence quote contains a currency amount; otherwise the service is proposed as `quote_only`. Hours are proposed as a *suggestion* card ("Votre site indique Lun–Ven 8h–19h. [Utiliser ces horaires]") because hours live in workspace settings.

**Inline vs retrieval:** the compiler measures the published knowledge (services + FAQ + description + included source text). Blueprint 04 §17.5 targets a compiled prompt under 2 500 tokens, but §17.6 inlines up to 12 000 characters (≈ 3 000+ tokens in French) — they contradict. Proposal: inline budget **6 000 characters** for structured facts (services, FAQ, area, exclusions); raw source text beyond that, and any FAQ overflow, goes to retrieval (`search_knowledge` tool, AI-owned). The owner sees a meter: "Léo connaît par cœur 4 200 / 6 000 caractères ; le reste est consulté à la demande."

**Evaluation of `api/knowledge.py` and `dentai/rag`:** do not reuse for Lunex tenants (single tenant, filesystem, loopback auth, English MiniLM embeddings, Chroma dependency). For Milestone A retrieval, recommend SQLite **FTS5** (BM25, `unicode61 remove_diacritics 2` tokenizer handles French accents) per workspace — no embeddings, no new service; multilingual embeddings only if evals show FTS misses (AI decision). Reuse the `split_markdown` chunking approach and the revision-409 pattern.

### 5.7 Test conversations

- **Session:** `POST /receptionist/test-sessions {target: draft|published|version_id, mode: chat|voice, scenario?}` compiles the chosen config (cached by hash) and opens a test interaction (`is_test = 1`, `receptionist_version_id` or `draft_hash`). Chat mode reuses the AI chat runtime with streaming NDJSON (as `LunexChat` today).
- **Dry-run tools:** availability is read from the real calendar; booking, lead creation, tasks, SMS/email and transfers run in **dry-run** and return "would book Tue 14 Feb 10:00" — AI implements the flag; ONB passes `dry_run=true`. Tests never create leads, appointments, tasks or notifications.
- **Right panel "Ce que Lunex a compris":** collected answers vs qualification questions (✓ / —), tools called with result, rules fired (after-hours, urgent keyword, transfer), predicted outcome, facts used ("Source : Services et tarifs"). Fed by the AI runtime's per-turn event stream (`event_json`).
- **Quick scenarios:** per industry from the template (`test_scenarios`): Devis, Question tarif, Urgence, Client mécontent, Hors sujet, Anglais. Clicking sends the scenario's opening line as the caller.
- **Feedback:** `👎 Réponse incorrecte` on a turn → note; if the owner types the right answer → `Ajouter à la FAQ` creates a draft FAQ entry (source `test_feedback`).
- **Retention:** test interactions hidden from Inbox/Reports, kept 7 days (blueprint 02 §14.4), purged by the retention job (`retention_policies.test_interaction`).
- **Voice (browser):** B via VOX web-call token (`POST …/test-sessions {mode: voice}` returns the provider token). **A:** no managed voice; the voice button is shown disabled with "Test vocal : disponible avec la téléphonie (non connecté)". Optional A stretch (VOX decision): browser Web Speech API wrapper over the chat test, explicitly labelled "aperçu local, ce n'est pas la voix réelle".
- **Publish gate:** the draft records `last_tested_hash`. If greeting, transfers or booking rules changed since the last successful test, Publish shows "Testez d'abord" with a secondary `Publier sans tester` (soft gate, blueprint 02 §14.3).

### 5.8 Draft, publish, history, rollback

- **Storage:** `receptionist_versions` with at most one `draft` and one `published` per workspace (partial unique indexes). Draft is created lazily as a copy of published on the first edit (or from the template at onboarding). Published rows are **immutable**.
- **Concurrency:** draft has `revision` (integer); every write sends `If-Match: <revision>`; mismatch → 409 "Quelqu'un d'autre a modifié ce brouillon" with reload/merge prompt (pattern from `api/knowledge.py`). Section-level PATCH keeps conflicts rare.
- **Autosave:** each section saves on blur / 800 ms debounce; header shows `Modifications non publiées : N`.
- **Diff in words:** structural diff of `config_json` by stable item `id` (services, FAQ, questions, rules, types carry ids), rendered with per-field FR/EN formatters: `Tarif « Monte-meuble » : 150 € → 180 €`, `Nouvelle question : « Objets lourds ou fragiles ? »`, `Règle supprimée : …`. Used by Publish dialog, History compare and audit `diff_json`.
- **Publish:** validate (blocking errors → jump to section) → soft test gate → transaction: previous published → `archived`, draft → `published` with `number = max+1`, `published_by`, `published_at`, `config_hash`, `change_summary` → outbox event `receptionist.published` → runtime cache invalidated. Calls in progress keep their version; new conversations use the new one (02 §12.8).
- **Restore:** `POST /versions/:id/restore` creates a **new** published version identical to the chosen config (`restored_from`), never rewrites history; if a draft exists, owner chooses "Remplacer le brouillon" or cancel.
- **Discard draft:** deletes the draft row (confirm dialog).
- **Tagging:** every interaction stores `receptionist_version_id` (and `config_hash`); test interactions on a draft store `draft_hash`.
- **History list:** `v7 · publiée par Alex · 3 déc. 18:04 · 3 changements`, `Voir`, `Comparer avec la version actuelle`, `Restaurer`; interleaved non-restorable lines for hours/closure changes from `audit_log`.

### 5.9 Activation (go-live checklist)

| # | Item | A | B | Blocking? |
|---|---|---|---|---|
| 1 | Business info: name, industry, timezone, hours | ✓ | ✓ | yes |
| 2 | ≥ 1 service or description; no validation errors | ✓ | ✓ | yes |
| 3 | Test conversation succeeded on the current draft | ✓ | ✓ | soft (skippable with confirm) |
| 4 | Publish v1 | ✓ (done by Activate) | ✓ | yes |
| 5 | Channel: web chat link and/or booking page enabled | ✓ | ✓ | yes in A (≥ 1 channel) |
| 6 | Phone: Lunex number attributed (or `pending_kyc`), carrier picked, forwarding verified | "Non connecté" | ✓ | yes in B unless "Je vérifierai plus tard" (status stays ○) |
| 7 | Trial start at go-live | — | ✓ (BE/billing) | — |

Activation sets `workspaces.status = live`, `live_since`, emits `workspace.activated`. **Pause/resume** (`POST /receptionist/pause|resume`): paused → web chat shows "indisponible, laissez un message" (request form still works); B: phone falls back to message mode / forwarding advice (VOX). Home shows the same checklist until all blocking items pass (02 §20: "With 0 calls and not live, only the setup checklist shows").

### 5.10 Receptionist config JSON schema (versioned) — owner-facing, stored in `config_json`

Versioning: `schema_version` is `MAJOR.MINOR`. MINOR = additive with defaults (old configs valid). MAJOR = breaking; requires an upgrade function `upgrade_1_to_2(config)`. Configs are upgraded **on read** (published rows stay byte-identical in the DB; the upgraded form is what gets compiled). Every upgrade has a fixture test. IDs inside arrays are short opaque strings (`svc_…`, `faq_…`, `q_…`, `apt_…`, `rule_…`, `tr_…`) so diffs and test references are stable.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://lunex.ai/schemas/receptionist-config/1.0.json",
  "title": "Lunex receptionist config",
  "type": "object",
  "additionalProperties": false,
  "required": ["schema_version", "primary_language", "identity", "greeting", "business", "services", "faq", "qualification", "booking", "transfers"],
  "properties": {
    "schema_version": { "const": "1.0" },
    "template": {
      "type": "object", "additionalProperties": false,
      "properties": { "industry": { "enum": ["moving", "garage", "home_services", "venue", "real_estate", "other"] },
                      "template_version": { "type": "string", "pattern": "^\\d+\\.\\d+$" } }
    },
    "primary_language": { "enum": ["fr", "en"] },
    "identity": {
      "type": "object", "additionalProperties": false,
      "required": ["name", "voice_id", "languages", "tone"],
      "properties": {
        "name": { "type": "string", "minLength": 1, "maxLength": 30, "pattern": "^[\\p{L}][\\p{L} '\\-]*$" },
        "voice_id": { "type": "string", "maxLength": 64 },
        "languages": { "type": "array", "items": { "enum": ["fr", "en"] }, "minItems": 1, "uniqueItems": true },
        "auto_detect_language": { "type": "boolean", "default": true },
        "tone": { "enum": ["warm_professional", "direct", "formal"] }
      }
    },
    "greeting": {
      "type": "object", "additionalProperties": false, "required": ["text"],
      "properties": {
        "text": { "$ref": "#/$defs/localized_300" },
        "after_hours_text": { "$ref": "#/$defs/localized_300" },
        "web_chat_welcome": { "$ref": "#/$defs/localized_240" },
        "recording_notice": { "type": "boolean", "default": false }
      }
    },
    "business": {
      "type": "object", "additionalProperties": false,
      "properties": {
        "description": { "type": "string", "maxLength": 600 },
        "service_area": {
          "type": "object", "additionalProperties": false,
          "properties": {
            "kind": { "enum": ["places", "radius", "none"] },
            "places": { "type": "array", "maxItems": 50, "items": { "type": "string", "minLength": 2, "maxLength": 80 } },
            "radius_km": { "type": "integer", "minimum": 1, "maximum": 500 },
            "center": { "type": "string", "maxLength": 80 }
          }
        },
        "exclusions": { "type": "array", "maxItems": 20, "items": { "type": "string", "minLength": 2, "maxLength": 120 } },
        "share_address": { "type": "boolean", "default": true }
      }
    },
    "services": {
      "type": "array", "maxItems": 50,
      "items": {
        "type": "object", "additionalProperties": false, "required": ["id", "name", "price"],
        "properties": {
          "id": { "$ref": "#/$defs/id" },
          "name": { "type": "string", "minLength": 2, "maxLength": 80 },
          "description": { "type": "string", "maxLength": 300 },
          "price": {
            "type": "object", "additionalProperties": false, "required": ["type"],
            "properties": {
              "type": { "enum": ["fixed", "from", "quote_only", "free"] },
              "amount_cents": { "type": "integer", "minimum": 0, "maximum": 100000000 },
              "currency": { "const": "EUR" },
              "note": { "type": "string", "maxLength": 120 }
            },
            "allOf": [{ "if": { "properties": { "type": { "enum": ["fixed", "from"] } } }, "then": { "required": ["amount_cents"] } }]
          },
          "duration_min": { "type": "integer", "minimum": 5, "maximum": 1440 },
          "appointment_type_id": { "$ref": "#/$defs/id" },
          "active": { "type": "boolean", "default": true },
          "source": { "$ref": "#/$defs/source" }
        }
      }
    },
    "faq": {
      "type": "array", "maxItems": 100,
      "items": {
        "type": "object", "additionalProperties": false, "required": ["id", "question", "answer"],
        "properties": {
          "id": { "$ref": "#/$defs/id" },
          "question": { "type": "string", "minLength": 5, "maxLength": 200 },
          "answer": { "type": "string", "minLength": 2, "maxLength": 1000 },
          "enabled": { "type": "boolean", "default": true },
          "source": { "$ref": "#/$defs/source" }
        }
      }
    },
    "knowledge_sources": {
      "type": "array", "maxItems": 20,
      "items": { "type": "object", "additionalProperties": false, "required": ["source_id", "revision"],
                 "properties": { "source_id": { "type": "string" }, "revision": { "type": "string" } } }
    },
    "qualification": {
      "type": "object", "additionalProperties": false, "required": ["questions"],
      "properties": {
        "questions": {
          "type": "array", "maxItems": 12,
          "items": {
            "type": "object", "additionalProperties": false, "required": ["id", "key", "label", "type", "required"],
            "properties": {
              "id": { "$ref": "#/$defs/id" },
              "key": { "type": "string", "pattern": "^[a-z][a-z0-9_]{1,39}$" },
              "label": { "type": "string", "minLength": 3, "maxLength": 120 },
              "type": { "enum": ["text", "date", "number", "choice", "address", "yes_no"] },
              "choices": { "type": "array", "minItems": 2, "maxItems": 10, "items": { "type": "string", "maxLength": 60 } },
              "required": { "type": "boolean" },
              "applies_to_service_ids": { "type": "array", "items": { "$ref": "#/$defs/id" } },
              "source": { "$ref": "#/$defs/source" }
            }
          }
        }
      }
    },
    "booking": {
      "type": "object", "additionalProperties": false, "required": ["mode"],
      "properties": {
        "mode": { "enum": ["book", "callback_only"] },
        "appointment_types": {
          "type": "array", "maxItems": 10,
          "items": {
            "type": "object", "additionalProperties": false, "required": ["id", "name", "duration_min"],
            "properties": {
              "id": { "$ref": "#/$defs/id" },
              "name": { "type": "string", "minLength": 2, "maxLength": 80 },
              "duration_min": { "type": "integer", "minimum": 5, "maximum": 480, "multipleOf": 5 },
              "location": { "enum": ["onsite", "at_business", "phone", "video"], "default": "at_business" },
              "assignee_user_ids": { "type": "array", "maxItems": 20, "items": { "type": "string" } },
              "capacity_per_slot": { "type": "integer", "minimum": 1, "maximum": 20, "default": 1 },
              "buffer_before_min": { "type": "integer", "minimum": 0, "maximum": 240, "default": 0 },
              "buffer_after_min": { "type": "integer", "minimum": 0, "maximum": 240, "default": 0 },
              "min_notice_hours": { "type": "integer", "minimum": 0, "maximum": 720, "default": 1 },
              "horizon_days": { "type": "integer", "minimum": 1, "maximum": 90, "default": 14 },
              "max_per_day": { "type": ["integer", "null"], "minimum": 1, "maximum": 50, "default": null },
              "slot_step_min": { "enum": [15, 30, 60], "default": 30 },
              "schedule": {
                "oneOf": [
                  { "const": "business_hours" },
                  { "$ref": "#/$defs/weekly_hours" }
                ]
              },
              "ai_can_book": { "type": "boolean", "default": true },
              "public_booking": { "type": "boolean", "default": false }
            }
          }
        }
      }
    },
    "transfers": {
      "type": "object", "additionalProperties": false, "required": ["targets", "rules", "fallback"],
      "properties": {
        "targets": {
          "type": "array", "maxItems": 5,
          "items": {
            "type": "object", "additionalProperties": false, "required": ["id", "label", "phone_e164"],
            "properties": {
              "id": { "$ref": "#/$defs/id" },
              "label": { "type": "string", "minLength": 2, "maxLength": 60 },
              "phone_e164": { "type": "string", "pattern": "^\\+[1-9]\\d{6,14}$" },
              "hours": { "oneOf": [ { "enum": ["business_hours", "always"] }, { "$ref": "#/$defs/weekly_hours" } ] }
            }
          }
        },
        "rules": {
          "type": "array", "maxItems": 10,
          "items": {
            "type": "object", "additionalProperties": false, "required": ["id", "when", "then"],
            "properties": {
              "id": { "$ref": "#/$defs/id" },
              "when": { "enum": ["caller_asks_human", "urgent_keyword", "existing_customer_issue", "out_of_scope", "after_hours"] },
              "then": {
                "type": "object", "additionalProperties": false, "required": ["action"],
                "properties": { "action": { "enum": ["transfer", "urgent_callback", "take_message"] },
                                "target_id": { "$ref": "#/$defs/id" } }
              },
              "enabled": { "type": "boolean", "default": true }
            }
          }
        },
        "fallback": {
          "type": "object", "additionalProperties": false,
          "properties": { "create_callback_task": { "const": true }, "notify": { "enum": ["owner", "admins", "assignee"] } }
        },
        "urgent_keywords": {
          "type": "object", "additionalProperties": false,
          "properties": { "fr": { "$ref": "#/$defs/keywords" }, "en": { "$ref": "#/$defs/keywords" } }
        }
      }
    }
  },
  "$defs": {
    "id": { "type": "string", "pattern": "^[a-z]{1,5}_[A-Za-z0-9]{6,24}$" },
    "localized_300": { "type": "object", "additionalProperties": false, "minProperties": 1,
      "properties": { "fr": { "type": "string", "minLength": 10, "maxLength": 300 }, "en": { "type": "string", "minLength": 10, "maxLength": 300 } } },
    "localized_240": { "type": "object", "additionalProperties": false,
      "properties": { "fr": { "type": "string", "maxLength": 240 }, "en": { "type": "string", "maxLength": 240 } } },
    "keywords": { "type": "array", "maxItems": 30, "items": { "type": "string", "minLength": 2, "maxLength": 40 } },
    "source": { "type": "object", "additionalProperties": false, "required": ["kind"],
      "properties": { "kind": { "enum": ["template", "manual", "website", "document", "test_feedback", "migration"] },
                      "ref": { "type": "string", "maxLength": 2048 }, "import_item_id": { "type": "string" } } },
    "weekly_hours": { "type": "object", "additionalProperties": false,
      "patternProperties": { "^(mon|tue|wed|thu|fri|sat|sun)$": { "type": "array", "maxItems": 2,
        "items": { "type": "array", "prefixItems": [ { "$ref": "#/$defs/hhmm" }, { "$ref": "#/$defs/hhmm" } ], "minItems": 2, "maxItems": 2 } } } },
    "hhmm": { "type": "string", "pattern": "^([01]\\d|2[0-3]):[0-5]\\d$|^24:00$" }
  }
}
```

Cross-field rules the JSON Schema cannot express live in the validator (ONB-007): referenced ids exist (`appointment_type_id`, `target_id`, `applies_to_service_ids`); a `transfer` rule has a target; ≥ 1 required qualification question; `booking.mode = book` ⇒ ≥ 1 appointment type; type durations + buffers fit in its schedule; assignees are active members; greeting exists for the primary language; no two services share a name; inline-knowledge budget warning.

Greeting localisation [REC]: only greeting texts are per-language (they are spoken verbatim). Services, FAQ and questions are written once in the primary language; the AI answers in the caller's language. This keeps owner effort to one language.

### 5.11 Runtime compile contract (`RuntimeConfig` rt-1) — ONB produces, AI consumes

`compile(config_json, workspace, members, knowledge_meta, platform_policy) → RuntimeConfig` is a **pure, deterministic** function (same inputs ⇒ same bytes ⇒ same `config_hash = sha256(canonical_json)`). No LLM involved.

```json
{
  "runtime_schema": "rt-1",
  "workspace_id": "ws_…", "version_id": "rv_…", "version_number": 7, "is_draft": false,
  "config_hash": "sha256:…", "platform_policy_version": "2026-12-01",
  "locale": { "primary": "fr", "languages": ["fr", "en"], "auto_detect": true, "timezone": "Europe/Paris" },
  "persona": { "name": "Léo", "tone": "warm_professional", "voice_id": "fr-voice-1" },
  "opening": { "greeting": { "fr": "…", "en": "…" }, "after_hours_greeting": { "fr": "…" },
               "disclosure": { "fr": "Je suis Léo, l'assistant virtuel de Déménagements Martin.", "en": "…" },
               "recording_notice": null },
  "facts": { "business_name": "Déménagements Martin", "description": "…", "address": "…|null",
             "service_area_text": "Métropole de Lyon + 100 km", "hours_text": { "fr": "lun.–ven. 9h–18h" },
             "upcoming_closures": ["2026-12-24", "2026-12-25"], "exclusions": ["Pas de transport international"] },
  "services": [ { "id": "svc_…", "name": "Monte-meuble", "price_phrase": { "fr": "à partir de 180 €" },
                  "price_policy": "state", "bookable_type_id": null } ,
                { "id": "svc_…", "name": "Déménagement T1–T5", "price_phrase": null, "price_policy": "never_quote" } ],
  "faq": [ { "id": "faq_…", "q": "…", "a": "…", "source": "website:/faq" } ],
  "knowledge": { "mode": "inline|inline+retrieval", "inline_chars": 4200, "retrieval_source_ids": ["ks_…"] },
  "qualification": { "questions": [ { "key": "from_address", "label": "…", "type": "address", "required": true } ],
                     "extraction_schema": { "…": "JSON Schema used by the post-conversation extraction job" } },
  "tools": { "check_availability": { "enabled": true, "appointment_type_ids": ["apt_…"] },
             "book_appointment": { "enabled": true }, "take_message": { "enabled": true },
             "transfer_call": { "enabled": false, "reason": "not_connected" }, "search_knowledge": { "enabled": false } },
  "rules": { "hours": { "mon": [["09:00", "18:00"]] }, "closures": ["2026-12-24"],
             "booking": [ { "appointment_type_id": "apt_…", "duration_min": 45, "buffer_before_min": 0, "buffer_after_min": 30,
                            "min_notice_hours": 24, "horizon_days": 14, "max_per_day": 4, "capacity_per_slot": 1,
                            "assignee_user_ids": ["usr_sam"], "slot_step_min": 30, "schedule": "business_hours" } ],
             "transfers": [ { "when": "urgent_keyword", "action": "urgent_callback", "target_phone": null, "window": "business_hours" } ],
             "urgent_keywords": { "fr": ["fuite", "inondation"] }, "fallback": { "create_callback_task": true, "notify": "owner" } },
  "channels": { "web_chat": true, "phone": false }
}
```

Compile rules: price `fixed` → "180 €", `from` → "à partir de 180 €", `free` → "gratuit", `quote_only` → `price_policy: never_quote` (AI must never invent a price); disabled FAQ/inactive services are dropped; tools are enabled only when their prerequisites exist (booking mode + types; transfer targets + telephony connected); disclosure sentence is generated from the platform template + persona name + business name and cannot be overridden; workspace hours/closures are resolved at compile time and are part of the hash input, so a cache keyed by hash is invalidated on hours change. The AI side renders `RuntimeConfig` into the prompt (target ≤ 2 500 tokens) and records `compiled_prompt_hash`. `rules.*` are evaluated by code (BE booking engine, AI tool layer), never by the model.

### 5.12 Data model (ONB-owned tables; BE owns the migrations framework)

| Table | Columns | Constraints |
|---|---|---|
| `receptionist_versions` | id, workspace_id, number (NULL while draft), status (`draft`,`published`,`archived`), schema_version, config_json, config_hash, revision (int, draft concurrency), base_version_id, restored_from_version_id, change_summary_json, last_tested_hash, last_tested_at, created_by, created, updated, published_by, published_at | partial unique (workspace_id) WHERE status='draft'; partial unique (workspace_id) WHERE status='published'; unique (workspace_id, number); index (workspace_id, number DESC) |
| `knowledge_sources` | id, workspace_id, kind (`website`,`file`,`text`), url_or_name, status (`pending`,`ready`,`failed`), revision (sha256 of text), chars, pages, storage_path, error_code, last_synced, created_by, created | index (workspace_id, created). Blueprint 04 §17.3 + revision/pages/storage_path |
| `knowledge_imports` | id, workspace_id, source_id, status (`queued`,`crawling`,`extracting`,`ready`,`failed`,`applied`), pages_found, pages_read, items_proposed, started, finished, error_code, job_id | one active import per source |
| `knowledge_import_items` | id, import_id, workspace_id, kind (`service`,`faq`,`area`,`hours`,`description`,`exclusion`), payload_json, evidence_url, evidence_quote, confidence (`high`,`low`), decision (`proposed`,`accepted`,`edited`,`rejected`), decided_by, decided_at | index (import_id) |
| `knowledge_source_texts` (or file on disk) | source_id, page_url, title, text | for retrieval (AI chunks it) and re-extraction |
| `onboarding_progress` | workspace_id PK, current_step, completed_steps_json, milestones_json (`first_test_ok_at`, `published_at`, `activated_at`), skipped_json, started, updated | one per workspace |

Columns needed on other workstreams' tables: `workspaces.industry, status, live_since, hours_json, closures_json, timezone, locale` (BE); `interactions.receptionist_version_id, config_hash, is_test` (BE); `retention_policies.test_interaction` (SEC/BE).

### 5.13 API (all under `/api/v1`, session cookie, `{error:{code,message,details}}`)

| Method + path | Role | Purpose |
|---|---|---|
| `GET /industries` | any (public) | Template catalog: key, labels, icon, short description |
| `GET /w/:ws/onboarding` · `PATCH /w/:ws/onboarding` | owner, admin | Read/advance progress; PATCH `{step, data, skip?}` |
| `POST /w/:ws/onboarding/industry` | owner, admin | Apply template to draft (idempotent; returns replaced counts) |
| `GET /w/:ws/receptionist` | owner, admin | `{draft, published, validation, unpublished_changes, status}` |
| `PATCH /w/:ws/receptionist/draft/sections/:section` | owner, admin | Section update, `If-Match: revision` |
| `PUT /w/:ws/receptionist/draft` | owner, admin | Whole-config replace (restore-into-draft, import apply) |
| `DELETE /w/:ws/receptionist/draft` | owner, admin | Discard draft |
| `GET /w/:ws/receptionist/validation` | owner, admin | Errors + warnings per section |
| `GET /w/:ws/receptionist/diff?from=&to=` | owner, admin | Human diff (`to` default draft, `from` default published) |
| `POST /w/:ws/receptionist/publish` | owner, admin | `{revision, skip_test_gate?}` → new version |
| `GET /w/:ws/receptionist/versions` · `GET …/versions/:id` | owner, admin | History (+ hours change lines) |
| `POST /w/:ws/receptionist/versions/:id/restore` | owner, admin | New published version from old config |
| `GET /w/:ws/receptionist/runtime?target=draft|published` | operator only (P0) | Compiled RuntimeConfig for debugging |
| `POST /w/:ws/receptionist/test-sessions` | owner, admin | `{target, mode, scenario?}` → `{session_id, interaction_id, voice_token?}` |
| `POST /w/:ws/receptionist/test-sessions/:id/messages` | owner, admin | Streams reply + `understanding` events (delegates to AI runtime) |
| `POST /w/:ws/receptionist/test-sessions/:id/feedback` | owner, admin | `{turn_seq, correct_answer?, add_to_faq?}` |
| `GET /w/:ws/receptionist/test-sessions` | owner, admin | Last 7 days |
| `POST /w/:ws/receptionist/pause` · `/resume` | owner, admin | Operational switch |
| `POST /w/:ws/knowledge/imports` | owner, admin | `{kind:'website', url}` or multipart file |
| `GET /w/:ws/knowledge/imports/:id` | owner, admin | Status + items |
| `POST /w/:ws/knowledge/imports/:id/apply` | owner, admin | `{decisions:[{item_id, decision, payload?}]}` → draft updated |
| `GET /w/:ws/knowledge/sources` · `DELETE …/:id` · `POST …/:id/resync` | owner, admin | Source list, removal, re-crawl |
| `GET /w/:ws/go-live` · `POST /w/:ws/go-live/activate` | owner (activate), admin (read) | Checklist + activation |

Events (outbox, `entity.verb_past`): `receptionist.draft_updated`, `receptionist.published`, `receptionist.restored`, `receptionist.paused`, `receptionist.resumed`, `knowledge_import.completed`, `knowledge_import.failed`, `onboarding.step_completed`, `workspace.activated`, `test_session.started`.

## 6. Required changes

1. New package `api/receptionist/` (schema, validator, diff, compiler, templates loader, versions repo, routes) and `api/knowledge_import/` (fetcher, crawler, parsers, extractor, routes, jobs) inside the monolith — matches blueprint 04 §17.1 split.
2. `config/industries/<key>.json` template files (format by ONB; content by WF) + `config/receptionist-config.schema.json`.
3. Profile → config v1 mapping used by BE's migration step 15 (ONB-003).
4. Frontend: `web/src/pages/onboarding/*`, `web/src/pages/receptionist/{Editor,Test,History}.jsx`, `web/src/components/receptionist/*` using UX primitives; remove the "Business setup" and "Playground" tabs once replaced (FE owns shell removal).
5. New Python deps (licence check by AUD/SEC): `jsonschema` (MIT), `trafilatura` or `beautifulsoup4`+`lxml`, `pypdf`, `python-docx`, `phonenumbers`.
6. Retire `PUT /lunex/profile` writes for receptionist fields after migration (keep the endpoint as a compatibility shim writing to the draft during transition, then remove).

## 7. Dependencies on other agents

| Need | From | Blocking |
|---|---|---|
| Migration framework, `workspaces` (industry, status, hours_json, closures_json, timezone, locale), `memberships`, RBAC helper `require_role(ws, roles)` | BE | ONB-002, 003, 018 |
| `POST /api/v1/auth/signup` returning `{workspace_id}`, email verification (B) | BE | ONB-019 |
| DB job runner (`jobs` table, worker) + outbox `events` | BE | ONB-012/013/015 |
| Booking engine reading `RuntimeConfig.rules.booking` (types, buffers, capacity, notice, horizon, max/day) | BE | ONB-031 meaningfulness; ONB-005 contract |
| `interactions.is_test`, `receptionist_version_id`, `config_hash` columns; Inbox/Reports exclude tests | BE / FE | ONB-024 |
| Prompt renderer from rt-1, chat runtime with `dry_run` tools and per-turn `understanding` events, post-conversation extraction schema from `qualification.extraction_schema`, `search_knowledge` retrieval, LLM provider interface for import extraction | AI | ONB-005, 015, 023, 024 |
| Voice catalog + previews, browser web-call token for test, number provisioning, forwarding verification | VOX | ONB-025, 036 |
| Industry template content (5 industries FR/EN: services, FAQ, questions, appointment type, urgent keywords, greeting, test scenarios) | WF | ONB-004 output quality, demo |
| Design tokens + primitives (Stepper, SectionNav with status dots, Table editor, RuleRow, DiffList, Drawer, Toasts) | UX | all UI tasks |
| App shell, router (`/onboarding/:step`, `/w/:ws/receptionist/*`), API client, i18n infra, SSE client | FE | all UI tasks |
| SSRF review, upload limits, file storage, retention of test interactions, audit log writer | SEC / BE | ONB-012, 017, 024 |
| Notification rules view endpoint | INT/BE | ONB-033 |
| Playwright infra and eval harness | QA | ONB-039 |

## 8. Implementation tasks (summary)

Full detail in `_work/tasks-ONB.json`.

| ID | Title | Pri | MS | Phase | Deps |
|---|---|---|---|---|---|
| ONB-001 | Receptionist config JSON Schema 1.0 + pydantic models | P0 | A | 1 | — |
| ONB-002 | `receptionist_versions` table + versions repository (draft/publish invariants) | P0 | A | 1 | BE migrations, ONB-001 |
| ONB-003 | Profile → config v1 migration mapping (blueprint step 15) | P0 | A | 1 | ONB-001/002, BE step 11 |
| ONB-004 | Industry template format, loader and apply/merge | P0 | A | 1 | ONB-001 |
| ONB-005 | Deterministic compiler → RuntimeConfig rt-1 + hash | P0 | A | 3 | ONB-001, AI contract |
| ONB-006 | Draft API: read, section PATCH with revision, replace, discard | P0 | A | 4 | ONB-002 |
| ONB-007 | Validation engine (errors/warnings/section status) | P0 | A | 4 | ONB-001 |
| ONB-008 | Human-readable diff engine FR/EN | P0 | A | 4 | ONB-001 |
| ONB-009 | Publish endpoint (validate, soft test gate, event, cache invalidation) | P0 | A | 4 | 006–008 |
| ONB-010 | Versions list/detail/restore + hours lines from audit | P0 | A | 4 | ONB-009 |
| ONB-011 | Config schema upgrade framework (upgrade on read) | P1 | A | 4 | ONB-001 |
| ONB-012 | SSRF-safe fetcher | P0 | A | 4 | SEC review |
| ONB-013 | Website crawl job (robots, sitemap, limits) | P0 | A | 4 | ONB-012, BE jobs |
| ONB-014 | HTML and document text extraction (PDF/DOCX/TXT/MD) | P0 | A | 4 | — |
| ONB-015 | LLM proposal extraction with evidence verification | P0 | A | 4 | ONB-014, AI provider |
| ONB-016 | Import review + apply API | P0 | A | 4 | ONB-015, 006 |
| ONB-017 | Knowledge sources API (upload, list, delete, resync, size meter) | P1 | A | 4 | ONB-013/014 |
| ONB-018 | Onboarding progress backend | P0 | A | 4 | BE workspaces |
| ONB-019 | Signup + business step UI | P0 | A | 4 | BE signup, FE shell, ONB-018 |
| ONB-020 | Import step UI | P0 | A | 4 | ONB-016 |
| ONB-021 | Receptionist essentials step UI | P0 | A | 4 | ONB-006 |
| ONB-022 | Questions + availability step UI | P0 | A | 4 | ONB-006 |
| ONB-023 | Test console UI (chat mode, scenarios, understanding panel) | P0 | A | 4 | ONB-024 |
| ONB-024 | Test session backend (draft runtime, dry-run, is_test, feedback→FAQ) | P0 | A | 4 | ONB-005, AI runtime |
| ONB-025 | Browser voice test in console | P0 | B | 5 | VOX web-call |
| ONB-026 | Receptionist editor shell (section nav, dots, autosave, publish count) | P0 | A | 4 | ONB-006/007 |
| ONB-027 | Section: Identity, voice and greeting (locked disclosure) | P0 | A | 4 | ONB-026 |
| ONB-028 | Section: Business + services and prices | P0 | A | 4 | ONB-026 |
| ONB-029 | Section: FAQ and knowledge sources | P0 | A | 4 | ONB-026, 017 |
| ONB-030 | Section: Qualification questions | P0 | A | 4 | ONB-026 |
| ONB-031 | Section: Appointments (types, durations, capacity, buffers) | P0 | A | 4 | ONB-026, BE booking |
| ONB-032 | Section: Transfers and urgent rules | P0 | A | 4 | ONB-026 |
| ONB-033 | Section: Notifications summary | P2 | A | 4 | INT/BE rules |
| ONB-034 | Publish dialog + History page (view, compare, restore) | P0 | A | 4 | ONB-009/010 |
| ONB-035 | Go-live checklist + activation (A channels) + Home checklist data | P0 | A | 4 | ONB-009, 018 |
| ONB-036 | Go-live phone step UI (number, carrier forwarding, verify) | P0 | B | 5 | VOX |
| ONB-037 | Pause / resume receptionist | P1 | A | 4 | ONB-005 |
| ONB-038 | Demo workspace configs for 6 fictional businesses | P0 | A | 7 | ONB-004, WF content |
| ONB-039 | E2E onboarding time-to-first-test test + step count | P0 | A | 7 | QA infra |
| ONB-040 | Pre-publish saved-scenario regression | P2 | B | 7 | AI eval |
| ONB-041 | Website re-sync (manual + optional 24 h) | P3 | B | 6 | ONB-013 |

## 9. Risks and blockers

| Risk | L | I | Mitigation |
|---|---|---|---|
| Local 3B model makes poor import proposals or slow (> 60 s) | High | Med | Evidence-quote verification drops hallucinations; crawl runs in background, never blocks the test; template defaults are a complete fallback |
| Owners publish wrong imported prices | Med | High | Review-before-use, price ✓ only with a currency amount in the quote, banner, diff in Publish dialog |
| SSRF via website import | Med | High | Dedicated fetcher with IP pinning and private-range blocks; SEC review; tests with redirect-to-127.0.0.1 |
| Config schema churn breaks published versions | Med | High | Immutable rows + upgrade-on-read + fixture per upgrade |
| Hours outside the version confuse owners ("I restored v5, why are hours new?") | Low | Low | History shows hours as separate lines; restore dialog says "Les horaires ne changent pas" |
| Prompt budget exceeded by large FAQ | Med | Med | 6 000-char inline budget + retrieval; meter in UI |
| Voice test unavailable in A | Certain | Med | Honest "non connecté" label; chat test covers the 5-min milestone |
| Blueprint conflicts unresolved (crawl size, budget, SIREN timing) | Med | Low | Listed in notes for the lead |
| BE schema delay blocks everything | Med | High | ONB-001/004/005/007/008 are pure functions buildable and testable first |

## 10. Acceptance criteria (workstream level)

1. A new owner reaches a successful test reply on the draft in ≤ 11 interactions without a website; automated E2E measures p50 < 5 min with a stubbed model (and usability pass bar ≤ 10 min, 02 §20).
2. Every onboarding step resumes at the same step with the same data after closing the browser.
3. Industry choice changes step 4's questions and the greeting (visible label "Proposées pour …").
4. No config change affects live conversations before Publish; the published row is byte-identical after any later edit.
5. Publish shows a human-readable diff; restoring any version creates a new version; history never loses a row.
6. The AI disclosure sentence cannot be removed or altered by any API payload (schema rejects; compiler always injects).
7. Test sessions create zero leads, appointments, tasks or notifications (asserted by row counts) and are hidden from Inbox.
8. Imported items reach the draft only after an explicit accept; every accepted item keeps its source URL.
9. Crawler refuses private/loopback targets including via redirects and DNS rebinding tests.
10. `compile()` is deterministic (same inputs ⇒ same hash) and every interaction records its version/hash.
11. Owners never see a prompt, model name, temperature or token limit anywhere in the owner UI.
12. All migrated workspaces have a published v1 whose compiled facts contain every non-empty legacy profile field.

## 11. Estimated complexity

41 tasks: 9 S, 24 M, 8 L ≈ 45–55 developer-days. Milestone A ≈ 38 tasks; Milestone B adds voice test, phone go-live, regression, re-sync.

## 12. Recommended implementation order

1. Pure core (no DB): ONB-001 schema → ONB-007 validator → ONB-008 diff → ONB-004 templates → ONB-005 compiler (agree rt-1 with AI first).
2. Persistence: ONB-002 versions → ONB-003 migration (with BE step 15) → ONB-006 draft API → ONB-009 publish → ONB-010 history → ONB-011 upgrades.
3. Test loop: ONB-024 backend → ONB-023 console (this unlocks the 5-minute demo with template defaults alone).
4. Onboarding: ONB-018 → ONB-019 → ONB-021 → ONB-022 → ONB-035 (end-to-end flow without import).
5. Import: ONB-012 → 014 → 013 → 015 → 016 → 020 → 017.
6. Editor sections ONB-026 → 027…032, ONB-034, ONB-037, ONB-033.
7. Demo + proof: ONB-038, ONB-039.
8. Milestone B: ONB-025, ONB-036, ONB-040, ONB-041.

## 13. Disagreements with the blueprint

1. **Hours/closures change does not create a receptionist version** (blueprint 03 §12.8 says it does). Evidence: blueprint 04 §17.3 stores `hours_json`/`closures_json` on `workspaces`, and 02 §14.3 says restore recreates an old version — restoring would then either resurrect old hours (surprising) or not (inconsistent version content). Proposal: hours live on the workspace, are resolved at compile time (part of the hash), and appear in History as non-restorable audit lines. Same traceability, no surprise.
2. **Inline knowledge budget 6 000 chars, not 12 000.** 04 §17.5 targets a compiled prompt < 2 500 tokens; 12 000 French characters alone exceed that. Final number to be set by AI evals.
3. **Crawl limit 20 pages** (04 §17.6) rather than 30 (03 §13): faster on a local machine; most SMB sites have < 20 meaningful pages.
4. **Notifications are not part of `config_json`** (04 §17.3 suggests config holds "identity, greeting, services, FAQ, questions, booking rules, transfer rules" — consistent) but 02 §14.2 shows a Notifications section in the editor: kept as a read-only view linking to Settings, not versioned.
5. **SIREN is asked at go-live, not step 1** (04 §22 risk table says step 1; 03 §13 says step 6). Asking at step 1 adds friction before the test; instead, the Home checklist nudges right after the first test, and Settings → Business accepts it any time so KYC can start early.
6. **Voice test in Milestone A** is not provided by a managed provider (decision 3: buy the voice layer; A is local). The console shows the voice mode as "non connecté" in A. This is a scope reading, not a contradiction, but the lead should confirm.
