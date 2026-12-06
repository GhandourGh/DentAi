import { ClipboardList, LibraryBig, PanelLeft, Plus, RefreshCw } from 'lucide-react';
import { listStamp, money, tr } from '../lib/i18n.js';
import { useDentAi } from '../lib/useDentAi.jsx';
import { MODELS } from '../api/models.js';
import { Mark, Wordmark } from './Brand.jsx';
import { Button, IconButton } from './ui.jsx';

const ROW = 'touch flex min-h-9 w-full items-center gap-2.5 rounded-lg px-2 text-left text-slate transition disabled:opacity-50';

export function Rail({ onExpand, onNew, onSummary, onKnowledge, view }) {
  const { t, state } = useDentAi();
  return (
    <nav aria-label={t.navigation} className="flex w-16 shrink-0 flex-col items-center gap-1.5 border-r border-line bg-linen py-3.5">
      <Mark className="mb-2" />
      <IconButton icon={PanelLeft} label={t.expand} onClick={onExpand} />
      <IconButton icon={Plus} label={t.newChat} onClick={onNew} />
      <IconButton icon={ClipboardList} label={t.staffSummary} disabled={!!state.busy} onClick={onSummary} />
      <IconButton icon={LibraryBig} label={t.knowledgeBase} onClick={onKnowledge} aria-current={view === 'knowledge' ? 'page' : undefined}
        className={view === 'knowledge' ? 'bg-teal-tint text-teal' : ''} />
    </nav>
  );
}

export function Sidebar({ narrow, onClose, onNavigate, onNew, onSummary, view, onChat, onKnowledge }) {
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
          <h2 className="px-2 pb-1.5 text-xs font-medium text-quiet">{t.staff}</h2>
          <button type="button" disabled={!!state.busy} onClick={onSummary} className={`${ROW} hover:bg-sand`}>
            <ClipboardList size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />
            <span className="truncate">{t.staffSummary}</span>
          </button>
          <button type="button" aria-current={view === 'knowledge' ? 'page' : undefined} onClick={onKnowledge}
            className={`${ROW} ${view === 'knowledge' ? 'bg-white font-medium !text-navy ring-1 ring-line' : 'hover:bg-sand'}`}>
            <LibraryBig size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />
            <span className="truncate">{t.knowledgeBase}</span>
          </button>
        </section>
      </div>

      <Status />
    </div>
  );
}

const DOT = { connected: 'bg-teal', connecting: 'border-2 border-amber bg-white', offline: 'bg-amber' };

function Status() {
  const { store, state, conv, lang, t } = useDentAi();
  const connection = state.connection[state.mode];
  const model = MODELS[state.mode];
  return (
    <div className="flex shrink-0 flex-col gap-2.5 border-t border-line p-3">
      <div className="flex items-center gap-2.5 pl-1.5">
        <span className={`size-2 shrink-0 rounded-full ${DOT[connection]}`} />
        <span role="status" className="flex min-w-0 flex-1 flex-col">
          <span className="truncate text-[13px] leading-[17px] font-medium">{state.devTools ? model.name : t.assistant}</span>
          <span className="truncate text-xs text-quiet">{state.devTools ? `${model.provider} · ` : ''}{t[connection]}</span>
        </span>
        <IconButton icon={RefreshCw} label={t.checkConnection} disabled={connection === 'connecting'} onClick={store.reconnect} />
      </div>
      {state.devTools && (
        <dl className="px-1.5">
          <dt className="text-xs text-quiet">{t.sessionCost}</dt>
          <dd className="num text-[13px] font-medium">{money(store.sessionTotals(conv).cost, lang)}</dd>
        </dl>
      )}
    </div>
  );
}
