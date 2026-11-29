import { X } from 'lucide-react';
import { duration, money, number, tr } from '../../lib/i18n.js';
import { useDentAi } from '../../lib/useDentAi.jsx';
import { AGENTS } from '../../mock/clinic.js';
import { MODELS } from '../../mock/planner.js';
import { IconButton } from '../ui.jsx';
import { AgentMap } from './AgentMap.jsx';
import { Empty, Facts, Key, Section, agentStatusLabels } from './parts.jsx';

export function TraceTab({ run, selected, onSelect }) {
  const { store, t } = useDentAi();
  const states = store.agentStates(run);
  const agent = states.find((s) => s.agent.id === selected);
  return (
    <>
      {run ? <Routing run={run} /> : <Empty title={t.noRun} body={t.noRunSub} />}
      <Section title={t.agentMap}>
        <AgentMap states={states} selected={selected} onSelect={onSelect} />
        {agent ? <AgentDetail entry={agent} run={run} onClose={() => onSelect(null)} /> : <p className="text-quiet">{t.selectAgent}</p>}
      </Section>
      {run?.finished > 0 && <Timeline run={run} />}
      {run && <Measurements run={run} />}
    </>
  );
}

function Routing({ run }) {
  const { lang, t } = useDentAi();
  const routed = run.finished > 0;
  const { intent, routing } = run.plan;
  const percent = number((intent.confidence ?? 0) * 100, lang) + (lang === 'fr' ? ' %' : '%');
  return (
    <Section className="gap-2">
      <dl className="grid grid-cols-2 gap-5">
        <div>
          <dt className="text-xs text-quiet">{t.intent}</dt><dd className="font-semibold">{routed ? tr(intent.label, lang) : '…'}</dd>
          {routed && intent.confidence != null && <dd className="num text-[11.5px] text-quiet">{percent} {t.confidence}</dd>}
        </div>
        <div><dt className="text-xs text-quiet">{t.decidedBy}</dt><dd className="font-semibold">{routed ? t.methods[intent.method] : '…'}</dd></div>
      </dl>
      {routed && <p className="text-pretty text-slate">{tr(routing, lang)}</p>}
      {run.error && <p className="text-amber">{tr(run.error, lang)}</p>}
    </Section>
  );
}

function AgentDetail({ entry, run, onClose }) {
  const { lang, t } = useDentAi();
  const { agent, status, step, io } = entry;
  const ran = status === 'done';
  const note = ran || !run ? null : status === 'skipped' ? t.notRun : status === 'unreached' ? t.notReached : status === 'error' ? tr(run.error, lang) : t.waitingRun;
  return (
    <div className="flex flex-col gap-2.5 border-t border-line pt-3">
      <div className="flex items-start justify-between gap-2">
        <div><h3 className="font-semibold">{tr(agent.name, lang)} · {agentStatusLabels(t)[status]}</h3><p className="text-quiet">{tr(agent.role, lang)}</p></div>
        <IconButton icon={X} label={t.close} onClick={onClose} className="-mt-2 -mr-2" />
      </div>
      <div><p className="text-xs font-medium text-quiet">{t.purpose}</p><p className="text-pretty text-slate">{tr(agent.purpose, lang)}</p></div>
      {note && <p className="font-medium">{note}</p>}
      {ran && (
        <>
          <Facts items={[
            [t.engine, step.engine === 'llm' ? t.llmPlus : t.deterministic], [t.model, step.calls ? MODELS[run.mode].name : t.noModel],
            [t.time, duration(step.ms, lang), true], [t.tokens, `${number(step.tin, lang)} / ${number(step.tout, lang)}`, true],
          ]} />
          <p className="text-xs font-medium text-quiet">{t.operations}</p>
          <ol className="text-xs">
            {step.ops.map((op) => (
              <li key={op.name} className="border-t border-line py-2">
                <div className="flex gap-2"><span className="num min-w-0 flex-1 wrap-anywhere">{op.name}</span><span className="text-quiet">{t.kinds[op.kind]}</span><span className="num w-15 text-right">{duration(op.took, lang)}</span></div>
                <p className="text-slate">{tr(op.detail, lang)}</p>
              </li>
            ))}
          </ol>
          <Json label={t.input} value={io.input} />
          <Json label={t.output} value={io.output} />
        </>
      )}
    </div>
  );
}

function Json({ label, value }) {
  return (
    <div className="flex flex-col gap-1.5">
      <p className="text-xs font-medium text-quiet">{label}</p>
      <pre className="rounded-lg bg-sand px-3 py-2.5 font-mono text-[11.5px] leading-[17px] whitespace-pre-wrap wrap-anywhere">{JSON.stringify(value, null, 2)}</pre>
    </div>
  );
}

const BAR = { llm: 'bg-signal', python: 'bg-local', delivery: 'bg-delivery' };

function Timeline({ run }) {
  const { lang, t } = useDentAi();
  const { steps, total, delivery } = run.prof;
  const bars = steps.slice(0, run.finished).map((s) => ({ id: s.agent, name: tr(AGENTS.find((a) => a.id === s.agent).name, lang), kind: s.engine, start: s.start, ms: s.ms }));
  if (run.status === 'done' && delivery) bars.push({ id: 'delivery', name: t.delivery, kind: 'delivery', start: total - delivery, ms: delivery });
  return (
    <Section title={t.timeline}>
      <div className="flex flex-col gap-1.5">
        {bars.map((b) => (
          <div key={b.id} className="flex items-center gap-2">
            <span className="w-21 shrink-0 truncate">{b.name}</span>
            <span className="relative h-3.5 flex-1 border-l border-strong">
              <span className="absolute inset-x-0 top-1/2 h-px bg-line" />
              <span className={`absolute top-0.5 h-2.5 min-w-[3px] rounded-r ${BAR[b.kind]}`} style={{ left: `${(b.start / total) * 100}%`, width: `${(b.ms / total) * 100}%` }} />
            </span>
            <span className="num w-15 shrink-0 text-right text-xs">{duration(b.ms, lang)}</span>
          </div>
        ))}
      </div>
      <div className="flex flex-wrap gap-x-3.5 gap-y-1.5"><Key color="bg-signal">{t.llmWork}</Key><Key color="bg-local">{t.pyWork}</Key><Key color="bg-delivery">{t.deliveryWork}</Key></div>
    </Section>
  );
}

function Measurements({ run }) {
  const { store, lang, t } = useDentAi();
  const x = store.runTotals(run);
  const done = run.status === 'done';
  const { cache, validation } = run.plan;
  return (
    <Section title={t.measures}>
      <Facts items={[
        [t.llmCalls, number(x.calls, lang), true], [t.tokens, `${number(x.tin, lang)} / ${number(x.tout, lang)}`, true],
        [t.ttft, done ? duration(x.ttft, lang) : '—', true], [t.latency, done ? duration(x.total, lang) : '—', true],
        [t.cost, money(x.cost, lang), true], [t.cache, run.finished ? t.cacheNames[cache.status] : '—'],
        [t.validation, done ? t.validationNames[validation.status] : run.status === 'running' ? t.validationNames.pending : '—'],
        [t.engine, x.calls ? t.llmPlus : t.deterministic],
      ]} />
      <p className="text-xs text-quiet">{t.reasoningNote}</p>
    </Section>
  );
}
