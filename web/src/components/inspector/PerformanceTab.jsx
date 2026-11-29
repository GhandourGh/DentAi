import { Bar, BarChart, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { duration, money, number, tr } from '../../lib/i18n.js';
import { useDentAi } from '../../lib/useDentAi.jsx';
import { MODELS } from '../../mock/planner.js';
import { Empty, Key, Section } from './parts.jsx';

export default function PerformanceTab({ run }) {
  const { t } = useDentAi();
  return (
    <>
      {run ? <><Comparison run={run} /><LatencyChart /></> : <Empty title={t.noRun} body={t.noRunSub} />}
      <Section title={t.assumptions} className="gap-2">
        <p className="text-pretty text-slate">{t.assumptionsBody}</p>
        <p className="text-pretty text-slate">{t.notBenchmark}</p>
      </Section>
    </>
  );
}

function Comparison({ run }) {
  const { store, conv, lang, t } = useDentAi();
  const done = run.status === 'done';
  const modes = ['local', 'cloud'].map((id) => ({ id, run: store.runTotals(run, id), session: store.sessionTotals(conv, id) }));
  const rows = [
    [t.responseLatency, (m) => (done ? duration(m.run.total, lang) : '—')],
    [t.ttft, (m) => (done ? duration(m.run.ttft, lang) : '—')],
    [t.llmCalls, (m) => number(m.run.calls, lang)],
    [t.tokenTotal, (m) => number(m.run.tin + m.run.tout, lang)],
    [t.cost, (m) => money(m.run.cost, lang)],
    [t.sessionTokens, (m) => number(m.session.tin + m.session.tout, lang)],
    [t.sessionCostRow, (m) => money(m.session.cost, lang)],
  ];
  return (
    <Section title={t.compare}>
      <table className="w-full">
        <thead>
          <tr className="align-bottom text-xs">
            <th scope="col"><span className="sr-only">{t.metric}</span></th>
            {modes.map(({ id }) => (
              <th key={id} scope="col" className="pb-2 text-right font-semibold">{MODELS[id].name}<span className="block font-normal text-quiet">{id === run.mode ? t.used : t.estimate}</span></th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map(([name, value]) => (
            <tr key={name} className="border-t border-line">
              <th scope="row" className="py-2 text-left font-normal text-slate">{name}</th>
              {modes.map((m) => <td key={m.id} className="num py-2 text-right text-xs">{value(m)}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </Section>
  );
}

function LatencyChart() {
  const { store, conv, lang, t } = useDentAi();
  const data = conv.runs.filter((r) => r.status === 'done').slice(-6).map((r) => ({
    name: String(r.number), title: `${r.number}. ${tr(r.plan.title, lang)}`,
    local: store.runTotals(r, 'local').total, cloud: store.runTotals(r, 'cloud').total,
  }));
  if (!data.length) return null;
  const label = { position: 'right', formatter: (v) => duration(v, lang), fontSize: 11, fill: '#465364' };
  return (
    <Section title={t.chartTitle}>
      <p className="-mt-2 text-quiet">{t.chartSub}</p>
      <div className="flex gap-3.5"><Key color="bg-local">{MODELS.local.name}</Key><Key color="bg-signal">{MODELS.cloud.name}</Key></div>
      <div style={{ height: data.length * 46 + 8 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" barGap={2} barSize={10} margin={{ top: 0, right: 62, bottom: 0, left: 0 }} accessibilityLayer>
            <XAxis type="number" hide domain={[0, 'dataMax']} />
            <YAxis type="category" dataKey="name" width={24} tickLine={false} axisLine={{ stroke: '#c9c4ba' }} tick={{ fontSize: 12, fill: '#465364' }} />
            <Tooltip cursor={{ fill: '#ece8e1' }} content={<ChartTip />} />
            <Bar dataKey="local" fill="#1d5fa8" radius={[0, 4, 4, 0]} minPointSize={2} isAnimationActive={false}><LabelList dataKey="local" {...label} /></Bar>
            <Bar dataKey="cloud" fill="#1a9d90" radius={[0, 4, 4, 0]} minPointSize={2} isAnimationActive={false}><LabelList dataKey="cloud" {...label} /></Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Section>
  );
}

function ChartTip({ active, payload }) {
  const { lang } = useDentAi();
  if (!active || !payload?.length) return null;
  const row = payload[0].payload;
  return (
    <div className="rounded-lg border border-line bg-white px-3 py-2 text-xs shadow-md shadow-navy/10">
      <p className="font-semibold">{row.title}</p>
      {['local', 'cloud'].map((id) => <p key={id} className="flex justify-between gap-4 text-slate">{MODELS[id].name}<span className="num">{duration(row[id], lang)}</span></p>)}
    </div>
  );
}
