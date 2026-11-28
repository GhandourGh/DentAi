# 🦷 DentAi: AI Receptionist for a Dental Clinic

A **multi-agent, multi-LLM RAG** assistant for the fictional *DentAi Dental Clinic* (Paris).
Patients ask questions, book appointments or report emergencies. DentAi answers **only from the clinic's own
documents**, uses a **cheap or a strong model** depending on the task, sends emergencies to a **human**, and writes a
**summary for staff** at the end of each conversation.

Course: Multi-LLM Architectures & Eco-Responsible AI (ECE MSc AI, M2). Team of 5. Due Tue 1 Dec 2026.

```
Patient message
   → Router agent (info / booking / emergency / other)     ← keyword safety rules + cheap/local LLM
   → RAG search in data/corpus (Chroma, saved on disk)
   → Info / Booking / Triage agent                         ← cheap model for info+booking, strong for triage
   → Evaluator agent checks the answer is grounded         ← strong model; retries with strong model if it fails
   → Reply (+ booking confirmation template)
   → Summary agent fills the staff summary template        ← strong model
Every LLM call: cache (SQLite) + token & cost log (logs/calls.jsonl) + shown in the UI
```

## Quick start (10 minutes)

```bash
git clone https://github.com/GhandourGh/DentAi.git
cd DentAi
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env               # Windows: copy .env.example .env
# open .env and paste your FREE Gemini key from https://aistudio.google.com/apikey (no credit card)

python -m dentai.rag.ingest        # builds the vector DB in vectorstore/ (first run downloads a small 80 MB embedding model)
streamlit run app/streamlit_app.py # opens the chat in your browser
```

**No API key yet?** It still runs: without a key DentAi switches to **mock mode** (simple offline rules, no cost),
so you can test the whole pipeline. The sidebar says which mode you are in.

Other commands:

```bash
python scripts/demo.py             # runs the 4 demo scenarios in the terminal, with costs
pytest -q                          # offline tests
uvicorn api.main:app --reload      # optional REST API → http://localhost:8000/docs  (/health, /chat, /summary/{id})
```

Optional local model (Green AI point for the report): install [Ollama](https://ollama.com), run `ollama pull llama3.2`,
then set `LOCAL_MODEL=llama3.2` in `.env`. Intent detection then runs locally for free.

## Project structure

| Path | What it is | Owner |
|---|---|---|
| `data/corpus/` | Clinic documents: info, hours, prices, treatments, cancellation, insurance, FAQ | RAG lead |
| `data/templates/` | Booking confirmation, reminder, staff call summary, emergency triage script | Agents lead |
| `dentai/rag/` | `ingest.py` (chunking + embeddings + Chroma), `retriever.py` (search) | RAG lead |
| `dentai/agents/` | Router, Info, Booking, Triage, Summary, Evaluator agents | Agents lead |
| `dentai/orchestrator.py` | Connects the agents into one pipeline | Agents lead |
| `dentai/llm/` | `router.py` (model choice + fallback), `cache.py`, `costs.py`, `providers.py` | Routing/cost lead |
| `dentai/config.py` | All settings: models, prices, chunk size, top-k | Routing/cost + RAG |
| `app/streamlit_app.py` | Chat UI with "behind the scenes" panel and cost log | UI/demo lead |
| `api/main.py` | Optional FastAPI | UI/demo lead |
| `docs/report/`, `docs/part2/` | Report outline and Part 2 (Responsible AI) research | Report lead |
| `team/` | One page per role: what you own and your to-do list | Everyone |

## Model routing rules

| Task | Model | Why |
|---|---|---|
| Intent detection | local Llama (if running) → Gemini Flash-Lite | Simple classification, cheapest option |
| FAQ / info answers | Gemini Flash-Lite | Fast, cheap, answers come from documents anyway |
| Booking details | Gemini Flash-Lite | Simple extraction |
| Emergency triage | Gemini Flash | Safety-critical. Urgency level itself is fixed by rules from the script |
| Evaluator | Gemini Flash | Must catch hallucinations |
| Staff summary | Gemini Flash | Needs good reasoning over the whole conversation |
| Info answer fails the Evaluator | retry with Gemini Flash | Escalation only when needed |

If a model call fails, the router falls back (strong → cheap → local → mock) so the demo never crashes.

## Things we guessed (marked `GUESS` in the code)

- All clinic facts, prices, staff names and the triage script are **invented for the demo**.
- Model prices in `dentai/config.py`: check https://ai.google.dev/pricing before writing the report.
- Model names `gemini-3.5-flash-lite` (cheap) / `gemini-3.6-flash` (strong): both on the free tier. Change them in `.env` if Google renamed them.
- The project costs nothing to run: free Gemini tier, local embeddings, optional local Llama. Logged costs are what it *would* cost on the paid tier.
- No real calendar: bookings are *requests* that staff confirm.
- `MAX_DISTANCE` in config (when a document counts as "not relevant") needs tuning on real questions.
- The live Gemini path was written but **not tested yet** (no key when it was built). Mock mode is tested.

## Responsible AI built into the code

The assistant says it is an AI, patients can ask for a human at any time, emergencies always go to triage via fixed
keyword rules (an LLM cannot miss them), answers must be grounded in documents (Evaluator + "I don't know"), and
nothing is stored except the local cost log. See `docs/part2/` for the full analysis.

See [CONTRIBUTING.md](CONTRIBUTING.md) for how we work with Git.
