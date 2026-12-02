import { useRef, useState } from 'react';
import { AlertTriangle, BookOpen, Check, CircleDashed, Download, LoaderCircle, Menu, MessageCircle, Play } from 'lucide-react';
import { useDentAi } from '../lib/useDentAi.jsx';
import { Button, IconButton } from './ui.jsx';

/* Clinic plan (staff view): the clinic's digital transformation roadmap through DentAi, built by four plan steps
   from the framework papers (Wade 2015, Peter 2018 and 2024, Elia et al. 2024). Talks to POST /clinic-plan, which
   streams one JSON line per step. English only: the plan itself is written in English. */
const API = import.meta.env?.VITE_DENTAI_API || '/api';
const STEPS = [
  ['planner', 'Planner', 'Reads the clinic case, lists what to look up'],
  ['retrieval', 'Retrieval', 'Searches the framework papers (own Chroma index)'],
  ['canvas', 'Canvas Analysis', 'Why/What/How, 7 action fields, Elia canvas'],
  ['strategist', 'Strategist', 'Vision, projects and KPIs'],
  ['roadmap', 'Roadmap Generator', 'Budget, quarters and milestones'],
  ['checks', 'Checks', 'Coverage, KPIs, dates, budget, citations'],
];
const eur = (n) => `${Math.round(n).toLocaleString('en-GB')} €`;
const QUARTERS = Array.from({ length: 12 }, (_, i) => i + 1);

export function ClinicPlan({ narrow, onMenu, onChat }) {
  const { state } = useDentAi();
  const mode = state.mode;
  const [steps, setSteps] = useState({});
  const [plan, setPlan] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [caseText, setCaseText] = useState(null);
  const [showCase, setShowCase] = useState(false);
  const started = useRef(0);

  const openCase = async () => {
    setShowCase(!showCase);
    if (caseText === null) {
      try { setCaseText((await (await fetch(`${API}/clinic-plan/case`)).json()).case); } catch { setCaseText(''); }
    }
  };

  const generate = async () => {
    setBusy(true); setError(''); setPlan(null); setSteps({}); started.current = Date.now();
    try {
      const r = await fetch(`${API}/clinic-plan`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mode, case: showCase ? caseText : null }) });
      if (!r.ok || !r.body) throw new Error(`The server answered ${r.status}.`);
      const reader = r.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop();
        for (const line of lines.filter(Boolean)) {
          const ev = JSON.parse(line);
          if (ev.step === 'result') setPlan(ev.plan);
          else if (ev.step === 'error') setError(ev.error);
          else setSteps((s) => ({ ...s, [ev.step]: ev }));
        }
      }
    } catch (e) {
      setError(`Could not reach the DentAi API (${e.message}). Is uvicorn running?`);
    } finally {
      setBusy(false);
    }
  };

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
              <Button icon={BookOpen} onClick={openCase} aria-expanded={showCase}>{showCase ? 'Hide the case' : 'Edit the business case'}</Button>
              {plan && <Button icon={Download} onClick={download}>Download Markdown</Button>}
            </div>
            {showCase && (
              <textarea aria-label="Business case" value={caseText ?? 'Loading…'} onChange={(e) => setCaseText(e.target.value)} rows={10}
                className="w-full rounded-[10px] border border-edge bg-white p-3 text-[13px] leading-5" />
            )}
          </section>

          {(busy || Object.keys(steps).length > 0) && <Progress steps={steps} />}
          {error && <p role="alert" className="flex items-center gap-2 rounded-xl bg-red-tint px-4 py-3 text-red"><AlertTriangle size={17} aria-hidden="true" />{error}</p>}
          {plan && <PlanView plan={plan} />}
        </div>
      </div>
    </>
  );
}

function Progress({ steps }) {
  return (
    <section aria-label="Steps" className="grid gap-2 sm:grid-cols-3 lg:grid-cols-6">
      {STEPS.map(([id, name, what]) => {
        const s = steps[id];
        const done = s?.status === 'done';
        const Icon = done ? Check : s ? LoaderCircle : CircleDashed;
        const model = s?.calls?.at(-1);
        return (
          <div key={id} className={`flex flex-col gap-1 rounded-xl border p-3 ${done ? 'border-teal/40 bg-teal-tint' : 'border-line bg-white'}`}>
            <span className="flex items-center gap-1.5 font-semibold"><Icon size={15} aria-hidden="true" className={s && !done ? 'animate-spin' : ''} />{name}</span>
            <span className="text-xs leading-4 text-slate">{what}</span>
            {done && <span className="num text-[11px] text-quiet">{(s.elapsed_ms / 1000).toFixed(1)} s{model ? ` · ${model.cached ? 'cache' : model.model}` : ' · code'}</span>}
            {done && s.notes?.length > 0 && <span className="text-[11px] leading-4 text-amber">{s.notes.length} repaired</span>}
          </div>
        );
      })}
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

function PlanView({ plan }) {
  const b = plan.budget;
  const failed = plan.checks.filter((c) => !c.ok);
  return (
    <>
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

      <Card title="Checks" source="code, like the Evaluator">
        <ul className="flex flex-col gap-1.5">
          {plan.checks.map((c) => (
            <li key={c.name} className="flex items-start gap-2 text-[13px]">
              {c.ok ? <Check size={16} className="mt-0.5 shrink-0 text-teal" aria-label="passed" /> : <AlertTriangle size={16} className="mt-0.5 shrink-0 text-amber" aria-label="warning" />}
              <span><b>{c.name}</b> · <span className="text-slate">{c.detail}</span></span>
            </li>
          ))}
        </ul>
        {plan.notes.length > 0 && <p className="text-[13px] text-amber">Repaired: {plan.notes.join('; ')}</p>}
      </Card>

      <Card title="Sources" source={`${plan.mode === 'free' ? 'Free mode' : 'Gemini'}${plan.mock ? ' (offline rules)' : ''} · ${(plan.elapsed_ms / 1000).toFixed(1)} s · $${plan.cost_usd.toFixed(4)}`}>
        <ul className="flex flex-col gap-1.5 text-[13px]">
          {plan.sources.map((s, i) => <li key={i}><span className="rounded bg-mist px-1 text-[11px] font-medium">{s.label}</span> {s.heading}</li>)}
        </ul>
      </Card>
    </>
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

