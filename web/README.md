# DentAi web app

React 19, Tailwind CSS 4, Vite, Lucide, Framer Motion and Recharts. It talks to the DentAi API (`api/main.py`).

```bash
npm install
npm run dev        # http://localhost:5173, forwards /api/* to the API (DENTAI_API, default http://127.0.0.1:8000)
npm run build      # production build in dist/ (npm run preview serves it with the same /api proxy)
```

Set `VITE_DENTAI_API` at build time if the API is served somewhere other than `/api`.

## Structure

| Path | Contents |
|---|---|
| `src/App.jsx` | layout: navigation, chat, Knowledge Base, inspector, dialogs |
| `src/api/store.js` | conversation store: calls `POST /chat`, `GET /summary/{id}`, `GET /health`, `DELETE /session/{id}` and turns each reply into a "run" the chat renders |
| `src/api/clinic.js` | clinic facts the interface needs before the API answers (name, phone, hours) and agent descriptions |
| `src/api/models.js` | model names per mode, filled from `/health` when developer tools are on |
| `src/components/` | chat, messages, booking and emergency cards, dialogs, sidebar |
| `src/components/knowledge/` | Knowledge Base: edit clinic documents, inspect chunks and embeddings (`/knowledge/*`) |
| `src/components/inspector/` | "Behind the scenes" inspector: route, retrieved passages, model calls, latency and cost |
| `src/lib/i18n.js` | all interface text (English and French) and formatting helpers |

The inspector only appears when the API runs with `DENTAI_DEV_TOOLS=1` (`/health` says so); otherwise the API
doesn't send traces, model calls or costs at all.
