# 01 · Research and architecture

[← Index](README.md)

## 1. Executive summary

**Product.** Lunex answers a service business's phone when nobody else can. It speaks French or English and says up front that it is an AI. It answers from the business's own facts, collects what a quote needs and books an estimate visit or a callback. It transfers urgent calls to a person. Every call ends as a short, actionable record that a person can follow up in under a minute.

**Who pays and why.** The owner of a 1–20 person moving company, garage, home-services firm, wedding venue or estate agency. They pay to stop losing jobs to unanswered calls. Earlier repo research ranks small French movers first and puts the market entry price at about €79–€149 a month excl. VAT ([reports/AI receptionist sectors France.md](../AI%20receptionist%20sectors%20France.md)). The value they can see is **leads captured and visits booked**. AI sophistication is not.

**Where the repo is today [REPO].** The repo already has a working multi-tenant base: owner, admin and staff roles, invitations, password recovery, tenant-scoped SQLite, leads with CSV export, appointments with atomic overlap checks, a public request link, self-booking, signed manage-booking links, an embeddable text chat, retention, export, backup and restore, and readiness probes. It has no telephony, SMS, outbound email notifications (except password reset), contact model, task model, receptionist versioning or billing. The workspace is a single 433-line component with tab buttons: Overview, Activity, Business setup, Requests, Leads, Appointments, Conversations, Playground and Team.

**What changes.**

| Today | Blueprint |
|---|---|
| 9 flat tabs, settings mixed with work | 5 work destinations (Home, Inbox, Leads, Calendar, Contacts) + Receptionist + Settings |
| Requests, Conversations and Leads stored separately | Contact → Interaction → Lead / Appointment / Task |
| Text chat on a local model | Phone first through a managed voice platform. Text chat stays as a secondary channel |
| "Business setup" free-text knowledge | Guided receptionist editor with draft and publish, test calls and version history |
| Landing in dark charcoal and ember, workspace reusing landing panels | Light, quiet app UI that keeps DM Sans and the ember accent, with a dark theme derived from the landing page |

**The smallest product that delivers the full experience (P0).** It covers sign-up, industry template, website import, test call in the browser, French number with forwarding, live calls, post-call summary and lead, estimate booking with SMS/email confirmation, transfer and callback tasks, Inbox, Leads, Calendar, Contacts, team invites, notification email/SMS, usage meter, Stripe billing, an operator console and GDPR erasure. Everything else waits for paying pilots. See [04 §18](04-technical-and-roadmap.md#18-mvp-feature-prioritisation).

## 2. Competitor research

**Method and limits.** Between 7 and 8 December 2026 I ran web searches against official help centres and documentation, and against third-party reviews where no official page surfaced. I had search summaries of those pages. **I did not sign in to any product, did not open any app screen and did not view screenshots.** Layouts below are as the vendors document them. Mobbin, Pageflows, Dribbble, Behance and Figma Community galleries need accounts or are image-only, and did not surface in search. They are listed as inaccessible in §3.

### 2.1 AI voice-agent platforms (developer-facing)

| Product | Verified observation | Complexity to avoid | Adopt for Lunex |
|---|---|---|---|
| **Retell AI** · [session history](https://docs.retellai.com/features/session-history) · [post-call analysis](https://docs.retellai.com/features/post-call-analysis) · [knowledge base](https://docs.retellai.com/build/knowledge-base) | [DOC] Call History can be filtered by status, outcome, sentiment, duration and analysis fields. The call-detail panel has recording playback, Conversation Analysis, Summary, and tabs for transcript, data, detail logs and packet capture. Phone numbers are partly masked. Analysis can be rerun and backfilled. The knowledge base can auto-crawl a URL path every 24 h (sitemap dialog with "Auto add future page"). With auto-refresh on, Drive, OneDrive and Notion sources re-sync every 24 h. | Packet capture, detail logs and agent versions are developer tools. A garage owner should never see them. | The detail-panel order (play, analysis, summary, transcript). Filters on outcome, not on sentiment. Masked numbers in lists. Website crawl as the knowledge on-ramp. **Leading candidate for P0; a 20-call French test against Vapi decides** ([04 §17.4](04-technical-and-roadmap.md#174-voice-and-telephony)). |
| **Vapi** · [debugging](https://docs.vapi.ai/debugging) · [call logs](https://docs.vapi.ai/observability/logs/call-logs) | [DOC] "Talk to Assistant" tests in the browser with a live transcript and tool results, without a phone network. Logs cover transcripts, recordings, analysis, latency and cost. Individual tools can be tested. Simulations and Evals run automated tests. | Seven log tabs (transcripts, logs, analysis, structured outputs, messages, call cost, latency summary). These are operator data. | **Browser test call before any phone setup.** Put cost and latency in the operator console only. |
| **Synthflow** · [agent editor](https://docs.synthflow.ai/the-agent-editor) · [create an agent](https://docs.synthflow.ai/create-an-agent) | [DOC] One editor for prompt, settings, actions, deployment and testing. Each save makes a version snapshot that can be compared or restored. Builders choose Flow Designer (node graph) or Prompt Builder (single prompt). | Making users choose between a node graph and a prompt is a technical decision exposed to them. | **Version history with restore.** Do not add a flow designer, because SMB owners do not think in graphs. |
| **ElevenLabs Agents** · [agent analysis](https://elevenlabs.io/docs/eleven-agents/customization/agent-analysis) · [success evaluation](https://elevenlabs.io/docs/eleven-agents/customization/agent-analysis/success-evaluation) | [DOC] Evaluation criteria run a prompt against each transcript and return success, failure or unknown with a rationale, up to 30 per agent. Data collection extracts structured fields from each call. | Owners will not write evaluation prompts. | Use the same mechanics internally: fixed criteria Lunex defines ("captured name and phone", "booked or callback set", "answered without inventing a price"). Show the result in plain words. |
| **Bland AI** · [pathways](https://docs.bland.ai/tutorials/pathways) | [DOC] Node-based "conversational pathways" with JavaScript nodes, webhook scheduling and warm transfer. A 2025 changelog adds generating a pathway from a description. | Graph editing and custom code. | Nothing for the owner UI. It confirms that structured qualification steps are better than a free prompt. Lunex gets this from a *question list*, not a graph. |

### 2.2 AI receptionists sold to small businesses

| Product | Verified observation | Complexity to avoid | Adopt |
|---|---|---|---|
| **Rosie** · [mobile app](https://heyrosie.com/features/mobile-app) · [App Store](https://apps.apple.com/us/app/id6757593086) · [pricing](https://heyrosie.com/pricing) | [DOC] One inbox for calls and texts, each call with AI summary, transcript and recording. The agent can be configured from the phone. Setup can start from a Google Business profile or website. [3P] Limited integrations and languages, inbound only ([CloudTalk review](https://www.cloudtalk.io/blog/rosie-ai-review/)). | — | **Setup from website or Google Business profile.** A unified inbox. A mobile-first record view. |
| **Goodcall** · [Capterra](https://www.capterra.com/p/10031138/Goodcall/) · [CloudTalk pricing review](https://www.cloudtalk.io/blog/goodcall-pricing/) | [3P] Billed per agent and per *unique customer*, not per minute: about 100 and 250 unique callers on the lower plans, $0.50 per extra. No official help page surfaced. | A metric people do not understand ("unique customer") causes billing surprises, as reviewers note. | Bill on a unit an owner understands (**handled calls**, see [04 §22](04-technical-and-roadmap.md#22-open-questions-risks-and-assumptions) open question 1). Show the meter on Home. |
| **Smith.ai** · [Lawyerist review](https://lawyerist.com/reviews/virtual-receptionists-outsourced-staffing/smith-ai/) · [Clutch](https://www.clutch.co/profile/smithai) | [3P] Each call is emailed as a detailed log. Each log has a way to give feedback or ask for follow-up. No mobile app, but a mobile-accessible dashboard. AI and human hybrid. | — | **The per-call email is the primary product surface for many owners.** Add a feedback action ("This was wrong") on every call record. |
| **Fonio** · [quickstart](https://fonio-knowledge-base.help.usepylon.com/articles/6835891909-fonio-quickstart) · [site](https://www.fonio.ai/en) | [DOC] Pick voice, language and welcome message. The quickstart calls the prompt "the most important step". Unlimited browser audio test. Forwarding from a mobile phone. A "Send Email" action with recipients (content not specified). [3P] G2 reviewer took about 1 h to set up, against "under 10 minutes" in marketing. | Asking owners to write the prompt. | Browser test. A forwarding walkthrough. Generate the prompt from form fields and never show it by default. |
| **Ringover AIRO** · [support: AIRO in IVR](https://support.ringover.com/hc/en-us/articles/39109867472017-Activate-AIRO-in-an-IVR-configuration-and-call-redirection) | [DOC] Enable the add-on, then "New agent" from an **industry template**, add industry keywords for speech recognition, put the agent in an IVR scenario, and assign a number to go live. Pay-as-you-go billing starts as soon as an agent is created. Language list not verified. | IVR scenario plumbing. Billing that starts silently. | **Industry templates + keyword boosting.** An explicit "Go live" step. Never bill before the owner activates. |
| **Aircall AI Voice Agent** · [setup article](https://support.aircall.io/en-gb/articles/31087471863325) · [Nov 2026 roundup](https://aircall.io/blog/features/ai-voice-agents-nov-roundup/) | [DOC] Setup sections: agent profile, company info, call script, conversational guidelines, knowledge base, transfer rules, greeting, intake flow, custom actions, then test before live. A recap goes into call notes. | Call-flow widgets for escalation routing. | **The section list maps almost one-to-one to the Lunex Receptionist editor.** Callback offer as the default fallback ([REC], not sourced from Aircall). A knowledge size warning ([REC]). |
| **Quo (OpenPhone) Sona** · [AI automations](https://support.quo.com/core-concepts/ai-automations/overview) · [AI calls](https://www.quo.com/product/ai/phone-calls) | [DOC] Sona answers when you are unavailable and takes messages (add-on). Summaries with suggested next steps. Native HubSpot and Salesforce integrations. Transcripts are time-stamped. [3P] Summaries can misread context ([CallRail](https://www.callrail.com/blog/quo-review)). Quo says Sona currently supports English only (the agent, not just summaries). | — | **Summary = what happened + next step.** Click-to-seek transcript. Summaries in the business's language, with French as a first-class language. |
| **Vocca** (healthcare, FR) · [site](https://vocca.com/) | [DOC] The dashboard is "one command centre": who called, why, what was booked, what needs your team. Analytics: calls, booking requests, appointments, automation rate, call categories. | — | **Use that four-part sentence as the Home brief.** |
| **ServiceTitan Voice Agents** · [dashboard](https://help.servicetitan.com/release-hub/docs/en/use-the-voice-agents-dashboard-to-prove-ai-call-performance) | [DOC] Call volume, booked jobs, booking rate, revenue from booked jobs, outcomes, escalation reasons, transcripts and recordings. [unverified: not in the fetched page text, which may need JavaScript; re-check in a browser] Two booking rates, *for the business* and *for the AI* (only calls the AI could reasonably have booked). Managers choose which reasons count as bookable. Revenue counts only once invoiced. | Revenue that requires invoicing integration. | **"Bookable calls" as the denominator** so the AI's rate is fair. **Escalation reasons** as a ranked list. Revenue only as an *estimate* from an owner-set average job value. |
| **Chariot (movers CRM)** · [AI dashboard guide](https://intercom.help/chariot-move/en/articles/12824633-ai-voice-calls-a-guide-to-our-ai-dashboard-and-its-uses) · [product](https://www.chariotmove.com/ai-voice-assistant) | [DOC] AI Voice Calls has tabs for All calls, Leads, Voicemails, Hangups and Stats. Calls that are not new enquiries (past or upcoming moves, damage, complaints) are sorted into Voicemails rather than handled as leads. | — | **This is the closest direct analogue for the first segment.** Separating new enquiries from everything else is worth copying ([REC]). Treat hang-ups and spam as a filter, not as leads. |
| **Others seen:** [HighLevel Voice AI](https://help.gohighlevel.com/support/solutions/articles/155000004693-voice-ai-agents-dashboard-overview), [CallScaler](https://callscaler.com/docs/dashboard-overview), [Housecall Pro call log](https://help.housecallpro.com/en/articles/8150011-use-the-hcp-assist-call-log) | [DOC] HighLevel splits inbound and outbound. In CallScaler, clicking a call opens recording, transcript, summary and attribution *without leaving the dashboard*. Housecall Pro filters calls by reason, source and duration. | — | A side drawer from any list. A "reason" filter. |

### 2.3 Inbox, CRM and scheduling

| Product | Verified observation | Adopt / avoid |
|---|---|---|
| **Intercom** · [customise](https://www.intercom.com/help/en/articles/7911926-customize-help-desk-to-suit-you-and-how-you-work-best) | [DOC] Three collapsible panels: navigation, conversation list, details. Shortcuts `[` and `]`. The details sidebar shows assignee, team and linked ticket. Teammates reorder sections for themselves. Admins can enforce a layout per role. | **Adopt** list + detail + context. **Avoid** per-user sidebar customisation at this scale. |
| **Front** · [internal discussions](https://help.front.com/en/articles/2098) · [comments and @mentions](https://help.front.com/en/articles/2065) | [DOC] Internal comments in the thread with @mentions. Discussions can be assigned, snoozed and archived. | **Adopt** ([REC]) one owner per item, internal notes with @mention, snooze. |
| **Zendesk** · [customer context](https://support.zendesk.com/hc/en-us/articles/4408829170458) | [DOC] The context panel shows interaction history filtered by type. Notes in the user card belong to the *person*, not the ticket. | **Adopt** notes that live on the Contact and show in every interaction. |
| **HubSpot** · [work with records](https://knowledge.hubspot.com/records/work-with-records) | [DOC] Record = left sidebar (properties, quick actions), middle (tabs About / Activities / Catch-up / Revenue / Intelligence), right (association cards). | **Adopt** ([REC]) the timeline with upcoming items pinned first. **Avoid** three columns of cards, which is too dense on a laptop. Lunex uses two columns. |
| **Attio** · [create and view records](https://attio.com/help/reference/managing-your-data/records/create-and-view-records) · [glossary](https://attio.com/help/reference/attio-101/attio-glossary) | [DOC] A record page has a Record Details panel and an Activity timeline filterable by event type. Views are saved table or kanban layouts with their own filters and sorting. | **Adopt** table/board toggle over the *same* lead records, and saved views later (P1). |
| **Pipedrive** · [pipeline view](https://support.pipedrive.com/en/article/pipeline-view) | [DOC] Kanban stages. A card shows title, contact, value, label and owner. Won or lost deals leave the active board and are found by filter. | **Adopt** the card content and won/lost leaving the board. **Avoid** a separate leads list before the pipeline (Pipedrive has a Leads Inbox, not covered by the cited page): in Lunex, the Inbox already does qualification. |
| **Calendly** · [scheduling FAQ](https://calendly.com/help/scheduling-faq) · [event types](https://calendly.com/features/event-types) | [DOC] The confirmation email and invite carry reschedule and cancel links, and both calendars update. Single-use links. | **Adopt** manage links in every confirmation. **Avoid** event-type sprawl: Lunex has one to three "visit types". |
| **Cal.com** · [availability](https://cal.com/help/availabilities/availability-dashboard-overview) · [routing](https://cal.com/help/routing/routing-overview.md) | [DOC] New schedules start Mon–Fri 9:00–17:00, editable. One default schedule used by any link without its own. Routing forms with fallbacks. | **Adopt** a default schedule pre-filled by industry template. Every rule has a fallback. |

### 2.4 Design-quality references

| Product | Verified observation | Adopt |
|---|---|---|
| **Linear** · [design refresh](https://linear.app/now/behind-the-latest-design-refresh) · [navigating Linear](https://linear.app/enablement/guides/navigating-linear) · [command menu](https://linear.app/changelog/2019-12-18-new-command-menu) | [DOC] "Don't compete for attention you haven't earned". The sidebar is dimmer, with fewer and smaller icons. Almost everything is reached from the sidebar, personal items first. The command menu runs any command in a few keystrokes. | Quiet sidebar, ⌘K, Inbox with badge, keyboard shortcuts as an accelerator, never as a requirement. |
| **Stripe** · [accessible colour systems](https://stripe.com/blog/accessible-color-systems) | [DOC] Hand-picked vibrant colours built so that contrast passes by default. | Every token pair in §11 is checked for contrast. |
| **Vercel Geist** · [Geist](https://vercel.com/geist) | [DOC] A high-contrast accessible palette. Sans and Mono faces. Components ship as a package. Exact values were not visible in what I could read. | Tabular figures, a mono face only for IDs and phone numbers in technical contexts. |
| **Notion onboarding** · [Appcues teardown](https://goodux.appcues.com/blog/notions-lightweight-onboarding) · [Supademo](https://supademo.com/user-flow-examples/notion) | [3P] One "How will you use Notion?" question selects about 5 templates and visibly reshapes the workspace. A critique: questions with no visible consequence get junk answers. | **The industry question must visibly change what follows** (questions, hours, greeting). |
| **shadcn/ui** · [docs](https://ui.shadcn.com/docs) · [2026 changelogs](https://ui.shadcn.com/docs/changelog/2026-02-radix-ui) | [DOC] Copy-in components on Radix or Base UI primitives (Base UI became the default in July 2026). Sidebar and dashboard blocks. | The component source for the app ([02 §11.8](02-pages-and-design-system.md#118-libraries)). |

### 2.5 Patterns to adopt and to avoid

**Adopt**
1. List + detail drawer everywhere (Intercom, CallScaler, Retell). You never lose your place.
2. Summary first, transcript second, audio third (Retell, Quo, Rosie).
3. One owner per item and internal notes with @mention (Front).
4. Notes belong to the person (Zendesk).
5. Industry templates that pre-fill everything (Ringover, Notion).
6. Browser test call before telephony (Vapi, Fonio).
7. Draft → publish with version restore (Synthflow).
8. Bookable-call denominator and escalation reasons (ServiceTitan; the bookable-rate detail is unverified, see §2.2).
9. Per-call email as a first-class surface (Smith.ai).
10. Manage links in every confirmation (Calendly).

**Avoid**
1. Node-graph flow editors (Bland, Synthflow Flow Designer).
2. Exposing prompts, models, latency, cost or packet logs to owners (Retell, Vapi).
3. Sentiment scores as a headline metric (Retell filters). It is unreliable and owners cannot act on it.
4. Billing on units owners cannot predict (Goodcall "unique customers").
5. Billing that starts before go-live (Ringover PAYG).
6. Separate "leads inbox" and "deals pipeline" for a 5-person business (Pipedrive).
7. Customisable three-column record pages (HubSpot) at this scale.

## 3. Visual reference library

| Reference | URL | Look at | Access |
|---|---|---|---|
| Retell analytics screen | [saasframe.io/examples/retell-ai-analytics](https://www.saasframe.io/examples/retell-ai-analytics) | Analytics layout of a voice platform | URL found, not opened |
| Intercom help desk inbox | [saasframe.io/examples/intercom-help-desk-inbox](https://www.saasframe.io/examples/intercom-help-desk-inbox) | Three-panel inbox | URL found, not opened |
| Intercom UI teardown | [saasframe.io/blog/intercom-product-ui-teardown](https://www.saasframe.io/blog/intercom-product-ui-teardown) | Panel anatomy | URL found, not opened |
| Linear refresh write-up | [linear.app/now/behind-the-latest-design-refresh](https://linear.app/now/behind-the-latest-design-refresh) | Sidebar density, muted chrome | Read in summary |
| Geist system | [vercel.com/geist](https://vercel.com/geist) | Colour scales, type, materials | Navigation text only |
| shadcn blocks | [ui.shadcn.com/blocks](https://ui.shadcn.com/blocks) | Sidebar, dashboard, data table | Not opened |
| ServiceTitan Voice Agents dashboard | [help.servicetitan.com](https://help.servicetitan.com/release-hub/docs/en/use-the-voice-agents-dashboard-to-prove-ai-call-performance) | Metric choice for AI calls | Read in summary |
| Chariot AI calls | [intercom.help/chariot-move](https://intercom.help/chariot-move/en/articles/12824633-ai-voice-calls-a-guide-to-our-ai-dashboard-and-its-uses) | Movers-specific call tabs | Read in summary |

**Not accessible in this session:** Mobbin, Pageflows, Dribbble, Behance and Figma Community (sign-in or image-only, nothing indexed), Stripe's internal Sail tokens (not public), Goodcall and Smith.ai official help centres (not surfaced), and every logged-in app screen. **Before building the UI, spend 60 minutes on Mobbin.** Search "call log", "inbox", "AI agent settings" and "onboarding checklist", then save 10 screens to a board next to this document.

## 4. Recommended product architecture

```mermaid
flowchart LR
  subgraph Public
    M[Marketing site<br/>lunex.ai] -->|Start free| A[Auth]
    W[Booking & manage links<br/>book.lunex.ai/b/slug] 
    C[Chat widget iframe]
  end
  subgraph App[Business workspace · app.lunex.ai]
    O[Onboarding] --> H[Home]
    H --- I[Inbox] --- L[Leads] --- K[Calendar] --- P[Contacts]
    R[Receptionist editor + Test] 
    S[Settings: business, team, phone, notifications, billing, privacy]
  end
  subgraph Ops[Operator console · ops.lunex.ai]
    T[Tenants] --- F[Failures & health] --- U[Usage & costs] --- G[Audit & flags]
  end
  Caller((Caller)) -->|PSTN| V[Voice platform] <-->|webhooks + tools| API[(Lunex API + worker)]
  A --> O
  App <--> API
  Public <--> API
  Ops <--> API
```

| Surface | Users | Why it exists | Access | Belongs | Does not belong |
|---|---|---|---|---|---|
| Marketing site | Prospects | Explain, prove, convert | Public `lunex.ai`, FR default + EN | Industries, pricing, live demo call number, sign-up | Any tenant data |
| Auth | Everyone with an account | Sign up, sign in, recovery, invite acceptance | `app.lunex.ai/login` | Email + password, magic link (P1), Google (P1) | Business setup |
| Onboarding | New owner | First AI-handled call fast | After sign-up, until activated | 6 steps ([03 §13](03-journeys-and-experiences.md#13-onboarding-architecture)) | Team, billing details, integrations |
| Workspace | Owner, admin, staff | Daily work and setup | `app.lunex.ai/w/{slug}/…` | Work pages + Receptionist + Settings | Operator data, raw prompts, model names, costs per call |
| Staff experience | Staff | Follow up leads | Same workspace, fewer nav items | Inbox, Leads, Calendar, Contacts | Receptionist, Settings, export |
| Caller-facing pages | Callers | Confirm, reschedule, cancel, request callback | Signed links in SMS/email, optional public booking page | One booking at a time | Accounts, history, login |
| Chat widget | Website visitors | Same receptionist on the website | Iframe snippet | Text chat + booking | Admin anything |
| Billing | Owner | Plan, payment, invoices | Settings → Billing, Stripe Checkout and Portal | Plan, meter, invoices | Custom invoicing |
| Operator console | You (super admin) | Run the service | Separate origin, 2FA, allow-listed IP | Tenants, failures, usage and cost, audit, flags, support access | Day-to-day tenant work |
| Debug view | You, and owners in a reduced form | Explain a bad call | Operator: full trace. Owner: "Why did it say this?" panel | Tool calls, knowledge used, rule triggers | Prompts for owners |

**Multi-tenancy [REC].** Use a shared database with a `workspace_id` on every tenant row. Every query goes through a repository layer that requires the workspace from the session, as `lunex.py` already does for `business`. Add a database test that creates two workspaces and proves no endpoint leaks across them; the repo already tests this. Do not use a schema per tenant or a database per tenant: for under 500 tenants they only add operational cost.

**Workspace switching and invitations [REC].**
- Replace the 1:1 `owners.business` with `memberships(user_id, workspace_id, role)`.
- A user may belong to several workspaces. The switcher in the sidebar header only appears when they have more than one.
- Invitations stay as signed single-use links, as they are today, and are also emailed (P0 once mail exists). The invite is bound to the email address, and the recipient verifies it by following the emailed link.
- Workspace settings belong to the workspace. Personal settings (name, language, notification channel, password) belong to the user.

## 5. Roles and permission matrix

**Which roles need what [REC]:**

| Role | Interface | Rationale |
|---|---|---|
| Platform super admin (you) | Separate operator console | Must never be mixed with tenant UI. Access to tenant content is audited and time-boxed |
| Business owner | Full workspace | Pays, configures, sees everything |
| Admin (rename "Manager" in UI: *Responsable*) | Workspace without billing, ownership transfer or deletion | Office manager who runs setup and the team |
| Staff (*Équipe*) | Workspace with work pages only | Estimators, mechanics, coordinators who call leads back |
| "Receptionist / support employee" | **Same as Staff.** No separate role | Different job title, same permissions. A role per job title is complexity with no value |
| Caller | No interface. Phone, SMS, email and signed links | See [03 §15](03-journeys-and-experiences.md#15-customer-facing-experience) |
| AI receptionist | No UI. A system actor in the audit log (`actor = receptionist`) | Its actions must be attributable and reversible |
| Internal AI jobs (extraction, summary, website import) | No UI. A system actor | Same |
| Viewer / accountant | **Not built** (P3) | No evidence of need |

**Permission matrix** (✓ allowed · ◐ own items only or read-only · — hidden):

| Capability | Owner | Admin | Staff | Operator (support access) |
|---|---|---|---|---|
| View Home, Inbox, Leads, Calendar, Contacts | ✓ | ✓ | ✓ (P1 workspace setting: limit Staff to items assigned to them, see [02 §8.2](02-pages-and-design-system.md)) | ◐ read-only, with reason, logged |
| Play recordings, read transcripts | ✓ | ✓ | ✓ | ◐ logged |
| Assign, close, snooze items, add notes | ✓ | ✓ | ✓ | — |
| Create or edit leads, appointments, tasks | ✓ | ✓ | ✓ | — |
| Delete a lead or appointment | ✓ | ✓ | ◐ own-created within 24 h | — |
| Export CSV (leads, contacts) | ✓ | ✓ | — | — |
| Edit receptionist draft, run test calls | ✓ | ✓ | — | ◐ with tenant consent |
| Publish receptionist / roll back | ✓ | ✓ | — | — |
| Pause or resume receptionist | ✓ | ✓ | — | ✓ emergency kill switch, logged and notified |
| Phone numbers and forwarding | ✓ | ✓ | — | ✓ |
| Notification rules (workspace) | ✓ | ✓ | — | — |
| Own notification preferences | ✓ | ✓ | ✓ | — |
| Invite or remove staff | ✓ | ✓ | — | — |
| Invite or remove admins, change roles | ✓ | — | — | — |
| Billing, plan, invoices | ✓ | — | — | ◐ read |
| Privacy: retention, export all, erase a contact | ✓ | ◐ erase a contact only | — | ✓ on documented request |
| Delete workspace, transfer ownership | ✓ | — | — | ✓ |
| View workspace audit log | ✓ | ✓ | — | ✓ |

**Notifications by role (defaults):**

| Event | Owner | Admin | Staff (assignee) |
|---|---|---|---|
| New qualified lead | Email + push / SMS (immediate) | Email | If auto-assigned to them: push / SMS |
| Visit booked by AI | Email | Email | If they are the estimator: SMS + calendar invite |
| Urgent transfer failed → callback task | SMS immediately | SMS | SMS if assigned |
| Daily digest (08:00 local) | Email | Email | Email of own open items |
| Call failed / receptionist offline | Email + SMS | Email | — |
| Usage 80% / 100% | Email | — | — |
| Payment failed | Email | — | — |

**Authentication.** Email + password (12+ characters, already implemented). Email verification is required before going live on a phone number. TOTP 2FA is optional for owners and admins in P1, and mandatory for the operator. Sessions are revocable, as they are today. Callers never authenticate. Their links are signed, single-purpose, expire at the appointment's end, and only the digest is stored. The repo already does this.

## 6. Sitemap and routes

```
lunex.ai (marketing, FR default, /en)
├─ /                     Home
├─ /demenageurs /garages /artisans /lieux-de-reception /immobilier   Industry pages
├─ /tarifs               Pricing
├─ /demo                 Call the demo line / browser demo
├─ /legal/*              Terms, privacy, DPA, AI disclosure, cookies
└─ /signup → app

app.lunex.ai
├─ /login  /signup  /forgot  /reset/:token  /join/:invite  /verify/:token
├─ /onboarding/:step      business · import · receptionist · availability · test · go-live
└─ /w/:ws
   ├─ /                         Home
   ├─ /inbox                    ?view=needs-action|mine|all|spam  &item=:id (drawer)
   ├─ /leads                    ?view=table|board &stage= &owner=  &lead=:id (drawer)
   ├─ /calendar                 ?view=week|day|list &date=  &appt=:id
   ├─ /contacts                 list
   │  └─ /:contactId            Contact page (timeline)
   ├─ /receptionist             Editor (sections as anchors)
   │  ├─ /test                  Test console
   │  └─ /history               Versions
   ├─ /reports                  (P1)
   └─ /settings
      ├─ /business  /team  /phone  /notifications  /integrations (P1)
      ├─ /billing  /privacy  /audit
      └─ /profile               (personal)

book.lunex.ai (caller-facing, no auth, noindex)
├─ /b/:slug                     Public booking / request page (opt-in)
├─ /m/:token                    Manage booking (reschedule, cancel)
└─ /c/:slug                     Chat widget (iframe)

ops.lunex.ai (operator, 2FA + IP allow-list)
├─ /tenants  /tenants/:id
├─ /calls?status=failed  /calls/:id   (full trace, content requires support access)
├─ /usage  /health  /audit  /flags  /support-access
```

**Mapping from today [REPO → REC]:**

| Today | Becomes |
|---|---|
| Overview | Home |
| Activity | Reports (P1). Two Home cards in P0 |
| Business setup | Receptionist (what the AI knows and does) + Settings → Business (name, address, timezone, hours) |
| Requests | Inbox (forms are interactions with channel `form`) |
| Conversations | Inbox "All" view + the transcript inside each item |
| Playground | Receptionist → Test |
| Leads, Appointments | Leads, Calendar |
| Team | Settings → Team |

## 7. Navigation structure

**Decisions [REC]:**
- **Left sidebar** on desktop (≥1024 px), 232 px wide, collapsible to 56 px icons. Why a sidebar rather than a top bar: 7+ destinations, a workspace switcher, an Inbox badge and Linear/Intercom user expectations. A top bar would also crowd out the receptionist status.
- **Sidebar header:** workspace name (switcher if more than one), then the **receptionist status pill**: `● Active`, `◐ Paused`, `○ Not live`, `⚠ Issue`. Clicking it opens a popover with Pause/Resume and "Call your number to test".
- **Global search + command palette ⌘K** in P1. P0 has search inside each list. When it ships, the palette searches contacts by name, phone (any format) and email, plus leads and pages, and offers actions ("New appointment", "Pause receptionist").
- **Notifications:** no notification centre page. The Inbox *is* the notification centre. A bell would duplicate it. Personal alerts (mentions, assignments) appear in Inbox → Mine.
- **User menu** at the bottom of the sidebar: profile, language FR/EN, theme, help, sign out.
- **Breadcrumbs** only on nested pages (Contact page, Receptionist → Test or History, Settings → sub-page).
- **Tabs** only inside a page for peer views (Inbox views, Lead table or board). Never as top-level navigation, as the current workspace does.
- **Primary action** at the top right of each page, one per page.
- **Mobile (<768 px):** bottom tab bar with **Home · Inbox · Leads · Calendar · More**. More holds Contacts, Receptionist, Settings and the user menu. Drawers become full-screen sheets. Owners will use Lunex mostly on phones between jobs, so every work page must be fully usable at 375 px.

**Sidebar by role:**

```
OWNER / ADMIN                     STAFF
┌──────────────────────────┐      ┌──────────────────────────┐
│ Déménagements Martin  ▾  │      │ Déménagements Martin     │
│ ● Receptionist active    │      │ ● Receptionist active    │
│                          │      │                          │
│ ⌂  Home                  │      │ ⌂  Home                  │
│ ▣  Inbox             4   │      │ ▣  Inbox             2   │
│ ◇  Leads                 │      │ ◇  Leads                 │
│ ▦  Calendar              │      │ ▦  Calendar              │
│ ◯  Contacts              │      │ ◯  Contacts              │
│                          │      │                          │
│ ✦  Receptionist          │      │                          │
│ ▤  Reports        (P1)   │      │                          │
│ ⚙  Settings              │      │                          │
│ ──────────────────────── │      │ ──────────────────────── │
│ ▮▮▮▮▮▯▯ 312/500 calls    │ (owner only)                    │
│ (A) Alex Martin       ⋯  │      │ (S) Sam Diallo        ⋯  │
└──────────────────────────┘      └──────────────────────────┘
```
Icons (lucide): Home `house`, Inbox `inbox`, Leads `kanban-square`, Calendar `calendar`, Contacts `users`, Receptionist `audio-lines`, Reports `chart-no-axes-column`, Settings `settings`.

Admin sees the same as Owner, except that Settings → Billing is hidden and the usage meter is read-only.

**Keyboard (desktop, P1):** `g h` Home · `g i` Inbox · `g l` Leads · `g c` Calendar · `j / k` next or previous item · `e` mark done · `a` assign · `n` note · `⌘K` palette · `?` shortcut list.
