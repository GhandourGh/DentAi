import test from 'node:test';
import assert from 'node:assert/strict';
import { UI } from '../src/lib/i18n.js';
import { buildPlan, createStore } from '../src/live/store.js';

const reply = (over = {}) => ({ reply: 'Hello.', agent: 'Chat', agents: ['Router', 'Chat'], intent: 'other', trace: [], calls: [], sources: [], citations: [], choices: null, elapsed_ms: 2, ...over });

test('stopping the first reply keeps the conversation ID, and Free mode is the default', async () => {
  const bodies = [];
  let hang = true;
  globalThis.fetch = (url, init) => {
    if (!url.endsWith('/chat')) return Promise.resolve({ ok: true, json: async () => ({ local_ready: true }) });
    const body = JSON.parse(init.body);
    bodies.push(body);
    if (!hang) return Promise.resolve({ ok: true, json: async () => ({ ...reply(), session_id: body.session_id }) });
    return new Promise((_, reject) => init.signal.addEventListener('abort', () => reject(new Error('aborted'))));
  };
  const store = createStore();
  store.send('I want to book a filling');
  store.stop();
  for (let i = 0; i < 200 && store.getState().busy; i++) await new Promise((r) => setTimeout(r, 10));
  assert.equal(store.conversation().messages.at(-1).status, 'stopped');
  hang = false;
  store.send('Marc Dubois');
  for (let i = 0; i < 300 && store.getState().busy; i++) await new Promise((r) => setTimeout(r, 10));
  assert.equal(store.conversation().messages.at(-1).status, 'done');
  assert.ok(bodies[0].session_id);
  assert.equal(bodies[1].session_id, bodies[0].session_id);
  assert.deepEqual(bodies.map((b) => b.mode), ['local', 'local']);
});

test('booking confirmations keep their bold; headings become bold lines', () => {
  const plan = buildPlan('09:00', reply({ agent: 'Booking', reply: '# Appointment Booked\n\n- **Date:** Monday\n- **Time:** 09:00' }), 'local');
  assert.equal(plan.reply.text, '**Appointment Booked**\n\n• **Date:** Monday\n• **Time:** 09:00');
});

test('an exact fact has no search score and is not called a cache miss', () => {
  const plan = buildPlan('hours?', reply({ agent: 'Info', agents: ['Router', 'Info', 'Evaluator'], intent: 'info', citations: ['Opening hours'],
    trace: ["Exact fact (hours): read from ['02_opening_hours.md'], 0 LLM calls", 'Evaluator: passed=True (pass)'],
    sources: [{ source: '02_opening_hours.md', title: 'Opening hours', heading: 'hours', distance: null, text: 'Monday' }] }), 'local');
  assert.equal(plan.retrieval[0].score, null);
  assert.equal(plan.cache.status, 'bypass');
  assert.deepEqual(plan.steps.map((s) => s.agent), ['router', 'info', 'evaluator']);
});

test('the urgent card gives the same closed-clinic advice as the triage script', () => {
  assert.equal(UI.en.urgentSteps[2], 'If the clinic is closed, call SOS Dentaire on 01 43 37 51 00.');
  assert.equal(UI.fr.urgentSteps[2], 'Si le cabinet est fermé, appelez SOS Dentaire au 01 43 37 51 00.');
});
