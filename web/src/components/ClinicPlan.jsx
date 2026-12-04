import { useState } from 'react';
import { AlertTriangle, BookOpen, Check, CircleDashed, Download, LoaderCircle, Menu, MessageCircle, PanelRight, Play, Square } from 'lucide-react';
import { useDentAi } from '../lib/useDentAi.jsx';
import { usePlanRun } from '../lib/usePlanRun.js';
import { Button, IconButton } from './ui.jsx';

/* Clinic plan (staff view): the clinic's digital transformation roadmap through DentAi, built by four plan steps
   from the framework papers (Wade 2015, Peter 2018 and 2024, Elia et al. 2024). Talks to POST /clinic-plan, which
   streams one JSON line per event (src/live/planRun.js reads it; the "Behind the scenes" panel shows the trace).
   English only: the plan itself is written in English. */
const API = import.meta.env?.VITE_DENTAI_API || '/api';
const STEPS = [
  ['planner', 'Planner', 'Reads the clinic case, lists what to look up'],
  ['retrieval', 'Retrieval', 'Searches the framework papers (own Chroma index)'],
  ['canvas', 'Canvas Analysis', 'Why/What/How, 7 action fields, Elia canvas'],
  ['strategist', 'Strategist', 'Vision, projects and KPIs'],
  ['roadmap', 'Roadmap Generator', 'Budget, quarters and milestones'],
  ['checks', 'Checks', 'Coverage, KPIs, dates, budget, citations, then the Critic’s review'],
];
const eur = (n) => `${Math.round(n).toLocaleString('en-GB')} €`;
const QUARTERS = Array.from({ length: 12 }, (_, i) => i + 1);

export function ClinicPlan({ narrow, onMenu, onChat, inspecting, onToggleInspector }) {
  const { state } = useDentAi();
  const mode = state.mode;
  const { run, busy, plan, error, trace } = usePlanRun();
  const [caseText, setCaseText] = useState(null);
  const [showCase, setShowCase] = useState(false);

  const openCase = async () => {
    setShowCase(!showCase);
    if (caseText === null) {
      try { setCaseText((await (await fetch(`${API}/clinic-plan/case`)).json()).case); } catch { setCaseText(''); }
    }
  };

  const generate = () => run.generate({ mode, caseText: showCase ? caseText : null });

  const download = () => {
    const url = URL.createObjectURL(new Blob([plan.markdown], { type: 'text/markdown' }));
    const a = Object.assign(document.createElement('a'), { href: url, download: 'dentai-clinic-plan.md' });
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <>
      <header className="flex min-h-16 shrink-0 items-center gap-1.5 border-b border-line px-2 sm:pr-4 sm:pl-6">
        {narrow && <IconButton icon={Menu} label="Open menu" onClick={onMenu} />}
        <div className="min-w-0 flex-1">
          <h1 className="truncate text-base font-semibold tracking-[-0.01em]">Clinic plan</h1>
          <p className="truncate text-[13px] leading-[18px] text-slate">Staff view · the clinic's digital transformation through DentAi</p>
        </div>
        <Button icon={MessageCircle} onClick={onChat} className="!min-h-9 max-sm:hidden">Back to chat</Button>
        <IconButton icon={PanelRight} label={inspecting ? 'Hide Behind the scenes' : 'Show Behind the scenes'} aria-expanded={inspecting} onClick={onToggleInspector} />
      </header>

      <div className="min-h-0 flex-1 overflow-y-auto">
        <div className="mx-auto flex max-w-[1080px] flex-col gap-6 px-4 py-6 sm:px-6">
          <section className="flex flex-col gap-3 rounded-2xl border border-line bg-white p-5">
            <p className="leading-[21px] text-slate">
              Four agents apply the framework papers to DentAi's own business case: <b className="text-navy">why, what and how to transform</b> (Wade 2015),
              the <b className="text-navy">7 action fields</b> (Peter 2018) and the <b className="text-navy">transformation canvas</b> (Elia et al. 2024),
              then lay out a 3-year <b className="text-navy">roadmap</b> in Peter's (2024) template. It uses the model chosen at the bottom left:
              {mode === 'local' ? ' Free mode, local model, $0 (takes a few minutes).' : ' Gemini, routed per step.'} A second run is instant from the cache.
            </p>
            <div className="flex flex-wrap gap-2">
              <Button variant="primary" icon={busy ? LoaderCircle : Play} disabled={busy} onClick={generate}>{busy ? 'Building the plan…' : plan ? 'Build again' : 'Build the plan'}</Button>
              {busy && <Button icon={Square} onClick={run.stop}>Stop</Button>}
              <Button icon={BookOpen} onClick={openCase} aria-expanded={showCase}>{showCase ? 'Hide the case' : 'Edit the business case'}</Button>
              {plan && <Button icon={Download} onClick={download}>Download Markdown</Button>}
            </div>
            {showCase && (
              <textarea aria-label="Business case" value={caseText ?? 'Loading…'} onChange={(e) => setCaseText(e.target.value)} rows={10}
                className="w-full rounded-[10px] border border-edge bg-white p-3 text-[13px] leading-5" />
            )}
          </section>

          {trace.status !== 'idle' && <Progress trace={trace} onOpen={inspecting ? null : onToggleInspector} />}
          {error && <p role="alert" className="flex items-center gap-2 rounded-xl bg-red-tint px-4 py-3 text-red"><AlertTriangle size={17} aria-hidden="true" className="shrink-0" />{error}</p>}
          {plan && <PlanView plan={plan} trace={trace} />}
        </div>
      </div>
    </>
  );
}

const STEP_ICON = { done: Check, running: LoaderCircle, failed: AlertTriangle, interrupted: Square };
const STEP_LOOK = { done: 'border-teal/40 bg-teal-tint', failed: 'border-red/40 bg-red-tint', skipped: 'border-amber/40 bg-amber-tint',
  interrupted: 'border-amber/40 bg-amber-tint', not_reached: 'border-line bg-sand' };
const STEP_WORD = { failed: 'failed', skipped: 'skipped', interrupted: 'interrupted', not_reached: 'not reached' };

function Progress({ trace, onOpen }) {
  return (
    <section aria-label="Steps" className="flex flex-col gap-2">
      <div className="grid gap-2 sm:grid-cols-3 lg:grid-cols-6">
        {STEPS.map(([id, name, what]) => {
          const s = trace.stages[id];
          const Icon = STEP_ICON[s.status] || CircleDashed;
          const answered = s.models?.filter((m) => m.tier !== 'mock').map((m) => m.model) ?? [];
          const mocked = s.models?.some((m) => m.tier === 'mock');
          return (
            <div key={id} className={`flex flex-col gap-1 rounded-xl border p-3 ${STEP_LOOK[s.status] || 'border-line bg-white'}`}>
              <span className="flex items-center gap-1.5 font-semibold"><Icon size={15} aria-hidden="true" className={s.status === 'running' ? 'animate-spin' : ''} />{name}</span>
              <span className="text-xs leading-4 text-slate">{what}</span>
              {s.elapsedMs != null && <span className="num text-[11px] text-quiet">{(s.elapsedMs / 1000).toFixed(1)} s · {s.engine === 'python' ? 'code' : answered.length ? answered.join(', ') : mocked ? 'no model (reference data)' : 'no model'}</span>}
              {STEP_WORD[s.status] && <span className="text-[11px] leading-4 font-semibold text-red">{STEP_WORD[s.status]}</span>}
              {s.warnings?.length > 0 && <span className="text-[11px] leading-4 text-amber">{s.warnings.length} repaired or replaced</span>}
            </div>
          );
        })}
      </div>
      {onOpen && <button type="button" onClick={onOpen} className="self-start text-[13px] font-medium text-teal hover:underline">See what happened in Behind the scenes</button>}
    </section>
  );
}

const Cite = ({ text }) => {
  const parts = String(text ?? '').split(/(\[[^\]]+\])/g);
  return parts.map((p, i) => (p.startsWith('[') ? <span key={i} className="ml-0.5 rounded bg-mist px-1 text-[11px] font-medium whitespace-nowrap text-slate">{p.slice(1, -1)}</span> : p));
};

function Card({ title, source, children }) {
  return (
    <section className="flex flex-col gap-3 rounded-2xl border border-line bg-white p-5">
      <h2 className="flex flex-wrap items-baseline justify-between gap-2 text-[15px] font-semibold">{title}{source && <span className="text-xs font-normal text-quiet">{source}</span>}</h2>
      {children}
    </section>
  );
}

function Table({ head, rows }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-left text-[13px] leading-[18px]">
        <thead><tr>{head.map((h) => <th key={h} className="border-b border-line px-2 py-1.5 font-semibold whitespace-nowrap text-slate">{h}</th>)}</tr></thead>
        <tbody>{rows.map((r, i) => <tr key={i} className="align-top odd:bg-porcelain">{r.map((c, j) => <td key={j} className="px-2 py-1.5">{c}</td>)}</tr>)}</tbody>
      </table>
    </div>
  );
}

function Gap({ today, target }) {
  return (
    <span className="flex items-center gap-0.5" aria-label={`today ${today}, target ${target} out of 5`}>
      {[1, 2, 3, 4, 5].map((n) => <span key={n} className={`h-2 w-4 rounded-sm ${n <= today ? 'bg-navy' : n <= target ? 'bg-signal' : 'bg-sand'}`} />)}
    </span>
  );
}

function PlanView({ plan, trace }) {
  const b = plan.budget;
  const failed = plan.checks.filter((c) => !c.ok);
  const replaced = plan.notes.filter((n) => /reference|by rule/i.test(n));
  const plannerFailed = trace.stages.planner?.warnings?.some((w) => w.kind === 'reference_fallback');
  return (
    <>
      {plan.mock && (
        <p role="status" className="flex items-start gap-2 rounded-xl bg-amber-tint px-4 py-3 text-amber">
          <AlertTriangle size={17} aria-hidden="true" className="mt-0.5 shrink-0" />
          <span><b>Mock mode: no model was called.</b> This plan is the team's offline reference plan, not an analysis of the business case. {trace.mockReason}</span>
        </p>
      )}
      {!plan.mock && replaced.length > 0 && (
        <div role="status" className="flex items-start gap-2 rounded-xl bg-amber-tint px-4 py-3 text-amber">
          <AlertTriangle size={17} aria-hidden="true" className="mt-0.5 shrink-0" />
          <div>
            <p><b>Parts of this plan come from DentAi's reference plan, not from the business case.</b>
              {plannerFailed ? ' The Planner could not read the case, so the organisation and goals below are the reference clinic’s.' : ''}</p>
            <ul className="mt-1 list-disc pl-5 text-[13px]">{replaced.map((n) => <li key={n}>{n}</li>)}</ul>
          </div>
        </div>
      )}
      <section className="grid gap-3 sm:grid-cols-4">
        {[['One-off budget', eur(b.investment)], ['Running cost per year', eur(b.running_per_year)], ['Total over 3 years', eur(b.three_year_total)],
          ['Checks passed', `${plan.checks.length - failed.length} / ${plan.checks.length}`]].map(([k, v]) => (
          <div key={k} className="rounded-2xl border border-line bg-white p-4"><div className="text-xs text-quiet">{k}</div><div className="num mt-1 text-xl font-semibold">{v}</div></div>
        ))}
      </section>

      <Card title="Digital vision" source="Peter 2024">
        <p className="text-[15px] leading-6"><Cite text={plan.vision} /></p>
        <p className="text-[13px] text-slate">{plan.case.summary}</p>
      </Card>

      <Card title="1. Why transform?" source="Wade 2015">
        <p className="leading-[21px]"><Cite text={plan.why.summary} /></p>
        <ul className="grid gap-2 sm:grid-cols-3">
          {(plan.why.drivers || []).map((d) => <li key={d.driver} className="rounded-xl bg-porcelain p-3 text-[13px] leading-[19px]"><b>{d.driver}</b><br /><Cite text={d.text} /></li>)}
        </ul>
      </Card>

      <Card title="2. What to transform? The digitization piano" source="Wade 2015 · dark = today, green = target (1-5)">
        <Table head={['Area', 'Gap', 'What changes']} rows={plan.what.map((w) => [<b key="a">{w.area}</b>, <Gap key="g" today={w.today} target={w.target} />, <Cite key="c" text={w.change} />])} />
      </Card>

      <Card title="3. How to transform? Digital business agility" source="Wade 2015">
        <ul className="grid gap-2 sm:grid-cols-3">
          {plan.how.map((h) => <li key={h.capability} className="rounded-xl bg-porcelain p-3 text-[13px] leading-[19px]"><b>{h.capability}</b><br /><Cite text={h.text} /></li>)}
        </ul>
      </Card>

      <Card title="The 7 action fields" source="Peter 2018">
        <Table head={['Action field', 'Today', 'What we do']} rows={plan.action_fields.map((a) => [<b key="f">{a.field}</b>, a.today, <Cite key="c" text={a.action} />])} />
      </Card>

      <Card title="DentAi on the transformation canvas" source="Elia et al. 2024">
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5">
          {plan.canvas.map((c) => (
            <div key={c.element} className={`rounded-xl p-3 text-[13px] leading-[19px] ${c.group === 'Pitfalls' ? 'bg-amber-tint' : c.group === 'Value' ? 'bg-teal-tint' : 'bg-porcelain'}`}>
              <div className="text-[11px] text-quiet">{c.group}</div><b>{c.element}</b><br /><Cite text={c.text} />
            </div>
          ))}
        </div>
      </Card>

      <Card title="3-year roadmap" source="Peter 2024 template · M = milestone">
        <Timeline projects={plan.projects} />
        <Table head={['Project', 'Action field', 'Objective', 'KPI', 'Owner', 'Budget']} rows={plan.projects.map((p) => [
          <b key="n">{p.name}</b>, p.field, <Cite key="o" text={p.objective} />, p.kpi, p.owner,
          <span key="b" className="num whitespace-nowrap">{eur(p.investment)}{p.running ? <><br />+ {eur(p.running)}/yr</> : null}</span>])} />
      </Card>

      <Card title="KPIs" source="most come from DentAi's own logs">
        <Table head={['KPI', 'Baseline', 'Year 1', 'Year 3', 'Measured from']} rows={plan.kpis.map((k) => [<b key="n">{k.name}</b>, k.baseline, k.year1, k.year3, k.source])} />
      </Card>

      <Card title="Checks and critique" source="code checks, then the Critic agent">
        <ul className="flex flex-col gap-1.5">
          {plan.checks.map((c) => (
            <li key={c.name} className="flex items-start gap-2 text-[13px]">
              {c.ok ? <Check size={16} className="mt-0.5 shrink-0 text-teal" aria-label="passed" /> : <AlertTriangle size={16} className="mt-0.5 shrink-0 text-amber" aria-label="warning" />}
              <span><b>{c.name}</b> · <span className="text-slate">{c.detail}</span></span>
            </li>
          ))}
        </ul>
        {plan.notes.length > 0 && <p className="text-[13px] text-amber">Repaired: {plan.notes.join('; ')}</p>}
        <Critique critique={plan.critique} />
      </Card>

      <Card title="Sources" source={`${plan.mode === 'free' ? 'Free mode' : 'Gemini'}${plan.mock ? ' (offline rules)' : ''} · ${(plan.elapsed_ms / 1000).toFixed(1)} s · $${plan.cost_usd.toFixed(4)}`}>
        <ul className="flex flex-col gap-1.5 text-[13px]">
          {plan.sources.map((s, i) => <li key={i}><span className="rounded bg-mist px-1 text-[11px] font-medium">{s.label}</span> {s.heading}</li>)}
        </ul>
      </Card>
    </>
  );
}

const CRITIQUE_TYPE = { inconsistency: 'Inconsistency', omission: 'Omission', weak_point: 'Weak point', under_treated_risk: 'Under-treated risk' };
const SEVERITY_LOOK = { high: 'bg-red-tint text-red', medium: 'bg-amber-tint text-amber', low: 'bg-mist text-slate' };

/* The Critic agent's review: advisory only, the plan above is not changed by it. */
export function Critique({ critique, compact = false }) {
  if (!critique) return null;
  if (critique.status !== 'done') {
    return <p className="text-[13px] text-quiet">Critic: no review of this plan ({critique.reason}).</p>;
  }
  return (
    <div className="flex flex-col gap-2 border-t border-line pt-3">
      <p className="text-[13px]"><b>Critic</b> <span className="text-quiet">· {critique.model} · advisory, the plan is unchanged</span></p>
      {critique.overall && <p className="text-[13px] leading-[19px] text-slate">{critique.overall}</p>}
      {critique.findings.length === 0 && <p className="text-[13px] text-slate">No findings.</p>}
      <ul className="flex flex-col gap-1.5">
        {critique.findings.map((f, i) => (
          <li key={i} className="flex items-start gap-2 text-[13px] leading-[19px]">
            <span className={`mt-px shrink-0 rounded px-1.5 text-[11px] font-semibold uppercase ${SEVERITY_LOOK[f.severity]}`}>{f.severity}</span>
            <span><b>{CRITIQUE_TYPE[f.type] || f.type}</b> <span className="text-quiet">({f.section})</span> · {f.finding}
              {f.suggestion && !compact && <span className="text-slate"> <i>Suggestion:</i> {f.suggestion}</span>}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function Timeline({ projects }) {
  return (
    <div className="overflow-x-auto">
      <div className="min-w-[720px]">
        <div className="grid grid-cols-[220px_repeat(12,1fr)] text-[11px] text-quiet">
          <span />
          {QUARTERS.map((q) => <span key={q} className={`py-1 text-center ${q % 4 === 1 ? 'border-l border-line' : ''}`}>{q % 4 === 1 ? `Year ${Math.ceil(q / 4)} · ` : ''}Q{((q - 1) % 4) + 1}</span>)}
        </div>
        {projects.map((p) => (
          <div key={p.name} className="grid grid-cols-[220px_repeat(12,1fr)] items-center border-t border-line py-1.5">
            <span className="truncate pr-2 text-[13px] font-medium" title={p.name}>{p.name}</span>
            {QUARTERS.map((q) => {
              const on = q >= p.start && q <= p.end;
              const ms = p.milestones.findIndex((m) => m.quarter === q);
              return (
                <span key={q} className={`flex h-6 items-center justify-center ${q % 4 === 1 ? 'border-l border-line' : ''}`}>
                  {on && <span className={`flex h-4 w-full items-center justify-center bg-teal/80 text-[10px] font-semibold text-white ${q === p.start ? 'rounded-l' : ''} ${q === p.end ? 'rounded-r' : ''}`}
                    title={ms >= 0 ? p.milestones[ms].label : undefined}>{ms >= 0 ? `M${ms + 1}` : ''}</span>}
                </span>
              );
            })}
          </div>
        ))}
      </div>
    </div>
  );
}

