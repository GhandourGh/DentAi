# Notes · QA (Agent 10)

## (a) Shared interfaces proposed or depended on

- `tests/support/` package: `clock` (wraps BE `clock.freeze()`), `ids`, `world` (multi-tenant builder, CLI `python -m tests.support.world --db path`), `factories` (reuses BE-005), `faults` (llm_down, llm_slow, llm_garbage, provider_timeout, smtp_down, db_locked, worker_dead), `fake_receiver`, `llm_stub` (Ollama-compatible, scripted by scenario id), `route_walker`.
- Pytest markers: unit, api, e2e, slow, ollama, nightly, flaky, legacy. Playwright tags: @smoke, @nightly.
- Needs from BE: route registry iterable (route, method, capability, tenant-scope flag) from SEC-004; test-only endpoint to freeze server clock, enabled only when `LUNEX_ENV=test`; `LUNEX_WORKER=inline`; OpenAPI snapshot file.
- Needs from AI: stub-compatible LLM URL setting (`LUNEX_LLM_URL`), eval harness entry `python -m receptionist.evals` with `--pack`, `--stub`, JSON result output and non-zero exit below thresholds.
- Budget files: `tests/perf/budgets.json`, `web/size-budget.json`. Quarantine: `tests/ci/quarantine.json`. Journey IDs J1-J14 used in test names and in draft-18.
- Scenario fixtures in `tests/support/llm_scripts/*.yaml`, one per E2E scenario.

## (b) Requests to other workstreams

- **SEC:** SEC-004 should own only the route registry (and make it importable); QA-004/005 implement the cross-tenant and role matrix tests. Close PRD-005 via QA-005.
- **BE:** expose registry data; frozen-clock test endpoint; `Idempotency-Key` behaviour documented for QA-006; stable error codes (`forbidden`, `slot_taken`, `slot_not_offered`, `open_lead_exists`, `invalid_transition`, retryable busy code).
- **FE (tasks not yet written):** `data-testid` convention only where role/label queries are insufficient; code-splitting per route (size budget); route manifest consumed by QA-017/018; no `waitForTimeout`-style flaky animations (respect reduced motion in test env: add `?motion=off` or media emulation).
- **AI:** eval harness must run without Ollama on a stubbed model for the PR subset (deterministic scorers, schema and guard fixtures); results JSON schema stable.
- **UX:** `/__ui` gallery stable for visual and axe baselines; UX-030 scripts invoked from the PR pipeline.
- **AUD:** `scripts/check.sh` (AUD-002) to call the same stages as QA-020; legacy tests under marker `legacy`; AUD-020/022 supply ruff and ESLint.
- **WF:** WF-035 uses QA-002 clock and QA-011 rig; WF-034 demo seed is reused by QA-028.
- **ONB:** ONB-039 and ONB-040 reuse QA-011 and QA-022 (no forks).
- **PRD:** specify limit behaviour at 80 and 100 percent usage (J12); route manifest data file; feature-status registry format for the dead-control crawler (QA-027).
- **INT:** INT-008 sink and INT-027 cases remain INT's; QA-008 supplies shared fake receiver.

## (c) Conflicts found

1. PRD-005 and SEC-004 both specify permission/cross-tenant matrix tests; QA implements one (QA-004/005). Needs lead to reassign ownership wording.
2. Dependency strings expect QA tasks named "test harness", "test infrastructure and CI test stage", "Playwright infrastructure and eval harness", "frozen-clock utilities and E2E harness". Mapping: harness = QA-001/QA-003; CI test stage = QA-020; Playwright infra = QA-011; eval harness CI = QA-022; frozen clock = QA-002; E2E harness = QA-011. The merger should rewrite those strings.
3. Brief says tasks 15-45; AI-028 owns the eval harness code while QA owns CI wiring (QA-022); boundary kept explicit.
4. Blueprint journeys assume phone calls; Milestone A tests use chat and simulated call.
5. BE-030 criterion "p50 under 400 ms" versus QA budget p95 400 ms (stricter); lead to confirm.
6. TEST_REPORT.md vs generated report (QA-024) - AUD should not hand-edit the numbers.

## (d) Open decisions for the user

- D-QA-1: approve new dev dependencies (Vitest, Testing Library, MSW, Playwright, axe, hypothesis, xdist).
- Where nightly runs: the developer Mac, a small self-hosted VM, or a rented GPU box (no purchase made here).
- Whether GitHub Actions (or another CI) is the CI host; none exists yet.
- Release gate strictness: block merge on PR eval subset failure (recommended) or warn only.
- Whether to keep legacy tests running in CI until `dentai/` removal (AUD D1) or move them to nightly.
- Who acts as reviewer for DoD item 14 in a solo setup.
