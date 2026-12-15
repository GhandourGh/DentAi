# Lunex product blueprint

Version 1 · 8 December 2026 · Research and design only. No application code was changed.

This blueprint sets the structure, pages, interactions, design system and technical direction for Lunex. Lunex is an AI receptionist for service businesses: it answers calls, qualifies leads, books estimate visits and hands the rest to people. An implementing agent should be able to build from it without inventing product structure.

| File | Contents (deliverable numbers from the brief) |
|---|---|
| [01-research-and-architecture.md](01-research-and-architecture.md) | 1 Executive summary · 2 Competitor research · 3 Visual reference library · 4 Product architecture · 5 Roles and permissions · 6 Sitemap and routes · 7 Navigation |
| [02-pages-and-design-system.md](02-pages-and-design-system.md) | 8 Page specifications · 9 Wireframes · 10 Component inventory · 11 Design system · 14 AI configuration · 20 Acceptance criteria |
| [03-journeys-and-experiences.md](03-journeys-and-experiences.md) | 12 User journeys · 13 Onboarding · 15 Caller experience · 16 Platform administration · 21 Usability tests |
| [04-technical-and-roadmap.md](04-technical-and-roadmap.md) | 17 Data model and technical recommendations · 18 MVP prioritisation · 19 Roadmap · 22 Open questions, risks and assumptions |

## How to read the labels

- **[DOC]**: the vendor's own help centre or documentation describes it. I read search summaries of those pages. I did not sign in to any product.
- **[3P]**: a third-party review, comparison page or tutorial. Treat it as weaker evidence.
- **[REPO]**: observed in this repository on 8 December 2026.
- **[REC]**: my recommendation. It is not a research finding.

## Read this first: the five decisions

1. **One record model, not five pages of duplicates.** A *Contact* has *Interactions* (calls, chats, forms). An interaction can open or update a *Lead*, create an *Appointment* and create *Tasks*. Calls, conversations, leads and customers are views of these records, not separate stores.
2. **The Inbox is the product.** Owners open Lunex to answer one question: what needs me now? The Home page answers it in five seconds and the Inbox lets them act on it.
3. **Buy the voice layer and own the business logic.** Use a managed voice platform (Retell first, Vapi as fallback) on a French number. Lunex keeps configuration, tools, records and notifications. Do not build real-time telephony with LiveKit or Pipecat as a solo developer, and do not run phone calls on the local 3B Ollama model.
4. **One live agent plus deterministic rules, then one post-call extraction.** The DentAi router, evaluator and semantic cache add latency and are not justified on a phone call. Keep the principle that rules decide safety, availability and transfers, and the model decides wording.
5. **Callers never get an account.** Phone, SMS or email confirmations and a signed *Manage booking* link cover every caller need. The repo already has the link.
