# ONB notes (from 09-ONBOARDING-CONFIGURATION.md)

## (a) Shared interfaces proposed or depended on

**Entities (ONB-owned, section 5.12):** `receptionist_versions`, `knowledge_sources`, `knowledge_imports`, `knowledge_import_items`, `knowledge_source_texts` (or file on disk), `onboarding_progress`.

**Columns needed on BE/other tables:** `workspaces.industry, status, live_since, hours_json, closures_json, timezone, locale`; `interactions.receptionist_version_id, config_hash, is_test`; `retention_policies.test_interaction`.

**Config contract:** `receptionist-config` schema 1.0 (section 5.10). Industry keys: `moving, garage, home_services, venue, real_estate, other`.

**Runtime contract:** `RuntimeConfig` rt-1 (section 5.11), produced by ONB `compile()`, consumed by AI. Fields include `runtime_schema, config_hash, platform_policy_version, locale, persona, opening, facts, services, faq, knowledge, qualification, tools, rules, channels`. AI must agree rt-1 before ONB-005 is finalised.

**Endpoints:** all under `/api/v1`, session cookie, errors `{error:{code,message,details}}`. Full list in section 5.13; each endpoint is attached to the task that implements it in tasks-ONB.json.

**Events (outbox):** `receptionist.draft_updated, receptionist.published, receptionist.restored, receptionist.paused, receptionist.resumed, knowledge_import.completed, knowledge_import.failed, onboarding.step_completed, workspace.activated, test_session.started`.

**Components:** UI primitives Stepper, SectionNav with status dots, Table editor, RuleRow, DiffList, Drawer, Toasts (UX). `web/src/pages/onboarding/*`, `web/src/pages/receptionist/{Editor,Test,History}.jsx`, `web/src/components/receptionist/*`.

**Config placement:** owner-facing config in `receptionist_versions.config_json`; hours and closures on `workspaces` (not versioned); notification rules, channel enablement and pause outside config; voice IDs, model, temperature and prompt template in platform config (hidden from owners).

**Proposed file names:** the document names only packages and directories (`api/receptionist/`, `api/knowledge_import/`, `config/industries/`, `config/receptionist-config.schema.json`). Module file names inside those folders were not given and are left at package level in tasks-ONB.json.

## (b) Requests to other workstreams

- **BE:** migrations framework (ONB-002, 003, 018); `workspaces` columns (ONB-018); `POST /api/v1/auth/signup` returning `workspace_id` (ONB-019); DB job runner with `jobs` table and worker (ONB-013, 015); outbox `events` table; `require_role(ws, roles)` helper; booking engine reading `RuntimeConfig.rules.booking` (ONB-031); `interactions` columns `is_test, receptionist_version_id, config_hash` with Inbox and Reports excluding tests (ONB-024); audit log writer (ONB-012, 017, 024); email verification for B (blocks ONB-019 per section 7).
- **AI:** rt-1 contract agreed before ONB-005; prompt renderer from rt-1; chat runtime with `dry_run` tools and per-turn `understanding` events (ONB-024, 023); post-conversation extraction schema from `qualification.extraction_schema`; `search_knowledge` retrieval; LLM provider interface for import extraction (ONB-015); eval harness (ONB-040).
- **VOX:** voice catalog and previews (ONB-021); browser web-call token for voice test (ONB-025); number provisioning and forwarding verification (ONB-036); pause fallback in B (ONB-037).
- **WF:** industry template content for all five industries in FR and EN, with services, FAQ, questions, appointment type, urgent keywords, greeting and test scenarios (ONB-004, 038).
- **UX:** design tokens and primitives (Stepper, SectionNav, Table editor, RuleRow, DiffList, Drawer, Toasts) for all UI tasks.
- **FE:** app shell, router (`/onboarding/:step`, `/w/:ws/receptionist/*`), API client, i18n infrastructure, SSE client; removal of the "Business setup" and "Playground" tabs once replaced.
- **SEC / BE:** SSRF review (ONB-012); upload limits and file storage (ONB-014, 017); retention of test interactions (ONB-024); audit log.
- **INT / BE:** notification rules view endpoint (ONB-033).
- **QA:** Playwright infrastructure and eval harness (ONB-039).
- **AUD / SEC:** licence checks for `jsonschema` (MIT), `trafilatura` or `beautifulsoup4` + `lxml`, `pypdf`, `python-docx`, `phonenumbers` (Apache-2.0 per doc, to verify).

## (c) Conflicts and contradictions

1. **Hours and closures versus versioning:** blueprint 03 section 12.8 says an hours change creates a receptionist version. The ONB plan (section 13.1) keeps hours on the workspace and shows them in history as non-restorable lines. Lead to resolve.
2. **Inline knowledge budget:** blueprint 04 section 17.6 inlines up to 12 000 characters; 04 section 17.5 targets a compiled prompt under 2 500 tokens. The ONB plan proposes 6 000 characters (section 13.2). Final number set by AI evals.
3. **Crawl page limit:** blueprint 04 section 17.6 says 20 pages; 03 section 13 says 30. ONB uses 20 (section 13.3).
4. **SIREN timing:** blueprint 04 section 22 says step 1; 03 section 13 says step 6. ONB asks at go-live (section 13.5).
5. **Voice test in Milestone A:** decision 3 buys the voice layer, but Milestone A is local with no managed voice. ONB shows voice as "non connecté" in A (section 13.6). Lead to confirm.
6. **Notifications:** 02 section 14.2 shows a Notifications section in the editor; 04 section 17.3 config excludes it. ONB keeps it as a read-only view, not versioned (section 13.4).
7. **Industry in profile:** the current `Profile.industry` is free text with no effect. ONB maps it to the closest template key or `other` (ONB-003). Mapping rules are not given in the document.

## (d) Open decisions for the user

1. **Complexity per task:** the document gives totals only (41 tasks: 9 S, 24 M, 8 L). The per-task S, M, L values are not stated, so `complexity` is left as "" for every task. The document also gives no per-task split for L tasks.
2. **Definition of done:** not given in the document. Left as "" for every task.
3. **HTML extraction library:** trafilatura or BeautifulSoup + readability (ONB-014). Choice open.
4. **Voice previews in Milestone A:** whether VOX provides a local preview (ONB-021).
5. **Hours suggestion from import:** whether an accepted hours suggestion should be offered as a one-click action in Settings (ONB-016).
6. **ONB-040 scope:** the document gives only the title "Pre-publish saved-scenario regression". Tests and acceptance criteria are empty until this is detailed.
7. **Demo config location (ONB-038):** the document does not say where the six demo configs are stored.
8. **Tasks with no detail in section 5:** ONB-041 is described from section 5.6 (crawl) and section 8 only. Its scope may need confirmation.
9. **Skipped dependency:** ONB-009 publish depends on the BE outbox table, which section 7 lists only for ONB-012, 013 and 015. Added in notes only, not in its dependency list.

## Task counts

41 tasks: Milestone A 37; Milestone B 4 (ONB-025, 036, 040, 041). Phase 4 holds 30 tasks.
