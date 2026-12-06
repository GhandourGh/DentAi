import { lazy, Suspense, useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Conversation, Header } from './components/Conversation.jsx';
import { DialDialog, PrivacyDialog, SummaryDialog } from './components/Dialogs.jsx';
import { Inspector } from './components/inspector/Inspector.jsx';
import { Rail, Sidebar } from './components/Sidebar.jsx';
import { DentAiProvider, useDentAi } from './lib/useDentAi.jsx';
import { useWidth } from './lib/useWidth.js';

const KnowledgeBase = lazy(() => import('./components/knowledge/KnowledgeBase.jsx'));

export default function App() {
  return <DentAiProvider><Shell /></DentAiProvider>;
}

/* Below 1200 px the inspector (developer tools only) opens as a drawer. Below 900 px, so does the navigation. */
function Shell() {
  const { store, state, conv, lang, t } = useDentAi();
  const width = useWidth();
  const narrow = width < 900;
  const overlay = width < 1200;
  const [docked, setDocked] = useState({ side: true, inspector: true });
  const [drawer, setDrawer] = useState(null);
  const [tab, setTab] = useState(0);
  const [agent, setAgent] = useState(null);
  const [dialog, setDialog] = useState(null);
  const [view, setView] = useState(() => window.location.hash === '#knowledge' ? 'knowledge' : 'chat');
  const [knowledgeOpened, setKnowledgeOpened] = useState(view === 'knowledge');

  useEffect(() => { document.documentElement.lang = lang; }, [lang]);
  useEffect(() => { setAgent(null); }, [conv.id]);
  useEffect(() => {
    const url = new URL(window.location.href);
    if (view === 'knowledge') url.hash = 'knowledge';
    else if (url.hash === '#knowledge') url.hash = '';
    if (url.href !== window.location.href) window.history.replaceState(null, '', url.href);
  }, [view]);

  const devTools = state.devTools;
  const inspecting = devTools && (overlay ? drawer === 'inspector' : docked.inspector);
  const toggle = (panel, floating) => {
    if (floating) setDrawer(drawer === panel ? null : panel);
    else setDocked({ ...docked, [panel]: !docked[panel] });
  };
  const closeDialog = () => setDialog(null);
  const startNew = () => { setView('chat'); store.startNew(); setDrawer(null); document.getElementById('composer')?.focus(); };
  const summarise = () => { setView('chat'); setDrawer(null); setTab(0); setAgent(null); store.requestSummary(); };
  const openKnowledge = () => { setKnowledgeOpened(true); setView('knowledge'); setDrawer(null); };

  const sidebar = (
    <Sidebar narrow={narrow} onClose={() => toggle('side', narrow)} onNew={startNew} onSummary={summarise}
      view={view} onChat={() => setView('chat')} onKnowledge={openKnowledge} onNavigate={() => setDrawer(null)} />
  );
  const inspector = (
    <Inspector tab={tab} onTab={setTab} agent={agent} onAgent={setAgent} overlay={overlay} onClose={() => toggle('inspector', overlay)} />
  );

  return (
    <div className="relative flex h-dvh min-h-[480px] overflow-hidden" data-view={view}>
      {!narrow && (docked.side
        ? <aside aria-label={t.navigation} className="w-[264px] shrink-0 border-r border-line">{sidebar}</aside>
        : <Rail onExpand={() => toggle('side', false)} onNew={startNew} onSummary={summarise} onKnowledge={openKnowledge} view={view} />)}

      {knowledgeOpened && (
        <main className={view === 'knowledge' ? 'flex min-w-0 flex-1 flex-col' : 'hidden'}>
          <Suspense fallback={<p role="status" className="p-5 text-slate">Opening the Knowledge Base…</p>}>
            <KnowledgeBase narrow={narrow} live={store.live} onMenu={() => toggle('side', true)} onChat={() => setView('chat')} />
          </Suspense>
        </main>
      )}
      {view === 'chat' && (
        <main className="flex min-w-0 flex-1 flex-col">
          <Header narrow={narrow} inspecting={inspecting} onMenu={() => toggle('side', true)} onPrivacy={() => setDialog({ kind: 'privacy' })} onToggleInspector={devTools ? () => toggle('inspector', overlay) : null} />
          <Conversation inspecting={inspecting} onDial={(call) => setDialog({ kind: 'dial', ...call })} onPrivacy={() => setDialog({ kind: 'privacy' })}
            onInspect={(runId) => { store.selectRun(runId); setTab(0); setAgent(null); }} />
        </main>
      )}

      <AnimatePresence initial={false}>
        {devTools && view === 'chat' && !overlay && docked.inspector && (
          <motion.aside key="docked" aria-label={t.inspector} initial={{ width: 0 }} animate={{ width: 400 }} exit={{ width: 0 }} transition={{ duration: 0.22, ease: [0.2, 0.8, 0.2, 1] }} className="shrink-0 overflow-hidden">
            <div className="h-full w-[400px] border-l border-line">{inspector}</div>
          </motion.aside>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {narrow && drawer === 'side' && <Drawer key="side" side="left" label={t.navigation} closeLabel={t.close} onClose={() => setDrawer(null)}>{sidebar}</Drawer>}
        {devTools && view === 'chat' && overlay && drawer === 'inspector' && <Drawer key="inspector" side="right" label={t.inspector} closeLabel={t.close} onClose={() => setDrawer(null)}>{inspector}</Drawer>}
      </AnimatePresence>

      {state.summary && <SummaryDialog />}
      {dialog?.kind === 'dial' && <DialDialog number={dialog.number} sms={dialog.sms} onClose={closeDialog} />}
      {dialog?.kind === 'privacy' && <PrivacyDialog onClose={closeDialog} onDelete={() => { store.deleteConversation(conv.id); closeDialog(); }} />}
    </div>
  );
}

function Drawer({ side, label, closeLabel, onClose, children }) {
  const from = side === 'left' ? -24 : 24;
  return (
    <div className="absolute inset-0 z-30" onKeyDown={(e) => { if (e.key === 'Escape') onClose(); }}>
      <motion.button type="button" aria-label={closeLabel} onClick={onClose} initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="absolute inset-0 w-full bg-navy/30" />
      <motion.aside aria-label={label} initial={{ x: from, opacity: 0 }} animate={{ x: 0, opacity: 1 }} exit={{ x: from, opacity: 0 }} transition={{ duration: 0.22, ease: [0.2, 0.8, 0.2, 1] }}
        className={`absolute inset-y-0 shadow-drawer ${side === 'left' ? 'left-0 w-[min(300px,88%)]' : 'right-0 w-[min(400px,100%)]'}`}>
        {children}
      </motion.aside>
    </div>
  );
}
