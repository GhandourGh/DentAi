import { useId, useState } from 'react';
import { motion } from 'framer-motion';
import { CalendarCheck, CalendarX, Lock } from 'lucide-react';
import { dayParts, fill, longDate, tr, validMobile, validName } from '../lib/i18n.js';
import { bothLanguages, useDentAi } from '../lib/useDentAi.jsx';
import { availability, CLINIC, DEMO_REF, SERVICES } from '../mock/clinic.js';
import { Button, Field } from './ui.jsx';

const PANEL = 'rounded-[14px] border border-line bg-white';

export function DetailsForm() {
  const { store, state, t } = useDentAi();
  const id = useId();
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [errors, setErrors] = useState({});
  const submit = (e) => {
    e.preventDefault();
    const found = { name: !validName(name), phone: !validMobile(phone) };
    setErrors(found);
    if (!found.name && !found.phone) store.act({ type: 'details', name, phone }, bothLanguages('detailsSent'));
  };
  return (
    <form noValidate onSubmit={submit} className={`${PANEL} flex flex-col gap-4 p-5`}>
      <div className="grid gap-4 sm:grid-cols-2">
        <Field id={`${id}name`} label={t.name} value={name} placeholder={t.namePh} error={errors.name} errorText={t.nameError} onChange={(e) => { setName(e.target.value); setErrors({ ...errors, name: false }); }} />
        <Field id={`${id}phone`} type="tel" label={t.mobile} value={phone} placeholder={t.mobilePh} error={errors.phone} errorText={t.mobileError} onChange={(e) => { setPhone(e.target.value); setErrors({ ...errors, phone: false }); }} />
      </div>
      <p className="flex gap-2 text-[13px] leading-[18px] text-slate"><Lock size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />{t.detailsWhy}</p>
      <div className="flex flex-wrap gap-2">
        <Button type="submit" variant="primary" disabled={!!state.busy}>{t.continue}</Button>
        <Button onClick={() => { setName(t.namePh); setPhone(t.mobilePh); setErrors({}); }}>{t.fillDemo}</Button>
      </div>
    </form>
  );
}

const choice = (on) => (on ? 'border-teal bg-teal text-white' : 'border-line bg-white enabled:hover:border-teal disabled:bg-linen disabled:text-[#646b75]');

export function SlotPicker() {
  const { store, state, conv, lang, t } = useDentAi();
  const { draft } = conv;
  const days = availability(state.bookings, draft.ref);
  const chosen = days.find((d) => d.date === draft.date);
  return (
    <div className={`${PANEL} flex flex-col gap-[18px] p-5`}>
      <div role="group" aria-label={t.chooseDay} className="flex flex-col gap-2.5">
        <p className="font-semibold">{t.chooseDay}</p>
        <div className="grid grid-cols-[repeat(auto-fit,minmax(84px,1fr))] gap-2">
          {days.map((d) => {
            const p = dayParts(d.date, lang);
            const n = d.slots.length;
            const free = n === 0 ? t.full : n === 1 ? t.freeOne : fill(t.freeMany, { n });
            const on = d.date === draft.date;
            return (
              <button key={d.date} type="button" disabled={!n} aria-pressed={on} aria-label={`${longDate(d.date, lang)}, ${free}`} onClick={() => store.act({ type: 'date', date: d.date })}
                className={`flex min-h-[76px] flex-col items-center justify-center rounded-[10px] border transition active:scale-[.98] ${choice(on)}`}>
                <span className="text-xs">{p.weekday}</span>
                <span className="text-base font-semibold">{p.day} {p.month}</span>
                <span className="text-xs">{free}</span>
              </button>
            );
          })}
        </div>
      </div>
      <div role="group" aria-label={t.chooseTime} className="flex flex-col gap-2.5">
        <p className="font-semibold">{t.chooseTime}</p>
        {!chosen && <p className="text-slate">{t.pickDayFirst}</p>}
        {chosen && (
          <div className="grid grid-cols-[repeat(auto-fill,minmax(84px,1fr))] gap-2">
            {chosen.slots.map((time) => (
              <button key={time} type="button" aria-pressed={time === draft.time} onClick={() => store.act({ type: 'time', time })}
                className={`min-h-11 rounded-[10px] border font-medium transition active:scale-[.98] ${choice(time === draft.time)}`}>{time}</button>
            ))}
          </div>
        )}
      </div>
      {chosen && draft.time && (
        <motion.div initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} className="flex flex-wrap items-center justify-between gap-3 border-t border-line pt-4">
          <p className="font-medium">{longDate(draft.date, lang)} {t.at} {draft.time}</p>
          <Button variant="primary" disabled={!!state.busy} onClick={() => store.act({ type: 'confirm' }, bothLanguages('confirmText'))}>
            {draft.mode === 'reschedule' ? t.confirmMove : t.confirmBooking}
          </Button>
        </motion.div>
      )}
    </div>
  );
}

export function VerifyForm({ bookingRef }) {
  const { store, state, conv, t } = useDentAi();
  const id = useId();
  const [digits, setDigits] = useState('');
  const [badFormat, setBadFormat] = useState(false);
  const wrong = conv.verify?.error && !digits;
  const submit = (e) => {
    e.preventDefault();
    if (!/^\d{2}$/.test(digits)) { setBadFormat(true); return; }
    store.act({ type: 'verify', ref: bookingRef, digits });
    setDigits('');
  };
  return (
    <form noValidate onSubmit={submit} className={`${PANEL} p-5`}>
      <Field id={id} label={t.digits} inputMode="numeric" maxLength={2} value={digits} className="w-[92px] tracking-widest"
        error={badFormat || wrong} errorText={badFormat ? t.digitsFormat : fill(t.digitsError, { n: conv.verify?.tries })}
        hint={bookingRef === DEMO_REF ? t.digitsHint : t.digitsHintOwn}
        onChange={(e) => { setDigits(e.target.value.replace(/\D/g, '')); setBadFormat(false); }}>
        <Button type="submit" variant="primary" disabled={!!state.busy}>{t.verify}</Button>
      </Field>
    </form>
  );
}

/* Shows the live booking record, so older cards reflect later changes. */
export function AppointmentCard({ block, live }) {
  const { store, state, lang, t } = useDentAi();
  const b = state.bookings[block.ref];
  if (!b) return null;
  const service = SERVICES[b.service];
  const off = b.status === 'cancelled';
  const manage = block.type === 'manage';
  const Icon = off ? CalendarX : CalendarCheck;
  const title = off ? t.cancelled : manage ? t.yourAppointment : block.moved ? t.moved : t.booked;
  const busy = !!state.busy;
  const rows = [
    [t.treatment, `${tr(service.label, lang)}, ${service.minutes} ${t.minutes}`],
    [t.dentist, service.dentist], [t.place, CLINIC.address], [t.reference, b.ref],
  ];
  const askCancel = () => store.send({ en: `I need to cancel my appointment, reference ${b.ref}`, fr: `Je dois annuler mon rendez-vous, référence ${b.ref}` });
  return (
    <div className={`${PANEL} overflow-hidden`}>
      <div className={`flex items-center gap-2.5 border-b border-line px-5 py-4 ${off ? 'text-slate' : 'text-teal'}`}>
        <Icon size={18} strokeWidth={1.75} aria-hidden="true" /><h3 className="text-[15px] font-semibold">{title}</h3>
      </div>
      <div className="flex flex-col gap-4 px-5 pt-[18px] pb-5">
        <p className={`text-xl leading-7 font-semibold tracking-[-0.02em] text-balance ${off ? 'text-quiet line-through' : ''}`}>{longDate(b.date, lang)} {t.at} {b.time}</p>
        <dl className="grid gap-x-5 gap-y-3 sm:grid-cols-2">
          {rows.map(([k, v]) => <div key={k}><dt className="text-xs text-quiet">{k}</dt><dd className="font-medium">{v}</dd></div>)}
        </dl>
        {block.type === 'cancelled' && <p className="text-slate">{t.released}</p>}
        {live && !off && (
          <div className="flex flex-wrap gap-2">
            <Button disabled={busy} onClick={() => store.act({ type: 'reschedule', ref: b.ref }, bothLanguages('rescheduleText'))}>{t.reschedule}</Button>
            <Button disabled={busy} onClick={manage ? () => store.act({ type: 'cancel', ref: b.ref }, bothLanguages('cancelText')) : askCancel}>{t.cancel}</Button>
            {manage && <Button disabled={busy} onClick={() => store.act({ type: 'keep', ref: b.ref }, bothLanguages('keepText'))}>{t.keep}</Button>}
          </div>
        )}
      </div>
    </div>
  );
}
