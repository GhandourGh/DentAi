# Lunex.ai implementation plan

The existing Vite/React landing page is the visual baseline. FastAPI, SQLite, the local Ollama installation, and the dental prototype give us a working starting point. The legacy API keeps conversation state in memory, uses dental-specific corpus and prompts, and has a single calendar. Its local stores and existing data will be preserved. Lunex will use a separate SQLite store and routes so demo data and business data do not enter the dental prototype.

1. **Foundation.** Add a versioned database, business-scoped sessions, owner registration, secure password storage, and tenant-scoped queries. Acceptance: restart preserves configuration and a second account cannot read or modify the first account's records.
2. **Customer flow.** Replace the scripted landing demo with actual Ollama streaming. Use sample business profiles, isolated resettable sessions, and a per-client usage cap. Acceptance: users can ask unscripted questions in English or French and see useful errors when Ollama is unavailable.
3. **Business operations.** Add a workspace for setup, conversation history, leads, and appointments. Keep booking writes behind validated actions and serialize conflicting writes. Acceptance: booking records appear in the workspace, overlaps fail, and cancellation/reschedule are scoped.
4. **Assistant and channels.** Add an owner playground and an embeddable public chat. Expand structured actions, lead management, settings, and reporting from real records. Acceptance: settings affect new responses, and channel traffic cannot access business administration.
5. **Customer readiness.** Verify end-to-end flows and accessibility. Before any public rollout, add lifecycle controls, team roles, password recovery, retention jobs, TLS deployment, abuse controls, and privacy review. Add external integrations and billing only after credentials and provider contracts are available.

The machine has 16 GB of RAM and Qwen 2.5 3B, Qwen 2.5 7B, and Llama 3.2 installed. Start with Qwen 2.5 3B for lower memory use and measure actual streaming. Keep the model selectable via server configuration.
