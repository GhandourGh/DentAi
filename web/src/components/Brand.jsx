export function Mark({ size = 30, className = '' }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true" className={`shrink-0 ${className}`}>
      <path className="fill-navy" d="M16 7.2C13.6 5.6 11.2 4.6 8.8 5.2 5.2 6.1 3.6 9.6 4.2 13.4c.5 3 2.1 5 2.7 8.2C7.4 24.4 7.7 28 10 28c2.6 0 2.2-7.8 6-7.8s3.4 7.8 6 7.8c2.3 0 2.6-3.6 3.1-6.4.6-3.2 2.2-5.2 2.7-8.2.6-3.8-1-7.3-4.6-8.2-2.4-.6-4.8.4-7.2 2z" />
      <circle className="fill-signal" cx="16" cy="26" r="2.5" />
    </svg>
  );
}

export function Wordmark() {
  return (
    <div role="img" aria-label="DentAi" className="flex items-center gap-2">
      <Mark />
      <span aria-hidden="true" className="text-xl font-semibold tracking-[-0.03em]">Dent<span className="text-teal">Ai</span></span>
    </div>
  );
}
