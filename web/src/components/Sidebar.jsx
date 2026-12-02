import { CalendarCheck, CalendarX, ClipboardList, Cloud, Cpu, FileText, MessageCircle, PanelLeft, Plug, Plus, RefreshCw, RotateCcw, Route, ShieldAlert, Siren, WifiOff } from 'lucide-react';
import { listStamp, money, tr } from '../lib/i18n.js';
import { useDentAi } from '../lib/useDentAi.jsx';
import { MODELS, SCENARIOS } from '../mock/planner.js';
import { Mark, Wordmark } from './Brand.jsx';
import { Button, IconButton, Segmented } from './ui.jsx';

const ICONS = { chat: MessageCircle, info: FileText, booking: CalendarCheck, triage: Siren, cancel: CalendarX, guard: ShieldAlert };
const ROW = 'touch flex min-h-9 w-full items-center gap-2.5 rounded-lg px-2 text-left text-slate transition disabled:opacity-50';

export function Rail({ onExpand, onNew, onSummary, onPlan }) {
  const { t, state } = useDentAi();
  return (
    <nav aria-label={t.navigation} className="flex w-16 shrink-0 flex-col items-center gap-1.5 border-r border-line bg-linen py-3.5">
      <Mark className="mb-2" />
      <IconButton icon={PanelLeft} label={t.expand} onClick={onExpand} />
      <IconButton icon={Plus} label={t.newChat} onClick={onNew} />
      <IconButton icon={ClipboardList} label={t.staffSummary} disabled={!!state.busy} onClick={onSummary} />
      <IconButton icon={Route} label="Clinic plan" onClick={onPlan} />
    </nav>
  );
}

export function Sidebar({ narrow, onClose, onNavigate, onNew, onSummary, onReset, view, onPlan, onChat }) {
  const { store, state, conv, lang, t } = useDentAi();
  const open = (action) => { action(); onNavigate(); };
  return (
    <div className="flex h-full flex-col bg-linen">
      <div className="flex h-16 shrink-0 items-center justify-between pr-2.5 pl-4">
        <Wordmark />
        <IconButton icon={PanelLeft} label={narrow ? t.closeMenu : t.collapse} autoFocus={narrow} onClick={onClose} />
      </div>

      <div className="flex min-h-0 flex-1 flex-col gap-4 overflow-y-auto px-3 pb-3">
        <Button icon={Plus} onClick={onNew} className="!min-h-10 w-full shrink-0">{t.newChat}</Button>
        <section>
          <h2 className="px-2 pb-1.5 text-xs font-medium text-quiet">{t.conversations}</h2>
          {state.conversations.map((c) => (
            <button key={c.id} type="button" aria-current={view === 'chat' && c.id === conv.id ? 'page' : undefined} onClick={() => open(() => { onChat(); store.openConversation(c.id); })}
              className={`${ROW} ${view === 'chat' && c.id === conv.id ? 'bg-white font-medium !text-navy ring-1 ring-line' : 'hover:bg-sand'}`}>
              <span className="min-w-0 flex-1 truncate">{c.title ? tr(c.title, lang) : t.emptyChat}</span>
              <span className="num text-[11px] text-quiet">{listStamp(c.startedAt, lang)}</span>
            </button>
          ))}
        </section>
        <section>
          <h2 className="px-2 pb-1.5 text-xs font-medium text-quiet">{t.scenarios}</h2>
          {SCENARIOS.map((s) => {
            const Icon = ICONS[s.icon];
            return (
              <button key={s.id} type="button" title={tr(s.path, lang)} onClick={() => open(() => { onChat(); store.runScenario(s.id); })} className={`${ROW} hover:bg-sand`}>
                <Icon size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />
                <span className="truncate">{tr(s.label, lang)}</span>
              </button>
            );
          })}
          <button type="button" disabled={!!state.busy} onClick={onSummary} className={`${ROW} hover:bg-sand`}>
            <ClipboardList size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />
            <span className="truncate">{t.staffSummary}</span>
          </button>
        </section>
        <section>
          <h2 className="px-2 pb-1.5 text-xs font-medium text-quiet">Staff</h2>
          <button type="button" aria-current={view === 'plan' ? 'page' : undefined} onClick={onPlan}
            className={`${ROW} ${view === 'plan' ? 'bg-white font-medium !text-navy ring-1 ring-line' : 'hover:bg-sand'}`}>
            <Route size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />
            <span className="truncate">Clinic plan</span>
          </button>
        </section>
      </div>

      <Inference onReset={onReset} />
    </div>
  );
}

const DOT = { connected: 'bg-teal', connecting: 'border-2 border-amber bg-white', offline: 'bg-amber' };

function Inference({ onReset }) {
  const { store, state, conv, lang, t } = useDentAi();
  const connection = state.connection[state.mode];
  const model = MODELS[state.mode];
  const online = connection === 'connected';
  return (
    <div className="flex shrink-0 flex-col gap-2.5 border-t border-line p-3">
      <Segmented label={t.inference} value={state.mode} onChange={store.setMode} options={[
        { id: 'local', icon: Cpu, name: t.local, sub: t.localSub },
        { id: 'cloud', icon: Cloud, name: t.cloud, sub: t.cloudSub },
      ]} />
      <div className="flex items-center gap-2.5 pl-1.5">
        <span className={`size-2 shrink-0 rounded-full ${DOT[connection]}`} />
        <span role="status" className="flex min-w-0 flex-1 flex-col">
          <span className="truncate text-[13px] leading-[17px] font-medium">{model.name}</span>
          <span className="truncate text-xs text-quiet">{model.provider} · {t[connection]}</span>
        </span>
        <IconButton icon={store.live ? RefreshCw : online ? Plug : WifiOff} label={online ? t.simulateLoss : t.reconnect} disabled={connection === 'connecting'} onClick={online ? store.disconnect : store.reconnect} />
      </div>
      <dl className="grid grid-cols-2 gap-x-3 px-1.5">
        <div><dt className="text-xs text-quiet">{t.sessionCost}</dt><dd className="num text-[13px] font-medium">{money(store.sessionTotals(conv).cost, lang)}</dd></div>
        <div><dt className="text-xs text-quiet">{t.totalCost}</dt><dd className="num text-[13px] font-medium">{money(store.totalCost(), lang)}</dd></div>
      </dl>
      <div className="flex items-center justify-between gap-2 pl-1.5">
        <span className="text-[11.5px] leading-[15px] text-quiet">{t.costNote}</span>
        <IconButton icon={RotateCcw} label={t.resetDemo} onClick={onReset} />
      </div>
    </div>
  );
}
