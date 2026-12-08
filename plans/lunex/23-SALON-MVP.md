# 23 — Skincare clinic MVP: Skinova (replaces the scope of 22)

**Direction:** the Lunex.ai brand and landing page stay industry-neutral. The first working product is **dedicated to skincare clinics** (demo clinic: **Skinova**). The code stays industry-neutral underneath (a "service business" with services, staff and branches), but only the salon is built and seeded now.

**Kept as is:** sign-up and roles, team invites, password recovery, privacy export and retention, the public receptionist page, the provider switch (Ollama or an OpenAI-compatible API), the AI booking tools with the confirm-button safety rule, the customer manage-booking link, and the tests.

**Way of working:** one step at a time. Each step ends with tests passing, a demo in the browser and a commit, then waits for your go before the next step.

---

## Step 1: Salon data model and booking engine (backend)

- New tables: `branches` (address, opening hours, closed dates), `staff` (name, specialties, colour, active), `staff_hours` (weekly schedule per branch, plus time off), `service_categories`, `services` (price, duration, buffer, which staff can do it), `customers` (deduplicated by phone, then email; notes), and an `appointment_services` link.
- `appointments` gain: service, staff, branch, customer, source (AI, online or manual), a fuller status (confirmed, cancelled, completed, no-show), price and notes. Existing rows are migrated, not dropped.
- Availability engine: a slot is free when the branch is open, the staff member is working and not booked, and the whole service duration plus buffer fits. "Any stylist" picks the first free qualified one. The existing atomic overlap check is applied per staff member.
- API: CRUD for branches, staff, services and customers; appointment create, reschedule, cancel and status change; calendar query (by range, branch and staff).
- **Done when:** API tests cover double-booking per staff member, working hours, time off, the service-to-staff rule and tenant isolation.

## Step 2: Fictional demo salon (seed)

- "Skinova", a Paris skincare clinic: 2 branches, 6 practitioners (dermatologists, aesthetic doctor, nurse, skin therapists, laser technician), about 16 treatments in 5 categories (consultations, facials, peels, laser and light, injectables) with real-looking € prices and durations, about 80 customers, about 3 months of past and upcoming appointments (including cancellations and no-shows), plus AI conversations, inquiries and leads.
- One command to reset the demo data, and an "Explore the demo salon" button on the login page.
- **Done when:** every number later shown on the dashboard comes from this data.

## Step 3: White dashboard shell

- New white theme (tokens: type scale, spacing, 1px borders, rounded cards, one accent colour, no gradients), a sidebar with 13 sections plus a top bar (branch switcher, search, user menu), and responsive behaviour (collapsible sidebar on mobile).
- Add a router (React Router) so each section has a URL. Shared components: card, metric tile, table, drawer, dialog, tabs, empty state, toast. Icons from one set (Lucide). Charts use Recharts, which is already installed.
- The old dark workspace keeps working until each page is replaced.
- **Done when:** navigating every section works on desktop and mobile; sections not built yet show an honest "coming in step N" state.

## Step 4: Core pages

- **Overview:** KPI tiles (bookings, revenue, no-show rate, AI-handled conversations), a booking-trend graph, upcoming appointments and recent activity.
- **Calendar:** day, week and month views, with columns per staff member, working hours shaded, click to create, drag to reschedule.
- **Appointments:** list with filters, a detail drawer, and reschedule, cancel or status actions.
- **Services**, **Staff** (specialties and weekly schedule editor) and **Branches** (hours and closures): full editing.

## Step 5: The salon AI agent

- AI tools become salon-aware: choose a service and stylist (or any), check availability across staff, book, plus new **find booking**, **reschedule** and **cancel** tools (the customer is verified by phone or email and a reference; changes still need a confirm button).
- **AI Agent page:** a per-business personality, instructions and knowledge (FAQ, policies), a greeting, enabled actions, and a test chat panel that shows which tool was used.
- Fix along the way: speed on this Mac (fewer model rounds; ready-made replies where possible).

## Step 6: Customer-facing pages

- **Inquiries:** a single inbox of conversations and requests, with a **human takeover** switch (the AI stops replying and staff answer from the inbox).
- **Leads:** status pipeline (new, contacted, booked, lost), follow-up date, and convert to appointment.
- **Customers:** profile, contact details, visit history, total spent, notes.

## Step 7: Analytics, Integrations, Settings

- **Analytics:** bookings by source, conversion rate (conversation to booking), AI activity, revenue by service and staff, no-shows, busiest hours.
- **Integrations:** an honest status page. Webhooks and the calendar (ICS) feed work; Google Calendar, WhatsApp and others are marked "planned", with no fake connected states.
- **Settings:** business profile, account, team and permissions (reusing the existing team pages), preferences, privacy.

## Step 8: Showcase

- Final pass on empty, error and loading states; an accessibility and mobile check; an end-to-end test of the full loop.
- README with screenshots, a 90-second demo video script and the Upwork portfolio text.

---

**Defaults I'll use unless you say otherwise:** Paris, €, French and English, a Europe/Paris timezone; the clinic name "Skinova"; Lucide icons and React Router as the only new libraries.

**Model use per step:** Opus for steps 1 and 5 (data model and AI safety); Sonnet for steps 2, 3, 4, 6 and 7; Haiku for mechanical work (seed data volume, copy).
