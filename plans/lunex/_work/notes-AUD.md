# AUD notes (extracted from 01-REPOSITORY-AUDIT.md)

Source: `plans/lunex/01-REPOSITORY-AUDIT.md` §8 (task table), §5-§7 (layout, dependencies), §13-§14 (capability matrix, disagreements). Extraction only; no task was added beyond the 24 in §8.

## (a) Shared interfaces

- **Python package `lunex/`** at repo root (doc §5): `lunex/core/` (settings, db, clock, ids, security, ratelimit, errors), `lunex/auth.py`, `team.py`, `recovery.py`, `workspace.py`, `analytics.py`, `privacy.py`, `leads.py`, `intake.py`, `booking/` (availability pure, engine transactional, routes, manage), `receptionist/` (chat, providers/ollama, drafts), `router.py`. Created by AUD-015 and later.
- **Test seams** that other agents' tests will patch, moved in AUD-015/019 to core and receptionist: `DB`, `now`, `provider`, `reset_mailer`, `MODEL`. Rule: read by attribute (`clock.now()`), never `from x import now`.
- **Pytest markers**: `lunex` (29 tests), `legacy` (426 tests, removed by AUD-008). AUD-003.
- **Route inventory test** `tests/test_lunex_routes.py` (proposed name): 46 handlers, unchanged after AUD-015 to AUD-020. Other workstreams adding routes must update it.
- **Scripts/docs**: `scripts/check.sh` (AUD-002; runs pytest by marker, build, later ruff and lint), `docs/baseline.md`, `docs/tech-debt.md` (AUD-023), `docs/archive/`.
- **Env var prefix**: `LUNEX_*` and `VITE_LUNEX_*` (AUD-012). Lunex settings module (AUD-004) must not read legacy keys.
- **Baseline numbers** to preserve (audit RUN): pytest 455 passed in 9.59 s; Lunex 29; build 412 ms, 3,250 modules; JS 1.0 MB of which 634 kB legacy.
- **Events, components, endpoints**: none added by AUD. Endpoint paths are not enumerated per module in the doc, so `endpoints` is empty for AUD-016 to AUD-020; the AUD-014 inventory is the reference.

## (b) Requests to other workstreams

- **BE**: WAL mode and `busy_timeout` (S11; currently rollback journal, `timeout=5` only). Manage-link expiry (S9; key never expires). Error envelope `{error:{code,message,details}}` (S15). Real migration framework for schema 11-15 (S18), starting after AUD-015. Audit log (S10). Workspace 100-row truncation (S14). Session column rename to `token_digest` (§14 item 1, rename only, do not re-hash). Postgres exclusion constraint for the overlap guarantee (§1.7) at the Postgres move.
- **SEC**: proxy-header trust for rate limits (S5), `Secure` cookie default (S3), Origin check always on (S4), enumeration on register and invite (S7), email verification (S8), rate-limit breaker (S6).
- **AI**: async streaming provider (S13), cross-process model concurrency (S12), public chat 1 h expiry (S21).
- **FE**: react-router replaces the App.jsx fallback; move `lunexRequest` out of `LunexChat.jsx` into `web/src/api/`; i18n infrastructure (§1.9).
- **UX**: token set replacing legacy tokens in `index.css`; decision on the two script fonts (AUD-011 depends on it).
- **QA**: CI workflow that runs `scripts/check.sh` (§7). No CI exists today (S19).
- **INT**: none required by AUD tasks.

## (c) Conflicts and contradictions

Blueprint vs repository (doc §14, summarised):
1. Session token: blueprint says store a digest; code already stores `sha256(token)`. Migration must not hash again.
2. Manage-link expiry: blueprint says already implemented; it is not (S9).
3. Invite expiry: blueprint says 7 days; code uses 24 h.
4. Landing script fonts: blueprint says used; they are unused.
5. WAL: blueprint assumes WAL is on; DB runs in rollback journal.
6. Blueprint line references drift; tasks cite function names instead.
7. Lead status: blueprint says free text; API is a closed enum (New, Qualified, Contacted, Booked, Converted, Lost).
8. Cookie SameSite: blueprint says Lax; code is Strict. Changing to Lax weakens CSRF protection, so the Origin check must become always on.
9. Blueprint says leave `dentai/` alone; Lunex imports it, and the dev server is legacy. Doc recommends removal after tagging (decision D1).
10. Timestamps: BRIEF says UTC ISO-8601; blueprint 04 §17.3 says epoch seconds; code uses epoch integers. Doc recommends epoch in DB and ISO in API (decision D2).

Inside the audit doc (found while extracting):
- **Unused public assets count**: §1.4 says "28 files; 9 unused"; §1.11 says "27 files"; §1.8 lists 11 unused files (4 webp, 3 jpg, 2 ttf, 2 licence txt). AUD-011 follows the §1.8 list. Real count needs checking when AUD-011 runs.
- **Cross reference**: §1.4 points to "§1.7" for the unused assets; the list is in §1.8.
- **AUD-006 dependency**: §8 table says AUD-004; the §5 diagram draws AUD-002 to AUD-006. Table used.
- **AUD-014 order**: §12 puts AUD-014 before AUD-004, but AUD-014 depends only on AUD-003. Table dependencies used.
- **Gap, not assigned**: §5 target layout renames `api/lunex_server.py` to `app.py`; no AUD task does this. AUD-020 creates `router.py` but not `app.py`. Lead to assign (or leave `lunex_server.py` as the name).
- **Gap, not assigned**: §6 item 4 "drop legacy dependencies" is covered by AUD-009 and AUD-010, but the dev-only `httpx` is in AUD-009 only.
- **Test name**: §3/§13 writes `test_embedded_chat_uses_only_public_facts…` with an ellipsis; the full name must be confirmed in the repo when AUD-019 runs.
- **Missing per-task complexity**: §11 gives only totals (S×13, M×10, L×1). The doc does not map sizes to tasks, so `complexity` is "" for all 24. The lead should assign.
- **Missing per-task endpoints**: the doc does not list route paths by module, so `endpoints` is [] for AUD-016 to AUD-020 and most others.

## (d) Open decisions for the user

- **D1 (blocks AUD-005, AUD-007, AUD-008)**: keep DentAi as a second product, or tag and remove it? Default in the doc: tag `dentai-final` and remove. Removes 426 tests and about 60% of the JS bundle.
- **D2**: timestamp convention. Epoch integers in the DB and ISO-8601 with offset in the API (doc recommendation), or ISO everywhere (BRIEF)?
- **D3**: invite expiry, 24 h (code) or 7 days (blueprint)?
- **D4**: session cookie SameSite, Strict (code) or Lax (blueprint)? Lax needs the Origin check always on (SEC).
- **D5**: keep the two unused script fonts for marketing (UX decides; AUD-011 removes them by default).
- **D6**: confirm that `lunex/` sits at repo root (doc §5) rather than under `api/`.
- **D7 (execution gate)**: AUD-001 commits the whole untracked product to git on a branch and creates a tag. That is a repository change; it needs explicit user approval before it runs. The doc does not name the branch.
- **D8**: complexity sizes per task (see (c)).
- **D9**: whether `lunex_server.py` is renamed to `app.py` as §5 shows (no task owns it).
