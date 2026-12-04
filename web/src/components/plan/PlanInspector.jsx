import { useId, useRef, useState } from 'react';
import { AlertTriangle, Check, ChevronDown, ChevronRight, CircleDashed, LoaderCircle, Square, X } from 'lucide-react';
import { duration, number } from '../../lib/i18n.js';
import { useNow, usePlanRun } from '../../lib/usePlanRun.js';
import { STATUS_LABEL, failedStage, performance, stageModel, tierLabel } from '../../live/planTrace.js';
import { Critique } from '../ClinicPlan.jsx';
import { IconButton } from '../ui.jsx';
import { Empty, Facts, Key, Section } from '../inspector/parts.jsx';

/* "Behind the scenes" for the Clinic plan page: the real execution trace of the current plan, streamed by
   POST /clinic-plan. Same look as the chat inspector (components/inspector). English only, like the page. */
const TABS = ['Execution trace', 'RAG sources', 'Performance'];
const NA = 'N/A';
const ms = (v) => (v == null ? NA : duration(v, 'en'));
const usd = (v) => (v == null ? NA : `$${v.toFixed(v > 0 && v < 0.01 ? 5 : 4)}`);
const num = (v) => (v == null ? NA : number(v, 'en'));
const clockOf = (ts) => {
  if (ts == null) return NA;
  const d = new Date(ts * 1000);
  return `${d.toLocaleTimeString('en-GB', { hour12: false })}.${String(d.getMilliseconds()).padStart(3, '0')}`;
};
const score = (v, digits = 3) => (v == null ? NA : number(v, 'en', digits));

export function PlanInspector({ tab, onTab, overlay, onClose }) {
  const { trace } = usePlanRun();
  const id = useId();
  const tabList = useRef(null);
  const onKeyDown = (e) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step) return;
    const next = (tab + step + 3) % 3;
    onTab(next);
    tabList.current.children[next].focus();
  };
  return (
    <div className="flex h-full flex-col bg-linen text-[13px] leading-[18px]">
      <div className="flex min-h-16 shrink-0 items-center justify-between border-b border-line pr-2.5 pl-4">
        <div className="min-w-0">
          <h2 className="text-base font-semibold tracking-[-0.01em]">Behind the scenes</h2>
          <p className="truncate text-xs text-quiet">Clinic plan · live trace from the DentAi API</p>
        </div>
        <IconButton icon={X} label="Hide Behind the scenes" autoFocus={overlay} onClick={onClose} />
      </div>
      {trace.status !== 'idle' && <RunBar trace={trace} />}
      <div ref={tabList} role="tablist" aria-label="Behind the scenes" onKeyDown={onKeyDown} className="flex shrink-0 gap-[18px] border-b border-line px-4">
        {TABS.map((name, i) => (
          <button key={name} type="button" role="tab" id={`${id}tab${i}`} aria-selected={i === tab} aria-controls={`${id}panel`} tabIndex={i === tab ? 0 : -1} onClick={() => onTab(i)}
            className={`min-h-11 border-b-2 transition ${i === tab ? 'border-teal font-semibold' : 'border-transparent font-medium text-quiet hover:text-navy'}`}>{name}</button>
        ))}
      </div>
      <div role="tabpanel" id={`${id}panel`} aria-labelledby={`${id}tab${tab}`} tabIndex={0} className="min-h-0 flex-1 overflow-y-auto -outline-offset-2">
        {trace.status === 'idle'
          ? <Empty title="No trace yet" body="Build the plan to see each stage, the model that actually answered, the retrieved sources and the measured timings." />
          : tab === 0 ? <TraceTab trace={trace} /> : tab === 1 ? <RagTab trace={trace} /> : <PerformanceTab trace={trace} />}
      </div>
    </div>
  );
}

/* ---------------------------------------------------------------- run summary and alerts */
const RUN_STATUS = { running: 'Running', done: 'Completed', failed: 'Failed', interrupted: 'Interrupted' };

function RunBar({ trace }) {
  const now = useNow(trace.status === 'running');
  const failedStages = trace.order.filter((id) => trace.stages[id].status === 'failed').length;
  const label = trace.status === 'done' && failedStages ? `Completed, ${failedStages} stage${failedStages > 1 ? 's' : ''} failed` : RUN_STATUS[trace.status];
  const live = trace.status === 'running' && trace.clientStart ? now - trace.clientStart : null;
  const configured = trace.configured;
  return (
    <div className="flex shrink-0 flex-col gap-1 border-b border-line px-4 py-2">
      <p className="flex flex-wrap items-center gap-x-2 font-semibold">
        <StatusIcon status={trace.status === 'done' && failedStages ? 'failed' : trace.status} />
        <span className={trace.status === 'failed' || failedStages ? 'text-red' : ''}>{label}</span>
        <span className="num font-normal text-quiet">{trace.elapsedMs != null ? ms(trace.elapsedMs) : live != null ? `${ms(live)} so far` : ''}</span>
      </p>
      <p className="num text-[11.5px] leading-4 text-quiet">
        {trace.mode === 'local' ? 'Local mode selected' : trace.mode === 'cloud' ? 'Cloud mode selected' : 'Mode not reported yet'}
        {configured?.local_model && trace.mode === 'local' ? ` · configured model ${configured.local_model}` : ''}
        {configured && trace.mode === 'cloud' ? ` · configured ${configured.cheap_model} / ${configured.strong_model}` : ''}
        {trace.runId ? ` · run ${trace.runId}` : ''}
      </p>
      <p className="text-[11.5px] leading-4 text-quiet">The selected mode is the request; the models listed below are the ones that actually answered.</p>
    </div>
  );
}

function Alerts({ trace }) {
  const out = [];
  if (trace.mockMode) {
    out.push(['amber', 'Mock mode: no model was called', trace.mockReason || 'The backend runs in mock mode.']);
  }
  if (trace.runError) {
    const where = trace.runError.stage ? ` in ${trace.stages[trace.runError.stage]?.name ?? trace.runError.stage}` : '';
    out.push(['red', trace.status === 'interrupted' ? 'Generation interrupted' : `The run failed${where}`, trace.runError.message]);
  }
  const failed = trace.order.filter((id) => trace.stages[id].status === 'failed' && id !== trace.runError?.stage);
  if (failed.length) {
    out.push(['red', `${failed.length} stage${failed.length > 1 ? 's' : ''} failed: ${failed.map((id) => trace.stages[id].name).join(', ')}`,
      'Their output was replaced by reference data or rules, as listed in each stage. That part of the plan is not generated from your business case.']);
  }
  const usedRef = trace.order.flatMap((id) => trace.stages[id].warnings).filter((w) => w.kind === 'reference_fallback' || w.kind === 'rule_fallback');
  if (usedRef.length && !failed.length) {
    out.push(['amber', `${usedRef.length} part${usedRef.length > 1 ? 's' : ''} of the plan came from reference data`, 'Open the stages marked with a warning to see which output was replaced and why.']);
  }
  trace.clientErrors.forEach((m) => out.push(['amber', 'Display problem', m]));
  if (!out.length) return null;
  return (
    <Section className="gap-2">
      {out.map(([tone, title, body], i) => (
        <div key={i} role={tone === 'red' ? 'alert' : undefined} className={`flex gap-2 rounded-lg px-3 py-2 ${tone === 'red' ? 'bg-red-tint text-red' : 'bg-amber-tint text-amber'}`}>
          <AlertTriangle size={16} aria-hidden="true" className="mt-px shrink-0" />
          <div className="min-w-0"><p className="font-semibold">{title}</p><p className="text-pretty wrap-anywhere">{body}</p></div>
        </div>
      ))}
    </Section>
  );
}

function StatusIcon({ status, size = 15 }) {
  if (status === 'done') return <Check size={size} aria-hidden="true" className="shrink-0 text-teal" />;
  if (status === 'running') return <LoaderCircle size={size} aria-hidden="true" className="shrink-0 animate-spin text-teal" />;
  if (status === 'failed') return <AlertTriangle size={size} aria-hidden="true" className="shrink-0 text-red" />;
  if (status === 'interrupted') return <Square size={size - 2} aria-hidden="true" className="shrink-0 text-amber" />;
  return <CircleDashed size={size} aria-hidden="true" className={`shrink-0 ${status === 'skipped' || status === 'not_reached' ? 'text-amber' : 'text-quiet'}`} />;
}

function Tier({ tier }) {
  const tone = { local: 'bg-[#e3ecf7] text-local', cheap: 'bg-teal-tint text-teal', strong: 'bg-teal-tint text-teal', mock: 'bg-amber-tint text-amber' }[tier] || 'bg-sand text-slate';
  return <span className={`rounded px-1.5 py-px text-[11px] font-semibold ${tone}`}>{tierLabel(tier)}</span>;
}

/* ---------------------------------------------------------------- Tab A: execution trace */
function TraceTab({ trace }) {
  const [open, setOpen] = useState(() => new Set());
  const toggle = (id) => setOpen((s) => { const n = new Set(s); if (n.has(id)) n.delete(id); else n.add(id); return n; });
  const now = useNow(trace.status === 'running');
  const failed = failedStage(trace);
  return (
    <>
      <Alerts trace={trace} />
      <Section title="Pipeline" aside={<span className="text-xs text-quiet">Select a stage for details</span>}>
        <ol className="relative flex flex-col">
          {trace.order.map((id, i) => (
            <StageRow key={id} trace={trace} id={id} index={i} last={i === trace.order.length - 1} open={open.has(id)} onToggle={() => toggle(id)} now={now} highlight={id === failed} />
          ))}
        </ol>
      </Section>
      <Section className="gap-1">
        <p className="text-xs text-quiet">Times are measured on the server. Model names, tiers and token counts come from the calls that were actually made. The trace shows decisions and tool activity, not a model’s private reasoning.</p>
      </Section>
    </>
  );
}

function StageRow({ trace, id, index, last, open, onToggle, now, highlight }) {
  const s = trace.stages[id];
  const model = stageModel(trace, id);
  const attempts = trace.attempts.filter((a) => a.stage === id);
  const llmCalls = attempts.filter((a) => a.status !== 'unavailable' && a.tier !== 'mock').length;
  const liveMs = s.status === 'running' && s.startMs != null && trace.clientStart ? Math.max(0, now - trace.clientStart - s.startMs) : null;
  const warn = s.warnings.length;
  return (
    <li className="relative pl-7">
      {!last && <span aria-hidden="true" className={`absolute top-6 bottom-0 left-[9px] w-0.5 ${s.status === 'done' ? 'bg-teal' : 'bg-strong'}`} />}
      <span className="absolute top-[13px] left-[2px] flex size-[18px] items-center justify-center rounded-full bg-linen"><StatusIcon status={s.status} /></span>
      <button type="button" aria-expanded={open} onClick={onToggle}
        className={`my-1 flex w-full flex-col gap-0.5 rounded-[9px] border px-3 py-2 text-left transition hover:border-edge ${highlight ? 'border-red bg-white' : s.status === 'running' ? 'border-teal bg-white ring-3 ring-teal-tint' : s.status === 'waiting' ? 'border-transparent bg-sand' : 'border-line bg-white'}`}>
        <span className="flex items-center gap-2">
          <span className="num text-[11px] text-quiet">{index + 1}</span>
          <span className="min-w-0 flex-1 truncate font-semibold">{s.name}</span>
          <span className={`text-xs ${s.status === 'failed' ? 'font-semibold text-red' : s.status === 'skipped' || s.status === 'interrupted' || s.status === 'not_reached' ? 'text-amber' : 'text-slate'}`}>{STATUS_LABEL[s.status]}</span>
          <span className="num w-14 text-right text-xs">{s.elapsedMs != null ? ms(s.elapsedMs) : liveMs != null ? ms(liveMs) : ''}</span>
          {open ? <ChevronDown size={15} aria-hidden="true" className="shrink-0 text-quiet" /> : <ChevronRight size={15} aria-hidden="true" className="shrink-0 text-quiet" />}
        </span>
        <span className="flex flex-wrap items-center gap-1.5 text-[11.5px] text-slate">
          <ModelLine model={model} engine={s.engine} />
          {llmCalls > 0 && <span className="text-quiet">· {llmCalls} LLM call{llmCalls > 1 ? 's' : ''}</span>}
          {warn > 0 && <span className="font-medium text-amber">· {warn} warning{warn > 1 ? 's' : ''}</span>}
          {s.error && <span className="font-medium text-red">· error</span>}
        </span>
      </button>
      {open && <StageDetail trace={trace} id={id} attempts={attempts} model={model} />}
    </li>
  );
}

function ModelLine({ model, engine }) {
  if (engine === 'python' || model.kind === 'python') return <span>Python only · no model</span>;
  if (model.kind === 'none') return <span className="text-quiet">No model call yet</span>;
  return model.models.map((m, i) => (
    <span key={i} className="inline-flex items-center gap-1">
      <Tier tier={m.tier} /><span className="num wrap-anywhere">{m.tier === 'mock' ? 'offline reference answer' : m.model}</span>
      {model.kind === 'trying' && <span className="text-quiet">(in progress)</span>}
      {model.kind === 'interrupted' && <span className="text-amber">(no answer: interrupted)</span>}
    </span>
  ));
}

function stageProvider(trace, id, model) {
  const s = trace.stages[id];
  if (id === 'retrieval') return ['ChromaDB + BM25 (hybrid, RRF)', `Not applicable · embeddings: ${trace.retrieval?.embedder ?? trace.configured?.embedder ?? NA}`, 'Not applicable'];
  if (s.engine === 'python') return ['Python rules', 'Not applicable', 'Not applicable'];
  if (model.kind === 'none') return [NA, NA, NA];
  if (model.kind === 'interrupted') return [model.models[0].provider, `${model.models[0].model} (interrupted, no answer)`, tierLabel(model.models[0].tier)];
  const ms_ = model.models;
  return [[...new Set(ms_.map((m) => m.provider))].join(', '), ms_.map((m) => (m.tier === 'mock' ? 'mock (no model)' : m.model)).join(', '),
    [...new Set(ms_.map((m) => tierLabel(m.tier)))].join(', ')];
}

function StageDetail({ trace, id, attempts, model }) {
  const s = trace.stages[id];
  const [provider, modelName, tier] = stageProvider(trace, id, model);
  const sent = attempts.filter((a) => a.status !== 'unavailable' && a.tier !== 'mock').length;
  return (
    <div className="mb-2 ml-1 flex flex-col gap-2.5 rounded-[9px] border border-line bg-porcelain px-3 py-2.5">
      {s.description && <p className="text-pretty text-slate">{s.description}</p>}
      <Facts items={[
        ['Status', STATUS_LABEL[s.status]], ['Duration', s.elapsedMs != null ? `${ms(s.elapsedMs)} (measured)` : NA, true],
        ['Started', clockOf(s.startTs), true], ['Completed', clockOf(s.endTs), true],
        ['Provider', provider], ['Model', modelName, true], ['Model tier', tier], ['LLM calls', s.engine === 'python' ? '0 (Python only)' : num(sent), true],
      ]} />
      {s.plannedRoute && model.kind === 'none' && s.status === 'waiting' && (
        <p className="text-xs text-quiet">Planned route (not yet run): {tierLabel(s.plannedRoute.tier)} · {s.plannedRoute.model}</p>
      )}
      {s.error && (
        <div role="alert" className="rounded-lg bg-red-tint px-3 py-2 text-red">
          <p className="font-semibold">{s.error.kind === 'model_unavailable' ? 'No model answered' : s.error.kind === 'invalid_output' ? 'Model output rejected' : s.error.kind === 'retrieval_failure' ? 'Retrieval failed' : 'Error'}{s.error.type ? ` · ${s.error.type}` : ''}</p>
          <p className="wrap-anywhere">{s.error.message}</p>
          {s.error.continued_with && <p className="mt-1 text-xs">The pipeline continued with {s.error.continued_with}.</p>}
        </div>
      )}
      {s.reason && <p className="text-amber">{s.reason}</p>}
      {s.warnings.length > 0 && (
        <div className="flex flex-col gap-1.5">
          <p className="text-xs font-medium text-quiet">Warnings</p>
          {s.warnings.map((w, i) => (
            <div key={i} className="rounded-lg bg-amber-tint px-3 py-2 text-amber">
              <p className="font-semibold">{{ reference_fallback: 'Replaced by reference data', rule_fallback: 'Replaced by a rule', retry: 'Retried', repair: 'Repaired by code', check_failed: 'Check failed' }[w.kind] || w.kind}</p>
              <p className="wrap-anywhere">{w.message}</p>
              {w.cause && <p className="mt-0.5 text-xs">Why: {w.cause}</p>}
            </div>
          ))}
        </div>
      )}
      <WhatItDid trace={trace} id={id} />
      {attempts.length > 0 && <Attempts attempts={attempts} />}
      {s.checks.length > 0 && (
        <div className="flex flex-col gap-1">
          <p className="text-xs font-medium text-quiet">Answer check</p>
          {s.checks.map((c, i) => <p key={i} className={c.result === 'valid_json' ? 'text-slate' : 'text-amber'}><b>{{ valid_json: 'Valid JSON', invalid_json: 'Invalid JSON', no_model_answer: 'No model answer', mock: 'Mock answer' }[c.result] || c.result}</b> · <span className="wrap-anywhere">{c.detail}</span></p>)}
        </div>
      )}
      {s.output && <Expandable label="Stage output (as sent by the server)"><pre className="rounded-lg bg-sand px-3 py-2.5 font-mono text-[11.5px] leading-[17px] whitespace-pre-wrap wrap-anywhere">{JSON.stringify(s.output, null, 2)}</pre></Expandable>}
    </div>
  );
}

function WhatItDid({ trace, id }) {
  const s = trace.stages[id];
  const o = s.output;
  if (!o) return s.status === 'running' ? <p className="text-quiet">Running: the summary appears when the stage ends.</p> : null;
  let lines = [];
  if (id === 'planner') {
    lines = [`Organisation: ${o.organisation || NA}${o.case_source === 'default' ? ' (DentAi’s own business case was used: none was supplied)' : ''}`,
      `${o.goals?.length ?? 0} goals, ${o.constraints?.length ?? 0} constraints`,
      `Search queries: ${o.model_queries?.length ?? 0} from the model + ${o.framework_queries?.length ?? 0} fixed framework queries`];
  } else if (id === 'retrieval') {
    lines = [`${o.queries} queries, ${o.unique_chunks} unique passages, ${o.in_prompt} given to the agents`,
      Object.entries(o.by_paper || {}).map(([k, v]) => `${k} ${v}`).join(' · ') || 'No passages retrieved'];
  } else if (id === 'canvas') {
    lines = [`Why: ${o.why || NA}`, `${o.piano_areas} piano areas, ${o.agility} agility capabilities, ${o.action_fields} action fields, ${o.canvas_elements} canvas elements`, ragLine(o.rag)];
  } else if (id === 'strategist') {
    lines = [`Vision: ${o.vision || NA}`, `${o.projects?.length ?? 0} projects, ${o.kpis} KPIs`, ragLine(o.rag)];
  } else if (id === 'roadmap') {
    const b = o.budget || {};
    lines = [`${o.projects?.length ?? 0} projects scheduled in Q1-Q12`, `Budget: ${num(b.investment)} EUR one-off, ${num(b.three_year_total)} EUR over 3 years${o.budget_limit ? ` (case limit ${num(o.budget_limit)} EUR)` : ''}`, 'No retrieved passages in this prompt'];
  } else if (id === 'checks') {
    return (
      <div className="flex flex-col gap-1">
        <p className="text-xs font-medium text-quiet">What it did · {o.passed} of {o.total} checks passed</p>
        {(o.checks || []).map((c) => (
          <p key={c.name} className="flex gap-2">{c.ok ? <Check size={15} className="mt-px shrink-0 text-teal" aria-label="passed" /> : <AlertTriangle size={15} className="mt-px shrink-0 text-amber" aria-label="failed" />}<span><b>{c.name}</b> · <span className="text-slate">{c.detail}</span></span></p>
        ))}
        <Critique critique={o.critique} compact />
      </div>
    );
  }
  return (
    <div className="flex flex-col gap-0.5">
      <p className="text-xs font-medium text-quiet">What it did</p>
      {lines.filter(Boolean).map((l, i) => <p key={i} className="text-pretty wrap-anywhere text-slate">{l}</p>)}
    </div>
  );
}

const ragLine = (rag) => (rag ? `RAG: ${rag.chunks_in_prompt} retrieved passages in the prompt (${(rag.papers_in_prompt || []).join(', ') || 'none'})` : 'No retrieved passages in this prompt');

const OUTCOME = { running: 'Running', ok: 'Answered', mock: 'Mock answer (no model)', cache_hit: 'Cache hit', error: 'Failed', unavailable: 'Not sent: unavailable', interrupted: 'Interrupted' };

function Attempts({ attempts }) {
  return (
    <div className="flex flex-col gap-1">
      <p className="text-xs font-medium text-quiet">Model calls, in order</p>
      <ol className="text-xs">
        {attempts.map((a) => (
          <li key={a.key} className="flex flex-col gap-0.5 border-t border-line py-2">
            <div className="flex flex-wrap items-center gap-1.5">
              <Tier tier={a.tier} />
              <span className="num min-w-0 flex-1 wrap-anywhere font-medium">{a.tier === 'mock' ? 'offline reference answer' : a.model ?? NA}</span>
              <span className={a.status === 'error' || a.status === 'unavailable' ? 'font-semibold text-red' : a.status === 'mock' ? 'text-amber' : 'text-slate'}>{OUTCOME[a.status] || a.status}</span>
            </div>
            <p className="text-slate">{a.provider}{a.agent ? ` · ${a.agent}` : ''}{a.escalated ? ' · escalated to the strong model' : ''}{a.fallback ? ' · fallback' : ''}</p>
            {(a.status === 'ok' || a.status === 'cache_hit') && (
              <p className="num text-slate">
                {a.status === 'cache_hit' ? 'from the answer cache · 0 s' : `${a.latencyS != null ? `${number(a.latencyS, 'en', 2)} s` : NA}`}
                {' · '}tokens {num(a.inputTokens)} in / {num(a.outputTokens)} out{a.tokensMeasured === false ? ' (estimated: characters ÷ 4)' : ''}
                {' · '}{a.tier === 'local' || a.status === 'cache_hit' ? '$0 API cost' : `${usd(a.costUsd)} estimated`}
              </p>
            )}
            {a.timings && <p className="num text-quiet">Ollama: load {number(a.timings.load_s, 'en', 2)} s · read prompt {number(a.timings.read_s, 'en', 2)} s · write {number(a.timings.write_s, 'en', 2)} s · first token {number(a.timings.first_token_s, 'en', 2)} s</p>}
            {a.fallback && a.fallbackFrom && <p className="text-amber wrap-anywhere">Fallback because: {a.fallbackFrom}</p>}
            {a.status === 'mock' && <p className="text-amber">Not a model answer: the router used the offline reference answer.</p>}
            {a.error && <p className="text-red wrap-anywhere">{a.errorKind ? `${a.errorKind}: ` : ''}{a.error}</p>}
            {a.reason && <p className="text-red wrap-anywhere">{a.reason}</p>}
          </li>
        ))}
      </ol>
    </div>
  );
}

function Expandable({ label, children }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="flex flex-col gap-1.5">
      <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className="flex items-center gap-1 self-start text-xs font-medium text-teal hover:underline">
        {open ? <ChevronDown size={14} aria-hidden="true" /> : <ChevronRight size={14} aria-hidden="true" />}{label}
      </button>
      {open && children}
    </div>
  );
}

/* ---------------------------------------------------------------- Tab B: RAG sources */
function RagTab({ trace }) {
  const r = trace.retrieval;
  const st = trace.stages.retrieval;
  if (!r) {
    const body = st.status === 'failed' ? st.error?.message : st.status === 'skipped' || st.status === 'not_reached' ? (st.reason || 'Retrieval did not run in this generation.')
      : 'Retrieval has not started yet. It runs after the Planner.';
    return <Empty title="RAG sources" body={body} />;
  }
  const hits = r.hits || [];
  const inPrompt = hits.filter((h) => h.status === 'in_prompt');
  const outPrompt = hits.filter((h) => h.status !== 'in_prompt');
  return (
    <>
      <Section title="How the papers were searched" className="gap-2">
        <Facts items={[['Method', 'Hybrid: vector + BM25, fused with RRF'], ['Engine', r.engine || NA], ['Embedding model', r.embedder || NA], ['Per query', r.k != null ? `top ${r.k}` : NA],
          ['Queries', num(r.queries.length), true], ['Passages given to agents', r.contextLimit != null ? `up to ${r.contextLimit}` : NA, true]]} />
        <p className="text-xs text-quiet">Similarity = 1 − cosine distance from Chroma (higher is closer). BM25 is the raw keyword score. RRF is the fused rank score that decides the top {r.k ?? 'k'}.</p>
      </Section>
      {st.status === 'failed' && <Section><p role="alert" className="text-red">Retrieval failed: {st.error?.message}</p></Section>}
      {r.status === 'running' && <Section><p className="text-slate">Searching… {r.perQuery.length} of {r.queries.length} queries done.</p></Section>}
      <Queries r={r} />
      {r.status === 'done' && hits.length === 0 && <Empty title="No documents were retrieved" body="The search returned nothing for any query, so no paper text reached the agents." />}
      {inPrompt.length > 0 && <Section title={`Retrieved and given to the agents (${inPrompt.length})`}><ol>{inPrompt.map((h) => <Source key={h.id} h={h} />)}</ol></Section>}
      {outPrompt.length > 0 && <Section title={`Retrieved, but beyond the prompt limit (${outPrompt.length})`} className="gap-2"><p className="text-xs text-quiet">Kept in the plan’s source list and checked for citations, but not sent to the model (the {trace.mode === 'local' ? 'local' : 'cloud'} prompt holds {r.contextLimit}).</p><ol>{outPrompt.map((h) => <Source key={h.id} h={h} />)}</ol></Section>}
      {r.notSelected && r.notSelected.length > 0 && (
        <Section title={`Considered, not selected (${r.notSelected.length})`} className="gap-2">
          <p className="text-xs text-quiet">Candidates from the vector or BM25 lists that no query ranked in its top {r.k}.</p>
          <Expandable label="Show the candidates"><ol>{r.notSelected.map((h) => <Source key={h.id} h={h} />)}</ol></Expandable>
        </Section>
      )}
      {r.missing && (
        <Section title="Missing or unavailable documents" className="gap-1.5">
          {r.missing.length === 0 ? <p className="text-slate">Every expected document is in the index.</p>
            : r.missing.map((d) => <p key={d.source} className="text-amber"><b>{d.label}</b> · <span className="num wrap-anywhere">{d.source}</span><br /><span className="text-xs">{d.problem}</span></p>)}
          {r.notRetrieved?.length > 0 && <p className="text-slate">Available but not retrieved by any query: {r.notRetrieved.join(', ')}.</p>}
        </Section>
      )}
    </>
  );
}

function Queries({ r }) {
  if (!r.perQuery.length) return null;
  return (
    <Section title={`Queries (${r.perQuery.length} of ${r.queries.length})`} className="gap-1.5">
      <ol className="text-xs">
        {r.perQuery.map((q) => (
          <li key={q.index} className="border-t border-line py-1.5">
            <div className="flex gap-2"><span className="num text-quiet">{q.index}</span><span className="min-w-0 flex-1 wrap-anywhere">{q.query}</span><span className="num text-quiet">{ms(q.elapsedMs)}</span></div>
            <p className="pl-4 text-slate">{q.selected.length} selected ({q.selected.filter((x) => x.new).length} new) · {q.notSelected ?? NA} considered, not selected</p>
          </li>
        ))}
      </ol>
    </Section>
  );
}

function Source({ h }) {
  const [more, setMore] = useState(false);
  const long = (h.excerpt || '').length > 320;
  return (
    <li className="flex flex-col gap-1.5 border-t border-line py-3">
      <div className="flex justify-between gap-3">
        <div className="min-w-0">
          <p className="font-semibold">{h.rank != null && <span className="num mr-1 text-quiet">#{h.rank}</span>}{h.label}</p>
          <p className="wrap-anywhere text-slate">{h.heading}</p>
          <p className="num text-[11.5px] wrap-anywhere text-quiet">{h.source}</p>
        </div>
        <div className="shrink-0 text-right">
          <p className="num font-medium" title="1 − cosine distance">{h.similarity != null ? score(h.similarity) : <span className="text-xs font-normal text-quiet">not in vector top 10</span>}</p>
          <p className="text-xs text-quiet">{{ in_prompt: 'Given to the agents', retrieved_not_in_prompt: 'Retrieved, not in prompt', considered_not_selected: 'Not selected' }[h.status]}</p>
        </div>
      </div>
      <p className="num text-xs text-slate">similarity {score(h.similarity)} · BM25 {score(h.bm25, 2)} · RRF {score(h.rrf, 4)}{h.selected_by?.length ? ` · selected by query ${h.selected_by.join(', ')}` : ''}{h.considered_by?.length ? ` · seen by query ${h.considered_by.join(', ')}` : ''}</p>
      {h.similarity != null && <div aria-hidden="true" className="h-1.5 rounded-full bg-line"><span className={`block h-full rounded-full ${h.status === 'considered_not_selected' ? 'bg-delivery' : 'bg-signal'}`} style={{ width: `${Math.max(0, Math.min(1, h.similarity)) * 100}%` }} /></div>}
      <p className={`text-pretty whitespace-pre-line text-slate ${more ? '' : 'line-clamp-4'}`}>{h.excerpt}</p>
      {long && <button type="button" onClick={() => setMore(!more)} aria-expanded={more} className="self-start text-xs font-medium text-teal hover:underline">{more ? 'Show less' : 'Show the whole excerpt'}</button>}
    </li>
  );
}

/* ---------------------------------------------------------------- Tab C: performance */
function PerformanceTab({ trace }) {
  const p = performance(trace);
  const max = Math.max(1, ...p.stages.map((s) => (s.startMs ?? 0) + (s.ms ?? 0)));
  const measured = <span className="text-[11px] text-quiet">measured</span>;
  const rows = [
    ['Total generation time', p.totalMs != null ? ms(p.totalMs) : trace.status === 'running' ? 'Running…' : NA, p.totalMeasuredTo === 'result' ? measured : p.totalMeasuredTo ? <span className="text-[11px] text-quiet">until the {p.totalMeasuredTo}</span> : null],
    ['LLM requests sent', num(p.llmCalls), measured],
    ['Local model calls', num(p.localCalls), measured],
    ['Cloud model calls', num(p.cloudCalls), measured],
    ['Failed calls', num(p.failedCalls), measured],
    ['Not sent (provider unavailable)', num(p.notSent), measured],
    ['Mock answers (no model)', num(p.mockAnswers), measured],
    ['Input tokens', num(p.inputTokens), p.inputTokens == null ? null : p.tokensEstimated ? <span className="text-[11px] text-amber">includes estimates</span> : <span className="text-[11px] text-quiet">reported by the provider</span>],
    ['Output tokens', num(p.outputTokens), p.outputTokens == null ? null : p.tokensEstimated ? <span className="text-[11px] text-amber">includes estimates</span> : <span className="text-[11px] text-quiet">reported by the provider</span>],
    ['Estimated API cost (cloud)', usd(p.cloudCostUsd), p.cloudCostUsd == null ? <span className="text-[11px] text-quiet">{p.cloudCalls ? 'no cloud call answered' : 'no cloud call'}</span> : <span className="text-[11px] text-amber">estimate: tokens × list price</span>],
    ['Local inference', p.localApiCostUsd == null ? NA : '$0 API cost', p.localApiCostUsd == null ? <span className="text-[11px] text-quiet">no local call</span> : <span className="text-[11px] text-quiet">hardware and electricity not counted</span>],
    ['Cache hits / misses', p.cacheHits == null ? NA : `${p.cacheHits} / ${p.cacheMisses}`, p.cacheOn === false ? <span className="text-[11px] text-quiet">cache off</span> : p.cacheHits == null ? null : measured],
  ];
  return (
    <>
      <Section title="This generation">
        <table className="w-full">
          <tbody>
            {rows.map(([name, value, note]) => (
              <tr key={name} className="border-t border-line align-top">
                <th scope="row" className="py-2 pr-2 text-left font-normal text-slate">{name}</th>
                <td className="num py-2 text-right text-xs">{value}{note && <span className="block">{note}</span>}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="text-xs text-quiet">N/A means the value was not available for this run, not zero.</p>
      </Section>
      <Section title="Stage durations">
        <div className="flex flex-col gap-1.5">
          {p.stages.map((s) => (
            <div key={s.id} className="flex items-center gap-2">
              <span className="w-24 shrink-0 truncate" title={s.name}>{s.name}</span>
              <span className="relative h-3.5 flex-1 border-l border-strong">
                <span className="absolute inset-x-0 top-1/2 h-px bg-line" />
                {s.ms != null && <span className={`absolute top-0.5 h-2.5 min-w-[3px] rounded-r ${s.engine === 'llm' ? 'bg-signal' : 'bg-local'}`} style={{ left: `${((s.startMs ?? 0) / max) * 100}%`, width: `${(s.ms / max) * 100}%` }} />}
              </span>
              <span className="num w-15 shrink-0 text-right text-xs">{s.ms != null ? ms(s.ms) : STATUS_LABEL[s.status]}</span>
            </div>
          ))}
        </div>
        <div className="flex flex-wrap gap-x-3.5 gap-y-1.5"><Key color="bg-signal">Stage with an LLM call</Key><Key color="bg-local">Python only</Key></div>
      </Section>
    </>
  );
}
