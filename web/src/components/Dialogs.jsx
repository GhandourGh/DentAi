import { useState } from 'react';
import { Check, Copy, Trash2 } from 'lucide-react';
import { fill, numericDate, summaryText, tr } from '../lib/i18n.js';
import { useDentAi } from '../lib/useDentAi.jsx';
import { Button, Dialog } from './ui.jsx';

export function DialDialog({ number, sms, onClose }) {
  const { t } = useDentAi();
  return (
    <Dialog title={sms ? t.dialTitleText : t.dialTitle} onClose={onClose}>
      <p className="text-[15px] leading-[23px] text-slate">{fill(sms ? t.dialBodyText : t.dialBody, { n: number })}</p>
      <p className="text-[15px] leading-[23px] font-semibold">{t.dialReal}</p>
      <div><Button variant="primary" onClick={onClose}>{t.understood}</Button></div>
    </Dialog>
  );
}

export function ResetDialog({ onClose, onReset }) {
  const { t } = useDentAi();
  return (
    <Dialog title={t.resetTitle} onClose={onClose}>
      <p className="text-[15px] leading-[23px] text-slate">{t.resetBody}</p>
      <div className="flex flex-wrap gap-2">
        <Button variant="primary" onClick={onReset}>{t.resetConfirm}</Button>
        <Button onClick={onClose}>{t.goBack}</Button>
      </div>
    </Dialog>
  );
}

export function PrivacyDialog({ onClose, onDelete }) {
  const { t } = useDentAi();
  return (
    <Dialog title={t.privacyTitle} onClose={onClose}>
      <dl className="border-b border-line">
        {t.privacyItems.map(([title, body]) => (
          <div key={title} className="border-t border-line py-3"><dt className="font-semibold">{title}</dt><dd className="text-pretty text-slate">{body}</dd></div>
        ))}
      </dl>
      <p className="text-slate">{t.privacyLive}</p>
      <div><Button icon={Trash2} onClick={onDelete}>{t.deleteChat}</Button></div>
    </Dialog>
  );
}

export function SummaryDialog() {
  const { store, state, t } = useDentAi();
  const { status, data } = state.summary;
  const notes = { empty: [t.summaryEmpty, t.summaryEmptySub], error: [t.summaryError, t.summaryErrorSub], stopped: [t.summaryStopped, ''] };
  return (
    <Dialog title={t.summaryTitle} onClose={store.closeSummary}>
      {status === 'loading' && (
        <div role="status" className="flex flex-col gap-3">
          <p className="font-semibold">{t.summaryLoading}</p><p className="text-slate">{t.summaryLoadingSub}</p>
          {['w-full', 'w-4/5', 'w-3/5'].map((w) => <div key={w} className={`h-3.5 animate-breathe rounded-md bg-sand ${w}`} />)}
        </div>
      )}
      {notes[status] && (
        <>
          <div><p className="text-base font-semibold">{notes[status][0]}</p><p className="text-slate">{notes[status][1]}</p></div>
          <div><Button variant="primary" onClick={store.closeSummary}>{t.close}</Button></div>
        </>
      )}
      {status === 'ready' && (data.text != null ? <SummaryText text={data.text} /> : <SummaryReport data={data} />)}
    </Dialog>
  );
}

/* The real backend's Summary agent fills data/templates/call_summary.md. */
function SummaryText({ text }) {
  const { t } = useDentAi();
  const [copied, setCopied] = useState(null);
  const copy = async () => {
    try { await navigator.clipboard.writeText(text); setCopied('copied'); } catch { setCopied('copyFailed'); }
  };
  return (
    <>
      <div className="flex max-h-[52vh] flex-col gap-1 overflow-y-auto rounded-lg border border-line bg-linen px-4 py-3 text-[14px] leading-[22px] wrap-anywhere">
        {text.replace(/\*\*/g, '').split('\n').filter((line, i, all) => line.trim() || (i > 0 && all[i - 1].trim())).map((line, i) => (/^#+\s/.test(line)
          ? <p key={i} className="pt-1.5 font-semibold first:pt-0">{line.replace(/^#+\s*/, '')}</p>
          : <p key={i} className={line.trim() ? '' : 'h-1'}>{line}</p>))}
      </div>
      <p className="text-[13px] leading-[18px] text-slate">{t.summaryReview}</p>
      <div><Button variant="primary" icon={copied === 'copied' ? Check : Copy} onClick={copy}><span role="status">{copied ? t[copied] : t.copy}</span></Button></div>
    </>
  );
}

function SummaryReport({ data }) {
  const { lang, t } = useDentAi();
  const [copied, setCopied] = useState(null);
  const names = (items) => items.map((x) => tr(x, lang));
  const sections = [
    [t.sUrgency, [t.urgencyNames[data.urgency]], { red: 'text-red', urgent: 'text-amber' }[data.urgency]],
    [t.sIntent, names(data.intents)],
    [t.sAppointments, data.appointments.map((b) => `${b.ref} · ${numericDate(b.date, lang)} ${b.time} · ${t.statusNames[b.status]}`)],
    [t.sInfo, names(data.info)],
    ...(data.callback ? [[t.sCallback, [data.callback]]] : []),
    [t.sActions, names(data.actions)],
  ];
  const copy = async () => {
    try { await navigator.clipboard.writeText(summaryText(data, lang)); setCopied('copied'); } catch { setCopied('copyFailed'); }
  };
  return (
    <>
      <dl className="border-b border-line">
        {sections.map(([name, items, color = '']) => (
          <div key={name} className="grid gap-x-4 gap-y-0.5 border-t border-line py-3 sm:grid-cols-[150px_1fr]">
            <dt className="text-quiet">{name}</dt>
            <dd className={`font-medium ${color}`}>{(items.length ? items : [t.none]).map((x) => <p key={x}>{x}</p>)}</dd>
          </div>
        ))}
      </dl>
      <p className="text-[13px] leading-[18px] text-slate">{t.summaryReview}</p>
      <div><Button variant="primary" icon={copied === 'copied' ? Check : Copy} onClick={copy}><span role="status">{copied ? t[copied] : t.copy}</span></Button></div>
    </>
  );
}
