import { Check, X } from 'lucide-react';
import { number, tr } from '../../lib/i18n.js';
import { useDentAi } from '../../lib/useDentAi.jsx';
import { KB, RETRIEVAL_THRESHOLD } from '../../mock/clinic.js';
import { Empty, Section } from './parts.jsx';

export function RagTab({ run }) {
  const { lang, t } = useDentAi();
  if (!run) return <Empty title={t.noRun} body={t.noRunSub} />;

  const { cache, validation, retrieval, steps } = run.plan;
  const infoAt = steps.findIndex((s) => s.agent === 'info');
  const done = run.status === 'done';
  if (infoAt >= 0 && run.finished <= infoAt) return <Empty title={t.retrieved} body={run.status === 'running' ? t.ragPending : t.ragFailed} />;
  const saved = !(cache.status === 'miss' && cache.key && !done);

  return (
    <>
      {infoAt < 0 && <Empty title={t.noRag} body={t.noRagSub} />}
      <Section title={t.cache} aside={<span className="font-semibold">{t.cacheNames[cache.status]}</span>} className="gap-1.5">
        {saved && <p className="text-slate">{tr(cache.note, lang)}</p>}
        {cache.key && <pre aria-label={t.cacheKey} className="rounded-lg bg-sand px-3 py-2.5 font-mono text-[11.5px] whitespace-pre-wrap wrap-anywhere">{cache.key}</pre>}
      </Section>
      {infoAt >= 0 && (
        <Section title={t.retrieved} aside={<span className="num text-xs text-quiet">{t.threshold} {number(RETRIEVAL_THRESHOLD, lang, 2)}</span>}>
          <ol>{retrieval.map((hit) => <Passage key={hit.id} hit={hit} />)}</ol>
        </Section>
      )}
      {(done || run.status === 'running') && (
        <Section title={t.validation} aside={<span className="font-semibold">{done ? t.validationNames[validation.status] : t.validationNames.pending}</span>} className="gap-2">
          {done && <p className="text-slate">{tr(validation.note, lang)}</p>}
          {done && validation.checks.map(({ label, ok }) => {
            const Icon = ok ? Check : X;
            return <p key={label.en} className="flex gap-2"><Icon size={17} aria-hidden="true" className={`shrink-0 ${ok ? 'text-teal' : 'text-amber'}`} />{tr(label, lang)}</p>;
          })}
        </Section>
      )}
    </>
  );
}

function Passage({ hit }) {
  const { lang, t } = useDentAi();
  const chunk = KB[hit.id];
  return (
    <li className="flex flex-col gap-[7px] border-t border-line py-3">
      <div className="flex justify-between gap-3">
        <div className="min-w-0"><p className="font-semibold">{tr(chunk.section, lang)}</p><p className="num text-[11.5px] text-quiet">{hit.id.startsWith(chunk.doc) ? hit.id : `${chunk.doc}#${hit.id}`}</p></div>
        <div className="text-right">{hit.score != null && <p className="num font-medium">{number(hit.score, lang, 2)}</p>}<p className="text-xs text-slate">{!hit.used ? t.belowS : hit.cached ? t.reusedS : t.usedS}</p></div>
      </div>
      {hit.score != null && <div aria-hidden="true" className="relative h-1.5 rounded-full bg-line">
        <span className={`absolute inset-y-0 left-0 rounded-full ${hit.used ? 'bg-signal' : 'bg-delivery'}`} style={{ width: `${hit.score * 100}%` }} />
        <span className="absolute -inset-y-[3px] w-0.5 bg-navy" style={{ left: `${RETRIEVAL_THRESHOLD * 100}%` }} />
      </div>}
      <p className="line-clamp-6 text-pretty whitespace-pre-line text-slate">{tr(chunk.text, lang)}</p>
    </li>
  );
}
