import { useMemo, useState } from 'react';
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Bot, CalendarCheck, ChevronLeft, ChevronRight, Clock, Euro, MapPin, Phone, Plus, UserX } from 'lucide-react';
import { appointments, branches, categories, conversations, services, staff } from './sampleData.js';
import { Avatar, Badge, Card, Drawer, Field, Metric, PageHeader, Tabs, day, money, short, time } from './ui.jsx';

const today = new Date(); today.setHours(0, 0, 0, 0);
const addDays = (date, count) => { const next = new Date(date); next.setDate(next.getDate() + count); return next; };
const sameDay = (a, b) => a.toDateString() === b.toDateString();
const inBranch = branch => item => branch === 'all' || item.branch === branch;
const tooltip = { contentStyle: { borderRadius: 10, border: '1px solid #e9e8e4', fontSize: 13, boxShadow: '0 6px 20px rgb(0 0 0 / .06)' } };
const axis = { tick: { fontSize: 12, fill: '#9b9ba3' }, tickLine: false, axisLine: false };

export function Overview({ branch }) {
  const list = appointments.filter(inBranch(branch));
  const past = list.filter(item => item.starts < today);
  const done = past.filter(item => item.status === 'completed');
  const revenue = done.reduce((sum, item) => sum + item.price, 0);
  const noShow = past.filter(item => item.status === 'no-show').length / Math.max(past.length, 1);
  const ai = past.filter(item => item.source === 'AI receptionist').length;
  const trend = Array.from({ length: 30 }, (_, index) => {
    const date = addDays(today, index - 30);
    const items = list.filter(item => sameDay(item.starts, date) && item.status !== 'cancelled');
    return { day: day(date, { day: 'numeric', month: 'short' }), bookings: items.length, revenue: items.reduce((sum, item) => sum + item.price, 0) };
  }).filter(point => point.bookings);
  const upcoming = list.filter(item => item.starts >= new Date() && item.status === 'confirmed').sort((a, b) => a.starts - b.starts).slice(0, 6);
  const sources = ['AI receptionist', 'Online', 'Phone', 'Walk-in'].map((name, index) => ({
    name, value: past.filter(item => item.source === name).length, color: ['#0a6b66', '#5a6fd6', '#b0603a', '#c9c4ba'][index],
  }));

  return (
    <>
      <PageHeader title="Good morning, Léa" description={`${day(new Date(), { weekday: 'long', day: 'numeric', month: 'long' })} · ${upcoming.filter(item => sameDay(item.starts, new Date())).length} appointments left today`}>
        <button type="button" className="lx-btn"><CalendarCheck />View calendar</button>
        <button type="button" className="lx-btn lx-btn-primary"><Plus />New appointment</button>
      </PageHeader>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Revenue · 30 days" value={money(revenue)} delta="+12.4%" icon={Euro} />
        <Metric label="Appointments · 30 days" value={done.length} delta="+8.1%" icon={CalendarCheck} tone="#5a6fd6" />
        <Metric label="Booked by AI" value={`${Math.round(ai / Math.max(past.length, 1) * 100)}%`} delta="+5.0%" icon={Bot} tone="#8a5cc2" />
        <Metric label="No-show rate" value={`${(noShow * 100).toFixed(1)}%`} delta="-1.2%" icon={UserX} tone="#b0603a" />
      </div>
      <div className="grid gap-4 mt-4 xl:grid-cols-3">
        <Card title="Bookings and revenue" className="xl:col-span-2" action={<span className="lx-faint text-[13px]">Last 30 days</span>}>
          <div className="h-[260px]">
            <ResponsiveContainer>
              <AreaChart data={trend} margin={{ left: -18, right: 6, top: 10 }}>
                <defs><linearGradient id="lx-area" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#0a6b66" stopOpacity={.16} /><stop offset="100%" stopColor="#0a6b66" stopOpacity={0} /></linearGradient></defs>
                <CartesianGrid vertical={false} stroke="#f0efeb" />
                <XAxis dataKey="day" {...axis} interval={3} />
                <YAxis {...axis} />
                <Tooltip {...tooltip} formatter={(value, name) => name === 'revenue' ? money(value) : value} />
                <Area type="monotone" dataKey="bookings" stroke="#0a6b66" strokeWidth={2} fill="url(#lx-area)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Card>
        <Card title="Where bookings come from">
          <div className="h-[170px]">
            <ResponsiveContainer>
              <PieChart>
                <Pie data={sources} dataKey="value" innerRadius={52} outerRadius={78} paddingAngle={2} stroke="none">
                  {sources.map(item => <Cell key={item.name} fill={item.color} />)}
                </Pie>
                <Tooltip {...tooltip} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <ul className="mt-2 space-y-2 text-[14px]">
            {sources.map(item => (
              <li key={item.name} className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full" style={{ background: item.color }} />{item.name}
                <span className="ml-auto font-semibold">{Math.round(item.value / Math.max(past.length, 1) * 100)}%</span>
              </li>
            ))}
          </ul>
        </Card>
      </div>
      <div className="grid gap-4 mt-4 xl:grid-cols-3">
        <Card title="Upcoming appointments" className="xl:col-span-2" pad={false}>
          <table className="lx-table">
            <tbody>
              {upcoming.map(item => (
                <tr key={item.id}>
                  <td className="w-[120px]"><div className="font-semibold">{time(item.starts)}</div><div className="lx-faint text-[12px]">{day(item.starts)}</div></td>
                  <td><div className="font-medium">{item.customer.name}</div><div className="lx-muted text-[13px]">{item.service.name}</div></td>
                  <td className="hidden md:table-cell"><span className="flex items-center gap-2"><Avatar name={item.staff.name} color={item.staff.color} size={26} />{short(item.staff.name)}</span></td>
                  <td className="text-right font-medium">{money(item.price)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
        <Card title="Recent activity">
          <ul className="space-y-4">
            {conversations.slice(0, 5).map(item => (
              <li key={item.id} className="flex gap-3">
                <span className="mt-1.5 w-2 h-2 rounded-full flex-none" style={{ background: item.status === 'Needs a human' ? '#a8281f' : '#0a6b66' }} />
                <div className="min-w-0">
                  <div className="text-[14px]"><span className="font-semibold">{item.customer}</span> <span className="lx-muted">· {item.topic}</span></div>
                  <div className="lx-faint text-[12px] mt-0.5">{item.channel} · {item.at}</div>
                </div>
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </>
  );
}

const HOURS = Array.from({ length: 11 }, (_, index) => 9 + index);
export function Calendar({ branch }) {
  const [view, setView] = useState('Day');
  const [anchor, setAnchor] = useState(() => (today.getDay() === 0 ? addDays(today, 1) : today));
  const [selected, setSelected] = useState(null);
  const team = staff.filter(inBranch(branch));
  const step = view === 'Day' ? 1 : view === 'Week' ? 7 : 30;
  const active = appointments.filter(item => item.status !== 'cancelled' && inBranch(branch)(item));
  const week = Array.from({ length: 6 }, (_, index) => addDays(anchor, index - ((anchor.getDay() + 6) % 7)));
  const monthStart = new Date(anchor.getFullYear(), anchor.getMonth(), 1);
  const month = Array.from({ length: 35 }, (_, index) => addDays(monthStart, index - ((monthStart.getDay() + 6) % 7)));
  const title = view === 'Month' ? anchor.toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })
    : view === 'Week' ? `${day(week[0])} – ${day(week.at(-1))}` : day(anchor, { weekday: 'long', day: 'numeric', month: 'long' });

  return (
    <>
      <PageHeader title="Calendar" description="Schedules and availability for every practitioner.">
        <Tabs value={view} onChange={setView} options={['Day', 'Week', 'Month']} />
        <button type="button" className="lx-btn lx-btn-primary"><Plus />New appointment</button>
      </PageHeader>
      <div className="lx-card">
        <div className="flex flex-wrap items-center gap-3 px-5 h-16 border-b border-[var(--lx-line)]">
          <button type="button" className="lx-btn px-2" onClick={() => setAnchor(addDays(anchor, -step))} aria-label="Previous"><ChevronLeft /></button>
          <button type="button" className="lx-btn" onClick={() => setAnchor(today)}>Today</button>
          <button type="button" className="lx-btn px-2" onClick={() => setAnchor(addDays(anchor, step))} aria-label="Next"><ChevronRight /></button>
          <h2 className="text-[16px] font-semibold ml-1">{title}</h2>
          <div className="ml-auto hidden md:flex items-center gap-3">
            {team.map(person => <span key={person.id} className="flex items-center gap-1.5 text-[13px] lx-muted"><span className="w-2.5 h-2.5 rounded-full" style={{ background: person.color }} />{short(person.name)}</span>)}
          </div>
        </div>

        {view === 'Day' && (
          <div className="overflow-x-auto">
            <div className="lx-cal-grid min-w-[760px]" style={{ gridTemplateColumns: `64px repeat(${team.length}, 1fr)` }}>
              <div className="border-b border-[var(--lx-line)]" />
              {team.map(person => (
                <div key={person.id} className="flex items-center gap-2 px-3 h-14 border-b border-l border-[var(--lx-line)]">
                  <Avatar name={person.name} color={person.color} size={28} />
                  <div className="min-w-0"><div className="text-[13px] font-semibold truncate">{person.name}</div><div className="lx-faint text-[11px]">{person.days}</div></div>
                </div>
              ))}
              <div>{HOURS.map(hour => <div key={hour} className="h-16 pr-2 text-right lx-faint text-[11px] -mt-1.5">{`${hour}:00`}</div>)}</div>
              {team.map(person => (
                <div key={person.id} className="relative border-l border-[var(--lx-line)]">
                  {HOURS.map(hour => <div key={hour} className="h-16 border-b border-[#f2f1ee]" />)}
                  {active.filter(item => item.staff.id === person.id && sameDay(item.starts, anchor)).map(item => {
                    const top = (item.starts.getHours() + item.starts.getMinutes() / 60 - 9) * 64;
                    return (
                      <button type="button" key={item.id} onClick={() => setSelected(item)} className="lx-cal-event absolute left-1 right-1 text-left hover:brightness-95"
                        style={{ top, height: Math.max(item.minutes / 60 * 64 - 3, 26), borderColor: person.color, background: `color-mix(in srgb, ${person.color} 10%, white)` }}>
                        <div className="font-semibold truncate">{item.customer.name}</div>
                        <div className="lx-muted truncate">{time(item.starts)} · {item.service.name}</div>
                      </button>
                    );
                  })}
                </div>
              ))}
            </div>
          </div>
        )}

        {view === 'Week' && (
          <div className="grid md:grid-cols-6">
            {week.map(date => {
              const items = active.filter(item => sameDay(item.starts, date)).sort((a, b) => a.starts - b.starts);
              return (
                <div key={date.toISOString()} className="border-b md:border-b-0 md:border-l first:border-l-0 border-[var(--lx-line)] p-3 min-h-[420px]">
                  <div className={`text-[13px] font-semibold mb-3 ${sameDay(date, today) ? 'text-[var(--lx-accent)]' : ''}`}>{day(date)}<span className="lx-faint font-normal"> · {items.length}</span></div>
                  <div className="space-y-1.5">
                    {items.slice(0, 9).map(item => (
                      <button type="button" key={item.id} onClick={() => setSelected(item)} className="lx-cal-event block w-full text-left"
                        style={{ borderColor: item.staff.color, background: `color-mix(in srgb, ${item.staff.color} 9%, white)` }}>
                        <span className="font-semibold">{time(item.starts)}</span> {short(item.customer.name)}
                      </button>
                    ))}
                    {items.length > 9 && <div className="lx-faint text-[12px] px-1">+{items.length - 9} more</div>}
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {view === 'Month' && (
          <div className="grid grid-cols-7">
            {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map(name => <div key={name} className="lx-label px-3 py-2 border-b border-[var(--lx-line)]">{name}</div>)}
            {month.map(date => {
              const count = active.filter(item => sameDay(item.starts, date)).length;
              const closed = date.getDay() === 0;
              return (
                <button type="button" key={date.toISOString()} onClick={() => { setAnchor(date); setView('Day'); }}
                  className={`h-24 p-2 text-left border-b border-l border-[var(--lx-line)] hover:bg-[#fafaf8] ${date.getMonth() !== anchor.getMonth() ? 'opacity-40' : ''} ${closed ? 'bg-[#fafaf8]' : ''}`}>
                  <div className={`text-[13px] font-semibold ${sameDay(date, today) ? 'inline-grid place-items-center w-6 h-6 rounded-full bg-[var(--lx-ink)] text-white' : ''}`}>{date.getDate()}</div>
                  {closed ? <div className="lx-faint text-[12px] mt-2">Closed</div> : count > 0 && (
                    <div className="mt-2"><div className="h-1.5 rounded-full bg-[#efefeb]"><div className="h-1.5 rounded-full bg-[var(--lx-accent)]" style={{ width: `${Math.min(count / 30 * 100, 100)}%` }} /></div>
                      <div className="lx-muted text-[12px] mt-1">{count} bookings</div></div>
                  )}
                </button>
              );
            })}
          </div>
        )}
      </div>
      {selected && <AppointmentDrawer item={selected} onClose={() => setSelected(null)} />}
    </>
  );
}

function AppointmentDrawer({ item, onClose, onChange }) {
  const [status, setStatus] = useState(item.status);
  const update = next => { setStatus(next); item.status = next; onChange?.(); };
  return (
    <Drawer title="Appointment" onClose={onClose}>
      <div className="flex items-center gap-3">
        <Avatar name={item.customer.name} size={44} />
        <div><div className="text-[17px] font-semibold">{item.customer.name}</div><div className="lx-muted text-[14px]">{item.customer.phone}</div></div>
        <span className="ml-auto"><Badge>{status}</Badge></span>
      </div>
      <dl className="mt-6 grid grid-cols-2 gap-4 text-[14px]">
        {[['Service', item.service.name], ['Price', money(item.price)], ['Date', day(item.starts, { weekday: 'long', day: 'numeric', month: 'long' })],
          ['Time', `${time(item.starts)} · ${item.minutes} min`], ['Practitioner', item.staff.name], ['Branch', branches.find(b => b.id === item.branch).name], ['Source', item.source]].map(([label, value]) => (
          <div key={label}><dt className="lx-faint text-[12px]">{label}</dt><dd className="font-medium mt-0.5">{value}</dd></div>
        ))}
      </dl>
      {status === 'confirmed' && (
        <div className="mt-8 grid gap-2">
          <button type="button" className="lx-btn lx-btn-primary justify-center">Reschedule</button>
          <div className="grid grid-cols-2 gap-2">
            <button type="button" className="lx-btn justify-center" onClick={() => update('completed')}>Mark completed</button>
            <button type="button" className="lx-btn justify-center" onClick={() => update('no-show')}>Mark no-show</button>
          </div>
          <button type="button" className="lx-btn lx-btn-ghost justify-center text-[#a8281f]" onClick={() => update('cancelled')}>Cancel appointment</button>
        </div>
      )}
    </Drawer>
  );
}

export function Appointments({ branch }) {
  const [tab, setTab] = useState('Upcoming');
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState(null);
  const [, refresh] = useState(0);
  const rows = useMemo(() => appointments.filter(inBranch(branch)).filter(item => {
    if (tab === 'Upcoming') return item.starts >= today && item.status === 'confirmed';
    if (tab === 'Past') return item.starts < today && item.status === 'completed';
    return item.status === 'cancelled' || item.status === 'no-show';
  }).filter(item => `${item.customer.name} ${item.service.name} ${item.staff.name}`.toLowerCase().includes(query.toLowerCase()))
    .sort((a, b) => tab === 'Upcoming' ? a.starts - b.starts : b.starts - a.starts), [branch, tab, query]);

  return (
    <>
      <PageHeader title="Appointments" description="Every booking, whoever made it.">
        <button type="button" className="lx-btn lx-btn-primary"><Plus />New appointment</button>
      </PageHeader>
      <div className="lx-card">
        <div className="flex flex-wrap items-center gap-3 p-4 border-b border-[var(--lx-line)]">
          <Tabs value={tab} onChange={setTab} options={['Upcoming', 'Past', 'Cancelled & no-show']} />
          <input className="lx-input sm:ml-auto sm:w-[260px]" placeholder="Search client, treatment or practitioner" value={query} onChange={event => setQuery(event.target.value)} aria-label="Search appointments" />
        </div>
        <div className="overflow-x-auto">
          <table className="lx-table">
            <thead><tr><th>Date</th><th>Client</th><th>Treatment</th><th>Practitioner</th><th>Source</th><th>Status</th><th className="text-right">Price</th></tr></thead>
            <tbody>
              {rows.slice(0, 40).map(item => (
                <tr key={item.id} className="cursor-pointer" onClick={() => setSelected(item)}>
                  <td className="whitespace-nowrap"><div className="font-medium">{day(item.starts)}</div><div className="lx-faint text-[12px]">{time(item.starts)} · {item.minutes} min</div></td>
                  <td className="font-medium whitespace-nowrap">{item.customer.name}</td>
                  <td className="lx-muted">{item.service.name}</td>
                  <td><span className="flex items-center gap-2 whitespace-nowrap"><Avatar name={item.staff.name} color={item.staff.color} size={24} />{short(item.staff.name)}</span></td>
                  <td className="lx-muted whitespace-nowrap">{item.source}</td>
                  <td><Badge>{item.status}</Badge></td>
                  <td className="text-right font-medium">{money(item.price)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {rows.length === 0 && <p className="lx-muted text-center p-10">No appointments match.</p>}
        </div>
        <div className="px-5 py-3 border-t border-[var(--lx-line)] lx-faint text-[13px]">Showing {Math.min(rows.length, 40)} of {rows.length}</div>
      </div>
      {selected && <AppointmentDrawer item={selected} onClose={() => setSelected(null)} onChange={() => refresh(value => value + 1)} />}
    </>
  );
}

export function Services() {
  const [category, setCategory] = useState('All');
  const [editing, setEditing] = useState(null);
  const shown = services.filter(item => category === 'All' || item.category === category);
  const booked = Object.fromEntries(services.map(item => [item.id, appointments.filter(a => a.service.id === item.id && a.status === 'completed').length]));
  return (
    <>
      <PageHeader title="Treatments" description="What clients can book, with prices and durations.">
        <button type="button" className="lx-btn lx-btn-primary" onClick={() => setEditing({ name: '', category: 'Facials', price: 0, minutes: 30 })}><Plus />Add treatment</button>
      </PageHeader>
      <div className="mb-4"><Tabs value={category} onChange={setCategory} options={['All', ...categories]} /></div>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {shown.map(item => (
          <button type="button" key={item.id} onClick={() => setEditing(item)} className="lx-card p-5 text-left hover:border-[var(--lx-line-strong)] transition-colors">
            <div className="flex items-start justify-between gap-3">
              <div><div className="lx-label">{item.category}</div><div className="text-[16px] font-semibold mt-1">{item.name}</div></div>
              <div className="text-[18px] font-semibold">{money(item.price)}</div>
            </div>
            <div className="flex items-center gap-4 mt-4 lx-muted text-[13px]">
              <span className="flex items-center gap-1.5"><Clock size={14} />{item.minutes} min</span>
              <span>{booked[item.id]} booked in 30 days</span>
              {!item.active && <Badge tone="planned">Hidden</Badge>}
            </div>
          </button>
        ))}
      </div>
      {editing && (
        <Drawer title={editing.id ? 'Edit treatment' : 'New treatment'} onClose={() => setEditing(null)}>
          <div className="grid gap-4">
            <Field label="Name"><input className="lx-input" defaultValue={editing.name} /></Field>
            <Field label="Category"><select className="lx-input" defaultValue={editing.category}>{categories.map(c => <option key={c}>{c}</option>)}</select></Field>
            <div className="grid grid-cols-2 gap-3">
              <Field label="Price (€)"><input className="lx-input" type="number" defaultValue={editing.price} /></Field>
              <Field label="Duration (min)"><input className="lx-input" type="number" step={5} defaultValue={editing.minutes} /></Field>
            </div>
            <Field label="Who can perform it">
              <div className="flex flex-wrap gap-2">{staff.map(person => <label key={person.id} className="lx-badge bg-[#f4f4f2] cursor-pointer"><input type="checkbox" defaultChecked={person.specialties.includes(editing.category)} />{short(person.name)}</label>)}</div>
            </Field>
            <button type="button" className="lx-btn lx-btn-primary justify-center mt-2" onClick={() => setEditing(null)}>Save treatment</button>
          </div>
        </Drawer>
      )}
    </>
  );
}

export function Staff({ branch }) {
  const [selected, setSelected] = useState(null);
  const team = staff.filter(inBranch(branch));
  const names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const worksOn = (person, name) => {
    const [from, to] = person.days.split('–').map(item => names.indexOf(item));
    return names.indexOf(name) >= from && names.indexOf(name) <= to;
  };
  return (
    <>
      <PageHeader title="Staff" description="Your team, their specialties and working hours.">
        <button type="button" className="lx-btn lx-btn-primary"><Plus />Add team member</button>
      </PageHeader>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {team.map(person => {
          const upcoming = appointments.filter(item => item.staff.id === person.id && item.starts >= today && item.status === 'confirmed').length;
          return (
            <button type="button" key={person.id} onClick={() => setSelected(person)} className="lx-card p-5 text-left hover:border-[var(--lx-line-strong)] transition-colors">
              <div className="flex items-center gap-3">
                <Avatar name={person.name} color={person.color} size={46} />
                <div><div className="text-[16px] font-semibold">{person.name}</div><div className="lx-muted text-[13px]">{person.role}</div></div>
              </div>
              <div className="flex flex-wrap gap-1.5 mt-4">{person.specialties.map(item => <span key={item} className="lx-badge bg-[#f4f4f2] text-[#55555c]">{item}</span>)}</div>
              <div className="mt-5">
                <div className="flex justify-between text-[13px]"><span className="lx-muted">Booked capacity</span><span className="font-semibold">{person.utilisation}%</span></div>
                <div className="h-1.5 rounded-full bg-[#efefeb] mt-2"><div className="h-1.5 rounded-full" style={{ width: `${person.utilisation}%`, background: person.color }} /></div>
              </div>
              <div className="flex justify-between mt-4 text-[13px] lx-muted"><span>{branches.find(b => b.id === person.branch).name} · {person.days}</span><span>{upcoming} upcoming</span></div>
            </button>
          );
        })}
      </div>
      {selected && (
        <Drawer title={selected.name} onClose={() => setSelected(null)}>
          <div className="lx-label mb-3">Weekly schedule</div>
          <div className="grid gap-2">
            {names.map(name => {
              const works = worksOn(selected, name);
              return (
                <div key={name} className="flex items-center gap-3 text-[14px]">
                  <span className="w-10 font-medium">{name}</span>
                  {works ? <><input className="lx-input w-24" defaultValue="09:30" /><span className="lx-faint">to</span><input className="lx-input w-24" defaultValue="18:30" /></> : <span className="lx-faint">Day off</span>}
                </div>
              );
            })}
          </div>
          <div className="lx-label mt-8 mb-3">Time off</div>
          <div className="lx-card p-4 text-[14px] flex justify-between"><span>Holiday</span><span className="lx-muted">22 Dec – 2 Jan</span></div>
          <button type="button" className="lx-btn lx-btn-primary w-full justify-center mt-8" onClick={() => setSelected(null)}>Save schedule</button>
        </Drawer>
      )}
    </>
  );
}

export function Branches() {
  return (
    <>
      <PageHeader title="Branches" description="Locations, opening hours and closures.">
        <button type="button" className="lx-btn lx-btn-primary"><Plus />Add branch</button>
      </PageHeader>
      <div className="grid gap-4 lg:grid-cols-2">
        {branches.map(item => {
          const week = appointments.filter(a => a.branch === item.id && a.starts >= addDays(today, -7) && a.starts < today && a.status === 'completed');
          return (
            <Card key={item.id} title={item.name} action={<button type="button" className="lx-btn">Edit</button>}>
              <div className="flex flex-col gap-1.5 lx-muted text-[14px]">
                <span className="flex items-center gap-2"><MapPin size={15} />{item.address}</span>
                <span className="flex items-center gap-2"><Phone size={15} />{item.phone}</span>
              </div>
              <div className="grid grid-cols-3 gap-3 mt-5">
                {[['Team', item.staff], ['Rooms', item.rooms], ['Last 7 days', money(week.reduce((sum, a) => sum + a.price, 0))]].map(([label, value]) => (
                  <div key={label} className="rounded-[12px] bg-[#f7f7f5] p-3"><div className="lx-faint text-[12px]">{label}</div><div className="text-[18px] font-semibold mt-0.5">{value}</div></div>
                ))}
              </div>
              <div className="lx-label mt-6 mb-2">Opening hours</div>
              <ul className="text-[14px] divide-y divide-[var(--lx-line)]">
                {item.hours.map(([name, hours]) => (
                  <li key={name} className="flex justify-between py-2"><span>{name}</span><span className={hours ? 'font-medium' : 'lx-faint'}>{hours ?? 'Closed'}</span></li>
                ))}
              </ul>
            </Card>
          );
        })}
      </div>
      <Card title="Bookings by branch" className="mt-4">
        <div className="h-[220px]">
          <ResponsiveContainer>
            <BarChart data={Array.from({ length: 8 }, (_, index) => {
              const start = addDays(today, (index - 8) * 7);
              const count = id => appointments.filter(a => a.branch === id && a.starts >= start && a.starts < addDays(start, 7) && a.status !== 'cancelled').length;
              return { week: day(start, { day: 'numeric', month: 'short' }), Opéra: count('b1'), Passy: count('b2') };
            }).filter(row => row.Opéra + row.Passy)} margin={{ left: -18 }}>
              <CartesianGrid vertical={false} stroke="#f0efeb" />
              <XAxis dataKey="week" {...axis} /><YAxis {...axis} />
              <Tooltip {...tooltip} cursor={{ fill: '#f7f7f5' }} />
              <Bar dataKey="Opéra" fill="#0a6b66" radius={[6, 6, 0, 0]} maxBarSize={28} />
              <Bar dataKey="Passy" fill="#c9c4ba" radius={[6, 6, 0, 0]} maxBarSize={28} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Card>
    </>
  );
}
