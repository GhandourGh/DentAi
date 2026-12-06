import { Bar, BarChart, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { duration, money, number, tr } from '../../lib/i18n.js';
import { useDentAi } from '../../lib/useDentAi.jsx';
import { MODELS } from '../../api/models.js';
import { Empty, Section } from './parts.jsx';

/* Measured figures for the selected reply and the conversation, as reported by the API. */
export default function PerformanceTab({ run }) {
  const { t } = useDentAi();
  return (
    <>
      {run ? <><Figures run={run} /><LatencyChart /></> : <Empty title={t.noRun} body={t.noRunSub} />}
      <Section title={t.assumptions} className="gap-2">
        <p className="text-pretty text-slate">{t.notBenchmark}</p>
      </Section>
    </>
  );
}

function Figures({ run }) {
  const { store, conv, lang, t } = useDentAi();
  const done = run.status === 'done';
  const r = store.runTotals(run);
  const session = store.sessionTotals(conv);
  const rows = [
    [t.responseLatency, done ? duration(r.total, lang) : '—'],
    [t.llmCalls, number(r.calls, lang)],
    [t.tokenTotal, number(r.tin + r.tout, lang)],
    [t.cost, money(r.cost, lang)],
    [t.sessionTokens, number(session.tin + session.tout, lang)],
    [t.sessionCostRow, money(session.cost, lang)],
  ];
  return (
    <Section title={MODELS[run.mode]?.name ?? t.compare}>
      <table className="w-full">
        <tbody>
          {rows.map(([name, value]) => (
            <tr key={name} className="border-t border-line">
              <th scope="row" className="py-2 text-left font-normal text-slate">{name}</th>
              <td className="num py-2 text-right text-xs">{value}</td>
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
    name: String(r.number), title: `${r.number}. ${tr(r.plan.title, lang)}`, total: store.runTotals(r).total,
  }));
  if (!data.length) return null;
  const label = { position: 'right', formatter: (v) => duration(v, lang), fontSize: 11, fill: '#465364' };
  return (
    <Section title={t.chartTitle}>
      <p className="-mt-2 text-quiet">{t.chartSub}</p>
      <div style={{ height: data.length * 34 + 8 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" barSize={12} margin={{ top: 0, right: 62, bottom: 0, left: 0 }} accessibilityLayer>
            <XAxis type="number" hide domain={[0, 'dataMax']} />
            <YAxis type="category" dataKey="name" width={24} tickLine={false} axisLine={{ stroke: '#c9c4ba' }} tick={{ fontSize: 12, fill: '#465364' }} />
            <Tooltip cursor={{ fill: '#ece8e1' }} content={<ChartTip />} />
            <Bar dataKey="total" fill="#1a9d90" radius={[0, 4, 4, 0]} minPointSize={2} isAnimationActive={false}><LabelList dataKey="total" {...label} /></Bar>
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
      <p className="num text-slate">{duration(row.total, lang)}</p>
    </div>
  );
}
