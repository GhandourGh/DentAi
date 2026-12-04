# DentAi web interface (React + Tailwind)

The patient chat and the **Behind the scenes** inspector for DentAi, built with React, Tailwind CSS 4, Vite, Lucide, Framer Motion and Recharts.

By default it talks to the real DentAi backend (`api/main.py`): every message goes through the same Router, RAG, Booking, Triage, Chat, Evaluator and Summary agents as the Streamlit app. The inspector shows the real route, model calls, tokens, latency, retrieved passages and cost for each message.

## Run it (two terminals, from the repo root)

You need Python with `requirements.txt` installed, and Node.js 22.12 or newer.

```bash
# 1. API (port 8000). Uses .env like the Streamlit app.
uvicorn api.main:app --reload
```

```bash
# 2. Web app (port 5173)
cd web
npm install        # first time only
npm run dev
```

Open http://localhost:5173. The Vite dev server forwards `/api/*` to `http://127.0.0.1:8000` (set `DENTAI_API` to change it).

- **Free** (default) runs every model call on Ollama (`FREE_MODEL` / `LOCAL_MODEL` in `.env`), never Gemini, so it costs $0.
- **Cloud** uses routed Gemini and spends API credit. Use it for the real demo only.
- If Ollama isn't running, or there's no `GOOGLE_API_KEY`, the backend answers with simple offline rules and the app shows a notice.

| Command | What it does |
|---|---|
| `npm run dev` | Web app on the real backend |
| `npm run dev:mock` | The original simulated backend (no API, fictional Lyon clinic), for design work |
| `npm test` | Tests the simulated backend's routing and scenarios |
| `npm run build` | Production build in `dist/` (`npm run preview` serves it, with the same `/api` proxy) |

## How the real backend is connected

Components import `../mock/clinic.js`, `../mock/planner.js` and `../mock/store.js`. In the default mode, `vite.config.js` points those imports to `src/live/`, which has the same exports:

- `src/live/store.js`: same methods and state as the mock store. It calls `POST /api/chat`, `GET /api/summary/{id}`, `GET /api/health` and `DELETE /api/session/{id}`, and turns each reply (agent, intent, trace, sources, citations, model-call log, elapsed time) into the trace the inspector draws.
- `src/live/clinic.js`: the real clinic (name, phone, Paris opening hours from `data/corpus/`) and agent descriptions.
- `src/live/planner.js`: model names (filled from `/api/health`), demo scenarios (the same messages as the Streamlit sidebar), and the estimate used for the mode a message did not run in.
- `src/live/text.js`: interface text that described the simulation.

The **Clinic plan** page has its own **Behind the scenes** panel (`src/components/plan/PlanInspector.jsx`): the execution trace of the six stages, the model that actually answered each one, the retrieved and rejected passages, and measured timings, tokens and cost. It is built live from the events `POST /api/clinic-plan` streams (`src/live/planRun.js` reads them, `src/live/planTrace.js` turns them into panel state). The event format is in `docs/clinic_plan_trace.md`.

Limits: replies aren't streamed yet (the text is revealed once the full reply arrives), the router doesn't report a confidence, and "Python" time on the timeline is server time not spent in model calls.

## Simulated backend (`npm run dev:mock`)

### Dependencies

React, Tailwind CSS 4, Lucide React, Framer Motion and Recharts, built with Vite. Recharts is used only for the local and cloud latency chart, and loads when the Performance tab is opened.

### Suggested demo (about 5 minutes)

1. **Say hello.** Router → Chat takes a few milliseconds, with 0 LLM calls and no API cost.
2. **Ask about insurance** in Free mode. Router → Info → Evaluator makes 3 LLM calls. Open **RAG sources** to see the scores, the 0.60 threshold and a passage that was rejected.
3. In the same chat, type `Is my mutuelle accepted?` This time the answer comes from the cache, with 0 LLM calls and no Evaluator.
4. Open **Performance** to compare the same message in local and cloud mode. Switch to Cloud, then ask about prices to see the session cost rise.
5. **Book a cleaning.** The first message makes 1 LLM call. Every form and button step after that uses Python only. To try moving or cancelling the booking, choose a day that is more than 24 hours away.
6. **Report an emergency.** Then use the plug icon to disconnect the model and run it again. Triage still escalates, using rules only.
7. **Cancel a booking.** This uses booking `DT-4821`. Enter `00` to see the error, then `47`. Three wrong attempts lock changes to that booking in the conversation. If the appointment is less than 24 hours away, the app won't change it.
8. **Staff summary.** Only the Summary Agent runs, and only when you ask for it.

Use the circular arrow in the sidebar to reset the demo. Reloading the page also clears everything.

### How it's organised

```
src/
  mock/                  Simulated backend, with no React code
    clinic.js            Clinic data, knowledge base, agents and availability
    planner.js           Routing rules, agent plans, and the latency and cost model
    store.js             Sessions, real-time playback, stop, retry, reset and totals
  lib/
    context.js           React context
    useDentAi.jsx        The only link between React and the mock backend
    i18n.js              English and French text, formatting and text streaming
    useWidth.js          Window width
  components/
    Sidebar.jsx          Navigation, scenarios, inference mode and costs
    Conversation.jsx     Header, welcome screen, message list and composer
    Message.jsx          Messages, citations, sources and quick replies
    BookingBlocks.jsx    Details form, time picker, identity check and appointment card
    TriageBlocks.jsx     Emergency guidance and callback form
    Dialogs.jsx          Summary, privacy, reset and simulated calls
    Brand.jsx, ui.jsx    Logo and shared controls
    inspector/           Trace, RAG sources and Performance tabs
test/                    Scenario tests
```

1. **Plan:** `planTurn(event)` returns a plan with the agents, operations, sources, validation and reply. A plan doesn't depend on the inference mode.
2. **Measure:** `profile(plan, mode)` turns a plan into times, tokens and cost. Running it for both modes compares exactly the same work.
3. **Play back:** the store plays the plan in real time, so the planned durations closely match what you wait through.

To connect a real backend, replace `src/mock/store.js` with a client that has the same methods and state. The components would not need to change.

### How the numbers are calculated

| | Local (Qwen 2.5 7B) | Cloud (Gemini) |
|---|---|---|
| Fixed delay per LLM call | 120 ms | 210 ms |
| Reading speed | 1,500 tokens/s | 12,000 tokens/s |
| Writing speed | 42 tokens/s | 190 tokens/s |
| Rate per million tokens, input / output | €0 / €0 | €0.28 / €2.30 |

These are illustrative values, not benchmarks or published prices. Change them in `MODELS` in `src/mock/planner.js`, then update the matching text (`assumptionsBody`) in `src/lib/i18n.js`. Each operation's time varies by up to 6%, but the same inputs always give the same result.

- The Evaluator checks a RAG answer before the patient sees any of it, so **time to first token** means the first token shown to the patient.
- Embedding and vector search are simulated as local in both modes. They are not counted as LLM calls.
- Local cost covers API fees only, not hardware or electricity.
- Retrieval scores are scripted for each topic. No real embedding model is running.
- Routing uses keyword patterns, including where the trace shows an LLM classifier. Unusual wording can be misrouted.

### Safety and privacy limits

- **Not for clinical use.** The emergency wording and rules have not been clinically reviewed. Keyword matching can miss real emergencies.
- Call and text buttons only open a notice. They never contact anyone.
- The simulated pipeline masks phone numbers and emails before the model step. It does not detect names typed in free text.
- Checking two digits only demonstrates the flow. It is not secure identity verification.
- The calendar includes fixed-date public holidays, but not movable ones such as Easter Monday.
- A real service would need its own GDPR, health-data hosting (HDS), security and clinical safety reviews.
