import { L, AGENTS, seedBookings } from './clinic.js';
import { MODELS, SCENARIOS, profile, usesLlm, planTurn, planSummary, buildSummary } from './planner.js';

/* Framework-free session store. It plays a plan back in real time, so the
   durations in the inspector match what the viewer waits through. */

const STAGE = { router: 'understanding', info: 'searching', booking: 'availability', triage: 'preparing', chat: 'preparing', evaluator: 'preparing', summary: 'preparing' };

function createStore(options) {
  const opts = options || {};
  const listeners = new Set();
  let version = 0;
  let nextId = 1;
  let active = null; // { fast, stopped, wake }
  let state = null;

  const id = (prefix) => prefix + nextId++;
  const notify = () => { version += 1; listeners.forEach((fn) => fn()); };
  const conv = (cid) => state.conversations.find((c) => c.id === (cid || state.activeId));

  const newConversation = (extra) => ({
    id: id('c'), title: null, startedAt: Date.now(), messages: [], runs: [], refs: [], verified: [], tries: {},
    draft: null, verify: null, urgency: null, callback: null, selectedRunId: null, ...extra,
  });

  const envFor = (c) => ({
    conv: c, bookings: state.bookings, cacheKeys: state.cacheKeys, lang: state.lang,
    offline: state.connection[state.mode] !== 'connected',
  });

  /* --------------------------------------------------------- recording */
  function openRun(c, plan, mode, at) {
    const prof = profile(plan, mode);
    const run = {
      id: id('r'), plan, mode, at, prof, status: 'running', finished: 0, current: -1, releasing: false, error: null,
      number: c.runs.length + 1,
    };
    c.runs.push(run);
    c.selectedRunId = run.id;
    return run;
  }

  function openReply(c, plan, run, at) {
    const m = {
      id: id('m'), role: 'assistant', at, runId: run.id, status: 'thinking', stage: STAGE[plan.steps[0].agent], progress: 0,
      text: plan.reply.text, rows: plan.reply.rows || null, sources: plan.reply.sources || [], block: plan.reply.block || null,
      quick: plan.reply.quick || null, tone: plan.reply.tone || null,
    };
    c.messages.push(m);
    return m;
  }

  function patientMessage(c, text, at) {
    c.messages.push({ id: id('m'), role: 'patient', at, text, status: 'done' });
  }

  function settle(c, plan, run, message) {
    run.status = 'done';
    run.finished = run.prof.steps.length;
    run.current = -1;
    run.releasing = false;
    if (plan.apply) plan.apply(c, state);
    if (message) { message.status = 'done'; message.progress = 1; }
  }

  /* ---------------------------------------------------------- playback */
  function wait(ms, token) {
    if (token.fast || token.stopped || ms < 2) return Promise.resolve();
    return new Promise((resolve) => {
      const timer = setTimeout(resolve, ms);
      token.wake = () => { clearTimeout(timer); resolve(); };
    });
  }

  async function play(c, plan, retryEvent, onDone) {
    const token = { fast: false, stopped: false, wake: null, convId: c.id };
    active = token;
    const now = Date.now();
    const run = openRun(c, plan, state.mode, now);
    const message = plan.reply ? openReply(c, plan, run, now) : null;
    state.busy = c.id;
    notify();

    for (let i = 0; i < run.prof.steps.length; i++) {
      const s = run.prof.steps[i];
      run.current = i;
      if (message) message.stage = STAGE[s.agent];
      notify();
      const offline = s.calls > 0 && state.connection[run.mode] !== 'connected';
      await wait(offline ? 900 : s.ms, token);
      if (token.stopped) return halt(token, run, message, 'stopped');
      if (offline) {
        run.error = L('Couldn’t reach ' + MODELS[run.mode].provider + ', so the model step didn’t run.', MODELS[run.mode].provider + ' est injoignable : l’étape du modèle n’a pas été exécutée.');
        if (message) message.retry = retryEvent;
        return halt(token, run, message, 'error');
      }
      run.finished = i + 1;
    }

    run.current = -1;
    if (message) {
      run.releasing = true;
      message.status = 'streaming';
      const started = Date.now();
      while (!token.stopped && !token.fast) {
        message.progress = Math.min(1, (Date.now() - started) / Math.max(1, run.prof.delivery));
        notify();
        if (message.progress >= 1) break;
        await wait(34, token);
      }
      // A stopped reply hides its controls, so its state change is not applied either.
      if (token.stopped) return halt(token, run, message, 'stopped');
    }
    settle(c, plan, run, message);
    release(token);
    if (onDone) onDone(run);
    notify();
    return run;
  }

  function release(token) {
    if (active === token) { active = null; state.busy = null; }
  }

  function halt(token, run, message, status) {
    run.status = status;
    run.releasing = false;
    if (message) { message.status = status; message.block = null; message.quick = null; message.sources = []; message.rows = null; }
    release(token);
    notify();
    return run;
  }

  /* Finishes a run at once when the viewer opens another conversation. */
  function flush() {
    if (!active) return;
    active.fast = true;
    if (active.wake) active.wake();
  }

  /* ----------------------------------------------------------- history */
  function record(c, event, patientText, at) {
    const plan = planTurn({ ...event, env: { ...envFor(c), offline: false } });
    if (patientText) patientMessage(c, patientText, at);
    const run = openRun(c, plan, state.mode, at + 1500);
    const message = plan.reply ? openReply(c, plan, run, at + 1500) : null;
    settle(c, plan, run, message);
  }

  function seedHistory() {
    const day = 86400000;
    const at = (days, h, m) => { const d = new Date(Date.now() - days * day); d.setHours(h, m, 0, 0); return d.getTime(); };
    const say = (c, text, t) => record(c, { type: 'text', text: text[state.lang] }, text, t);

    const hours = newConversation({ title: L('Hours and parking', 'Horaires et accès'), startedAt: at(1, 18, 42), sample: true });
    say(hours, L('Are you open on Saturday?', 'Êtes-vous ouverts le samedi ?'), at(1, 18, 42));
    say(hours, L('Is there parking nearby?', 'Y a-t-il un parking à proximité ?'), at(1, 18, 44));
    say(hours, L('Thank you', 'Merci'), at(1, 18, 45));

    const first = newConversation({ title: L('First visit', 'Première visite'), startedAt: at(3, 11, 8), sample: true });
    say(first, L('Hello', 'Bonjour'), at(3, 11, 8));
    say(first, L('What should I bring to my first visit?', 'Que dois-je apporter pour ma première visite ?'), at(3, 11, 9));

    const unknown = newConversation({ title: L('Question for the team', 'Question pour l’équipe'), startedAt: at(6, 9, 31), sample: true });
    say(unknown, L('Do you offer laser gum treatment?', 'Proposez-vous le traitement des gencives au laser ?'), at(6, 9, 31));

    state.conversations.push(hours, first, unknown);
    state.cacheKeys.clear(); // New chats start uncached, so the first question shows a full RAG run.
  }

  function init(lang, mode) {
    state = {
      lang, mode, connection: { local: 'connected', cloud: 'connected' }, conversations: [], activeId: null,
      bookings: seedBookings(), cacheKeys: new Set(), busy: null, summary: null,
    };
    const fresh = newConversation();
    state.conversations.push(fresh);
    state.activeId = fresh.id;
    seedHistory();
  }

  /* ----------------------------------------------------------- actions */
  function send(text) {
    const c = conv();
    const value = typeof text === 'string' ? text.trim() : text;
    if (state.busy || !value) return;
    const event = { type: 'text', text: typeof value === 'string' ? value : value[state.lang] };
    patientMessage(c, value, Date.now());
    c.startedAt = Date.now();
    run(c, event);
  }

  function run(c, event) {
    const plan = planTurn({ ...event, env: envFor(c) });
    // Titles use the topic and never the patient's own words.
    if (!c.sample && (!c.title || plan.intent.key === 'emergency')) c.title = plan.title;
    return play(c, plan, event);
  }

  /* Button and form events. Some also add a short patient message. */
  function act(event, patientText) {
    const c = conv();
    if (state.busy) return;
    if (patientText) patientMessage(c, patientText, Date.now());
    run(c, event);
  }

  function retry(messageId) {
    const c = conv();
    const i = c.messages.findIndex((m) => m.id === messageId);
    if (state.busy || i < 0 || !c.messages[i].retry) return;
    const event = c.messages[i].retry;
    c.messages.splice(i, 1);
    run(c, event);
  }

  function stop() {
    if (!active) return;
    active.stopped = true;
    if (active.wake) active.wake();
  }

  function startNew() {
    flush();
    const empty = state.conversations.find((c) => !c.messages.length);
    const c = empty || newConversation();
    if (!empty) state.conversations.unshift(c);
    state.activeId = c.id;
    notify();
    return c;
  }

  function openConversation(cid) {
    if (cid === state.activeId) return;
    flush();
    state.activeId = cid;
    notify();
  }

  function deleteConversation(cid) {
    if (active && active.convId === cid) stop();
    state.conversations = state.conversations.filter((c) => c.id !== cid);
    if (!state.conversations.length || state.activeId === cid) startNew();
    notify();
  }

  /* Waits for any flushed run to finish, then plays the preset in a new chat. */
  function runScenario(sid) {
    const scenario = SCENARIOS.find((s) => s.id === sid);
    const c = startNew();
    const begin = () => {
      if (state.activeId !== c.id) return;
      if (state.busy) return void setTimeout(begin, 20);
      send(scenario.text);
    };
    begin();
  }

  function requestSummary() {
    const c = conv();
    if (state.busy) return;
    const hasContent = c.runs.some((r) => r.status === 'done' && r.plan.kind !== 'staff');
    if (!hasContent) { state.summary = { status: 'empty', convId: c.id }; notify(); return; }
    state.summary = { status: 'loading', convId: c.id };
    const request = state.summary;
    play(c, planSummary(c), null, () => {
      Object.assign(request, { status: 'ready', at: Date.now(), data: buildSummary(c, state.bookings) });
    }).then((r) => {
      if (r.status !== 'done') { request.status = r.status; notify(); }
    });
  }

  function closeSummary() {
    if (state.summary && state.summary.status === 'loading') stop();
    state.summary = null;
    notify();
  }

  function setMode(mode) { state.mode = mode; notify(); }
  function setLang(lang) { state.lang = lang; notify(); }

  function disconnect() { state.connection[state.mode] = 'offline'; notify(); }
  function reconnect() {
    const mode = state.mode;
    const target = state.connection;
    target[mode] = 'connecting';
    notify();
    setTimeout(() => { if (target[mode] === 'connecting') { target[mode] = 'connected'; notify(); } }, 1100);
  }

  function selectRun(runId) { conv().selectedRunId = runId; notify(); }

  function reset() {
    const { lang } = state;
    stop();
    active = null;
    init(lang, 'local');
    notify();
  }

  /* --------------------------------------------------------- selectors */
  /* Counts only completed steps, so stopped runs are charged for work done. */
  function runTotals(r, mode) {
    const p = !mode || mode === r.mode ? r.prof : profile(r.plan, mode);
    if (r.status === 'done') return { ...p, steps: p.steps };
    const steps = p.steps.slice(0, r.finished);
    const sum = (k) => steps.reduce((a, s) => a + s[k], 0);
    const m = MODELS[p.mode];
    return { mode: p.mode, steps, tin: sum('tin'), tout: sum('tout'), calls: sum('calls'), ttft: null, total: sum('ms'), delivery: 0, cost: (sum('tin') * m.inRate + sum('tout') * m.outRate) / 1e6 };
  }

  function sessionTotals(c, mode) {
    return c.runs.reduce((a, r) => {
      const t = runTotals(r, mode);
      return { cost: a.cost + t.cost, calls: a.calls + t.calls, tin: a.tin + t.tin, tout: a.tout + t.tout };
    }, { cost: 0, calls: 0, tin: 0, tout: 0 });
  }

  const totalCost = () => state.conversations.reduce((a, c) => a + sessionTotals(c).cost, 0);

  /* One status per agent. Anything not on the route is skipped, not hidden. */
  function agentStates(r) {
    return AGENTS.map((agent) => {
      const index = r ? r.prof.steps.findIndex((s) => s.agent === agent.id) : -1;
      let status = r ? 'skipped' : 'idle';
      if (index >= 0) {
        if (index < r.finished) status = 'done';
        else if (r.status === 'error' && index === r.finished) status = 'error';
        else if (r.status !== 'running') status = index === r.finished ? 'stopped' : 'unreached';
        else status = index === r.current ? 'running' : 'queued';
      }
      return { agent, index, status, step: index >= 0 ? r.prof.steps[index] : null, io: index >= 0 ? r.plan.steps[index] : null };
    });
  }

  init(opts.lang || 'en', opts.mode || 'local');

  return {
    subscribe: (fn) => { listeners.add(fn); return () => listeners.delete(fn); },
    getVersion: () => version,
    getState: () => state,
    conversation: conv,
    send, act, retry, stop, startNew, openConversation, deleteConversation, runScenario,
    requestSummary, closeSummary, setMode, setLang, disconnect, reconnect, selectRun, reset,
    runTotals, sessionTotals, totalCost, agentStates, usesLlm,
  };
}

export { createStore };
