import { Button } from '../ui.jsx';

export const PICKER = 'touch w-full min-w-0 min-h-10 rounded-lg border border-edge bg-white px-2.5 py-1.5 text-sm text-navy hover:border-navy';

export function ErrorMessage({ message, onRetry }) {
  return (
    <div role="alert" className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-amber bg-amber-tint px-3 py-2 text-amber">
      <p className="min-w-0 wrap-anywhere">{message}</p>
      {onRetry && <Button onClick={onRetry} className="!min-h-9 !px-3">Retry</Button>}
    </div>
  );
}
