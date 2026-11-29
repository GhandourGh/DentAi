import { useState } from 'react';
import { CalendarCheck, Check, Copy, CreditCard, Info, MapPin } from 'lucide-react';
import { fill, longDate, UI } from '../lib/i18n.js';
import { CLINIC } from '../mock/clinic.js';
import { Button } from './ui.jsx';

/* "**bold**" inside an interface text. */
export function Bold({ text }) {
  return text.split(/(\*\*[^*]+\*\*)/).map((part, i) => (/^\*\*[^*]+\*\*$/.test(part)
    ? <strong key={i} className="font-semibold">{part.slice(2, -2)}</strong>
    : part.replaceAll('**', '')));
}

/* The confirmation of a real booking. Everything comes from the API (the saved booking), not from the reply text.
   It stays in the language of the conversation. */
export function BookingCard({ appointment: a }) {
  const lang = a.lang === 'fr' ? 'fr' : 'en';
  const t = UI[lang];
  const [copied, setCopied] = useState(null);
  const copy = async () => {
    try { await navigator.clipboard.writeText(a.reference); setCopied('copied'); } catch { setCopied('copyFailed'); }
  };
  const [until, untilTime] = (a.free_until || 'T').split('T');
  const notes = [
    [CreditCard, t.cardBring],
    [Info, until ? fill(t.cardFreeUntil, { date: longDate(until, lang), time: untilTime }) : t.cardFeeNow],
    [MapPin, `${CLINIC.address} · ${CLINIC.phone.replaceAll(' ', '\u00a0')}`],
  ];
  return (
    <section lang={lang} aria-label={a.replaces ? t.moved : t.booked} className="overflow-hidden rounded-[14px] border border-teal bg-white">
      <div className="flex items-center gap-2.5 bg-teal-tint px-5 py-3.5 text-teal">
        <CalendarCheck size={20} strokeWidth={2} aria-hidden="true" className="shrink-0" />
        <h3 className="text-base font-semibold">{a.replaces ? t.moved : t.booked}</h3>
      </div>
      <div className="flex flex-col gap-5 px-5 py-5">
        <div>
          <p className="text-[19px] leading-7 font-semibold tracking-[-0.015em] text-balance first-letter:uppercase">{longDate(a.date, lang)}</p>
          <p className="tabular-nums text-[32px] leading-10 font-bold tracking-[-0.02em] text-teal">{a.time}</p>
        </div>
        <dl className="grid grid-cols-2 gap-x-5 gap-y-3">
          {[[t.treatment, a.treatment], [t.cardPrice, a.price]].map(([name, value]) => (
            <div key={name}><dt className="text-[13px] text-quiet">{name}</dt><dd className="text-base font-semibold first-letter:uppercase">{value}</dd></div>
          ))}
        </dl>
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-[10px] bg-linen px-4 py-3">
          <div className="min-w-0">
            <p className="text-[13px] text-quiet">{t.cardReference}</p>
            <p className="tabular-nums text-xl font-bold tracking-wide">{a.reference}</p>
            <p className="text-[13px] text-slate">{t.cardKeep}</p>
          </div>
          <Button icon={copied === 'copied' ? Check : Copy} onClick={copy}><span role="status">{copied ? t[copied] : t.cardCopy}</span></Button>
        </div>
        <ul className="flex flex-col gap-2.5 border-t border-line pt-4 text-[15px] leading-[22px]">
          {notes.map(([Icon, text]) => (
            <li key={text} className="flex gap-3"><Icon size={18} strokeWidth={1.75} aria-hidden="true" className="mt-0.5 shrink-0 text-teal" /><span><Bold text={text} /></span></li>
          ))}
        </ul>
      </div>
    </section>
  );
}
