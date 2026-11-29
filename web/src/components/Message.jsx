import { useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { ChevronDown, FileText, RotateCcw } from 'lucide-react';
import { clock, fill, money, numericDate, segments, tr } from '../lib/i18n.js';
import { useDentAi } from '../lib/useDentAi.jsx';
import { KB } from '../mock/clinic.js';
import { AppointmentCard, DetailsForm, SlotPicker, VerifyForm } from './BookingBlocks.jsx';
import { Mark } from './Brand.jsx';
import { CallbackForm, TriageCard } from './TriageBlocks.jsx';
import { Button } from './ui.jsx';

const ENTER = { initial: { opacity: 0, y: 6 }, animate: { opacity: 1, y: 0 }, transition: { duration: 0.24, ease: [0.2, 0.8, 0.2, 1] } };
export const CHIP = 'touch min-h-10 rounded-full border border-strong bg-white px-3.5 py-2 text-left font-medium transition hover:border-teal hover:text-teal active:scale-[.98]';

export function PatientMessage({ message }) {
  const { lang, t } = useDentAi();
  return (
    <motion.article {...ENTER} className="flex flex-col items-end gap-1">
      <span className="sr-only">{t.you}</span>
      <p className="max-w-[min(520px,86%)] rounded-2xl rounded-br-sm bg-mist px-4 py-[11px] text-base wrap-anywhere">{tr(message.text, lang)}</p>
      <time className="text-xs text-quiet">{clock(message.at, lang)}</time>
    </motion.article>
  );
}

export function AssistantMessage({ message: m, isLast, live, inspecting, onInspect, onDial }) {
  const { store, state, lang, t } = useDentAi();
  const [open, setOpen] = useState(false);
  const [cited, setCited] = useState(null);
  const done = m.status === 'done';
  const showText = done || m.status === 'streaming' || (m.status === 'stopped' && m.progress > 0);
  const cite = (n) => { setOpen(true); setCited(n); };

  return (
    <motion.article {...ENTER} className="flex items-start gap-3.5">
      <Mark size={26} className="hidden sm:block" />
      <div className="flex min-w-0 flex-1 flex-col gap-3.5">
        <span className="sr-only">{t.assistant}</span>

        {m.status === 'thinking' && (
          <p role="status" className="flex min-h-[26px] items-center gap-2.5 text-slate">
            <span className="size-2 animate-breathe rounded-full bg-teal" />{t[m.stage]}
          </p>
        )}
        {showText && <Prose text={tr(m.text, lang)} progress={m.progress} onCite={cite} />}
        {m.status === 'stopped' && <p className="text-[13px] text-quiet">{t.stopped}</p>}
        {m.status === 'error' && (
          <div role="alert" className="flex flex-col items-start gap-3">
            <div><p className="text-base font-semibold">{t.failed}</p><p className="text-slate">{t.failedSub}</p></div>
            <Button icon={RotateCcw} disabled={!!state.busy} onClick={() => store.retry(m.id)}>{t.retry}</Button>
          </div>
        )}

        {done && m.rows && <PriceList rows={m.rows} />}
        {done && m.block && <Block block={m.block} live={live} onDial={onDial} />}
        {done && m.sources.length > 0 && <Sources ids={m.sources} open={open} cited={cited} onToggle={() => { setOpen(!open); setCited(null); }} />}

        {done && isLast && m.quick && !state.busy && (
          <div className="flex flex-wrap gap-2">
            {m.quick.map((q) => (
              <button key={q.label.en} type="button" className={CHIP} onClick={() => {
                if (q.dial) onDial({ number: q.dial });
                else if (q.event) store.act(q.event, q.label);
                else store.send(q.text);
              }}>{tr(q.label, lang)}</button>
            ))}
          </div>
        )}

        {(done || m.status === 'stopped') && (
          <p className="-mt-1.5 flex items-center gap-3 text-xs text-quiet">
            <time>{clock(m.at, lang)}</time>
            {inspecting && <button type="button" onClick={() => onInspect(m.runId)} className="min-h-6 font-medium text-teal hover:underline">{t.viewRun}</button>}
          </p>
        )}
      </div>
    </motion.article>
  );
}

/* **text** -> <strong>. While a reply is still being revealed a pair can be cut in half: a lone ** is hidden. */
function bold(text) {
  return text.split(/\*\*(.+?)\*\*/g).map((part, i) => (i % 2
    ? <strong key={i} className="font-semibold text-navy">{part}</strong>
    : part.replace(/\*\*/g, '')));
}

function Prose({ text, progress, onCite }) {
  return (
    <div className="flex flex-col gap-3 text-base leading-[26px] text-pretty wrap-anywhere">
      {segments(text, progress).map((p, i) => (
        <p key={i} className="whitespace-pre-line">
          {p.parts.map((s, j) => (s.cite
            ? <button key={j} type="button" aria-label={`Source ${s.cite}`} onClick={() => onCite(s.cite)} className="mx-px h-[19px] min-w-[19px] rounded-[5px] bg-teal-tint px-1 align-[2px] text-[11px] leading-[19px] font-semibold text-teal transition hover:bg-[#c9e2de] pointer-coarse:h-7 pointer-coarse:min-w-7 pointer-coarse:leading-7">{s.cite}</button>
            : <span key={j}>{bold(s.text)}</span>))}
        </p>
      ))}
    </div>
  );
}

function PriceList({ rows }) {
  const { lang, t } = useDentAi();
  return (
    <dl className="border-b border-line text-[15px]">
      {rows.map(([name, price, from]) => (
        <div key={name.en} className="flex justify-between gap-4 border-t border-line py-2.5">
          <dt>{tr(name, lang)}</dt>
          <dd className="font-semibold whitespace-nowrap">{from && <span className="font-normal text-quiet">{t.from} </span>}{money(price, lang, true)}</dd>
        </div>
      ))}
    </dl>
  );
}

/* Only the newest block is interactive. Earlier forms are hidden. */
function Block({ block, live, onDial }) {
  const { conv } = useDentAi();
  const { draft, verify, callback } = conv;
  switch (block.type) {
    case 'details': return live && draft?.mode === 'new' && !draft.phone ? <DetailsForm /> : null;
    case 'slots': return live && draft ? <SlotPicker /> : null;
    case 'verify': return live && verify ? <VerifyForm bookingRef={block.ref} /> : null;
    case 'triage': return <TriageCard level={block.level} onDial={onDial} />;
    case 'callback': return live && !callback ? <CallbackForm /> : null;
    default: return <AppointmentCard block={block} live={live && !draft} />;
  }
}

function Sources({ ids, open, cited, onToggle }) {
  const { lang, t } = useDentAi();
  return (
    <div>
      <button type="button" aria-expanded={open} onClick={onToggle} className="touch flex min-h-9 items-center gap-2 font-medium text-slate hover:text-navy">
        <FileText size={17} strokeWidth={1.75} aria-hidden="true" />
        {ids.length === 1 ? t.sourcesOne : fill(t.sourcesMany, { n: ids.length })}
        <ChevronDown size={16} aria-hidden="true" className={`transition-transform ${open ? 'rotate-180' : ''}`} />
      </button>
      <AnimatePresence initial={false}>
        {open && (
          <motion.ol initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} transition={{ duration: 0.2 }} className="mt-1.5 overflow-hidden border-b border-line">
            {ids.map((id, i) => (
              <li key={id} className={`flex gap-3 border-t border-line px-2 py-3 transition-colors ${cited === i + 1 ? 'bg-teal-tint/60' : ''}`}>
                <span className="size-[19px] shrink-0 rounded-[5px] bg-teal-tint text-center text-[11px] leading-[19px] font-semibold text-teal">{i + 1}</span>
                <div className="min-w-0">
                  <p className="font-semibold">{tr(KB[id].section, lang)}</p>
                  {tr(KB[id].text, lang) && <p className="line-clamp-4 text-pretty whitespace-pre-line text-slate">{tr(KB[id].text, lang)}</p>}
                  <p className="mt-1 text-xs text-quiet">{KB[id].doc}{KB[id].updated && <> · {t.updated} {numericDate(KB[id].updated, lang)}</>}</p>
                </div>
              </li>
            ))}
          </motion.ol>
        )}
      </AnimatePresence>
    </div>
  );
}
