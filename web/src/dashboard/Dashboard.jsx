import { useEffect, useState } from 'react';
import {
  BarChart3, Bot, Building2, CalendarDays, CalendarCheck, Contact, Inbox, LayoutGrid, Menu, Plug, Sparkle,
  Search, Settings, Sparkles, UserRound, Users, Bell,
} from 'lucide-react';
import { business, branches } from './sampleData.js';
import { Avatar } from './ui.jsx';
import * as Pages from './pages.jsx';
import * as More from './pagesMore.jsx';
import './dashboard.css';

export const sections = [
  ['overview', 'Overview', LayoutGrid, Pages.Overview],
  ['calendar', 'Calendar', CalendarDays, Pages.Calendar],
  ['appointments', 'Appointments', CalendarCheck, Pages.Appointments],
  ['agent', 'AI Agent', Bot, More.Agent],
  ['inquiries', 'Inquiries', Inbox, More.Inquiries],
  ['leads', 'Leads', Sparkles, More.Leads],
  ['customers', 'Customers', Contact, More.Customers],
  ['services', 'Treatments', Sparkle, Pages.Services],
  ['staff', 'Staff', Users, Pages.Staff],
  ['branches', 'Branches', Building2, Pages.Branches],
  ['analytics', 'Analytics', BarChart3, More.Analytics],
  ['integrations', 'Integrations', Plug, More.Integrations],
  ['settings', 'Settings', Settings, More.SettingsPage],
];
const groups = [['Workspace', 0, 3], ['Customers', 3, 7], ['Clinic', 7, 10], ['Business', 10, 13]];

const current = () => window.location.pathname.split('/')[2] || 'overview';

export function go(section) {
  window.history.pushState({}, '', `/app/${section}`);
  window.dispatchEvent(new PopStateEvent('popstate'));
}

export default function Dashboard() {
  const [section, setSection] = useState(current);
  const [open, setOpen] = useState(false);
  const [branch, setBranch] = useState('all');
  useEffect(() => {
    const update = () => { setSection(current()); setOpen(false); window.scrollTo(0, 0); };
    window.addEventListener('popstate', update);
    return () => window.removeEventListener('popstate', update);
  }, []);
  const [, label, , Page] = sections.find(item => item[0] === section) ?? sections[0];
  useEffect(() => { document.title = `${label} · ${business.name} · Lunex`; }, [label]);

  return (
    <div className="lx flex">
      {open && <div className="lx-scrim lg:hidden" onClick={() => setOpen(false)} />}
      <aside className={`lx-sidebar fixed inset-y-0 left-0 z-40 flex flex-col transition-transform lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`}>
        <div className="flex items-center gap-2.5 px-5 h-16">
          <span className="grid place-items-center w-8 h-8 rounded-[10px] bg-[var(--lx-ink)] text-white text-[15px] font-semibold">L</span>
          <span className="text-[17px] font-semibold tracking-[-0.01em]">Lunex</span>
          <span className="ml-auto lx-faint text-[12px]">for clinics</span>
        </div>
        <nav className="lx-nav flex-1 overflow-y-auto px-3 pb-4">
          {groups.map(([name, from, to]) => (
            <div key={name} className="mt-4 first:mt-1">
              <div className="lx-label px-3 mb-1.5">{name}</div>
              {sections.slice(from, to).map(([id, text, Icon]) => (
                <a key={id} href={`/app/${id}`} aria-current={id === section ? 'page' : undefined}
                  onClick={event => { event.preventDefault(); go(id); }}>
                  <Icon />{text}
                </a>
              ))}
            </div>
          ))}
        </nav>
        <div className="border-t border-[var(--lx-line)] p-3">
          <a href="/app/settings" onClick={event => { event.preventDefault(); go('settings'); }}
            className="flex items-center gap-3 rounded-[10px] p-2 hover:bg-[#f3f3f0]">
            <Avatar name={business.owner} />
            <span className="min-w-0">
              <span className="block text-[14px] font-semibold truncate">{business.owner}</span>
              <span className="block lx-faint text-[12px] truncate">Owner · {business.name}</span>
            </span>
          </a>
        </div>
      </aside>

      <div className="flex-1 min-w-0 lg:pl-[248px]">
        <header className="sticky top-0 z-30 flex items-center gap-3 h-16 px-4 sm:px-8 bg-[color-mix(in_srgb,var(--lx-bg)_88%,transparent)] backdrop-blur border-b border-[var(--lx-line)]">
          <button type="button" className="lx-btn lx-btn-ghost px-2 lg:hidden" onClick={() => setOpen(true)} aria-label="Open menu"><Menu /></button>
          <label className="relative hidden sm:block w-full max-w-[340px]">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 lx-faint" />
            <input className="lx-input pl-9 bg-white" placeholder="Search clients, bookings…" aria-label="Search" />
          </label>
          <div className="ml-auto flex items-center gap-2">
            <span className="lx-sample hidden md:inline-flex">Sample data</span>
            <select className="lx-input w-auto" value={branch} onChange={event => setBranch(event.target.value)} aria-label="Branch">
              <option value="all">All branches</option>
              {branches.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}
            </select>
            <button type="button" className="lx-btn lx-btn-ghost px-2 relative" aria-label="Notifications">
              <Bell /><span className="absolute top-1.5 right-2 w-2 h-2 rounded-full bg-[#c0487a]" />
            </button>
            <button type="button" className="lx-btn lx-btn-ghost px-1 sm:hidden" aria-label="Account"><UserRound /></button>
          </div>
        </header>
        <main className="px-4 sm:px-8 py-7 max-w-[1400px]">
          <Page branch={branch} />
        </main>
      </div>
    </div>
  );
}
