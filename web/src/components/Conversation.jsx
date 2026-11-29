import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { ArrowRight, ArrowUp, ChevronDown, Menu, PanelRight, Phone, ShieldCheck, Square, WifiOff } from 'lucide-react';
import { tr } from '../lib/i18n.js';
import { bothLanguages, useDentAi } from '../lib/useDentAi.jsx';
import { CLINIC, isOpen } from '../mock/clinic.js';
import { AssistantMessage, CHIP, PatientMessage } from './Message.jsx';
import { Button, IconButton, Segmented } from './ui.jsx';

const COLUMN = 'mx-auto w-full max-w-[728px] px-4 sm:px-6';

export function Header({ narrow, onMenu, onPrivacy, inspecting, onToggleInspector }) {
  const { store, lang, t } = useDentAi();
  const other = lang === 'en' ? 'fr' : 'en';
  return (
    <header className="flex min-h-16 shrink-0 items-center gap-1.5 border-b border-line px-2 sm:pr-4 sm:pl-6">
      {narrow && <IconButton icon={Menu} label={t.openMenu} onClick={onMenu} />}
      <div className="min-w-0 flex-1">
        <h1 className="truncate text-base font-semibold tracking-[-0.01em]">{CLINIC.name}</h1>
        <p className="flex items-center gap-1.5 text-[13px] leading-[18px] text-slate">
          <span className="size-2 shrink-0 rounded-full bg-teal" />
          <span className="truncate">{t.online}<span className="hidden sm:inline"> · {isOpen() ? t.clinicOpen : t.clinicClosed}</span></span>
        </p>
      </div>
      <Segmented label={t.language} value={lang} onChange={store.setLang} className="hidden w-24 sm:grid" options={[
        { id: 'en', name: 'EN', title: 'English' }, { id: 'fr', name: 'FR', title: 'Français' },
      ]} />
      <button type="button" onClick={() => store.setLang(other)} aria-label={other === 'fr' ? 'Français' : 'English'} className="touch size-10 rounded-lg font-semibold text-slate hover:bg-sand sm:hidden">{other.toUpperCase()}</button>
      <IconButton icon={ShieldCheck} label={t.privacy} onClick={onPrivacy} className="max-sm:hidden" />
      <IconButton icon={PanelRight} label={inspecting ? t.closeInspector : t.openInspector} aria-expanded={inspecting} onClick={onToggleInspector} />
    </header>
  );
}

export function Conversation({ inspecting, onInspect, onDial, onPrivacy }) {
  const { store, state, conv, lang, t } = useDentAi();
  const scroller = useRef(null);
  const follow = useRef(true);
  const [away, setAway] = useState(false);
  const count = conv.messages.length;
  const last = conv.messages.at(-1);
  const liveBlock = conv.messages.findLast((m) => m.block && m.status === 'done');

  const jump = () => { follow.current = true; setAway(false); };
  useEffect(jump, [conv.id, count]);

  /* Follows new text unless the reader has scrolled up. */
  useLayoutEffect(() => {
    if (follow.current && scroller.current) scroller.current.scrollTop = scroller.current.scrollHeight;
  });
  const onScroll = (e) => {
    const el = e.currentTarget;
    follow.current = el.scrollHeight - el.scrollTop - el.clientHeight < 72;
    setAway(!follow.current);
  };

  return (
    <>
      <div ref={scroller} onScroll={onScroll} className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
        {!count && <Welcome />}
        {count > 0 && (
          <div key={conv.id} role="log" aria-live="off" aria-label={t.chatLog} className={`${COLUMN} flex flex-col gap-7 py-8`}>
            {conv.messages.map((m) => (m.role === 'patient'
              ? <PatientMessage key={m.id} message={m} />
              : <AssistantMessage key={m.id} message={m} isLast={m === last} live={m === liveBlock} inspecting={inspecting} onInspect={onInspect} onDial={onDial} />))}
          </div>
        )}
      </div>

      <p className="sr-only" role="status">{last?.role === 'assistant' && last.status === 'done' ? tr(last.text, lang).replace(/\s*\[\d+\]|\*\*/g, '') : ''}</p>

      <div className="relative shrink-0 pb-3">
        {away && count > 0 && (
          <div className="pointer-events-none absolute inset-x-0 -top-13 flex justify-center">
            <button type="button" onClick={jump} className={`${CHIP} pointer-events-auto flex items-center gap-1.5 shadow-lg shadow-navy/10`}><ChevronDown size={16} aria-hidden="true" />{t.latest}</button>
          </div>
        )}
        <div className={`${COLUMN} flex flex-col gap-2`}>
          <ConnectionNotice />
          <Composer key={conv.id} busyHere={state.busy === conv.id} busy={!!state.busy} onSend={(text) => { jump(); store.send(text); }} onStop={store.stop} />
          <p className="text-center text-xs leading-[18px] text-quiet">
            {t.composerNote} <button type="button" onClick={onPrivacy} className="text-teal underline underline-offset-2">{t.privacy}</button>
          </p>
        </div>
      </div>
    </>
  );
}

function Welcome() {
  const { store, t } = useDentAi();
  const hour = new Date().getHours();
  const suggestions = bothLanguages('suggest');
  return (
    <div className={`${COLUMN} flex min-h-full flex-col justify-center py-10`}>
      <h2 className="text-[clamp(30px,4.2vw,42px)] leading-[1.12] font-semibold tracking-[-0.035em] text-balance">
        {hour < 12 ? t.morning : hour < 18 ? t.afternoon : t.evening}<br />{t.welcome}
      </h2>
      <p className="mt-4 mb-9 max-w-[480px] text-[17px] leading-[27px] text-pretty text-slate">{t.welcomeSub}</p>
      <div className="border-b border-line">
        {t.suggest.map((text, i) => (
          <button key={text} type="button" onClick={() => store.send({ en: suggestions.en[i], fr: suggestions.fr[i] })}
            className="group flex min-h-14 w-full items-center justify-between gap-4 border-t border-line text-left text-base transition-colors hover:text-teal">
            {text}<ArrowRight size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0 text-quiet transition group-hover:translate-x-1 group-hover:text-teal" />
          </button>
        ))}
      </div>
      <p className="mt-5 flex gap-2 text-slate"><Phone size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0" />{t.emergencyLine}</p>
    </div>
  );
}

function ConnectionNotice() {
  const { store, state, t } = useDentAi();
  const connection = state.connection[state.mode];
  const other = state.mode === 'local' ? 'cloud' : 'local';
  if (connection === 'connected') return null;
  return (
    <div role="status" className="flex flex-wrap items-center gap-x-3 gap-y-2.5 rounded-xl border border-[#e5cf9f] bg-amber-tint px-3.5 py-3">
      <WifiOff size={17} strokeWidth={1.75} aria-hidden="true" className="shrink-0 text-amber" />
      <div className="flex-[1_1_240px]">
        <p className="font-semibold">{connection === 'connecting' ? t.connectingTitle : t.offlineTitle}</p>
        <p className="text-[13px] text-slate">{t.offlineSub}</p>
      </div>
      {connection === 'offline' && (
        <div className="flex flex-wrap gap-2">
          <Button onClick={store.reconnect}>{t.reconnect}</Button>
          <Button onClick={() => store.setMode(other)}>{other === 'cloud' ? t.switchCloud : t.switchLocal}</Button>
        </div>
      )}
    </div>
  );
}

function Composer({ busyHere, busy, onSend, onStop }) {
  const { t } = useDentAi();
  const [text, setText] = useState('');
  const input = useRef(null);
  useLayoutEffect(() => {
    input.current.style.height = '44px';
    input.current.style.height = `${Math.min(140, input.current.scrollHeight)}px`;
  }, [text]);
  const submit = () => {
    if (!text.trim() || busy) return;
    onSend(text);
    setText('');
  };
  const round = 'flex size-11 shrink-0 items-center justify-center rounded-[11px] bg-navy text-white transition hover:bg-navy-soft active:scale-95 disabled:bg-[#e6e2db] disabled:text-[#646b75]';
  return (
    <div className="flex items-end gap-2 rounded-2xl border border-edge bg-white py-[7px] pr-[7px] pl-4 shadow-sm shadow-navy/5 focus-within:border-teal focus-within:ring-1 focus-within:ring-teal">
      <label htmlFor="composer" className="sr-only">{t.messageLabel}</label>
      <textarea id="composer" ref={input} rows={1} value={text} placeholder={t.placeholder} onChange={(e) => setText(e.target.value)}
        onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); submit(); } }}
        className="h-11 min-w-0 flex-1 resize-none bg-transparent py-2.5 text-base outline-none" />
      {busyHere
        ? <button type="button" onClick={onStop} aria-label={t.stop} title={t.stop} className={round}><Square size={14} fill="currentColor" aria-hidden="true" /></button>
        : <button type="button" onClick={submit} disabled={!text.trim() || busy} aria-label={t.send} title={t.send} className={round}><ArrowUp size={19} aria-hidden="true" /></button>}
    </div>
  );
}
