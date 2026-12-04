/* Clinic plan "Behind the scenes": turns the events streamed by POST /clinic-plan (trace protocol v1, see
   dentai/plan/pipeline.py) into the state the panel draws. Pure functions, no React, so it can be tested with
   `node --test`. Nothing here invents a value: a figure the server did not send stays null and is shown as N/A. */

export const STAGES = [
  ['planner', 'Planner'], ['retrieval', 'Retrieval'], ['canvas', 'Canvas Analysis'],
  ['strategist', 'Strategist'], ['roadmap', 'Roadmap Generator'], ['checks', 'Plan Validation / Checks'],
];
export const TIER_LABEL = { local: 'Local', cheap: 'Cheap', strong: 'Strong', mock: 'Mock', cache: 'Cache' };
export const STATUS_LABEL = {
  waiting: 'Waiting', running: 'Running', done: 'Completed', failed: 'Failed', skipped: 'Skipped',
  interrupted: 'Interrupted', not_reached: 'Not reached',
};

const stage = ([id, name]) => ({
  id, name, description: null, llmTask: null, plannedRoute: null, engine: null, status: 'waiting',
  startTs: null, endTs: null, startMs: null, endMs: null, elapsedMs: null, calls: [], warnings: [], notes: [],
  error: null, output: null, models: [], degraded: false, mock: false, reason: null, checks: [], attempts: [],
});

export function emptyTrace() {
  return {
    runId: null, status: 'idle', clientStart: null, serverStart: null, lastSeq: 0, seen: new Set(), events: 0,
    mode: null, mockMode: null, mockReason: null, configured: null, caseInfo: null, contextLimit: null,
    stages: Object.fromEntries(STAGES.map((s) => [s[0], stage(s)])), order: STAGES.map((s) => s[0]),
    attempts: [], retrieval: null, totals: null, fallbacks: [], elapsedMs: null, lastMs: 0,
    runError: null, clientErrors: [], endedAt: null,
  };
}

export function startTrace() {
  return { ...emptyTrace(), status: 'running', clientStart: Date.now() };
}

const attemptKey = (ev) => `${ev.call_id}#${ev.attempt}`;

function attemptFrom(ev) {
  return {
    key: attemptKey(ev), callId: ev.call_id, attempt: ev.attempt, stage: ev.step, agent: ev.agent, task: ev.task,
    tier: ev.tier, model: ev.model ?? null, provider: ev.provider, fallback: !!ev.fallback, fallbackFrom: ev.fallback_from ?? null,
    plannedTier: ev.planned_tier, plannedModel: ev.planned_model, routeReason: ev.route_reason, escalated: !!ev.escalated,
    cache: ev.cache ?? null, status: 'running', startMs: ev.t_ms, startTs: ev.ts, endMs: null, latencyS: null,
    inputTokens: null, outputTokens: null, tokensMeasured: null, costUsd: null, error: null, errorKind: null,
    reason: null, timings: null, note: null,
  };
}

/* Applies one server event. Returns the same trace object (mutated) so callers can bump a version. */
export function applyEvent(trace, ev) {
  if (!ev || typeof ev !== 'object') return trace;
  if (typeof ev.seq === 'number') {
    if (trace.seen.has(ev.seq)) return trace;      // a repeated line
    trace.seen.add(ev.seq);
    trace.lastSeq = Math.max(trace.lastSeq, ev.seq);
  }
  trace.events += 1;
  if (typeof ev.t_ms === 'number') trace.lastMs = Math.max(trace.lastMs, ev.t_ms);
  const st = trace.stages[ev.step];

  switch (ev.type) {
    case 'run_start':
      Object.assign(trace, {
        runId: ev.run_id, serverStart: ev.ts, mode: ev.mode, mockMode: !!ev.mock_mode, mockReason: ev.mock_reason ?? null,
        configured: ev.configured ?? null, caseInfo: ev.case ?? null, contextLimit: ev.context_limit ?? null,
      });
      (ev.stages || []).forEach((s) => {
        if (!trace.stages[s.id]) return;
        Object.assign(trace.stages[s.id], { description: s.description, llmTask: s.llm_task, plannedRoute: s.planned_route ?? null,
          engine: s.llm_task ? 'llm' : 'python' });
      });
      break;
    case 'stage_start':
      if (!st) break;
      Object.assign(st, { status: 'running', startTs: ev.ts, startMs: ev.t_ms, description: ev.description ?? st.description });
      if (!trace.runId) trace.runId = ev.run_id;
      break;
    case 'llm_start': {
      const a = attemptFrom(ev);
      trace.attempts.push(a);
      st?.attempts.push(a.key);
      break;
    }
    case 'llm_end': {
      let a = trace.attempts.find((x) => x.key === attemptKey(ev));
      if (!a) { a = attemptFrom(ev); trace.attempts.push(a); st?.attempts.push(a.key); }
      Object.assign(a, {
        status: ev.outcome, endMs: ev.t_ms, latencyS: ev.latency_s ?? null, cache: ev.cache ?? a.cache,
        inputTokens: ev.input_tokens ?? null, outputTokens: ev.output_tokens ?? null, tokensMeasured: ev.tokens_measured ?? null,
        costUsd: ev.cost_usd ?? null, error: ev.error ?? null, errorKind: ev.error_kind ?? null, timings: ev.timings ?? null,
        note: ev.note ?? null, model: ev.model ?? a.model,
      });
      break;
    }
    case 'llm_unavailable': {
      const a = { ...attemptFrom(ev), status: 'unavailable', endMs: ev.t_ms, reason: ev.reason ?? null };
      trace.attempts.push(a);
      st?.attempts.push(a.key);
      break;
    }
    case 'output_check':
      st?.checks.push({ agent: ev.agent, model: ev.model, tier: ev.tier, result: ev.result, detail: ev.detail });
      break;
    case 'retrieval_start':
      trace.retrieval = {
        status: 'running', queries: ev.queries || [], k: ev.k, method: ev.method, engine: ev.engine, embedder: ev.embedder,
        corpus: ev.corpus || [], perQuery: [], hits: null, notSelected: null, missing: null, notRetrieved: null, contextLimit: trace.contextLimit,
      };
      break;
    case 'retrieval_query':
      if (!trace.retrieval) break;
      trace.retrieval.perQuery.push({ query: ev.query, index: ev.index, of: ev.of, elapsedMs: ev.elapsed_ms, selected: ev.selected || [],
        notSelected: ev.not_selected ?? null, vectorCandidates: ev.vector_candidates ?? null, bm25Candidates: ev.bm25_candidates ?? null });
      break;
    case 'retrieval_end':
      if (!trace.retrieval) break;
      Object.assign(trace.retrieval, { status: 'done', hits: ev.hits || [], notSelected: ev.not_selected || [], missing: ev.missing_documents || [],
        notRetrieved: ev.papers_not_retrieved || [], contextLimit: ev.context_limit ?? trace.contextLimit });
      break;
    case 'stage_end':
      if (!st) break;
      Object.assign(st, {
        status: ev.status === 'done' ? 'done' : ev.status, endTs: ev.ts, endMs: ev.t_ms, elapsedMs: ev.elapsed_ms ?? null,
        calls: ev.calls || [], warnings: ev.warnings || [], notes: ev.notes || [], error: ev.error ?? null, output: ev.output ?? null,
        models: ev.models || [], degraded: !!ev.degraded, mock: !!ev.mock, reason: ev.reason ?? null, engine: ev.engine ?? st.engine,
      });
      if (ev.step === 'retrieval' && ev.status === 'failed' && trace.retrieval) trace.retrieval.status = 'failed';
      break;
    case 'result':
      Object.assign(trace, { status: 'done', totals: ev.totals ?? null, fallbacks: ev.fallbacks || [], elapsedMs: ev.elapsed_ms ?? null, endedAt: Date.now() });
      break;
    case 'run_failed':
      trace.status = 'failed';
      trace.runError = { stage: ev.failed_stage ?? null, message: ev.error, type: ev.error_type ?? null, atMs: ev.t_ms ?? null };
      trace.endedAt = Date.now();
      break;
    default:
      if (ev.step === 'error') {           // an older server: {"step": "error", "error": "..."}
        trace.status = 'failed';
        trace.runError = { stage: null, message: ev.error, type: null, atMs: null };
        trace.endedAt = Date.now();
      } else if (ev.step === 'result') {
        trace.status = 'done';
        trace.endedAt = Date.now();
      }
  }
  return trace;
}

/* The client ended the run without a result: stopped by the user, or the connection closed. */
export function interruptTrace(trace, message) {
  if (trace.status !== 'running') return trace;
  trace.status = 'interrupted';
  trace.runError = { stage: null, message, type: 'Interrupted', atMs: trace.lastMs };
  trace.endedAt = Date.now();
  let seenRunning = false;
  for (const id of trace.order) {
    const s = trace.stages[id];
    if (s.status === 'running') { s.status = 'interrupted'; seenRunning = true; s.reason = message; }
    else if (s.status === 'waiting') { s.status = 'not_reached'; s.reason = seenRunning ? 'The run stopped before this stage started.' : message; }
  }
  trace.attempts.filter((a) => a.status === 'running').forEach((a) => { a.status = 'interrupted'; });
  return trace;
}

export function clientError(trace, message) {
  trace.clientErrors.push(message);
  return trace;
}

/* The stage that failed or stopped the run, if any. */
export function failedStage(trace) {
  if (trace.runError?.stage) return trace.runError.stage;
  return trace.order.find((id) => ['failed', 'interrupted'].includes(trace.stages[id].status)) ?? null;
}

const SENT = new Set(['ok', 'error', 'interrupted', 'running']);   // a request actually went to a model

/* What the Performance tab shows. null = not available (shown as N/A), never 0 by default. */
export function performance(trace) {
  const at = trace.attempts;
  const sent = at.filter((a) => SENT.has(a.status) && a.tier !== 'mock');
  const ok = at.filter((a) => a.status === 'ok');
  const local = sent.filter((a) => a.tier === 'local');
  const cloud = sent.filter((a) => a.tier === 'cheap' || a.tier === 'strong');
  const tokenRows = ok.filter((a) => a.inputTokens != null);
  const sum = (rows, k) => rows.reduce((n, a) => n + (a[k] || 0), 0);
  const cacheOn = trace.configured ? trace.configured.cache !== false : null;
  // One cache lookup per model call (not per provider attempt): hit if it was answered from the cache.
  const lookups = new Map();
  at.filter((a) => a.cache === 'hit' || a.cache === 'miss').forEach((a) => lookups.set(a.callId, lookups.get(a.callId) === 'hit' || a.cache === 'hit' ? 'hit' : 'miss'));
  const cloudOk = ok.filter((a) => a.tier === 'cheap' || a.tier === 'strong');
  const ended = ['done', 'failed', 'interrupted'].includes(trace.status);
  return {
    totalMs: trace.elapsedMs ?? (ended && trace.lastMs ? trace.lastMs : null),
    totalMeasuredTo: trace.elapsedMs != null ? 'result' : ended ? 'last event' : null,
    stages: trace.order.map((id) => ({ id, name: trace.stages[id].name, ms: trace.stages[id].elapsedMs, status: trace.stages[id].status,
      startMs: trace.stages[id].startMs, engine: trace.stages[id].engine })),
    llmCalls: trace.status === 'idle' ? null : sent.length,
    localCalls: trace.status === 'idle' ? null : local.length,
    cloudCalls: trace.status === 'idle' ? null : cloud.length,
    failedCalls: trace.status === 'idle' ? null : at.filter((a) => a.status === 'error').length,
    notSent: trace.status === 'idle' ? null : at.filter((a) => a.status === 'unavailable').length,
    mockAnswers: trace.status === 'idle' ? null : at.filter((a) => a.status === 'mock').length,
    inputTokens: tokenRows.length ? sum(tokenRows, 'inputTokens') : null,
    outputTokens: tokenRows.length ? sum(tokenRows, 'outputTokens') : null,
    tokensEstimated: tokenRows.some((a) => a.tokensMeasured === false),
    cloudCostUsd: cloudOk.length ? cloudOk.reduce((n, a) => n + (a.costUsd || 0), 0) : null,
    localApiCostUsd: local.length ? 0 : null,
    cacheHits: cacheOn === false || !lookups.size ? null : [...lookups.values()].filter((v) => v === 'hit').length,
    cacheMisses: cacheOn === false || !lookups.size ? null : [...lookups.values()].filter((v) => v === 'miss').length,
    cacheOn,
  };
}

/* The model shown for a stage: what actually answered, else what is being tried, else nothing. */
export function stageModel(trace, id) {
  const s = trace.stages[id];
  if (s.engine === 'python') return { kind: 'python' };
  if (s.models.length) return { kind: 'answered', models: s.models };
  const mine = trace.attempts.filter((a) => a.stage === id);
  const live = mine.filter((a) => a.status === 'running' || a.status === 'interrupted').at(-1);
  if (live) return { kind: live.status === 'running' ? 'trying' : 'interrupted', models: [{ model: live.model, tier: live.tier, provider: live.provider }] };
  return { kind: 'none' };
}

export const tierLabel = (tier) => TIER_LABEL[tier] || tier || 'N/A';
