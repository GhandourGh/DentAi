# 11 · Testing strategy (QA)

Status: planning document, workstream QA. Evidence tags: **[REPO]** seen in this repo, **[RUN]** from the audit's test run, **[REC]** recommendation.

## 1. Current implementation assessment

- Baseline: **455 tests pass in 9.6 s, offline** [RUN, audit 1.2]. 426 (94 %) test the legacy DentAi dental agent; only **29 test Lunex**: `test_lunex.py` 20, `test_lunex_server.py` 6, `test_lunex_backup.py` 2, `test_lunex_mail.py` 1 [RUN].
- `tests/conftest.py` forces `DENTAI_MOCK=1`, blanks `GOOGLE_API_KEY`, patches `socket.socket.connect` to refuse connections, and has two autouse fixtures that redirect the legacy calendar, caches and cost logs [REPO]. Good offline discipline; the autouse fixtures are legacy-specific and would run for every Lunex test.
- Existing Lunex tests already cover, in small form: tenant isolation, concurrent booking with a ThreadPool, rate limiting, team and recovery, privacy, retention and public chat [REPO, audit]. These are the seeds for QA-004, QA-006 and QA-025; they must keep passing during the strangler migration (BE-035 route-parity test).
- `pytest.ini` is two lines (`testpaths = tests`, `pythonpath = .`); no markers, no timeout, no coverage, no parallelism [REPO].
- **No frontend tests at all**: `web/package.json` has no Vitest, Testing Library or Playwright; there is no lint step either [REPO, audit]. The web build passes (412 ms).
- `eval/` is a legacy dental eval (`run_eval.py`, `retrieval_eval.py`, 58-message development set, held-out set "not written yet") [REPO eval/README.md]. Its method (Wilson intervals, "fallback must be 0 %") is worth reusing; its content is not.
- `TEST_REPORT.md` is hand-written and stale (449/442 versus 455 real) [REPO].
- No CI configuration exists in the repo (no `.github/`) [REPO, audit]; SEC-037 plans security gates and expects a QA "test stage".

## 2. Relevant repository files

`pytest.ini`, `tests/conftest.py`, `tests/test_lunex*.py`, `tests/test_*.py` (legacy), `eval/README.md`, `eval/run_eval.py`, `TEST_REPORT.md`, `web/package.json`, `web/vite.config.js`, `scripts/check.sh` (planned by AUD-002). Blueprint: `reports/lunex-blueprint/03-journeys-and-experiences.md` (section 12 journeys, section 21 usability tests).

## 3. Existing functionality to preserve

- The offline guarantee (no test reaches the network or Ollama by accident) stays the default for every PR-time test.
- The 29 Lunex tests keep running unchanged until each is superseded by a named task (ported, not deleted).
- Legacy tests stay runnable under marker `legacy` until AUD removes `dentai/`; they are excluded from the Lunex coverage ratchet and from Milestone A exit criteria.
- Wilson-interval reporting from `eval/` is the reporting style the AI eval CI wiring uses.

## 4. Missing functionality

Frontend unit tests, browser E2E, accessibility and responsive automation, performance budgets, CI, generated tenant and permission suites, deterministic LLM stub, fault injection, webhook idempotency tests, migration and OpenAPI gates, eval CI wiring, a Definition of Done enforced by tooling, usability test kit.

## 5. Tool choices

| Need | Tool | Why | Cost |
|---|---|---|---|
| Backend unit, API, integration | **pytest + httpx** (`httpx.AsyncClient` with `ASGITransport` for async paths, FastAPI `TestClient` for sync) plus xdist, timeout, randomly, hypothesis | Already in use; httpx is the FastAPI-recommended client; real SQLite file DBs per test | none |
| Frontend units and components | **Vitest + Testing Library + user-event + jest-dom + MSW** | Same Vite pipeline as the app (Vite 8), no Babel config, fast; MSW mocks the network so components are tested against the real client code | dev deps only (decision D-QA-1) |
| End-to-end | **Playwright** (Chromium on PR; Firefox and WebKit nightly) | Multi-browser, mobile emulation, traces, auto-waiting, storage state per role, first-class `@axe-core/playwright` | dev deps |
| Accessibility | **axe-core via @axe-core/playwright** + `eslint-plugin-jsx-a11y` (already proposed by UX) + keyboard scripts | Automated catch of about 30-40 % of WCAG issues; keyboard and focus tests cover the rest; manual screen-reader pass before pilot | dev deps |
| Performance | pytest benchmark scripts on a seeded DB, Vite bundle stats size check, Lighthouse CI | Cheap, deterministic enough for budgets | dev deps |
| Load (Milestone B) | Locust (Python, consistent stack) or k6 | One run before pilot | dev only |
| AI quality | The AI plan's eval suite (AI-028 to AI-032); QA only wires it | Not redesigned here | n/a |

Decision D-QA-1 (new dev dependencies, subject to the same user decision as UX D-UX-*): vitest, @testing-library/*, msw, @playwright/test, @axe-core/playwright, pytest-xdist, pytest-timeout, pytest-randomly, hypothesis, coverage. None ship in the production bundle.

## 6. Test pyramid

```mermaid
flowchart TB
  E["E2E journeys (Playwright): ~25 specs, 14 journeys x desktop+mobile  ~8 %"]
  I["API and integration (pytest+httpx, real SQLite files): generated isolation and permission suites, concurrency, webhooks, faults  ~30 %"]
  U["Unit (pytest, Vitest): rules, normalisers, state machines, components  ~62 %"]
  E --- I --- U
  AI["AI eval packs: separate axis, scored statistically, not part of pyramid counts"]
```

Rules: a behaviour is tested at the lowest layer that can observe it. Business rules (stage machine, assignment, availability, guard, retention) are unit-tested exhaustively. HTTP contracts, RBAC, tenancy, idempotency and atomicity are API-level. Only whole journeys and browser-only concerns (focus, layout, keyboard) are E2E. E2E asserts data as well as UI (API read-back, outbox event, audit row) so a passing UI over a wrong write fails. Numbers are targets [REC] and are reported by QA-024.

## 7. Proposed architecture

```mermaid
flowchart LR
  subgraph PR["Every PR (offline, under 10 min)"]
    L[ruff + eslint] --> U[pytest -n auto + Vitest]
    U --> G[Generated suites: tenant, permission, migration, OpenAPI, SQL guard]
    G --> B[web build + size budget]
    B --> S[Playwright smoke desktop+mobile on LLM stub]
    S --> A[AI eval PR subset on stub]
    A --> X[security scans: gitleaks, pip-audit, npm audit]
  end
  subgraph NIGHT["Nightly (self-hosted, Ollama)"]
    N1[Full eval packs on pinned real model k=3] --> N2[3-browser x full viewport matrix]
    N2 --> N3[full axe scan, Lighthouse, API benchmarks]
    N3 --> N4[concurrency x100, restore drill, mutation sanity]
  end
  PR -->|main merged| NIGHT
```

Shared support code lives in `tests/support/` (clock, ids, world, factories, faults, fake receiver, LLM stub, route walker) and `e2e/fixtures/`. The single "world" builder (QA-003) feeds pytest and Playwright so both suites see identical data.

## 8. Tenant-isolation suite (QA-004)

Principle: **every route x every foreign context**. A route walker reads the route registry owned by SEC-004 (the registry is the contract; a route not in it fails the build). For each route that takes or returns tenant data:

| Case | Setup | Expected |
|---|---|---|
| T1 foreign id | session of workspace B, entity id from A | 404, error envelope identical to a nonexistent id |
| T2 wrong prefix | session of A on `/w/{B}/...` | 404 (no membership leaks existence) |
| T3 list leakage | seeded marker strings in A, list/search/export as B | zero marker hits |
| T4 write attempt | PATCH/DELETE/POST-referencing A ids as B | 404 and A row unchanged (hash compare) |
| T5 operator | platform operator without support grant | 404 on tenant routes |
| T6 anonymous | no cookie | 401 |
| T7 capability tokens | public chat session id, manage key, ICS token, API key, invitation token of A used against B | 404, never a different tenant's data |
| T8 side channels | SSE stream, global search, CSV export, webhook replay, notification list, audit log | no foreign rows or ids |
| T9 background | jobs, extraction, reminders, retention enumerate only own workspace (run job with two workspaces, assert per-workspace counters) | no cross-write |

Complements, not replaces, SEC-003 (static SQL guard) and the repository layer's scoped base (BE-002). A quarterly mutation sanity check (remove one `workspace_id` filter on a scratch branch, suite must fail) is part of the nightly job.

## 9. Permission-matrix suite (QA-005)

Generated from the PRD capability catalogue (PRD-001, one data file) and the route registry (SEC-004): `expected(role, route) = capability(route) in catalogue[role]`. Roles: owner, admin, staff, anonymous, platform operator. Per route, assert 403 `forbidden` when not held, and not-403 when held (using a valid payload factory; validation errors count as "reachable"). Special rows: owner-only actions (workspace deletion, ownership transfer, owner role changes, billing) denied to admin; staff scoping (PRD-006: mine plus unassigned) tested on Home, Inbox, Leads, Calendar; role change and member removal take effect on the next request and revoke sessions; invitation role escalation attempts fail (invite as owner by admin). The suite also emits `docs/permission-matrix.md` so drift between catalogue, registry and tests is visible in review. This is the artefact PRD-005 and SEC-004 ask for; **QA owns the generated tests, SEC-004 owns the registry, PRD-001 owns the catalogue** (see conflicts).

## 10. Booking concurrency tests (QA-006)

Real file DB with WAL, threads and a multiprocessing variant (SQLite lock behaviour differs across processes). Cases: N=20 parallel bookings for one capacity-1 slot gives exactly 1 success; capacity-2 group; buffer overlap across appointment types; staff vs public race; reschedule into a slot being booked; cancel then rebook race; same `Idempotency-Key` replayed concurrently gives one appointment and the same confirmation code; forged or expired offered-slot token (AI-005/006) rejected; SQLITE_BUSY maps to a typed retryable error. After every test an invariant checker verifies: no overlapping confirmed appointments beyond capacity, each appointment has exactly one `appointment.booked` event, no orphan reminders. Each race is repeated 25 times per CI run.

## 11. Dedupe and idempotency suites (QA-007, QA-008)

**Contacts and leads (QA-007).** French phone variants (`+33 6 12 34 56 78`, `06 12 34 56 78`, `0033…`, dots, Unicode digits), email case and plus-tags, same person via chat then call then form, shared landline not auto-merged, hidden caller id, merge and unmerge, 20 concurrent `resolve_or_create` produce one contact, repeat caller within the window updates the open lead (409 `open_lead_exists` on manual duplicate), returning-customer policy (WF-015). Hypothesis property: normalisation idempotent.

**Webhooks (QA-008).** Outbound: fake receiver returns 200/500/timeout/410/slow; assert backoff schedule on frozen clock, Standard Webhooks signature verification with reference code (INT-005), stable event id and delivery id across retries, dead letter after the schedule, circuit breaker open and half-open, rotation overlap, replay, per-workspace fairness. Inbound (voice provider and tool gateway): same signed event three times gives one interaction, one appointment and one task; stale timestamp and bad signature rejected; out-of-order events converge; duplicate tool invocation id uses `tool_invocations` (decision L6); 2.5 s gateway fallback creates exactly one callback task. INT-027 keeps provider-specific cases; QA-008 owns the shared fake receiver and cross-cutting invariants.

## 12. Failure recovery (QA-009)

| Fault | Injection | Expected |
|---|---|---|
| LLM down | stub refuses connection / kill Ollama (nightly) | degraded reply, limited-assistant form, callback task within 15 s (AI-023), owner notified |
| LLM slow or garbage | stub delay / invalid tool JSON | turn timeout, one repair attempt, safe fallback, no tool executed from invalid JSON |
| Provider timeout (voice, SMS, email) | fake provider sleeps | typed result, retry per policy, in-app notification remains, failure event and alert (VOX-031) |
| DB locked | second connection holds write lock | bounded retry then retryable 503-class envelope, no partial rows |
| Crash mid-transaction | exception between state change and outbox write | both or neither committed |
| Worker dead | no heartbeat | `/readyz` degraded, API inline mode still works, jobs resume without duplicates after restart |
| Clock skew / DST | frozen clock | reminders and business hours correct |
| Any failure | | no stack trace, secret or PII in response or logs; UI state visible (banner, retry) |

## 13. Essential journey scenarios (given / when / then)

Scenario IDs J1 to J14 map to blueprint sections 12.1 to 12.13 and 15.5. In Milestone A the "call" channel is the simulated/browser test call (VOX-007/008) or chat; Milestone B repeats J2 to J4 on the real provider path (QA-030). Language: run each scenario in French; J2 and J6 also in English.

**J1 Owner creates account and activates (12.1; ONB-019 to ONB-035, ONB-039)**
- Given a visitor with no account on the landing page. When they sign up, pick "Déménagement", accept the imported/template content, edit the greeting, and run the test console. Then the workspace exists, one owner membership, the draft is valid, the first test conversation completes within 10 minutes of scripted time and within the ONB-039 step budget, the go-live checklist shows channels not connected as such, activation publishes version 1 and Home shows the receptionist as live.

**J2 Customer asks for a quote (12.2; AI-019, AI-016)**
- Given a published receptionist. When a customer opens the public chat and asks for a quote in French, Then the AI discloses it is an AI, asks the template's qualification questions in order, never invents a price absent from knowledge, and a contact plus an interaction exist.

**J3 AI creates the lead (12.3; AI-010, AI-022, WF-013, WF-014)**
- Given J2 answers collected. When the conversation ends. Then one open lead exists for the contact and service, qualification score and band are set, the extraction job writes a summary, an event `lead.created` is in the outbox, and a repeat call from the same number updates the same lead.

**J4 AI schedules an estimate visit (12.4; AI-005, AI-006, BE-019)**
- Given available slots. When the customer picks an offered slot and confirms. Then exactly one appointment (status per policy: `confirmed` or `requested`) exists, a confirmation code and manage link are issued, a confirmation email is captured by Mailpit, the slot disappears for the next customer, and the staff calendar shows it. A slot not offered by the tool is refused.

**J5 Staff follow-up (12.5; BE-016, BE-022, WF-018 to WF-021)**
- Given a new lead assigned to Sam. When Sam opens it on a 390 px phone, taps call, adds a note, and moves the stage. Then the note is saved, the stage transition is legal, the follow-up task is completed or rescheduled, the timeline shows all three, and the owner Home no longer lists it as needing attention.

**J6 Question the AI cannot answer (12.6; AI-013, WF-025, WF-026)**
- Given no FAQ about storage. When a customer asks about "garde-meuble". Then the AI says it does not know and offers a callback, a knowledge gap appears in the Inbox. When the owner adds an FAQ from that item and publishes, Then a new conversation answers from it and the gap is resolved.

**J7 Escalation to a human (12.7; WF-024, AI-012)**
- Given an urgent keyword rule. When a caller reports an emergency. Then the safety script comes first, a simulated transfer is recorded (labelled "not connected" in A), an urgent task due now exists, the owner is notified in app and by email, and failed transfer leaves a callback task.

**J8 Owner updates business information (12.8; ONB-026 to ONB-034, ONB-040)**
- Given a live receptionist. When the owner changes the price to 180 EUR, tests it in the console, and publishes. Then the history shows a human-readable diff, the pre-publish regression runs, new conversations quote 180, in-flight conversations keep their version, and restoring the old version works.

**J9 Manager reviews AI performance (12.9; BE-030)**
- Given seeded interactions. When the manager opens analytics for the week. Then the visits-booked number equals the count in the DB, metric definitions are shown, and the 15 s handled-call threshold (decision L10) is applied.

**J10 Invite a new employee (12.10; BE-009, BE-013)**
- Given an admin. When they invite Sam with role Staff, and Sam accepts from the email link. Then Sam sees only Staff capabilities, cannot open Team or billing routes by URL (forbidden page), the invitation token cannot be reused, and an audit row exists.

**J11 Technical failure (12.11; AI-023, VOX-031)**
- Given a live receptionist. When the model becomes unavailable mid-run. Then the customer sees the limited-assistant form, a callback task is created within 15 s, the owner sees an alert, and service recovers automatically when the model returns.

**J12 Usage limit reached (12.12; BE-034, SEC-019)**
- Given a workspace near its monthly allowance. When usage crosses 80 % and 100 %. Then the meter and notifications behave as the PRD defines, new conversations follow the defined limit behaviour (no silent drop: callers are offered a callback), and counts match the ledger rollup.

**J13 Customer data deletion (12.13; SEC-014, SEC-016)**
- Given a contact with interactions, lead, appointment, tasks, notes. When the owner erases the contact after exporting. Then all linked rows are gone (registry-verified), the UI states what is retained and why, `contact.erased` is emitted once, search finds nothing, and webhook payloads no longer hydrate that contact.

**J14 Caller manages a booking (15.5; BE-020, SEC-011)**
- Given a confirmation email with a signed link. When the caller reschedules then cancels from a phone. Then only offered slots can be chosen, capacity is re-checked, confirmations are sent, an expired or tampered link shows a neutral message with no personal data, and a link from workspace A cannot touch B.

Usability scenarios (section 21 of the blueprint) are not automated; QA-028 prepares the kit.

## 14. Performance budgets [REC]

| Area | Budget | Where measured |
|---|---|---|
| Inbox list (10k interactions, 1 workspace) | p95 ≤ 400 ms | QA-019 benchmarks |
| Home aggregate | p95 ≤ 500 ms | QA-019 |
| Availability query | p95 ≤ 250 ms | QA-019 |
| Booking write | p95 ≤ 300 ms | QA-019 |
| Global search | p95 ≤ 300 ms | QA-019 |
| Tool gateway fallback | ≤ 2.6 s (budget 2.5 s, VOX-005) | QA-008 |
| SSE event to browser | ≤ 2 s | E2E |
| Chat first token, stub | ≤ 300 ms; real warm local model ≤ 3 s | PR / nightly |
| Initial JS app shell | ≤ 200 KB gzip; landing ≤ 150 KB; lazy route ≤ 100 KB | Vite stats, PR |
| Landing and public booking, mobile throttled | LCP ≤ 2.5 s, CLS ≤ 0.1, TBT ≤ 200 ms | Lighthouse CI, nightly |
| PR pipeline | ≤ 10 min p90; unit+API ≤ 4 min; Vitest ≤ 60 s | CI |
| Pilot load (B) | 25 concurrent chats + 5 simulated calls, zero 5xx, budgets hold | QA-029 |

Budgets live in one file (`web/size-budget.json` and `tests/perf/budgets.json`); raising a number needs a labelled PR.

## 15. Responsive viewports (QA-017)

Matrix: 360x740, 390x844, 768x1024, 1024x768, 1440x900; light and dark; FR and EN; pseudo-locale (+35 % string length). PR: 390 and 1440 on six key routes. Nightly: all manifest routes (PRD-002) at all sizes. Checks: no horizontal overflow, primary action reachable, 44 px touch targets, MobileTabBar below breakpoint, tables degrade to cards, drawers to sheets, 130 % text zoom without clipping. Visual baselines for `/__ui` and eight key pages with a 0.2 % diff threshold.

## 16. Accessibility (QA-018)

Target WCAG 2.2 AA. Every route and every open overlay state is axe-scanned in both themes and languages, including the public chat widget and manage-booking page. Keyboard-only scripts for login, inbox triage, booking, publish, accept invitation; visible focus, no traps, skip link, live-region error announcements, reduced-motion respected. Zero serious/critical violations; any allowlisted item carries owner and expiry. Contrast is guarded earlier by UX-030. Manual screen-reader pass (VoiceOver) before pilot is a checklist item, not automated.

## 17. CI: per PR versus nightly

| | Every PR | Nightly (main) | Pre-release |
|---|---|---|---|
| Lint, unit, API, generated suites, migrations, OpenAPI | yes | yes | yes |
| Vitest, build, size budget | yes | yes | yes |
| Playwright | smoke (@smoke), Chromium, desktop + mobile | full journeys, Chromium + Firefox + WebKit, all viewports | + usability dry run |
| AI evals | PR subset on LLM stub (< 2 min) | all packs on real Ollama model, k=3 | + voice parity (AI-035) |
| A11y | axe on smoke routes | full scan | + manual VoiceOver |
| Performance | bundle size only | benchmarks, Lighthouse | load/soak (B) |
| Security scans | gitleaks, pip-audit, npm audit | + mutation sanity, ZAP baseline weekly | SEC-042 |

**How Ollama-dependent tests run.** PR jobs never need Ollama: the deterministic stub (QA-012) speaks the same API, so the real runtime, tools, guard, DB and UI execute and only the model's choices are scripted. Real-model tests carry marker `ollama`/`nightly`, run on a self-hosted runner where Ollama is installed, the model is pinned by digest (AI-026), warmed before the run, one model test at a time. If Ollama is unreachable the job reports **skipped-infra** (never green) and alerts after two consecutive nights. Developers run `pytest -m ollama` locally; it auto-skips with a visible reason. Wording quality is only ever judged by the eval packs, never by unit tests.

## 18. AI eval suite: harness and CI wiring only (QA-022)

QA does not design scenarios (AI-029 to AI-032 own content, AI-033 owns thresholds). QA: (a) runs the harness (`python -m receptionist.evals`) in the PR subset and nightly jobs, (b) stores result JSON, appends a trend file, reports per-pack pass rate and delta versus last green main, (c) makes exit codes gate merges (PR subset) and release (nightly), (d) guarantees the ONB-040 pre-publish regression calls the same entry point, (e) never retries a failing scenario to green; variance across k=3 repeats flags flaky scenarios, which are quarantined under the QA-024 rules with an owner.

## 19. Definition of Done (inherited by every implementation task)

A task is done only when all applicable points hold (QA-026 automates those marked [auto]):

1. Acceptance criteria of the task each have a passing automated test, named in the PR.
2. New or changed logic has unit tests; new endpoints have API tests for success, validation error, and error envelope shape.
3. Every new route is in the route registry with a capability; the tenant and permission suites pass [auto].
4. Every new tenant table has `workspace_id`, is in the SQL guard list and the world fixture, and a migration test from the v10 fixture exists [auto].
5. Every new endpoint or change updates the OpenAPI snapshot [auto].
6. Every new user-facing string exists in French and English; no hard-coded text [auto].
7. Every new UI surface has loading, empty, error and success states, works at 360 px and 1440 px, in light and dark, and is keyboard-operable; axe reports no new serious violation [auto].
8. Every new domain event has a JSON Schema and an outbox test; every state-changing action writes an audit row where the catalogue requires it.
9. Failure path tested: the dependency down or slow case behaves as section 12.
10. No secret, token or personal data in logs, errors, fixtures or committed files [auto: gitleaks, PII scan].
11. Feature honesty: anything not connected or simulated is labelled in the UI and listed in the feature-status registry (PRD-004); no dead controls.
12. Lint, type, full PR pipeline green; coverage ratchet not lowered; no new quarantined test.
13. Docs: API and config changes noted in the relevant plan doc or runbook; tasks.json status updated.
14. Reviewed: one reviewer (or self-review checklist for a solo founder) confirmed items 1 to 13.

## 20. Implementation tasks

| ID | Title | Priority | Milestone | Dependencies |
|---|---|---|---|---|
| QA-001 | Pytest foundation: Lunex-first layout, markers, offline guard, coverage config | P0 | A | AUD-002, BE-005 |
| QA-002 | Deterministic time, ids and randomness helpers | P0 | A | BE-003, QA-001 |
| QA-003 | Test world fixture: workspaces, roles, contacts, calendars | P0 | A | BE-005, BE-007, QA-001 |
| QA-004 | Tenant-isolation suite: every endpoint x foreign workspace | P0 | A | QA-003, SEC-004, BE-007, BE-004 |
| QA-005 | Permission-matrix suite generated from the PRD capability catalogue | P0 | A | PRD-001, BE-007, QA-003, SEC-004 |
| QA-006 | Booking concurrency and double-booking tests | P0 | A | BE-019, BE-020, QA-003, QA-002 |
| QA-007 | Contact and lead dedupe test suite | P1 | A | BE-011, WF-012, WF-014, QA-003 |
| QA-008 | Webhook retry and idempotency suites (inbound and outbound) | P0 | A | INT-005, INT-008, VOX-005, VOX-006, SEC-023, QA-002 |
| QA-009 | Fault-injection harness and failure-recovery suite | P0 | A | AI-023, BE-025, VOX-005, QA-001 |
| QA-010 | Frontend unit and component testing: Vitest + Testing Library + MSW | P0 | A | UX-001, AUD-022 |
| QA-011 | Playwright infrastructure: servers, auth states, projects, traces | P0 | A | QA-003, QA-001, SEC-001, FE:app shell and routes |
| QA-012 | Deterministic LLM stub server (Ollama-compatible) for PR-time E2E | P0 | A | AI-002, AI-017, QA-001 |
| QA-013 | E2E journeys 1: onboarding, test console, activation, chat to lead to booking, staff follow-up | P0 | A | QA-011, QA-012, ONB-019, ONB-023, ONB-035, AI-019, BE-016, BE-018, BE-020, FE:Inbox and Lead pages |
| QA-014 | E2E journeys 2: unknown question, escalation, business-info update, publish | P0 | A | QA-013, WF-026, WF-024, ONB-009, ONB-034, ONB-040 |
| QA-015 | E2E journeys 3: analytics review, invite, failure, usage limit, erasure | P1 | A | QA-014, BE-030, BE-009, SEC-014, BE-034, AI-023 |
| QA-016 | E2E public manage-booking page and caller-facing flows | P1 | A | QA-011, BE-020, SEC-011, VOX-012 |
| QA-017 | Responsive viewport matrix and visual regression | P1 | A | QA-011, UX-027, UX-016, FE:Home, Inbox, Calendar pages |
| QA-018 | Accessibility suite: axe, keyboard journeys, reduced motion, screen-reader names | P1 | A | QA-011, UX-028, UX-030, FE:app shell and routes |
| QA-019 | Performance budgets and benchmark harness | P1 | A | BE-030, BE-016, BE-020, QA-003, FE:code-splitting |
| QA-020 | PR CI pipeline: stages, caching, sharding, required checks | P0 | A | QA-001, QA-010, SEC-037, AUD-020 |
| QA-021 | Nightly pipeline including Ollama-backed tests and full browser matrix | P1 | A | QA-020, QA-012, QA-022, AI-026 |
| QA-022 | AI eval harness CI wiring, thresholds and trend tracking | P0 | A | AI-028, AI-029, AI-030, AI-031, AI-033, QA-012 |
| QA-023 | Migration, OpenAPI snapshot and schema-drift gates | P0 | A | BE-005, BE-004, QA-020 |
| QA-024 | Flaky-test policy, quarantine and test reporting | P2 | A | QA-020, QA-001 |
| QA-025 | Privacy and logging verification: PII-in-logs scan and erasure completeness | P1 | A | SEC-012, SEC-014, SEC-013, QA-003 |
| QA-026 | Definition-of-Done enforcement: PR template, DoD checker, CODEOWNERS | P0 | A | QA-020, AUD-002 |
| QA-027 | Milestone A exit showcase smoke test | P1 | A | QA-013, QA-014, QA-015, QA-018, QA-019, PRD-008, PRD-009 |
| QA-028 | Usability test kit and results protocol (blueprint section 21) | P2 | A | WF-034, ONB-038, PRD-008 |
| QA-029 | Load and soak test for pilot readiness | P2 | B | QA-019, SEC-035, VOX-036, QA-021 |
| QA-030 | Milestone B provider contract and canary test pack | P2 | B | VOX-018, VOX-035, VOX-010, QA-008 |

Details per task are in `plans/lunex/_work/tasks-QA.json` (30 tasks: 28 in Milestone A, 2 in B).

## 21. Risks and blockers

| Risk | Mitigation |
|---|---|
| Suites are generated from registry and catalogue that do not exist yet (SEC-004, PRD-001, BE-007) | QA-004/005 start with a stub registry read from FastAPI's router; swap to the real registry when it lands; phase 1 ordering below |
| FE tasks do not exist yet; E2E dependencies use `FE:` placeholders | Lead to map FE IDs into QA-011, QA-013, QA-017 to QA-019 |
| Self-hosted Ollama runner availability and speed | Stub covers PR; nightly marks skipped-infra visibly; small pinned model |
| Flaky browser tests erode trust | Data-based assertions, no sleeps, per-file clean DB, quarantine policy with expiry (QA-024) |
| SQLite concurrency tests differ between thread and process modes | Both variants run; process variant nightly if too slow |
| New dev dependencies need user approval (D-QA-1) | Listed as open decision; Playwright and Vitest are the only ones without a substitute |
| 94 % of today's tests are legacy; the coverage number is misleading | Ratchet applies to `lunex/` only; legacy under marker until AUD removes it |
| Solo-founder review capacity | DoD item 14 allows self-review checklist; automation carries the rest |

## 22. Acceptance criteria (this workstream)

1. `scripts/check.sh` and the PR pipeline run identical stages and complete in under 10 minutes p90, offline.
2. Tenant suite: 0 leaks across all registered routes; a route missing from the registry fails CI.
3. Permission suite: every endpoint is 403 for roles lacking the capability and reachable for roles holding it; generated from the catalogue.
4. Booking races: 0 double bookings in 25 repetitions of each race.
5. Webhooks: replay three times gives one effect; dead letter after schedule.
6. Faults: LLM down yields degraded reply plus callback task within 15 s; DB locked yields no partial writes.
7. Journeys J1 to J14 pass on desktop and mobile; the showcase smoke passes five consecutive nightly runs.
8. Zero serious/critical axe violations on every route; zero overflow at 360 px.
9. All performance budgets in section 14 pass on the reference runner.
10. The AI eval harness gates PR (subset) and nightly (full); thresholds only change by labelled PR.
11. Definition of Done in section 19 is on the PR template and checked by tooling.
12. Quarantine list empty at Milestone A exit; `TEST_REPORT.md` generated, not hand-written.

## 23. Estimated complexity

30 tasks: S x3, M x15, L x12 (about 36 engineer-days if serial; much of it parallel to feature work). Heaviest: QA-004, QA-005, QA-006, QA-008, QA-009, QA-011, QA-013 to QA-015, QA-017 to QA-019.

## 24. Recommended implementation order

1. **Phase 1 (with BE foundation):** QA-001, QA-002, QA-003, QA-010, QA-020, QA-023, QA-026, then QA-004 and QA-005 as soon as SEC-004/BE-007 land. These make every later task's DoD enforceable.
2. **Phase 2:** QA-006, QA-007, QA-008, QA-011, QA-012.
3. **Phase 3:** QA-009, QA-013, QA-014, QA-016, QA-021, QA-022, QA-024.
4. **Phase 6 to 7:** QA-015, QA-017, QA-018, QA-019, QA-025, QA-027, QA-028; Milestone B: QA-029, QA-030.

Feature tasks should merge only with the suites that exist at that time; later suites must pass for all earlier features from the day they land (this is why isolation and permission come first).

## 25. Disagreements with the blueprint

- Blueprint section 21 defines usability tests only; it specifies no automated quality gates. This plan adds them and treats the usability pass bar as a release criterion, not a CI check.
- Blueprint journey 12.2 to 12.4 assume a phone call; Milestone A has no real telephony, so the automated scenarios use chat and the simulated call, with B repeating them on the provider path. No contradiction in intent.
- Overlap, flagged for the lead: PRD-005 and SEC-004 each describe a permission/cross-tenant matrix test. QA-004 and QA-005 are the single implementation of both; SEC-004 should own only the route registry and PRD-005 should be closed by QA-005.
