import { useEffect, useRef } from 'react';
import { X } from 'lucide-react';
import { useDentAi } from '../lib/useDentAi.jsx';

const VARIANTS = {
  primary: 'bg-navy text-white hover:bg-navy-soft',
  secondary: 'border border-strong bg-white hover:border-navy',
  danger: 'bg-red text-white hover:bg-[#8c1f17]',
};

export function Button({ variant = 'secondary', icon: Icon, className = '', children, ...props }) {
  return (
    <button type="button" className={`inline-flex min-h-11 items-center justify-center gap-2 rounded-[10px] px-4 font-semibold transition duration-150 active:scale-[.98] disabled:border-transparent disabled:bg-[#e6e2db] disabled:text-[#646b75] ${VARIANTS[variant]} ${className}`} {...props}>
      {Icon && <Icon size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />}
      {children}
    </button>
  );
}

export function IconButton({ icon: Icon, label, className = '', ...props }) {
  return (
    <button type="button" aria-label={label} title={label} className={`touch flex size-10 shrink-0 items-center justify-center rounded-lg text-slate transition hover:bg-sand hover:text-navy disabled:opacity-40 ${className}`} {...props}>
      <Icon size={17} strokeWidth={1.75} aria-hidden="true" />
    </button>
  );
}

export function Field({ id, label, error, errorText, hint, className = '', children, ...props }) {
  const help = `${id}-help`;
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="font-medium">{label}</label>
      <div className="flex flex-wrap gap-2">
        <input id={id} autoComplete="off" aria-invalid={!!error} aria-describedby={help}
          className={`h-[46px] rounded-[10px] border bg-white px-3 text-base ${error ? 'border-amber ring-1 ring-amber' : 'border-edge'} ${className || 'w-full'}`} {...props} />
        {children}
      </div>
      <div id={help} className="text-[13px] leading-[18px]">
        <span role="alert" className="block text-amber">{error ? errorText : ''}</span>
        {hint && <span className="text-slate">{hint}</span>}
      </div>
    </div>
  );
}

/* Uses the native dialog element for the focus trap, Escape key and backdrop. */
export function Dialog({ title, onClose, children }) {
  const { t } = useDentAi();
  const ref = useRef(null);
  useEffect(() => {
    const returnTo = document.activeElement;
    const el = ref.current;
    if (!el.open) el.showModal();
    return () => { el.close(); if (returnTo?.isConnected) returnTo.focus(); };
  }, []);
  return (
    <dialog ref={ref} aria-labelledby="dialog-title"
      onCancel={(e) => { e.preventDefault(); onClose(); }}
      onClick={(e) => { if (e.target === e.currentTarget) onClose(); }}
      className="m-auto max-h-[min(760px,calc(100vh-32px))] w-[min(560px,calc(100vw-32px))] overflow-auto rounded-2xl bg-white text-navy shadow-dialog backdrop:bg-navy/35">
      <div className="flex flex-col gap-[18px] px-6 pt-5 pb-6">
        <div className="flex items-center justify-between gap-3">
          <h2 id="dialog-title" className="text-xl font-semibold tracking-[-0.02em]">{title}</h2>
          <IconButton icon={X} label={t.close} onClick={onClose} className="-mr-2.5" />
        </div>
        {children}
      </div>
    </dialog>
  );
}

export function Segmented({ label, options, value, onChange, className = '' }) {
  return (
    <div role="group" aria-label={label} className={`grid grid-cols-2 gap-0.5 rounded-[10px] bg-[#e9e5dd] p-[3px] ${className}`}>
      {options.map(({ id, icon: Icon, title, name, sub }) => (
        <button key={id} type="button" aria-pressed={id === value} aria-label={title} onClick={() => onChange(id)}
          className={`touch flex min-h-[34px] items-center gap-2 rounded-lg transition ${sub ? 'px-2.5 py-1.5' : 'justify-center px-2'} ${id === value ? 'bg-white text-navy shadow-xs' : 'text-slate hover:text-navy'}`}>
          {Icon && <Icon size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />}
          <span className="flex min-w-0 flex-col text-left">
            <span className="text-[13px] leading-4 font-semibold">{name}</span>
            {sub && <span className="truncate text-[11px] leading-[14px]">{sub}</span>}
          </span>
        </button>
      ))}
    </div>
  );
}
