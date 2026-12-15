# 22 — MVP for the Upwork showcase

> **Superseded:** the product now targets beauty salons first. See [23-SALON-MVP.md](23-SALON-MVP.md). Items M1, M2 and M7 below are done.

The full plan (406 tasks, A1 alone 182 dev-days) is the product roadmap. This file cuts out the smallest slice that makes a convincing portfolio piece. Target: about 2–3 weeks of work, mostly reusing what already runs.

## What already works (no work needed)

From `PRODUCT_STATUS.md` and the audit: landing page with a streaming AI demo across six industries; sign-up and sign-in; workspace with conversations, leads (CSV export), appointments with an atomic overlap check; request link and inbox; customer self-booking with a reschedule/cancel link; embeddable AI receptionist chat (EN/FR); team roles and invitations; data export and retention. 455 tests pass.

## The one gap a client will notice

The AI receptionist **talks** about bookings but **cannot make one**. It hands the visitor a form. "An AI receptionist that books appointments" is the pitch, so this is the headline feature of the MVP.

## MVP scope

| # | Item | Why it matters for Upwork | Plan tasks it borrows from | Size |
|---|---|---|---|---|
| M1 | Commit the current code as the baseline | Nothing is in git yet; one mistake loses everything | AUD-001 | XS |
| M2 | AI tool calling: `check_availability`, `book_appointment`, `capture_lead`, `request_callback` | The headline: the AI books a real slot in chat, EN and FR | AI-005, AI-006, AI-008 (subset) | L |
| M3 | Safety rails: the AI may only book slots the code offered in that conversation; idempotent booking; confirmation before booking | Shows engineering maturity, not a toy | AI-008, L6 | M |
| M4 | Booked appointments and captured leads appear live in the owner dashboard with the linked chat | Closes the loop a viewer can see | BE-019/020 subset | S |
| M5 | One-click demo workspace with fictional seeded data ("Explore as owner") | A client can try it in 10 seconds without signing up | PRD-008 | S |
| M6 | Remove the legacy DentAi app from the build and UI | Cleaner product, ~60 % smaller bundle | AUD-012 area | S |
| M7 | LLM provider switch: Ollama locally, any OpenAI-compatible API when hosted | Needed for a public live link (only two call sites today) | AI-001 subset | S |
| M8 | Docker image + deploy recipe for the Lunex-only server | One command to host | SEC (deploy) subset | S |
| M9 | Tests: API-level journey test of the whole loop with a stubbed model, runs offline | Proof it works; nice to show in the repo | QA-012, QA-202 | M |
| M10 | Showcase assets: README with screenshots, 90-second screen recording script, Upwork portfolio text | What the client actually sees first | — | S |

## Explicitly out of the MVP

Real phone calls (Retell/Vapi), SMS/WhatsApp/email delivery, webhooks and integrations, billing, the frontend rewrite (router, TanStack Query, design system), Postgres, the `lunex/` package split. The Integrations section stays labelled "planned". These remain in the full plan.

## Order

M1 → M7 → M2 → M3 → M4 → M9 → M5 → M6 → M8 → M10. M6 and M5 can run alongside M2.

## Done means

On a fresh machine: `docker compose up`, open the site, click "Explore as owner", open the receptionist, type "Je voudrais un rendez-vous mardi matin", the AI offers real slots, the visitor confirms, the appointment appears in the dashboard with its transcript. The journey test passes offline in CI.
