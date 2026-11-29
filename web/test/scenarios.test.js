import test from 'node:test';
import assert from 'node:assert/strict';
import { createStore } from '../src/mock/store.js';
import { classify, SCENARIOS } from '../src/mock/planner.js';
import { availability } from '../src/mock/clinic.js';

const settle = async (store) => {
  for (let i = 0; i < 1500 && store.getState().busy; i++) await new Promise((r) => setTimeout(r, 10));
  assert.equal(store.getState().busy, null, 'the run should finish');
};
const scenario = async (id, options = { mode: 'cloud' }) => {
  const store = createStore(options);
  store.runScenario(id);
  await settle(store);
  return store;
};
const last = (store) => store.conversation().runs.at(-1);
const route = (run) => run.prof.steps.map((s) => s.agent).join('>');
const reply = (store) => store.conversation().messages.at(-1);

test('a greeting uses no model and costs nothing', async () => {
  const run = last(await scenario('hello'));
  assert.equal(route(run), 'router>chat');
  assert.equal(run.prof.calls, 0);
  assert.equal(run.prof.cost, 0);
});

test('clinic information uses RAG and validation, then the cache', async () => {
  const store = await scenario('info');
  let run = last(store);
  assert.equal(route(run), 'router>info>evaluator');
  assert.equal(run.prof.calls, 3);
  assert.equal(run.plan.cache.status, 'miss');
  assert.ok(run.prof.cost > 0);
  assert.equal(reply(store).sources.length, 3);
  store.send('Is my mutuelle accepted?');
  await settle(store);
  run = last(store);
  assert.equal(route(run), 'router>info');
  assert.equal(run.plan.cache.status, 'hit');
  assert.equal(run.prof.calls, 0);
});

test('booking uses one model call, and its buttons use none', async () => {
  const store = await scenario('booking');
  assert.equal(route(last(store)), 'router>booking');
  assert.equal(last(store).prof.calls, 1);
  const before = store.conversation().runs.length;
  store.act({ type: 'details', name: 'Camille Laurent', phone: '06 39 98 24 61' });
  await settle(store);
  const day = availability(store.getState().bookings).filter((d) => d.slots.length)[1];
  store.act({ type: 'date', date: day.date });
  await settle(store);
  store.act({ type: 'time', time: day.slots[0] });
  await settle(store);
  store.act({ type: 'confirm' });
  await settle(store);
  store.conversation().runs.slice(before).forEach((r) => assert.equal(r.prof.calls, 0));
  const { ref } = reply(store).block;
  assert.equal(store.getState().bookings[ref].date, day.date);
  assert.ok(!availability(store.getState().bookings).find((d) => d.date === day.date).slots.includes(day.slots[0]));

  store.act({ type: 'reschedule', ref });
  await settle(store);
  const other = availability(store.getState().bookings, ref).filter((d) => d.slots.length)[2];
  store.act({ type: 'date', date: other.date });
  await settle(store);
  store.act({ type: 'time', time: other.slots[0] });
  await settle(store);
  store.act({ type: 'confirm' });
  await settle(store);
  assert.equal(reply(store).block.ref, ref);
  assert.equal(store.getState().bookings[ref].date, other.date);
});

test('an emergency goes straight to triage, even when the model is offline', async () => {
  const run = last(await scenario('emergency'));
  assert.equal(route(run), 'router>triage');
  assert.equal(run.plan.intent.method, 'rules');
  const store = createStore({ mode: 'cloud' });
  store.disconnect();
  store.runScenario('emergency');
  await settle(store);
  assert.equal(last(store).status, 'done');
  assert.equal(last(store).prof.calls, 0);
  store.act({ type: 'triageNone' });
  await settle(store);
  store.act({ type: 'callback', phone: '06 39 98 24 61' });
  await settle(store);
  assert.equal(store.conversation().urgency, 'urgent');
});

test('cancellation verifies identity before it shows or changes anything', async () => {
  const store = await scenario('cancel');
  assert.equal(last(store).prof.calls, 0);
  assert.equal(reply(store).block.type, 'verify');
  store.act({ type: 'verify', ref: 'DT-4821', digits: '00' });
  await settle(store);
  assert.equal(store.conversation().verify.tries, 1);
  store.act({ type: 'verify', ref: 'DT-4821', digits: '47' });
  await settle(store);
  assert.equal(reply(store).block.type, 'manage');
  store.act({ type: 'cancel', ref: 'DT-4821' });
  await settle(store);
  assert.equal(store.getState().bookings['DT-4821'].status, 'cancelled');
});

test('changes within 24 hours are declined and the booking is kept', async () => {
  const store = await scenario('cancel');
  const soon = new Date(Date.now() + 3 * 3600000);
  const two = (n) => String(n).padStart(2, '0');
  Object.assign(store.getState().bookings['DT-4821'], {
    date: `${soon.getFullYear()}-${two(soon.getMonth() + 1)}-${two(soon.getDate())}`, time: `${two(soon.getHours())}:00`,
  });
  for (const type of ['cancel', 'reschedule']) {
    store.act({ type, ref: 'DT-4821' });
    await settle(store);
    assert.equal(last(store).plan.steps[1].output.allowed, false);
    assert.equal(store.getState().bookings['DT-4821'].status, 'booked');
    assert.equal(store.conversation().draft, null);
  }
});

test('three wrong attempts lock verification for that conversation', async () => {
  const store = await scenario('cancel');
  for (let i = 0; i < 3; i++) { store.act({ type: 'verify', ref: 'DT-4821', digits: '00' }); await settle(store); }
  assert.equal(store.conversation().verify, null);
  store.send('Cancel DT-4821');
  await settle(store);
  assert.notEqual(reply(store).block && reply(store).block.type, 'verify', 'asking again must not unlock it');
});

test('a summary runs on request, alone, and masks identifiers', async () => {
  const store = createStore({ mode: 'cloud' });
  store.requestSummary();
  assert.equal(store.getState().summary.status, 'empty');
  store.closeSummary();
  store.runScenario('emergency');
  await settle(store);
  store.act({ type: 'callback', phone: '06 39 98 24 61' });
  await settle(store);
  store.requestSummary();
  await settle(store);
  await new Promise((r) => setTimeout(r, 0));
  const { summary } = store.getState();
  assert.equal(route(last(store)), 'summary');
  assert.equal(summary.status, 'ready');
  assert.equal(summary.data.urgency, 'urgent');
  assert.ok(!JSON.stringify(summary.data).includes('98 24'));
});

test('stopping, going offline, retrying and resetting leave a clean state', async () => {
  const store = createStore({ mode: 'cloud' });
  store.runScenario('booking');
  await new Promise((r) => setTimeout(r, 60));
  store.stop();
  await settle(store);
  assert.equal(last(store).status, 'stopped');
  assert.equal(store.conversation().draft, null);

  store.disconnect();
  store.send('What are your opening hours?');
  await settle(store);
  assert.equal(reply(store).status, 'error');
  assert.equal(store.runTotals(last(store)).cost, 0);
  const shown = Object.fromEntries(store.agentStates(last(store)).map((s) => [s.agent.id, s.status]));
  assert.deepEqual([shown.router, shown.info, shown.evaluator, shown.chat], ['error', 'unreached', 'unreached', 'skipped']);
  store.setMode('local');
  store.setMode('cloud');
  store.reconnect();
  await new Promise((r) => setTimeout(r, 1200));
  store.retry(reply(store).id);
  await settle(store);
  assert.equal(reply(store).status, 'done');

  store.runScenario('info');
  await new Promise((r) => setTimeout(r, 60));
  store.reset();
  store.runScenario('hello');
  await settle(store);
  assert.equal(route(last(store)), 'router>chat');
  assert.equal(store.conversation().messages.length, 2);
});

test('opening another conversation completes the current run in its own chat', async () => {
  const store = createStore({ mode: 'local' });
  store.runScenario('info');
  const first = store.conversation();
  await new Promise((r) => setTimeout(r, 30));
  store.runScenario('hello');
  await settle(store);
  await new Promise((r) => setTimeout(r, 60));
  await settle(store);
  assert.equal(first.runs[0].status, 'done');
  assert.notEqual(store.conversation().id, first.id);
  assert.equal(store.conversation().messages.length, 2);
});

test('routing works the same in English and French', () => {
  const r = (text) => classify(text, new Set(), 'en');
  SCENARIOS.forEach((s) => assert.equal(r(s.text.en).intent, r(s.text.fr).intent, s.id));
  const cases = {
    'I can’t breathe': 'emergency', 'J’ai du mal à respirer': 'emergency', 'I have trouble swallowing': 'emergency',
    'My gums won’t stop bleeding': 'emergency', 'Do you treat bad breath?': 'unknown', 'I feel nervous': 'smalltalk',
    'Quels sont vos horaires d’ouverture ?': 'info', 'Combien coûte un détartrage ?': 'info', 'What is your cancellation policy?': 'info',
    'Je voudrais annuler mon rendez-vous': 'change', 'My tooth hurts': 'discomfort', 'Merci': 'thanks', 'J’ai mal aux dents': 'discomfort',
    'Quelles sont les conditions d’annulation ?': 'info', 'I knocked out a tooth': 'emergency', 'J’ai la joue enflée': 'emergency',
  };
  Object.entries(cases).forEach(([text, intent]) => assert.equal(r(text).intent, intent, text));
  assert.equal(r('I can’t breathe').level, 'red');
});
