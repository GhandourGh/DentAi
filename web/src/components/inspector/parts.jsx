export function Section({ title, aside, className = 'gap-3', children }) {
  return (
    <section className={`flex flex-col border-b border-line p-4 last:border-b-0 ${className}`}>
      {title && <div className="flex justify-between gap-3"><h3 className="text-[13px] font-semibold">{title}</h3>{aside}</div>}
      {children}
    </section>
  );
}

export function Empty({ title, body }) {
  return <Section title={title} className="gap-1"><p className="text-pretty text-slate">{body}</p></Section>;
}

export function Facts({ items }) {
  return (
    <dl className="grid grid-cols-2 gap-x-5">
      {items.map(([name, value, mono]) => (
        <div key={name} className="border-t border-line py-2">
          <dt className="text-xs text-quiet">{name}</dt>
          <dd className={`leading-5 font-medium ${mono ? 'num' : ''}`}>{value}</dd>
        </div>
      ))}
    </dl>
  );
}

export function Key({ color, children }) {
  return <span className="inline-flex items-center gap-1.5 text-xs text-slate"><span className={`size-2.5 rounded-[3px] ${color}`} />{children}</span>;
}

export const agentStatusLabels = (t) => ({ done: t.done, running: t.running, queued: t.queued, skipped: t.skipped, idle: t.idle, stopped: t.stoppedS, error: t.error, unreached: t.unreached });
