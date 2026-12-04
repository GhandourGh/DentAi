/* Clinic plan "Behind the scenes": the reducer (src/live/planTrace.js) and the run store (src/live/planRun.js).
   The fixtures are event streams recorded from POST /clinic-plan (real pipeline and API; the model was a test
   stand-in for Ollama, or missing, or the retrieval was made to fail). */
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { applyEvent, emptyTrace, failedStage, interruptTrace, performance, stageModel, startTrace } from '../src/live/planTrace.js';
import { createPlanRun } from '../src/live/planRun.js';

const load = (name) => readFileSync(new URL(`./fixtures/${name}`, import.meta.url), 'utf8');
const events = (name) => load(name).trim().split('\n').map((l) => JSON.parse(l));
const replay = (evs) => evs.reduce((t, ev) => applyEvent(t, ev), startTrace());

test('a local run: real model names, measured durations, every stage completed', () => {
  const t = replay(events('plan-stream-local-bakery.jsonl'));
  assert.equal(t.status, 'done');
  assert.equal(t.mode, 'local');
  assert.deepEqual(t.order.map((id) => t.stages[id].status), Array(6).fill('done'));
  for (const id of ['planner', 'canvas', 'strategist', 'roadmap']) {
    const m = stageModel(t, id);
    assert.equal(m.kind, 'answered');
    assert.deepEqual(m.models.map((x) => [x.model, x.tier, x.provider]), [['qwen2.5:7b', 'local', 'Ollama']]);
    assert.ok(t.stages[id].elapsedMs > 0);
  }
  assert.equal(stageModel(t, 'retrieval').kind, 'python');
  assert.equal(stageModel(t, 'checks').kind, 'python');
  assert.equal(t.stages.planner.output.organisation, 'Boulangerie Martin');
  const p = performance(t);
  assert.equal(p.llmCalls, 4);
  assert.equal(p.localCalls, 4);
  assert.equal(p.cloudCalls, 0);
  assert.equal(p.cloudCostUsd, null);          // no cloud call: N/A, not $0
  assert.equal(p.localApiCostUsd, 0);
  assert.equal(p.totalMs, t.elapsedMs);
  assert.equal(p.inputTokens, t.attempts.reduce((n, a) => n + a.inputTokens, 0));
  assert.equal(p.tokensEstimated, false);
});

test('reference data used for the case is listed with its cause', () => {
  const t = replay(events('plan-stream-local-bakery.jsonl'));
  const w = t.stages.canvas.warnings;
  assert.ok(w.length > 0 && w.every((x) => x.kind === 'reference_fallback' && x.cause));
  assert.ok(t.fallbacks.length >= w.length);
});

test('retrieval: ranks, scores and statuses come from the stream', () => {
  const t = replay(events('plan-stream-local-bakery.jsonl'));
  const r = t.retrieval;
  assert.equal(r.status, 'done');
  assert.equal(r.perQuery.length, r.queries.length);
  assert.deepEqual(r.hits.map((h) => h.rank), r.hits.map((_, i) => i + 1));
  assert.ok(r.hits.every((h) => h.status === (h.rank <= r.contextLimit ? 'in_prompt' : 'retrieved_not_in_prompt')));
  const ids = new Set(r.hits.map((h) => h.id));
  assert.ok(r.notSelected.every((h) => !ids.has(h.id)));
});

test('a missing model is a failure, never a Qwen answer', () => {
  const t = replay(events('plan-stream-model-missing.jsonl'));
  for (const id of ['planner', 'canvas', 'strategist', 'roadmap']) {
    assert.equal(t.stages[id].status, 'failed');
    assert.match(t.stages[id].error.message, /not installed/);
    assert.ok(t.stages[id].models.every((m) => m.tier === 'mock'));
  }
  assert.ok(!t.attempts.some((a) => a.tier === 'local' && a.status === 'ok'));
  const p = performance(t);
  assert.deepEqual([p.llmCalls, p.localCalls, p.notSent, p.mockAnswers], [0, 0, 4, 4]);
  assert.equal(p.inputTokens, null);           // mock answers have no real tokens: N/A
  assert.equal(p.localApiCostUsd, null);
  assert.equal(failedStage(t), 'planner');
});

test('a failed run keeps the trace and names the stage', () => {
  const t = replay(events('plan-stream-retrieval-failure.jsonl'));
  assert.equal(t.status, 'failed');
  assert.equal(t.runError.stage, 'retrieval');
  assert.match(t.runError.message, /vector store unreadable/);
  assert.equal(t.stages.planner.status, 'done');
  assert.equal(t.stages.retrieval.status, 'failed');
  assert.deepEqual(['canvas', 'strategist', 'roadmap', 'checks'].map((id) => t.stages[id].status), Array(4).fill('skipped'));
  assert.equal(failedStage(t), 'retrieval');
});

test('repeated lines are ignored and unknown event types do not break the trace', () => {
  const evs = events('plan-stream-local-bakery.jsonl');
  const t = replay([...evs.slice(0, 5), evs[3], { type: 'something_new', step: 'planner', seq: 999, run_id: evs[0].run_id }, ...evs.slice(5)]);
  assert.equal(t.status, 'done');
  assert.equal(t.attempts.length, replay(evs).attempts.length);
});

test('an interrupted run marks the running stage and what was not reached', () => {
  const evs = events('plan-stream-local-bakery.jsonl');
  const cut = evs.findIndex((e) => e.type === 'llm_start' && e.step === 'canvas');
  const t = interruptTrace(replay(evs.slice(0, cut + 1)), 'Stopped from this page.');
  assert.equal(t.status, 'interrupted');
  assert.equal(t.stages.canvas.status, 'interrupted');
  assert.deepEqual(['strategist', 'roadmap', 'checks'].map((id) => t.stages[id].status), Array(3).fill('not_reached'));
  assert.equal(stageModel(t, 'canvas').kind, 'interrupted');
  assert.equal(performance(t).totalMeasuredTo, 'last event');
});

test('nothing is shown as zero before a run', () => {
  const p = performance(emptyTrace());
  for (const k of ['llmCalls', 'localCalls', 'cloudCalls', 'failedCalls', 'inputTokens', 'cloudCostUsd', 'cacheHits', 'totalMs']) assert.equal(p[k], null, k);
});

/* ---------------------------------------------------------------- the run store, with a streamed response */
function streamingFetch(text, { splitEvery = 97, status = 200 } = {}) {
  const calls = [];
  const fetchImpl = async (url, init) => {
    calls.push({ url, body: JSON.parse(init.body) });
    const bytes = new TextEncoder().encode(text);
    let i = 0;
    const body = new ReadableStream({ pull(c) { if (i >= bytes.length) c.close(); else { c.enqueue(bytes.slice(i, i + splitEvery)); i += splitEvery; } } });
    return new Response(body, { status, headers: { 'Content-Type': 'application/x-ndjson' } });
  };
  return { fetchImpl, calls };
}

test('the store reads a stream split at arbitrary byte boundaries, and a new run starts a new trace', async () => {
  const { fetchImpl, calls } = streamingFetch(load('plan-stream-local-bakery.jsonl'));
  const run = createPlanRun({ fetchImpl });
  let updates = 0;
  run.subscribe(() => { updates += 1; });
  await run.generate({ mode: 'local', caseText: 'Boulangerie Martin is a family bakery.' });
  const s = run.getState();
  assert.equal(s.busy, false);
  assert.equal(s.trace.status, 'done');
  assert.equal(s.plan.case.organisation, 'Boulangerie Martin');
  assert.equal(s.error, '');
  assert.ok(updates > 10, 'the panel is updated while the stream arrives');
  assert.deepEqual(calls[0].body, { mode: 'local', case: 'Boulangerie Martin is a family bakery.' });
  const first = s.trace;
  await run.generate({ mode: 'cloud' });
  assert.notEqual(run.getState().trace, first);
  assert.equal(calls[1].body.mode, 'cloud');
});

test('the store keeps the trace of a failed run and reports the failed stage', async () => {
  const run = createPlanRun(streamingFetch(load('plan-stream-retrieval-failure.jsonl')));
  await run.generate({ mode: 'local' });
  const s = run.getState();
  assert.equal(s.trace.status, 'failed');
  assert.match(s.error, /stage: retrieval/);
  assert.equal(s.trace.stages.planner.status, 'done');
  assert.equal(s.plan, null);
});

test('a stream that ends without a result is an interruption, not a success', async () => {
  const text = load('plan-stream-local-bakery.jsonl').split('\n').slice(0, 12).join('\n') + '\n';
  const run = createPlanRun(streamingFetch(text));
  await run.generate({ mode: 'local' });
  const s = run.getState();
  assert.equal(s.trace.status, 'interrupted');
  assert.match(s.error, /connection closed/);
});

test('an unreachable API and an HTTP error are reported', async () => {
  const down = createPlanRun({ fetchImpl: async () => { throw new TypeError('fetch failed'); } });
  await down.generate({ mode: 'local' });
  assert.match(down.getState().error, /Could not reach the DentAi API/);
  assert.equal(down.getState().trace.status, 'failed');
  const bad = createPlanRun({ fetchImpl: async () => new Response(JSON.stringify({ detail: [{ msg: 'too long' }] }), { status: 422 }) });
  await bad.generate({ mode: 'local', caseText: 'x'.repeat(9000) });
  assert.match(bad.getState().error, /422.*too long/);
});

test('stop() aborts the request and marks the run as interrupted', async () => {
  const fetchImpl = (url, init) => new Promise((resolve, reject) => {
    const head = new TextEncoder().encode(load('plan-stream-local-bakery.jsonl').split('\n').slice(0, 4).join('\n') + '\n');
    const body = new ReadableStream({ start(c) { c.enqueue(head); init.signal.addEventListener('abort', () => c.error(new DOMException('aborted', 'AbortError'))); } });
    resolve(new Response(body, { status: 200 }));
  });
  const run = createPlanRun({ fetchImpl });
  const done = run.generate({ mode: 'local' });
  await new Promise((r) => setTimeout(r, 20));
  assert.equal(run.getState().trace.stages.planner.status, 'running');
  run.stop();
  await done;
  const s = run.getState();
  assert.equal(s.trace.status, 'interrupted');
  assert.equal(s.trace.stages.planner.status, 'interrupted');
  assert.match(s.trace.runError.message, /Stopped from this page/);
});
