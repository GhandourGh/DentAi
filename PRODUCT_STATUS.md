# Product status

## Available locally

- Landing page with an Ollama-powered demo using six fictional business profiles, streaming responses, fresh sessions, and SQLite-backed rate limits shared across processes using the same database.
- Owner registration and sign-in, persistent tenant-scoped profiles, conversation history, editable leads with CSV export, and a business playground. AI lead drafts require owner review and explicit saving.
- Owners can invite admins and staff through private, single-use links, change their roles, and remove or restore their access. Admins can manage business settings and intake. Staff can work with requests, leads, appointments, and transcripts. Team administration and bulk lead export are owner-only.
- Optional password recovery uses a TLS SMTP service and a single-use link valid for 30 minutes. Successful resets revoke existing sessions and generate a notification. No SMTP provider is configured in local staging.
- Owners can download a JSON export of workspace records and delete individual chat transcripts. Deletion preserves linked requests and appointments. Exports exclude authentication and booking-management secrets.
- Owners can opt in to automatic public chat retention for 7–365 days. The Lunex-only server applies the policy at startup and hourly. Private playground chats, linked business records, and backups are outside this policy.
- Manual appointment creation, reschedule, and cancellation with timezone checks and an atomic overlap check. Dashboard counts come from SQLite.
- Optional, revocable customer request link and a tenant-scoped inbox. Owners can review a request, create a lead from it, or mark it handled. Sending a request does not book an appointment.
- Owners can separately opt in to customer self-booking on the same link. One configured service is offered for the next 14 days. The confirmed appointment and staff contact record are written together in the business workspace.
- New online bookings include a private link to reschedule or cancel before the scheduled start. Changes update the same calendar and leave an entry for staff in Requests. Existing appointments created before this change do not gain customer links automatically.
- Customer web chat can be enabled on an active request link and embedded by iframe. The AI receives customer-facing FAQ and opening hours. Clear booking or callback requests in English and French surface the relevant controls. Visitors explicitly confirm a booking or submit a callback request, and staff can open the linked conversation from Requests.
- A loopback Caddy HTTPS smoke test with a disposable database verified secure session cookies, cross-origin rejection, cache and frame headers, and a complete Ollama response through the proxy. The public deployment still needs its own TLS and proxy verification.
- A Lunex-only staging server serves the production build and API together. It does not expose the legacy dental API, and it prevents framing of the workspace.
- The staging server exposes separate liveness and readiness endpoints. Readiness checks frontend assets, database schema and locking, and the configured model's presence in Ollama.
- Operators can take a consistent SQLite snapshot and restore to a new file. Restore validates database integrity and invalidates login sessions, invitations, and reset links in the restored copy.
- Legacy dental prototype preserved separately. Existing dental databases were not migrated into Lunex.

## Remaining before customer rollout

- Multi-turn conversational collection of contact details or booking preferences remains open. The widget offers intent-based handoffs to explicit forms. Other gaps include escalation workflows, additional service capacity, and email delivery. Current booking uses one capacity per business and shared daily hours across configurable opening days, with optional closure dates. The private management link is displayed on screen; it is not emailed.
- Service and availability management, richer inbox, full account deletion, analytics, account verification, pagination, and notifications beyond password recovery. A staff account currently belongs to one workspace. Invite links are shared manually, and the recipient's email is not independently verified. Live recovery email delivery still needs staging verification.
- Production hosting and privacy review, tenant security review, managed backup scheduling and hosted recovery drills, retention for other record types and backups, observability, and verification of mobile/accessibility flows. A production reverse proxy must preserve framing protection for the workspace and only allow embedding on the receptionist route. The Lunex-only staging server and Vite development and preview already enforce that distinction.
- Provider credentials, vetting, and a webhook security design for telephony, messaging, CRM/calendar integrations, and billing. No provider is connected.

Use the current build only on loopback with fictional data. Use the Lunex-only server for staging. The legacy dental FastAPI process is for development and must not be publicly exposed.
