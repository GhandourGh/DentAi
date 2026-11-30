/* Real-backend store: same methods and state shape as src/mock/store.js, but every message goes to the
   DentAi FastAPI backend (api/main.py) through the /api proxy in vite.config.js. The components are the
   ones from the design; only the data behind them is real. */
import { UI, fill, setCurrency } from '../lib/i18n.js';
import { AGENTS, CLINIC, KB, L } from './clinic.js';
import { MODELS, SCENARIOS, profile, usesLlm } from './planner.js';
import { applyLiveText } from './text.js';

const API = import.meta.env?.VITE_DENTAI_API || '/api';

applyLiveText(UI);
setCurrency('USD');

/* Which inspector agent a backend call or reply belongs to. */
const AGENT_OF = { Router: 'router', Guardrail: 'router', Retriever: 'info', Info: 'info', Booking: 'booking',
  Triage: 'triage', Chat: 'chat', Evaluator: 'evaluator', Summary: 'summary' };
const ORDER = ['router', 'info', 'booking', 'triage', 'chat', 'evaluator', 'summary'];
const STAGES = ['understanding', 'preparing']; // no 'searching' step: the API does not say if it searches

const INTENT_LABEL = {
  info: L('Clinic question', 'Question sur le cabinet'), booking: L('Booking', 'Rendez-vous'), emergency: L('Emergency', 'Urgence'),
  handoff: L('Speak to the team', 'Parler à l’équipe'), contact: L('Contact details', 'Coordonnées'), other: L('Conversation', 'Conversation'),
};
const TITLE = {
  info: L('Clinic question', 'Question sur le cabinet'), booking: L('Booking request', 'Demande de rendez-vous'),
  emergency: L('Emergency', 'Urgence'), handoff: L('Asked for a person', 'Demande à parler à une personne'), other: L('Conversation', 'Conversation'),
  contact: L('Contact details', 'Coordonnées'), Guardrail: L('Blocked request', 'Demande bloquée'), summary: L('Staff summary', 'Synthèse équipe'),
};
const label = (text) => ({ en: text, fr: text });

/* Replies can use simple Markdown. Headings become bold, lists get bullets, and the chat shows **bold**. */
const readable = (text) => text.replace(/^#+\s+(.+)$/gm, '**$1**').replace(/^- /gm, '• ');
/* A booking is shown as a card, so its text is only one short line. */
const bookedText = (a) => fill(UI[a.lang === 'fr' ? 'fr' : 'en'][a.replaces ? 'cardMoved' : 'cardReady'], { name: a.patient, ref: a.replaces });
const newSessionId = () => globalThis.crypto?.randomUUID?.() ?? `web-${Date.now()}-${Math.random().toString(36).slice(2)}`;

function methodOf(trace, agent) {
  const line = trace.find((x) => x.startsWith('Router -> '));
  if (!line) return agent === 'Guardrail' ? 'rules' : 'rules';
  const by = (line.match(/\(by (.*)\)$/) || [])[1] || '';
  if (/rule|^-$/.test(by)) return 'rules';
  if (/cache/.test(by)) return 'cache';
  return 'llm';
}

/* Turns one /chat response into the plan + measured profile the inspector draws. */
function buildPlan(text, data, mode) {
  const trace = data.trace || [];
  const calls = data.calls || [];
  const agentId = AGENT_OF[data.agent] || 'chat';
  const ids = new Set(agentId === 'summary' ? ['summary'] : ['router', agentId]);
  (data.agents || []).forEach((name) => AGENT_OF[name] && ids.add(AGENT_OF[name]));
  calls.forEach((c) => ids.add(AGENT_OF[c.agent] || 'router'));
  if (trace.some((x) => x.startsWith('Evaluator') || x.startsWith('Retried'))) ids.add('evaluator');
  const order = ORDER.filter((id) => ids.has(id));

  // Sources: each retrieved chunk gets a KB entry; "used" = cited by the reply (citations are chosen by code).
  const cited = new Set(data.citations || []);
  const retrieval = (data.sources || []).map((h, i) => {
    const id = `${h.source}#${(h.heading || h.title || i).toString().toLowerCase().replace(/\W+/g, '-')}`;
    KB[id] = { doc: h.source, section: label(h.heading || h.title || h.source), text: label((h.text || '').replace(/^\[[^\]\n]*\][^\n]*\n+/, '').trim()), updated: null, title: h.title };
    const score = h.distance == null ? null : Math.max(0, Math.min(1, 1 - h.distance));
    return { id, score, used: true, cached: false, bm25: h.bm25, distance: h.distance };
  });
  const citedIds = retrieval.filter((r) => cited.has(KB[r.id].title)).map((r) => r.id);
  // A cited document with no retrieved chunk (fixed replies such as "running late") still gets a card.
  (data.citations || []).filter((c) => !retrieval.some((r) => KB[r.id].title === c)).forEach((c) => {
    const id = `cite#${c}`;
    KB[id] = { doc: c, section: label(c), text: label(''), updated: null, title: c };
    citedIds.push(id);
  });

  // Time: each model call's measured latency; the rest of the server time is Python (rules, retrieval, tools).
  const llmMs = calls.reduce((a, c) => a + (c.cached ? 0 : c.latency_s * 1000), 0);
  const pyMs = Math.max(1, (data.elapsed_ms || 0) - llmMs);
  const pyHome = order.includes('info') ? 'info' : agentId === 'router' ? 'router' : agentId;
  let offset = 0;
  const steps = order.map((id) => {
    const mine = calls.filter((c) => (AGENT_OF[c.agent] || 'router') === id);
    const ops = mine.map((c) => ({
      name: `${c.task} · ${c.model}`, kind: 'llm', took: c.cached ? 0 : Math.round(c.latency_s * 1000), cached: c.cached,
      tin: c.input_tokens, tout: c.output_tokens, cost: c.cost_usd, detail: label(c.reason + (c.cached ? ' (cached)' : '')),
    }));
    if (id === pyHome) ops.unshift({ name: id === 'info' ? 'retrieve + rules' : 'rules', kind: 'python', took: Math.round(pyMs), detail: label(id === 'info' ? 'Vector + BM25 retrieval, guardrails and routing rules' : 'Guardrails and routing rules') });
    const ms = ops.reduce((a, o) => a + o.took, 0);
    const real = mine.filter((c) => !c.cached);
    const step = { agent: id, ops, ms, start: offset, tin: real.reduce((a, c) => a + c.input_tokens, 0), tout: real.reduce((a, c) => a + c.output_tokens, 0), calls: real.length, engine: real.length ? 'llm' : 'python' };
    offset += ms;
    return step;
  });
  const sum = (k) => steps.reduce((a, s) => a + s[k], 0);
  const measured = { mode, steps, tin: sum('tin'), tout: sum('tout'), calls: sum('calls'), delivery: 0, ttft: offset, total: offset,
    cost: calls.reduce((a, c) => a + (c.cost_usd || 0), 0) };

  const evalLine = [...trace].reverse().find((x) => /Evaluator: passed=/.test(x));
  const passed = evalLine ? /passed=True/.test(evalLine) : null;
  const cacheHit = trace.find((x) => x.startsWith('Semantic cache hit'));
  const exactFact = trace.some((x) => x.startsWith('Exact fact'));
  const routerLine = trace.find((x) => x.startsWith('Router -> '));
  const intentKey = data.intent || 'other';
  const triageLine = trace.find((x) => x.startsWith('Triage level:'));
  const level = triageLine ? (triageLine.match(/Triage level: ([\w-]+)/) || [])[1] : null;

  const io = (id) => {
    if (id === 'router') return { input: { message: text, language: (trace[0] || '').replace('Language: ', '') }, output: { intent: intentKey, decided_by: routerLine ? routerLine.replace(/^.*\(by /, '').replace(/\)$/, '') : trace.at(-1) } };
    if (id === 'evaluator') return { input: { draft: 'reply + retrieved context' }, output: { passed, note: evalLine || null } };
    if (id === agentId) return { input: { message: text }, output: { reply: data.reply, choices: data.choices?.options?.map((o) => o.value) ?? null, citations: data.citations || [] } };
    return { input: {}, output: {} };
  };

  return {
    kind: 'turn', mode, measured,
    title: TITLE[data.agent === 'Guardrail' ? 'Guardrail' : intentKey] || TITLE.other,
    intent: { key: intentKey, label: INTENT_LABEL[intentKey] || label(intentKey), confidence: null, method: cacheHit ? 'cache' : methodOf(trace, data.agent) },
    routing: label(trace.join(' · ')),
    steps: order.map((id) => ({ agent: id, ...io(id) })),
    cache: exactFact ? { status: 'bypass', key: null, note: label('Exact fact read from the clinic documents: no search, model or saved answer needed.') }
      : cacheHit ? { status: 'hit', key: null, note: label(cacheHit) }
      : order.includes('info') && intentKey === 'info' && retrieval.length ? { status: 'miss', key: null, note: label('No semantic cache match: the answer was generated from the documents.') }
        : { status: 'bypass', key: null, note: label('The semantic cache is only used for a first English clinic question.') },
    validation: passed == null
      ? { status: order.includes('info') ? 'rules' : 'not_required', note: label(order.includes('info') ? 'Fixed reply or cached answer, no model draft to check.' : 'Only RAG answers are checked by the Evaluator.'), checks: [] }
      : { status: passed ? 'passed' : 'abstained', note: label(evalLine), checks: [{ label: label('Answer supported by the retrieved sources'), ok: passed }] },
    retrieval,
    reply: {
      text: data.appointment ? bookedText(data.appointment) : readable(data.reply),
      sources: citedIds,
      block: data.appointment ? { type: 'booking', appointment: data.appointment } : level === 'life-threatening' ? { type: 'triage', level: 'red' } : level === 'urgent' ? { type: 'triage', level: 'urgent' } : null,
      quick: data.choices?.options?.length ? data.choices.options.map((o) => ({ label: label(o.label), text: o.value })) : null,
    },
    error: data.llm_error ? label(`A model call failed, so a fallback answered: ${data.llm_error}`) : null,
  };
}

function createStore(options) {
  const opts = options || {};
  const listeners = new Set();
  let version = 0;
  let nextId = 1;
  let active = null; // { controller, stopped, convId, run, message }
  let state = null;

  const id = (prefix) => prefix + nextId++;
  const notify = () => { version += 1; listeners.forEach((fn) => fn()); };
  const conv = (cid) => state.conversations.find((c) => c.id === (cid || state.activeId));
  const newConversation = () => ({
    id: id('c'), sessionId: newSessionId(), // made here, so stopping the first reply doesn't lose the conversation
    title: null, startedAt: Date.now(), messages: [], runs: [], refs: [], verified: [], tries: {},
    draft: null, verify: null, urgency: null, callback: null, selectedRunId: null, cost: 0,
  });

  async function api(path, init) {
    const r = await fetch(API + path, { headers: { 'Content-Type': 'application/json' }, ...init });
    if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
    return r.json();
  }

  async function checkHealth() {
    const target = state.connection;
    target.local = target.local === 'connected' ? 'connected' : 'connecting';
    target.cloud = target.cloud === 'connected' ? 'connected' : 'connecting';
    notify();
    try {
      const h = await api('/health');
      state.health = h;
      if (h.free_model) MODELS.local.name = MODELS.local.tag = h.free_model;
      MODELS.cloud.name = h.mock ? 'Offline rules (no API key)' : `${h.cheap_model} / ${h.strong_model}`;
      target.local = h.local_ready ? 'connected' : 'offline';
      target.cloud = h.mock ? 'offline' : 'connected';
      state.apiDown = false;
    } catch {
      target.local = target.cloud = 'offline';
      state.apiDown = true;
    }
    notify();
  }

  function openRun(c, plan, at) {
    const run = { id: id('r'), plan, mode: plan.mode, at, prof: plan.measured, status: 'running', finished: 0, current: 0, releasing: false, error: null, number: c.runs.length + 1 };
    c.runs.push(run);
    c.selectedRunId = run.id;
    return run;
  }

  const pendingPlan = (mode, title) => ({
    kind: 'turn', mode, title, measured: { mode, steps: [{ agent: 'router', ops: [], ms: 0, start: 0, tin: 0, tout: 0, calls: 0, engine: 'python' }], tin: 0, tout: 0, calls: 0, delivery: 0, ttft: null, total: 0, cost: 0 },
    intent: { key: 'other', label: label('…'), confidence: null, method: 'rules' }, routing: label(''), steps: [{ agent: 'router', input: {}, output: {} }],
    cache: { status: 'bypass', key: null, note: label('') }, validation: { status: 'pending', note: label(''), checks: [] }, retrieval: [], reply: null,
  });

  const wait = (ms) => new Promise((r) => setTimeout(r, ms));

  async function play(c, text) {
    const mode = state.mode;
    const at = Date.now();
    const run = openRun(c, pendingPlan(mode, label('…')), at);
    const message = { id: id('m'), role: 'assistant', at, runId: run.id, status: 'thinking', stage: STAGES[0], progress: 0, text: '', rows: null, sources: [], block: null, quick: null, tone: null };
    c.messages.push(message);
    const token = { controller: new AbortController(), stopped: false, convId: c.id };
    active = token;
    state.busy = c.id;
    notify();

    // The backend doesn't stream yet, so the stage label just moves along while we wait.
    let stage = 0;
    const ticker = setInterval(() => { if (stage < STAGES.length - 1) { message.stage = STAGES[++stage]; notify(); } }, 1600);
    let data;
    try {
      data = await api('/chat', { method: 'POST', body: JSON.stringify({ message: text, session_id: c.sessionId, mode }), signal: token.controller.signal });
    } catch (e) {
      clearInterval(ticker);
      if (token.stopped) return halt(token, run, message, 'stopped');
      run.error = label(`Couldn’t reach the DentAi API (${e.message}). Start it with: uvicorn api.main:app --reload`);
      message.retry = { type: 'text', text };
      state.apiDown = true;
      checkHealth();
      return halt(token, run, message, 'error');
    }
    clearInterval(ticker);
    if (token.stopped) return halt(token, run, message, 'stopped');

    c.sessionId = data.session_id;
    c.cost = data.cost_usd || 0;
    const plan = buildPlan(text, data, mode);
    run.plan = plan;
    run.prof = plan.measured;
    run.finished = plan.measured.steps.length;
    run.current = -1;
    run.error = plan.error;
    if (!c.title || plan.intent.key === 'emergency') c.title = plan.title;
    if (plan.reply.block?.type === 'triage') c.urgency = plan.reply.block.level;
    Object.assign(message, { text: plan.reply.text, sources: plan.reply.sources, block: plan.reply.block, quick: plan.reply.quick, status: 'streaming' });

    // Reveal the finished reply quickly, so it reads like the design. Not counted in the measurements.
    const reveal = Math.min(900, 120 + plan.reply.text.length * 4);
    const started = Date.now();
    while (!token.stopped) {
      message.progress = Math.min(1, (Date.now() - started) / reveal);
      notify();
      if (message.progress >= 1) break;
      await wait(30);
    }
    message.progress = 1;
    message.status = 'done';
    run.status = 'done';
    release(token);
    notify();
    return run;
  }

  function halt(token, run, message, status) {
    run.status = status;
    run.current = -1;
    if (message) { message.status = status; message.block = null; message.quick = null; message.sources = []; }
    release(token);
    notify();
    return run;
  }

  function release(token) {
    if (active === token) { active = null; state.busy = null; }
  }

  function init(lang, mode) {
    state = {
      lang, mode, connection: { local: 'connecting', cloud: 'connecting' }, conversations: [], activeId: null,
      bookings: {}, cacheKeys: new Set(), busy: null, summary: null, live: true, health: null, apiDown: false,
    };
    const fresh = newConversation();
    state.conversations.push(fresh);
    state.activeId = fresh.id;
    checkHealth();
  }

  /* ----------------------------------------------------------- actions */
  function send(value) {
    const c = conv();
    const raw = typeof value === 'string' ? value.trim() : value && value[state.lang];
    if (state.busy || !raw) return;
    c.messages.push({ id: id('m'), role: 'patient', at: Date.now(), text: raw, status: 'done' });
    c.startedAt = Date.now();
    play(c, raw);
  }

  /* Design buttons that send an event (forms) aren't used with the real backend: they send their label. */
  function act(event, patientText) {
    const text = patientText ? (typeof patientText === 'string' ? patientText : patientText[state.lang]) : event?.text;
    if (text) send(text);
  }

  function retry(messageId) {
    const c = conv();
    const i = c.messages.findIndex((m) => m.id === messageId);
    if (state.busy || i < 0 || !c.messages[i].retry) return;
    const { text } = c.messages[i].retry;
    c.messages.splice(i, 1);
    play(c, text);
  }

  function stop() {
    if (!active) return;
    active.stopped = true;
    active.controller.abort();
  }

  function startNew() {
    const empty = state.conversations.find((c) => !c.messages.length);
    const c = empty || newConversation();
    if (!empty) state.conversations.unshift(c);
    state.activeId = c.id;
    notify();
    return c;
  }

  function openConversation(cid) {
    if (cid === state.activeId) return;
    state.activeId = cid;
    notify();
  }

  function forget(c) {
    if (c.messages.length) api(`/session/${c.sessionId}`, { method: 'DELETE' }).catch(() => {});
  }

  function deleteConversation(cid) {
    if (active && active.convId === cid) stop();
    const c = conv(cid);
    if (c) forget(c);
    state.conversations = state.conversations.filter((x) => x.id !== cid);
    if (!state.conversations.length || state.activeId === cid) startNew();
    notify();
  }

  function runScenario(sid) {
    const scenario = SCENARIOS.find((s) => s.id === sid);
    if (!scenario || state.busy) return;
    startNew();
    send(scenario.text);
  }

  async function requestSummary() {
    const c = conv();
    if (state.busy) return;
    if (!c.messages.length) { state.summary = { status: 'empty', convId: c.id }; notify(); return; }
    const request = { status: 'loading', convId: c.id };
    state.summary = request;
    state.busy = c.id;
    notify();
    try {
      const data = await api(`/summary/${c.sessionId}?mode=${state.mode}`);
      const fake = buildPlan('(staff summary request)', { agent: 'Summary', intent: 'summary', reply: data.summary, trace: ['Staff asked for a summary'], calls: data.calls, elapsed_ms: data.elapsed_ms }, state.mode);
      fake.title = TITLE.summary;
      fake.kind = 'staff';
      fake.intent = { key: 'summary', label: label('Staff summary'), confidence: null, method: 'staff' };
      const run = openRun(c, fake, Date.now());
      Object.assign(run, { status: 'done', finished: fake.measured.steps.length, current: -1 });
      c.cost = data.cost_usd ?? c.cost;
      Object.assign(request, { status: 'ready', at: Date.now(), data: { text: data.summary } });
    } catch {
      request.status = 'error';
    }
    state.busy = null;
    notify();
  }

  function closeSummary() { state.summary = null; notify(); }
  function setMode(mode) { state.mode = mode; notify(); }
  function setLang(lang) { state.lang = lang; notify(); }
  function disconnect() { checkHealth(); }
  function reconnect() { checkHealth(); }
  function selectRun(runId) { conv().selectedRunId = runId; notify(); }

  function reset() {
    stop();
    state.conversations.forEach(forget);
    active = null;
    init(state.lang, 'local');
    notify();
  }

  /* --------------------------------------------------------- selectors */
  function runTotals(r, mode) {
    const p = !mode || mode === r.mode ? r.prof : profile(r.plan, mode);
    return { ...p, steps: p.steps };
  }

  function sessionTotals(c, mode) {
    return c.runs.reduce((a, r) => {
      const t = runTotals(r, mode);
      return { cost: a.cost + t.cost, calls: a.calls + t.calls, tin: a.tin + t.tin, tout: a.tout + t.tout };
    }, { cost: 0, calls: 0, tin: 0, tout: 0 });
  }

  const totalCost = () => state.conversations.reduce((a, c) => a + sessionTotals(c).cost, 0);

  function agentStates(r) {
    return AGENTS.map((agent) => {
      const index = r ? r.prof.steps.findIndex((s) => s.agent === agent.id) : -1;
      let status = r ? 'skipped' : 'idle';
      if (index >= 0) {
        if (r.status === 'running') status = 'running';
        else if (r.status === 'done') status = 'done';
        else if (r.status === 'error') status = 'error';
        else status = 'stopped';
      }
      return { agent, index, status, step: index >= 0 ? r.prof.steps[index] : null, io: index >= 0 ? r.plan.steps[index] : null };
    });
  }

  init(opts.lang || 'en', opts.mode || 'local');

  return {
    live: true,
    clinic: CLINIC,
    subscribe: (fn) => { listeners.add(fn); return () => listeners.delete(fn); },
    getVersion: () => version,
    getState: () => state,
    conversation: conv,
    send, act, retry, stop, startNew, openConversation, deleteConversation, runScenario,
    requestSummary, closeSummary, setMode, setLang, disconnect, reconnect, selectRun, reset,
    runTotals, sessionTotals, totalCost, agentStates, usesLlm,
  };
}

export { createStore, buildPlan };
