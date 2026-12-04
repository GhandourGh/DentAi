# Clinic plan: "Behind the scenes" trace (protocol v1)

`POST /clinic-plan` streams one JSON object per line (`application/x-ndjson`). The lines the page used before are
unchanged in meaning: every line still has `step` and `status`, stage lines still end with
`{"step": <stage>, "status": "done", "elapsed_ms", "calls", "notes"}`, and the run still ends with
`{"step": "result", "plan": {...}}` or `{"step": "error", "error": "..."}`. Each line now also carries a `type` and a
common header, so the panel can draw the run as it happens.

## Header (every line)

| Field | Meaning |
|---|---|
| `type` | event type (table below) |
| `step` | stage id (`planner`, `retrieval`, `canvas`, `strategist`, `roadmap`, `checks`), or `run`, `result`, `error` |
| `status` | status of that stage at this moment: `running`, `done`, `failed`, `skipped` |
| `v` | protocol version (1) |
| `run_id` | one id per generation |
| `seq` | 1, 2, 3… in sending order |
| `ts` | server time, Unix seconds |
| `t_ms` | milliseconds since the run started (server clock) |

## Event types

| `type` | Sent when | Main fields |
|---|---|---|
| `run_start` | before the first stage | `mode` (local/cloud, as requested), `mock_mode`, `mock_reason`, `configured` (models, Ollama URL, embedder, cache), `case` (user/default, length), `stages` (description, LLM task, *planned* route), `context_limit` |
| `stage_start` | a stage starts | `name`, `description`, `llm_task` |
| `llm_start` | a provider attempt starts | `call_id`, `attempt`, `agent`, `task`, `tier` (local/cheap/strong/mock), `model`, `provider`, `fallback`, `fallback_from`, `cache`, `route_reason`, `escalated` |
| `llm_end` | it ends | `outcome` (`ok`, `mock`, `cache_hit`, `error`), `latency_s`, `input_tokens`, `output_tokens`, `tokens_measured` (false = characters ÷ 4), `cost_usd`, `error`, `error_kind` (timeout, model_not_installed, unavailable, quota, busy, blocked, error), Ollama `timings` |
| `llm_unavailable` | a provider is skipped **without** a request | `tier`, `model`, `provider`, `reason` (e.g. "Ollama is not reachable at …", "model 'qwen2.5:7b' is not installed … run: ollama pull qwen2.5:7b") |
| `output_check` | the agent read the answer | `result` (`valid_json`, `invalid_json`, `no_model_answer`, `mock`), `detail` |
| `retrieval_start` | search starts | `queries`, `k`, `method`, `engine`, `embedder`, `corpus` (each expected document and whether it is available) |
| `retrieval_query` | after each query | `query`, `index`, `elapsed_ms`, `selected` (id, paper, heading, RRF, cosine distance, BM25, ranks, `new`), `not_selected` (count) |
| `retrieval_end` | search done | `hits` (rank, excerpt, similarity = 1 − distance, BM25, RRF, `selected_by`, status `in_prompt` / `retrieved_not_in_prompt`), `not_selected` (status `considered_not_selected`), `missing_documents`, `papers_not_retrieved`, `context_limit` |
| `stage_end` | a stage ends | `status`, `elapsed_ms`, `calls` (the router's call log), `models` (what actually answered), `engine` (llm/python), `notes`, `warnings` (`kind`: reference_fallback, rule_fallback, retry, repair; `cause`), `degraded`, `mock`, `output` (summary of what the stage produced), `error` (`kind`: model_unavailable, invalid_output, retrieval_failure, exception) or `reason` when skipped |
| `result` | the plan is ready | `plan`, `elapsed_ms`, `totals` (requests, local/cloud calls, mock answers, cache hits/misses, failures, tokens, cost), `fallbacks` |
| `run_failed` | the pipeline raised | `step: "error"`, `failed_stage`, `error_type`, `error` (stages after the failed one were already sent as `skipped`) |

## Rules the events follow

- A stage whose model never answered (Ollama down, model not installed, timeouts, all providers failed) ends
  `failed` with `error.kind = "model_unavailable"`, even though the pipeline continues with reference data.
- A stage whose model answered but whose every answer was unreadable ends `failed` with `invalid_output`.
- A mock answer is always `tier: "mock"`, `provider: "Mock (offline rules)"`, `outcome: "mock"`. Its tokens are not
  counted in the totals.
- Retrieval and Checks are Python only: no `llm_*` events, `models: []`, `engine: "python"`.
- Canvas and Strategist report `output.rag` (how many retrieved passages were in their prompt); Planner and Roadmap
  Generator receive no retrieved text.
- Cloud cost is an estimate (logged tokens × list price in `dentai/config.py`). Local calls cost $0 in API fees.

Model calls run in a worker thread per stage and report through `LLMRouter.on_call`, so `llm_start` reaches the
browser while the model is still working. The receptionist (chat) never sets `on_call` and is unchanged.

The web app reads the stream in `web/src/live/planRun.js`, folds it into panel state in `web/src/live/planTrace.js`
(pure functions, tested with `node --test`), and draws it in `web/src/components/plan/PlanInspector.jsx`.
