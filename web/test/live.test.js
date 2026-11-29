import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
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

test('headings and lists are readable, and bold text is kept', () => {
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

test('a booking becomes a card with a short line, in the language of the conversation', () => {
  const appointment = { reference: 'DA-6047', patient: 'Marc Dubois', treatment: 'filling', date: '2026-12-01', time: '15:30',
    price: '80 €', replaces: null, lang: 'en', free_until: '2026-11-30T15:30' };
  const card = (over = {}) => buildPlan('15:30', reply({ agent: 'Booking', appointment: { ...appointment, ...over } }), 'local').reply;
  assert.deepEqual(card().block, { type: 'booking', appointment });
  assert.equal(card().text, 'You’re all set, **Marc Dubois**!');
  assert.equal(card({ lang: 'fr' }).text, 'C’est confirmé, **Marc Dubois** !');
  assert.match(card({ replaces: 'DA-1111' }).text, /DA-1111\) is cancelled/);
  assert.equal(buildPlan('hi', reply(), 'local').reply.block, null);
});

test('the card gives the same 24-hour rule and fee as the clinic policy', () => {
  const policy = readFileSync(new URL('../../data/corpus/05_cancellation_policy.md', import.meta.url), 'utf8');
  assert.ok(policy.includes('**24 hours**') && policy.includes('**20 € missed-appointment fee**'));
  for (const t of [UI.en, UI.fr]) {
    assert.match(t.cardFreeUntil, /20 €/);
    assert.match(t.cardFeeNow, /24 .*20 €/);
  }
});
