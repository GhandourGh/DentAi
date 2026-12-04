import { useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { ClinicPlan } from './components/ClinicPlan.jsx';
import { Conversation, Header } from './components/Conversation.jsx';
import { DialDialog, PrivacyDialog, ResetDialog, SummaryDialog } from './components/Dialogs.jsx';
import { Inspector } from './components/inspector/Inspector.jsx';
import { PlanInspector } from './components/plan/PlanInspector.jsx';
import { Rail, Sidebar } from './components/Sidebar.jsx';
import { DentAiProvider, useDentAi } from './lib/useDentAi.jsx';
import { useWidth } from './lib/useWidth.js';

export default function App() {
  return <DentAiProvider><Shell /></DentAiProvider>;
}

/* Below 1200 px the inspector opens as a drawer. Below 900 px, so does the navigation. */
function Shell() {
  const { store, state, conv, lang, t } = useDentAi();
  const width = useWidth();
  const narrow = width < 900;
  const overlay = width < 1200;
  const [docked, setDocked] = useState({ side: true, inspector: true, plan: true });
  const [drawer, setDrawer] = useState(null);
  const [tab, setTab] = useState(0);
  const [planTab, setPlanTab] = useState(0);   // Clinic plan's own Behind the scenes tab, kept while it is closed
  const [agent, setAgent] = useState(null);
  const [dialog, setDialog] = useState(null);
  const [view, setView] = useState('chat');   // 'chat' | 'plan' (Clinic plan, staff view)

  useEffect(() => { document.documentElement.lang = lang; }, [lang]);
  useEffect(() => { setAgent(null); }, [conv.id]);

  const inspecting = overlay ? drawer === 'inspector' : docked.inspector;
  const planInspecting = overlay ? drawer === 'plan' : docked.plan;
  const toggle = (panel, floating) => {
    if (floating) setDrawer(drawer === panel ? null : panel);
    else setDocked({ ...docked, [panel]: !docked[panel] });
  };
  const closeDialog = () => setDialog(null);
  const startNew = () => { setView('chat'); store.startNew(); setDrawer(null); document.getElementById('composer')?.focus(); };
  const summarise = () => { setView('chat'); setDrawer(null); setTab(0); setAgent(null); store.requestSummary(); };

  const sidebar = (
    <Sidebar narrow={narrow} onClose={() => toggle('side', narrow)} onNew={startNew} onSummary={summarise}
      view={view} onPlan={() => { setView('plan'); setDrawer(null); }} onChat={() => setView('chat')}
      onNavigate={() => setDrawer(null)} onReset={() => { setDrawer(null); setDialog({ kind: 'reset' }); }} />
  );
  const inspector = (
    <Inspector tab={tab} onTab={setTab} agent={agent} onAgent={setAgent} overlay={overlay} onClose={() => toggle('inspector', overlay)} />
  );
  const planInspector = <PlanInspector tab={planTab} onTab={setPlanTab} overlay={overlay} onClose={() => toggle('plan', overlay)} />;

  return (
    <div className="relative flex h-dvh min-h-[480px] overflow-hidden">
      {!narrow && (docked.side
        ? <aside aria-label={t.navigation} className="w-[264px] shrink-0 border-r border-line">{sidebar}</aside>
        : <Rail onExpand={() => toggle('side', false)} onNew={startNew} onSummary={summarise} onPlan={() => setView('plan')} />)}

      {view === 'plan' ? (
        <main className="flex min-w-0 flex-1 flex-col">
          <ClinicPlan narrow={narrow} onMenu={() => toggle('side', true)} onChat={() => setView('chat')}
            inspecting={planInspecting} onToggleInspector={() => toggle('plan', overlay)} />
        </main>
      ) : (
      <main className="flex min-w-0 flex-1 flex-col">
        <Header narrow={narrow} inspecting={inspecting} onMenu={() => toggle('side', true)} onPrivacy={() => setDialog({ kind: 'privacy' })} onToggleInspector={() => toggle('inspector', overlay)} />
        <Conversation inspecting={inspecting} onDial={(call) => setDialog({ kind: 'dial', ...call })} onPrivacy={() => setDialog({ kind: 'privacy' })}
          onInspect={(runId) => { store.selectRun(runId); setTab(0); setAgent(null); }} />
      </main>
      )}

      <AnimatePresence initial={false}>
        {view === 'chat' && !overlay && docked.inspector && (
          <motion.aside key="docked" aria-label={t.inspector} initial={{ width: 0 }} animate={{ width: 400 }} exit={{ width: 0 }} transition={{ duration: 0.22, ease: [0.2, 0.8, 0.2, 1] }} className="shrink-0 overflow-hidden">
            <div className="h-full w-[400px] border-l border-line">{inspector}</div>
          </motion.aside>
        )}
        {view === 'plan' && !overlay && docked.plan && (
          <motion.aside key="plan-docked" aria-label="Behind the scenes, clinic plan" initial={{ width: 0 }} animate={{ width: 420 }} exit={{ width: 0 }} transition={{ duration: 0.22, ease: [0.2, 0.8, 0.2, 1] }} className="shrink-0 overflow-hidden">
            <div className="h-full w-[420px] border-l border-line">{planInspector}</div>
          </motion.aside>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {narrow && drawer === 'side' && <Drawer key="side" side="left" label={t.navigation} closeLabel={t.close} onClose={() => setDrawer(null)}>{sidebar}</Drawer>}
        {view === 'chat' && overlay && drawer === 'inspector' && <Drawer key="inspector" side="right" label={t.inspector} closeLabel={t.close} onClose={() => setDrawer(null)}>{inspector}</Drawer>}
        {view === 'plan' && overlay && drawer === 'plan' && <Drawer key="plan" side="right" label="Behind the scenes, clinic plan" closeLabel={t.close} onClose={() => setDrawer(null)}>{planInspector}</Drawer>}
      </AnimatePresence>

      {state.summary && <SummaryDialog />}
      {dialog?.kind === 'dial' && <DialDialog number={dialog.number} sms={dialog.sms} onClose={closeDialog} />}
      {dialog?.kind === 'privacy' && <PrivacyDialog onClose={closeDialog} onDelete={() => { store.deleteConversation(conv.id); closeDialog(); }} />}
      {dialog?.kind === 'reset' && <ResetDialog onClose={closeDialog} onReset={() => { store.reset(); setTab(0); closeDialog(); }} />}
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
