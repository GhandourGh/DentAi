import { useId, useState } from 'react';
import { MessageSquareText, Phone, Siren } from 'lucide-react';
import { validMobile } from '../lib/i18n.js';
import { bothLanguages, useDentAi } from '../lib/useDentAi.jsx';
import { CLINIC } from '../mock/clinic.js';
import { Button, Field } from './ui.jsx';

const TONE = {
  urgent: { index: 1, text: 'text-amber', border: 'border-amber', tint: 'bg-amber-tint', fill: 'bg-amber' },
  red: { index: 2, text: 'text-red', border: 'border-red', tint: 'bg-red-tint', fill: 'bg-red' },
};

export function TriageCard({ level, onDial }) {
  const { t } = useDentAi();
  const tone = TONE[level];
  const red = level === 'red';
  const title = red ? t.redTitle : t.urgentTitle;
  return (
    <section aria-label={title} className={`overflow-hidden rounded-[14px] border bg-white ${tone.border}`}>
      <div className={`flex flex-col gap-3.5 px-5 py-[18px] ${tone.tint}`}>
        <div className={`flex items-center gap-2.5 ${tone.text}`}>
          <Siren size={22} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />
          <h3 className="text-[19px] leading-[25px] font-semibold tracking-[-0.015em]">{title}</h3>
        </div>
        <div role="img" aria-label={`${t.urgencyLevel}: ${t.levels[tone.index]}`} className="grid grid-cols-3 gap-1">
          {t.levels.map((label, i) => (
            <div key={label} className={`flex flex-col gap-1 text-xs ${i === tone.index ? `font-semibold ${tone.text}` : 'text-quiet'}`}>
              <span className={`h-[5px] rounded-full ${i <= tone.index ? tone.fill : 'bg-[#d8d2c6]'}`} />{label}
            </div>
          ))}
        </div>
      </div>
      <div className="flex flex-col gap-3.5 px-5 pt-[18px] pb-5">
        <h4 className="text-[15px] font-semibold">{t.nextSteps}</h4>
        <ol className="flex flex-col gap-2.5 text-[15px] leading-[23px]">
          {(red ? t.redSteps : t.urgentSteps).map((text, i) => (
            <li key={text} className="flex gap-3"><span className={`w-[23px] shrink-0 font-semibold ${tone.text}`}>{i + 1}.</span>{text}</li>
          ))}
        </ol>
        <div className="flex flex-wrap gap-2">
          {!red && <Button variant="primary" icon={Phone} onClick={() => onDial({ number: CLINIC.phone })}>{t.callClinic}</Button>}
          <Button variant={red ? 'danger' : 'secondary'} icon={Phone} onClick={() => onDial({ number: '15' })}>{t.call15}</Button>
          <Button variant={red ? 'danger' : 'secondary'} icon={Phone} onClick={() => onDial({ number: '112' })}>{t.call112}</Button>
          <Button icon={MessageSquareText} onClick={() => onDial({ number: '114', sms: true })}>{t.text114}</Button>
        </div>
        <p className="border-t border-line pt-3 text-[13px] leading-[19px] text-slate">{t.notDiagnosis}</p>
      </div>
    </section>
  );
}

export function CallbackForm() {
  const { store, state, t } = useDentAi();
  const id = useId();
  const [phone, setPhone] = useState('');
  const [error, setError] = useState(false);
  const submit = (e) => {
    e.preventDefault();
    if (!validMobile(phone)) { setError(true); return; }
    store.act({ type: 'callback', phone: phone.trim() }, bothLanguages('callbackText'));
  };
  return (
    <form noValidate onSubmit={submit} className="rounded-[14px] border border-line bg-white p-5">
      <Field id={id} type="tel" label={t.callbackLabel} value={phone} placeholder={t.mobilePh} className="w-[220px]" error={error} errorText={t.mobileError} onChange={(e) => { setPhone(e.target.value); setError(false); }}>
        <Button type="submit" variant="primary" disabled={!!state.busy}>{t.requestCallback}</Button>
      </Field>
    </form>
  );
}
