/* The clinic plan run (POST /clinic-plan) as a small store, so the plan and its "Behind the scenes" trace survive
   closing the panel, switching tabs, and going to the chat and back. One run at a time; a new run starts a new trace. */
import { applyEvent, clientError, interruptTrace, startTrace, emptyTrace } from './planTrace.js';

const API = import.meta.env?.VITE_DENTAI_API || '/api';

export function createPlanRun({ fetchImpl } = {}) {
  const listeners = new Set();
  let version = 0;
  let controller = null;
  const state = { busy: false, plan: null, error: '', trace: emptyTrace(), stoppedByUser: false };
  const notify = () => { version += 1; listeners.forEach((fn) => fn()); };
  const doFetch = (...args) => (fetchImpl || globalThis.fetch)(...args);

  async function generate({ mode, caseText }) {
    if (state.busy) return;
    controller = new AbortController();
    Object.assign(state, { busy: true, plan: null, error: '', trace: startTrace(), stoppedByUser: false });
    notify();
    const trace = state.trace;
    try {
      const r = await doFetch(`${API}/clinic-plan`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: controller.signal,
        body: JSON.stringify({ mode, case: caseText ?? null }),
      });
      if (!r.ok || !r.body) {
        let detail = '';
        try { detail = JSON.stringify((await r.json()).detail ?? ''); } catch { /* the body is not JSON: the status says enough */ }
        throw new Error(`the server answered ${r.status}${detail ? `: ${detail.slice(0, 300)}` : ''}`);
      }
      const reader = r.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      const take = (line) => {
        let ev;
        try { ev = JSON.parse(line); } catch {
          clientError(trace, `Unreadable line from the server (${line.length} characters) was ignored.`);
          return;
        }
        applyEvent(trace, ev);
        if (ev.step === 'result') state.plan = ev.plan;
        else if (ev.step === 'error') state.error = ev.failed_stage ? `${ev.error} (stage: ${ev.failed_stage})` : ev.error;
      };
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop();
        lines.filter(Boolean).forEach(take);
        notify();
      }
      if (buffer.trim()) take(buffer);
      if (trace.status === 'running') {
        interruptTrace(trace, 'The connection closed before the plan was complete (no result and no error from the server).');
        state.error = trace.runError.message;
      }
    } catch (e) {
      if (state.stoppedByUser) {
        interruptTrace(trace, 'Stopped from this page. The server may still finish the model call that was running.');
      } else if (trace.events === 0) {
        state.error = `Could not reach the DentAi API (${e.message}). Is uvicorn running?`;
        trace.status = 'failed';
        trace.runError = { stage: null, message: state.error, type: 'NetworkError', atMs: null };
      } else {
        interruptTrace(trace, `The stream broke: ${e.message}`);
        state.error = trace.runError.message;
      }
    } finally {
      state.busy = false;
      controller = null;
      notify();
    }
  }

  function stop() {
    if (!controller) return;
    state.stoppedByUser = true;
    controller.abort();
  }

  return { subscribe: (fn) => { listeners.add(fn); return () => listeners.delete(fn); }, getVersion: () => version, getState: () => state, generate, stop };
}

export const planRun = createPlanRun();
