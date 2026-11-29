import { Suspense, lazy, useId, useRef } from 'react';
import { ChevronLeft, ChevronRight, X } from 'lucide-react';
import { fill, tr } from '../../lib/i18n.js';
import { useDentAi } from '../../lib/useDentAi.jsx';
import { MODELS } from '../../mock/planner.js';
import { IconButton } from '../ui.jsx';
import { RagTab } from './RagTab.jsx';
import { TraceTab } from './TraceTab.jsx';

/* Recharts loads only when the Performance tab is opened. */
const PerformanceTab = lazy(() => import('./PerformanceTab.jsx'));

export function Inspector({ tab, onTab, agent, onAgent, overlay, onClose }) {
  const { state, conv, t } = useDentAi();
  const id = useId();
  const tabList = useRef(null);
  const run = conv.runs.find((r) => r.id === conv.selectedRunId) ?? null;
  const onKeyDown = (e) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!step) return;
    const next = (tab + step + 3) % 3;
    onTab(next);
    tabList.current.children[next].focus();
  };
  return (
    <div className="flex h-full flex-col bg-linen text-[13px] leading-[18px]">
      <div className="flex min-h-16 shrink-0 items-center justify-between border-b border-line pr-2.5 pl-4">
        <div>
          <h2 className="text-base font-semibold tracking-[-0.01em]">{t.inspector}</h2>
          <p className="text-xs text-quiet">{t.demoData} · {state.mode === 'local' ? t.localProcessing : t.cloudProcessing}</p>
        </div>
        <IconButton icon={X} label={t.closeInspector} autoFocus={overlay} onClick={onClose} />
      </div>
      {run && <RunPicker run={run} />}
      <div ref={tabList} role="tablist" aria-label={t.inspector} onKeyDown={onKeyDown} className="flex shrink-0 gap-[18px] border-b border-line px-4">
        {t.tabs.map((name, i) => (
          <button key={i} type="button" role="tab" id={`${id}tab${i}`} aria-selected={i === tab} aria-controls={`${id}panel`} tabIndex={i === tab ? 0 : -1} onClick={() => onTab(i)}
            className={`min-h-11 border-b-2 transition ${i === tab ? 'border-teal font-semibold' : 'border-transparent font-medium text-quiet hover:text-navy'}`}>{name}</button>
        ))}
      </div>
      <div key={tab} role="tabpanel" id={`${id}panel`} aria-labelledby={`${id}tab${tab}`} tabIndex={0} className="min-h-0 flex-1 overflow-y-auto -outline-offset-2">
        {tab === 0 && <TraceTab run={run} selected={agent} onSelect={onAgent} />}
        {tab === 1 && <RagTab run={run} />}
        {tab === 2 && <Suspense fallback={<div className="m-4 h-40 animate-breathe rounded-lg bg-sand" />}><PerformanceTab run={run} /></Suspense>}
      </div>
    </div>
  );
}

function RunPicker({ run }) {
  const { store, conv, lang, t } = useDentAi();
  const at = conv.runs.indexOf(run);
  const status = { running: t.running, done: t.done, stopped: t.stoppedS, error: t.error }[run.status];
  return (
    <div role="group" aria-label={t.runPicker} className="flex shrink-0 items-center gap-1 py-1.5 pr-2 pl-4">
      <div className="min-w-0 flex-1">
        <p className="truncate font-semibold">{tr(run.plan.title, lang)}</p>
        <p className="num text-[11.5px] leading-4 text-quiet">{fill(t.runOf, { n: at + 1, m: conv.runs.length })} · {status} · {MODELS[run.mode].name}</p>
      </div>
      <IconButton icon={ChevronLeft} label={t.prevRun} disabled={at === 0} onClick={() => store.selectRun(conv.runs[at - 1].id)} />
      <IconButton icon={ChevronRight} label={t.nextRun} disabled={at === conv.runs.length - 1} onClick={() => store.selectRun(conv.runs[at + 1].id)} />
    </div>
  );
}
