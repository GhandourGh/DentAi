import { useState } from 'react';
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Bot, CalendarCheck, Check, Hand, MessageSquare, Plus, Send, Sparkles, Target, Trash2, Zap } from 'lucide-react';
import { agent as agentDefaults, appointments, business, conversations, customers, integrations, leads, services, staff } from './sampleData.js';
import { Avatar, Badge, Card, Drawer, Field, Metric, PageHeader, Switch, Tabs, day, money, short, time } from './ui.jsx';

const today = new Date(); today.setHours(0, 0, 0, 0);
const tooltip = { contentStyle: { borderRadius: 10, border: '1px solid #e9e8e4', fontSize: 13 } };
const axis = { tick: { fontSize: 12, fill: '#9b9ba3' }, tickLine: false, axisLine: false };

export function Agent() {
  const [tab, setTab] = useState('Personality');
  const [config, setConfig] = useState(agentDefaults);
  const [actions, setActions] = useState(agentDefaults.actions);
  const [chat, setChat] = useState([['ai', agentDefaults.greeting]]);
  const [draft, setDraft] = useState('');
  const set = key => event => setConfig({ ...config, [key]: event.target.value });
  function send(event) {
    event.preventDefault();
    if (!draft.trim()) return;
    setChat([...chat, ['customer', draft], ['ai', 'Sample reply: in step 5 this test chat runs the real receptionist with the settings on the left, and shows which tool it used.']]);
    setDraft('');
  }
  return (
    <>
      <PageHeader title="AI Agent" description="Your receptionist’s personality, knowledge and what it may do.">
        <Badge tone="available">Live on web chat</Badge>
        <button type="button" className="lx-btn lx-btn-primary"><Check />Save changes</button>
      </PageHeader>
      <div className="grid gap-4 sm:grid-cols-3 mb-4">
        <Metric label="Conversations · 30 days" value="412" delta="+18%" icon={MessageSquare} />
        <Metric label="Resolved without staff" value="81%" delta="+4%" icon={Bot} tone="#8a5cc2" />
        <Metric label="Bookings made by AI" value="164" delta="+22%" icon={CalendarCheck} tone="#5a6fd6" />
      </div>
      <div className="grid gap-4 xl:grid-cols-[1fr_400px]">
        <div className="lx-card">
          <div className="p-4 border-b border-[var(--lx-line)]"><Tabs value={tab} onChange={setTab} options={['Personality', 'Knowledge', 'Actions']} /></div>
          <div className="p-5 grid gap-5">
            {tab === 'Personality' && <>
              <div className="grid sm:grid-cols-2 gap-4">
                <Field label="Name"><input className="lx-input" value={config.name} onChange={set('name')} /></Field>
                <Field label="Tone"><select className="lx-input" value={config.tone} onChange={set('tone')}>{['Warm', 'Professional', 'Concise', 'Playful'].map(t => <option key={t}>{t}</option>)}</select></Field>
              </div>
              <Field label="Languages"><div className="flex gap-2">{['French', 'English', 'Spanish', 'Arabic'].map(l => <span key={l} className={`lx-badge ${config.languages.includes(l) ? 'bg-[var(--lx-accent-soft)] text-[var(--lx-accent)]' : 'bg-[#f4f4f2] text-[#7a7a82]'}`}>{l}</span>)}</div></Field>
              <Field label="Greeting"><textarea className="lx-input" rows={2} value={config.greeting} onChange={set('greeting')} /></Field>
              <Field label="Instructions"><textarea className="lx-input" rows={5} value={config.instructions} onChange={set('instructions')} /></Field>
            </>}
            {tab === 'Knowledge' && <>
              <p className="lx-muted text-[14px]">Treatments, prices, practitioners and opening hours are shared automatically. Add anything else clients ask about.</p>
              {config.knowledge.map(([title, text]) => (
                <div key={title} className="lx-card p-4 flex gap-3">
                  <div className="flex-1"><div className="font-semibold text-[14px]">{title}</div><div className="lx-muted text-[14px] mt-1">{text}</div></div>
                  <button type="button" className="lx-btn lx-btn-ghost px-2" aria-label={`Delete ${title}`}><Trash2 /></button>
                </div>
              ))}
              <button type="button" className="lx-btn self-start"><Plus />Add an answer</button>
            </>}
            {tab === 'Actions' && [['book', 'Book appointments', 'Offers real free times and books after the client confirms.'],
              ['reschedule', 'Reschedule bookings', 'Client is verified by phone or email and booking reference.'],
              ['cancel', 'Cancel bookings', 'Applies your 48-hour cancellation policy.'], ['callback', 'Request a callback', 'Sends the request to Inquiries.'],
              ['leads', 'Capture leads', 'Saves interested clients to Leads.']].map(([key, title, text]) => (
              <div key={key} className="flex items-center gap-4">
                <div className="flex-1"><div className="font-semibold text-[14px]">{title}</div><div className="lx-muted text-[13px]">{text}</div></div>
                <Switch checked={actions[key]} onChange={value => setActions({ ...actions, [key]: value })} label={title} />
              </div>
            ))}
          </div>
        </div>
        <div className="lx-card flex flex-col h-[560px]">
          <div className="flex items-center gap-2 px-5 h-14 border-b border-[var(--lx-line)]"><Sparkles size={16} className="text-[var(--lx-accent)]" /><span className="font-semibold text-[15px]">Test your agent</span>
            <button type="button" className="ml-auto lx-btn lx-btn-ghost text-[13px]" onClick={() => setChat([['ai', config.greeting]])}>Reset</button></div>
          <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-[#fafaf8]">
            {chat.map(([who, text], index) => (
              <div key={index} className={`max-w-[85%] rounded-[14px] px-3.5 py-2.5 text-[14px] ${who === 'customer' ? 'ml-auto bg-[var(--lx-ink)] text-white' : 'bg-white border border-[var(--lx-line)]'}`}>{text}</div>
            ))}
          </div>
          <form className="flex gap-2 p-3 border-t border-[var(--lx-line)]" onSubmit={send}>
            <input className="lx-input" placeholder="Ask like a client would…" value={draft} onChange={event => setDraft(event.target.value)} aria-label="Test message" />
            <button className="lx-btn lx-btn-primary px-3" aria-label="Send"><Send /></button>
          </form>
        </div>
      </div>
    </>
  );
}

export function Inquiries() {
  const [active, setActive] = useState(conversations[0].id);
  const [takeover, setTakeover] = useState({ q2: true });
  const [replies, setReplies] = useState({});
  const [draft, setDraft] = useState('');
  const item = conversations.find(c => c.id === active);
  const thread = [...item.messages, ...(replies[active] ?? [])];
  return (
    <>
      <PageHeader title="Inquiries" description="Every conversation in one inbox. Take over from the AI at any time." />
      <div className="lx-card grid lg:grid-cols-[340px_1fr] min-h-[600px] overflow-hidden">
        <ul className="border-b lg:border-b-0 lg:border-r border-[var(--lx-line)] divide-y divide-[var(--lx-line)]">
          {conversations.map(c => (
            <li key={c.id}>
              <button type="button" onClick={() => setActive(c.id)} className={`w-full text-left p-4 flex gap-3 ${c.id === active ? 'bg-[#f6f6f3]' : 'hover:bg-[#fafaf8]'}`}>
                <Avatar name={c.customer} size={36} />
                <span className="min-w-0 flex-1">
                  <span className="flex items-center gap-2"><span className="font-semibold text-[14px] truncate">{c.customer}</span>{c.unread && <span className="w-2 h-2 rounded-full bg-[var(--lx-accent)]" />}<span className="ml-auto lx-faint text-[12px] whitespace-nowrap">{c.at}</span></span>
                  <span className="block lx-muted text-[13px] truncate mt-0.5">{c.topic}</span>
                  <span className="block mt-2"><Badge>{takeover[c.id] && c.status === 'AI handling' ? 'Human replied' : c.status}</Badge></span>
                </span>
              </button>
            </li>
          ))}
        </ul>
        <div className="flex flex-col">
          <div className="flex flex-wrap items-center gap-3 px-5 h-16 border-b border-[var(--lx-line)]">
            <div><div className="font-semibold">{item.customer}</div><div className="lx-faint text-[12px]">{item.channel}</div></div>
            <div className="ml-auto flex items-center gap-3 text-[14px]">
              <Hand size={16} className="lx-muted" /><span className="font-medium">Human takeover</span>
              <Switch checked={!!takeover[active]} onChange={value => setTakeover({ ...takeover, [active]: value })} label="Human takeover" />
            </div>
          </div>
          <div className="flex-1 p-5 space-y-3 bg-[#fafaf8] overflow-y-auto">
            {thread.map(([who, text], index) => (
              <div key={index} className={`max-w-[75%] ${who === 'customer' ? '' : 'ml-auto text-right'}`}>
                <div className="lx-faint text-[11px] mb-1">{who === 'customer' ? item.customer : who === 'ai' ? 'AI receptionist' : 'You'}</div>
                <div className={`inline-block text-left rounded-[14px] px-3.5 py-2.5 text-[14px] ${who === 'customer' ? 'bg-white border border-[var(--lx-line)]' : who === 'ai' ? 'bg-[var(--lx-accent-soft)]' : 'bg-[var(--lx-ink)] text-white'}`}>{text}</div>
              </div>
            ))}
          </div>
          <form className="p-3 border-t border-[var(--lx-line)]" onSubmit={event => {
            event.preventDefault();
            if (!draft.trim()) return;
            setReplies({ ...replies, [active]: [...(replies[active] ?? []), ['staff', draft]] });
            setTakeover({ ...takeover, [active]: true });
            setDraft('');
          }}>
            {!takeover[active] && <p className="lx-muted text-[13px] mb-2">The AI is answering. Sending a reply turns on human takeover for this conversation.</p>}
            <div className="flex gap-2">
              <input className="lx-input" placeholder="Write a reply…" value={draft} onChange={event => setDraft(event.target.value)} aria-label="Reply" />
              <button className="lx-btn lx-btn-primary"><Send />Send</button>
            </div>
          </form>
        </div>
      </div>
    </>
  );
}

const STAGES = ['new', 'contacted', 'qualified', 'won', 'lost'];
export function Leads() {
  const [rows, setRows] = useState(leads);
  const move = (id, status) => setRows(rows.map(row => row.id === id ? { ...row, status } : row));
  const open = rows.filter(row => !['won', 'lost'].includes(row.status));
  return (
    <>
      <PageHeader title="Leads" description="Interested clients who have not booked yet.">
        <button type="button" className="lx-btn lx-btn-primary"><Plus />Add lead</button>
      </PageHeader>
      <div className="grid gap-4 sm:grid-cols-3 mb-4">
        <Metric label="Open leads" value={open.length} icon={Target} />
        <Metric label="Pipeline value" value={money(open.reduce((sum, row) => sum + row.value, 0))} icon={Sparkles} tone="#8a5cc2" />
        <Metric label="Won this month" value={rows.filter(row => row.status === 'won').length} delta="+2" icon={Check} tone="#2f7d4f" />
      </div>
      <div className="grid gap-3 md:grid-cols-3 xl:grid-cols-5">
        {STAGES.map(stage => (
          <div key={stage} className="rounded-[14px] bg-[#efefeb]/60 p-2.5 min-h-[260px]">
            <div className="flex items-center justify-between px-1.5 mb-2.5"><Badge>{stage}</Badge><span className="lx-faint text-[13px]">{rows.filter(row => row.status === stage).length}</span></div>
            <div className="space-y-2">
              {rows.filter(row => row.status === stage).map(row => (
                <div key={row.id} className="lx-card p-3.5">
                  <div className="font-semibold text-[14px]">{row.name}</div>
                  <div className="lx-muted text-[13px] mt-0.5">{row.service}</div>
                  <div className="flex items-center justify-between mt-3 text-[12px]"><span className="lx-faint">{row.source}</span><span className="font-semibold">{money(row.value)}</span></div>
                  {row.followUp !== '—' && <div className="text-[12px] mt-1.5 text-[#855000]">Follow up: {row.followUp}</div>}
                  <select className="lx-input h-8 mt-3 text-[13px]" value={row.status} onChange={event => move(row.id, event.target.value)} aria-label={`Stage for ${row.name}`}>
                    {STAGES.map(option => <option key={option} value={option}>Move to {option}</option>)}
                  </select>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </>
  );
}

export function Customers() {
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState(null);
  const shown = customers.filter(c => `${c.name} ${c.email} ${c.phone}`.toLowerCase().includes(query.toLowerCase())).sort((a, b) => b.spent - a.spent);
  const history = selected ? appointments.filter(a => a.customer.id === selected.id).sort((a, b) => b.starts - a.starts) : [];
  return (
    <>
      <PageHeader title="Customers" description={`${customers.length} clients`}>
        <button type="button" className="lx-btn lx-btn-primary"><Plus />Add client</button>
      </PageHeader>
      <div className="lx-card">
        <div className="p-4 border-b border-[var(--lx-line)]"><input className="lx-input sm:w-[320px]" placeholder="Search name, email or phone" value={query} onChange={event => setQuery(event.target.value)} aria-label="Search customers" /></div>
        <div className="overflow-x-auto">
          <table className="lx-table">
            <thead><tr><th>Client</th><th>Contact</th><th>Visits</th><th>Last visit</th><th>Favourite</th><th className="text-right">Total spent</th></tr></thead>
            <tbody>
              {shown.slice(0, 30).map(c => (
                <tr key={c.id} className="cursor-pointer" onClick={() => setSelected(c)}>
                  <td><span className="flex items-center gap-3 whitespace-nowrap"><Avatar name={c.name} size={32} /><span className="font-medium">{c.name}</span>{c.tag && <Badge>{c.tag}</Badge>}</span></td>
                  <td className="lx-muted text-[13px] whitespace-nowrap">{c.phone}<br />{c.email}</td>
                  <td>{c.visits}</td>
                  <td className="lx-muted whitespace-nowrap">{c.lastVisit === 0 ? 'Today' : `${c.lastVisit} days ago`}</td>
                  <td className="lx-muted">{c.favourite}</td>
                  <td className="text-right font-medium">{money(c.spent)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      {selected && (
        <Drawer title="Client profile" onClose={() => setSelected(null)}>
          <div className="flex items-center gap-3"><Avatar name={selected.name} size={52} /><div><div className="text-[18px] font-semibold">{selected.name}</div><div className="lx-muted text-[14px]">{selected.phone} · {selected.email}</div></div></div>
          <div className="grid grid-cols-3 gap-3 mt-6">
            {[['Visits', selected.visits], ['Spent', money(selected.spent)], ['Average', money(selected.spent / selected.visits)]].map(([label, value]) => (
              <div key={label} className="rounded-[12px] bg-[#f7f7f5] p-3"><div className="lx-faint text-[12px]">{label}</div><div className="text-[17px] font-semibold">{value}</div></div>
            ))}
          </div>
          <Field label="Notes"><textarea className="lx-input mt-6" rows={3} defaultValue="Sensitive, combination skin. Prefers Camille for facials. Allergic to salicylic acid." /></Field>
          <div className="lx-label mt-6 mb-2">Appointment history</div>
          <ul className="divide-y divide-[var(--lx-line)] text-[14px]">
            {history.slice(0, 8).map(a => (
              <li key={a.id} className="flex items-center justify-between py-2.5 gap-3">
                <div><div className="font-medium">{a.service.name}</div><div className="lx-faint text-[12px]">{day(a.starts)} · {time(a.starts)} · {short(a.staff.name)}</div></div>
                <Badge>{a.status}</Badge>
              </li>
            ))}
            {history.length === 0 && <li className="lx-faint py-2.5">No appointments yet.</li>}
          </ul>
        </Drawer>
      )}
    </>
  );
}

export function Analytics() {
  const past = appointments.filter(a => a.starts < today);
  const weeks = Array.from({ length: 4 }, (_, index) => {
    const start = new Date(today); start.setDate(today.getDate() - (4 - index) * 7);
    const end = new Date(start); end.setDate(start.getDate() + 7);
    const items = past.filter(a => a.starts >= start && a.starts < end);
    return { week: day(start, { day: 'numeric', month: 'short' }), AI: items.filter(a => a.source === 'AI receptionist').length,
      Online: items.filter(a => a.source === 'Online').length, Other: items.filter(a => !['AI receptionist', 'Online'].includes(a.source)).length,
      conversion: 34 + index * 3 };
  });
  const byService = services.map(s => ({ name: s.name, revenue: past.filter(a => a.service.id === s.id && a.status === 'completed').reduce((sum, a) => sum + a.price, 0) }))
    .sort((a, b) => b.revenue - a.revenue).slice(0, 6);
  const byStaff = staff.map(person => ({ name: short(person.name), revenue: past.filter(a => a.staff.id === person.id && a.status === 'completed').reduce((sum, a) => sum + a.price, 0), color: person.color }));
  const hours = Array.from({ length: 10 }, (_, index) => ({ hour: `${9 + index}h`, bookings: past.filter(a => a.starts.getHours() === 9 + index).length }));
  return (
    <>
      <PageHeader title="Analytics" description="Booking performance, conversion and AI activity · last 30 days." />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Chat → booking conversion" value="43%" delta="+6.0%" icon={Zap} />
        <Metric label="Average ticket" value={money(past.reduce((s, a) => s + a.price, 0) / past.length)} delta="+3.2%" icon={Sparkles} tone="#8a5cc2" />
        <Metric label="Rebooking rate" value="58%" delta="+2.1%" icon={CalendarCheck} tone="#5a6fd6" />
        <Metric label="Avg. AI reply time" value="2.4 s" delta="-0.8 s" icon={Bot} tone="#b0603a" />
      </div>
      <div className="grid gap-4 mt-4 xl:grid-cols-2">
        <Card title="Bookings by source">
          <div className="h-[250px]"><ResponsiveContainer><BarChart data={weeks} margin={{ left: -18 }}>
            <CartesianGrid vertical={false} stroke="#f0efeb" /><XAxis dataKey="week" {...axis} /><YAxis {...axis} /><Tooltip {...tooltip} cursor={{ fill: '#f7f7f5' }} />
            <Bar dataKey="AI" stackId="a" fill="#0a6b66" maxBarSize={40} /><Bar dataKey="Online" stackId="a" fill="#5a6fd6" /><Bar dataKey="Other" stackId="a" fill="#d9d7d1" radius={[6, 6, 0, 0]} />
          </BarChart></ResponsiveContainer></div>
        </Card>
        <Card title="Conversation to booking conversion">
          <div className="h-[250px]"><ResponsiveContainer><LineChart data={weeks} margin={{ left: -18 }}>
            <CartesianGrid vertical={false} stroke="#f0efeb" /><XAxis dataKey="week" {...axis} /><YAxis {...axis} unit="%" /><Tooltip {...tooltip} />
            <Line type="monotone" dataKey="conversion" stroke="#8a5cc2" strokeWidth={2.2} dot={{ r: 3 }} />
          </LineChart></ResponsiveContainer></div>
        </Card>
        <Card title="Top treatments by revenue">
          <ul className="space-y-3">{byService.map(s => (
            <li key={s.name}><div className="flex justify-between text-[14px]"><span>{s.name}</span><span className="font-semibold">{money(s.revenue)}</span></div>
              <div className="h-1.5 rounded-full bg-[#efefeb] mt-1.5"><div className="h-1.5 rounded-full bg-[var(--lx-accent)]" style={{ width: `${s.revenue / byService[0].revenue * 100}%` }} /></div></li>
          ))}</ul>
        </Card>
        <Card title="Revenue by practitioner">
          <div className="h-[230px]"><ResponsiveContainer><BarChart data={byStaff} layout="vertical" margin={{ left: 0 }}>
            <XAxis type="number" hide /><YAxis type="category" dataKey="name" {...axis} width={70} /><Tooltip {...tooltip} cursor={{ fill: '#f7f7f5' }} formatter={value => money(value)} />
            <Bar dataKey="revenue" radius={[0, 6, 6, 0]} maxBarSize={22} fill="#0a6b66" />
          </BarChart></ResponsiveContainer></div>
        </Card>
        <Card title="Busiest hours" className="xl:col-span-2">
          <div className="grid grid-cols-10 gap-2">{hours.map(h => {
            const max = Math.max(...hours.map(x => x.bookings));
            return <div key={h.hour} className="text-center"><div className="h-16 rounded-[10px]" style={{ background: `color-mix(in srgb, #0a6b66 ${Math.round(h.bookings / max * 85) + 5}%, white)` }} title={`${h.bookings} bookings`} /><div className="lx-faint text-[12px] mt-1.5">{h.hour}</div></div>;
          })}</div>
        </Card>
      </div>
    </>
  );
}

export function Integrations() {
  return (
    <>
      <PageHeader title="Integrations" description="Lunex works on its own. Connect other tools when you need them." />
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {integrations.map(([name, text, status]) => (
          <div key={name} className="lx-card p-5 flex flex-col">
            <div className="flex items-center justify-between"><span className="grid place-items-center w-10 h-10 rounded-[12px] bg-[#f4f4f2] font-semibold">{name[0]}</span><Badge tone={status}>{status === 'available' ? 'Available' : 'Planned'}</Badge></div>
            <div className="font-semibold mt-4">{name}</div>
            <p className="lx-muted text-[14px] mt-1 flex-1">{text}</p>
            <button type="button" className="lx-btn mt-4 justify-center" disabled={status !== 'available'}>{status === 'available' ? 'Set up' : 'Coming soon'}</button>
          </div>
        ))}
      </div>
    </>
  );
}

export function SettingsPage() {
  const [tab, setTab] = useState('Business');
  const [prefs, setPrefs] = useState({ email: true, sms: false, digest: true });
  return (
    <>
      <PageHeader title="Settings" />
      <div className="mb-4"><Tabs value={tab} onChange={setTab} options={['Business', 'Account', 'Team & permissions', 'Preferences']} /></div>
      <div className="lx-card p-6 max-w-[760px] grid gap-5">
        {tab === 'Business' && <>
          <div className="grid sm:grid-cols-2 gap-4">
            <Field label="Business name"><input className="lx-input" defaultValue={business.name} /></Field>
            <Field label="Industry"><input className="lx-input" defaultValue="Skincare clinic" disabled /></Field>
            <Field label="Timezone"><input className="lx-input" defaultValue={business.timezone} /></Field>
            <Field label="Currency"><input className="lx-input" defaultValue="EUR (€)" /></Field>
          </div>
          <Field label="Cancellation policy"><textarea className="lx-input" rows={3} defaultValue="Free cancellation up to 24 hours before the appointment." /></Field>
        </>}
        {tab === 'Account' && <>
          <div className="flex items-center gap-4"><Avatar name={business.owner} size={56} /><button type="button" className="lx-btn">Change photo</button></div>
          <div className="grid sm:grid-cols-2 gap-4">
            <Field label="Full name"><input className="lx-input" defaultValue={business.owner} /></Field>
            <Field label="Email"><input className="lx-input" defaultValue="lea.fabre@skinova.example" /></Field>
          </div>
          <button type="button" className="lx-btn self-start">Change password</button>
        </>}
        {tab === 'Team & permissions' && <table className="lx-table">
          <thead><tr><th>Member</th><th>Role</th><th>Can access</th></tr></thead>
          <tbody>{staff.map((person, index) => (
            <tr key={person.id}><td><span className="flex items-center gap-2"><Avatar name={person.name} color={person.color} size={28} />{person.name}</span></td>
              <td><Badge tone={index === 0 ? 'won' : index < 2 ? 'qualified' : 'planned'}>{index === 0 ? 'Owner' : index < 2 ? 'Admin' : 'Staff'}</Badge></td>
              <td className="lx-muted text-[13px]">{index === 0 ? 'Everything' : index < 2 ? 'All except billing' : 'Own calendar, inquiries'}</td></tr>
          ))}</tbody>
        </table>}
        {tab === 'Preferences' && [['email', 'Email me new bookings'], ['sms', 'Text me when a client needs a human'], ['digest', 'Daily summary at 8:00']].map(([key, label]) => (
          <div key={key} className="flex items-center justify-between"><span className="text-[14px] font-medium">{label}</span><Switch checked={prefs[key]} onChange={value => setPrefs({ ...prefs, [key]: value })} label={label} /></div>
        ))}
        <div className="pt-2 border-t border-[var(--lx-line)] flex justify-end"><button type="button" className="lx-btn lx-btn-primary">Save</button></div>
      </div>
    </>
  );
}
