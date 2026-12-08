import { X } from 'lucide-react';

export const money = (value, digits = 0) => `${value.toLocaleString('fr-FR', { maximumFractionDigits: digits })} €`;
export const time = date => date.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
export const day = (date, options = { weekday: 'short', day: 'numeric', month: 'short' }) => date.toLocaleDateString('en-GB', options);

export function PageHeader({ title, description, children }) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-4 mb-6">
      <div>
        <h1 className="text-[26px] font-semibold tracking-[-0.02em]">{title}</h1>
        {description && <p className="lx-muted mt-1 text-[15px]">{description}</p>}
      </div>
      {children && <div className="flex flex-wrap items-center gap-2">{children}</div>}
    </div>
  );
}

export function Card({ title, action, children, className = '', pad = true }) {
  return (
    <section className={`lx-card ${className}`}>
      {title && (
        <header className="flex items-center justify-between gap-3 px-5 pt-4 pb-1">
          <h2 className="text-[15px] font-semibold">{title}</h2>
          {action}
        </header>
      )}
      <div className={pad ? 'p-5 pt-3' : ''}>{children}</div>
    </section>
  );
}

export function Metric({ label, value, delta, icon: Icon, tone = 'var(--lx-accent)' }) {
  const up = delta && !String(delta).startsWith('-');
  return (
    <div className="lx-card p-5">
      <div className="flex items-center justify-between">
        <span className="lx-muted text-[13px] font-medium">{label}</span>
        {Icon && <span className="grid place-items-center w-9 h-9 rounded-full" style={{ background: `color-mix(in srgb, ${tone} 11%, white)`, color: tone }}><Icon size={17} strokeWidth={1.9} /></span>}
      </div>
      <div className="mt-3 text-[28px] font-semibold tracking-[-0.02em]">{value}</div>
      {delta && <div className={`mt-1 text-[13px] font-medium ${up ? 'text-[#2f7d4f]' : 'text-[#a8281f]'}`}>{delta} <span className="lx-faint font-normal">vs last 30 days</span></div>}
    </div>
  );
}

const tones = {
  confirmed: ['#e6f1ef', '#0a6b66'], completed: ['#eef0f3', '#465364'], cancelled: ['#f4f4f2', '#7a7a82'],
  'no-show': ['#fbf0ee', '#a8281f'], new: ['#e9effb', '#1d5fa8'], contacted: ['#fbf3e3', '#855000'],
  qualified: ['#f1ebfa', '#6b3fb0'], won: ['#e7f4eb', '#2f7d4f'], lost: ['#f4f4f2', '#7a7a82'],
  'AI handling': ['#e6f1ef', '#0a6b66'], 'Needs a human': ['#fbf0ee', '#a8281f'], Booked: ['#e7f4eb', '#2f7d4f'],
  'Human replied': ['#eef0f3', '#465364'], available: ['#e7f4eb', '#2f7d4f'], planned: ['#f4f4f2', '#7a7a82'],
  VIP: ['#fbf3e3', '#855000'], New: ['#e9effb', '#1d5fa8'],
};
export function Badge({ children, tone }) {
  const [background, color] = tones[tone ?? children] ?? ['#f4f4f2', '#55555c'];
  return <span className="lx-badge" style={{ background, color }}><span className="w-1.5 h-1.5 rounded-full" style={{ background: color }} />{children}</span>;
}

export function Avatar({ name, color = '#0a6b66', size = 32 }) {
  const initials = name.replace(/^Dr /, '').split(' ').map(part => part[0]).slice(0, 2).join('');
  return (
    <span className="inline-grid place-items-center rounded-full font-semibold flex-none"
      style={{ width: size, height: size, fontSize: size * 0.38, background: `color-mix(in srgb, ${color} 14%, white)`, color }}>
      {initials}
    </span>
  );
}

export function Tabs({ value, onChange, options }) {
  return (
    <div className="lx-tabs" role="tablist">
      {options.map(option => (
        <button key={option} type="button" role="tab" aria-selected={value === option} onClick={() => onChange(option)}>{option}</button>
      ))}
    </div>
  );
}

export function Switch({ checked, onChange, label }) {
  return <button type="button" role="switch" aria-checked={checked} aria-label={label} className="lx-switch" onClick={() => onChange(!checked)} />;
}

export function Drawer({ title, onClose, children }) {
  return (
    <>
      <div className="lx-scrim" onClick={onClose} />
      <aside className="lx-drawer flex flex-col" role="dialog" aria-label={title}>
        <header className="flex items-center justify-between px-6 h-16 border-b border-[var(--lx-line)]">
          <h2 className="text-[17px] font-semibold">{title}</h2>
          <button type="button" className="lx-btn lx-btn-ghost px-2" onClick={onClose} aria-label="Close"><X /></button>
        </header>
        <div className="flex-1 overflow-y-auto p-6">{children}</div>
      </aside>
    </>
  );
}

export function Field({ label, children }) {
  return <label className="block"><span className="block text-[13px] font-medium mb-1.5">{label}</span>{children}</label>;
}

export const short = name => (name.startsWith('Dr ') ? name.split(' ').slice(0, 2).join(' ') : name.split(' ')[0]);
