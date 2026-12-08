import { useEffect, useState } from 'react';
import { LunexChat, lunexRequest } from './LunexChat.jsx';
import LunexAnalytics from './LunexAnalytics.jsx';
import LunexTeam from './LunexTeam.jsx';
import LunexRetention from './LunexRetention.jsx';
import './landing.css';

const apiRoot = import.meta.env.VITE_DENTAI_API || '/api';
const leadStatuses = ['New', 'Qualified', 'Contacted', 'Booked', 'Converted', 'Lost'];
const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const defaultOpenDays = [0, 1, 2, 3, 4];
const fields = [
  ['name', 'Business name'], ['industry', 'Industry'], ['timezone', 'IANA timezone'],
  ['opens', 'Opening hour (0–23)', 'number'], ['closes', 'Closing hour (1–24)', 'number'],
  ['assistant', 'Assistant name'], ['greeting', 'Greeting preference'], ['escalation', 'Escalation contact'],
];

export default function LunexWorkspace() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [register, setRegister] = useState(false);
  const [registrationOpen, setRegistrationOpen] = useState(null);
  const [tab, setTab] = useState('Overview');
  const [problem, setProblem] = useState('');
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  const [editing, setEditing] = useState(null);
  const [conversation, setConversation] = useState(null);
  const [query, setQuery] = useState('');
  const [leadSearch, setLeadSearch] = useState(null);
  const [chatRevision, setChatRevision] = useState(0);
  const [intake, setIntake] = useState(null);

  async function loadIntake(offset = 0, previousOffsets = [], status = intake?.status ?? 'all') {
    const response = await lunexRequest(`/intake?offset=${offset}&status=${status}`);
    setIntake({ ...await response.json(), offset, previousOffsets, status });
  }

  async function changeRequestPage(offset, previousOffsets, status) {
    setBusy(true);
    setProblem('');
    try {
      await loadIntake(offset, previousOffsets, status);
    } catch (reason) {
      setProblem(reason.message);
    } finally {
      setBusy(false);
    }
  }

  function openTab(item) {
    setTab(item);
    setEditing(null);
    setConversation(null);
    setQuery('');
    setLeadSearch(null);
    setProblem('');
    setNotice('');
    if (item === 'Requests') {
      setIntake(null);
      loadIntake().catch(reason => setProblem(reason.message));
    }
  }

  async function load() {
    try {
      const response = await lunexRequest('/workspace');
      setData(await response.json());
    } catch (reason) {
      if (reason.message === 'Sign in to continue.') setData(null);
      else setProblem(reason.message);
    } finally { setLoading(false); }
  }
  useEffect(() => { load(); }, []);
  useEffect(() => {
    if (loading || data) return;
    const controller = new AbortController();
    lunexRequest('/registration', { signal: controller.signal })
      .then(response => response.json())
      .then(({ open }) => {
        if (!controller.signal.aborted) {
          setRegistrationOpen(open);
          if (!open) setRegister(false);
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) setRegistrationOpen(null);
      });
    return () => controller.abort();
  }, [loading, data]);

  async function submit(event, path, method, transform, onSuccess) {
    event.preventDefault();
    const form = event.currentTarget;
    const formData = new FormData(form);
    const values = Object.fromEntries(formData);
    setBusy(true);
    setProblem('');
    setNotice('');
    try {
      await lunexRequest(path, { method, body: transform ? transform(values, formData) : values });
      onSuccess?.(form);
      await load();
      setNotice(path === '/login' || path === '/register' ? '' : 'Saved.');
    } catch (reason) { setProblem(reason.message); }
    finally { setBusy(false); }
  }

  async function findLeads(event) {
    event.preventDefault();
    if (busy) return;
    if (!query.trim()) {
      setLeadSearch(null);
      return;
    }
    setBusy(true);
    setProblem('');
    try {
      const response = await lunexRequest('/leads/search', { method: 'POST', body: { query } });
      setLeadSearch(await response.json());
    } catch (reason) {
      setProblem(reason.message);
    } finally {
      setBusy(false);
    }
  }

  async function action(path, method, done) {
    setProblem('');
    setNotice('');
    setBusy(true);
    try {
      const result = await lunexRequest(path, { method });
      await done(result);
    } catch (reason) { setProblem(reason.message); }
    finally { setBusy(false); }
  }

  const profile = data?.profile;
  const owner = data?.role === 'owner';
  const manager = owner || data?.role === 'admin';
  const tabs = ['Overview', 'Activity', ...(manager ? ['Business setup'] : []), 'Requests', 'Leads', 'Appointments',
    'Conversations', ...(manager ? ['Playground'] : []), ...(owner ? ['Team', 'Privacy'] : [])];
  const formatTime = (value) => new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium', timeStyle: 'short', timeZone: profile.timezone,
  }).format(value * 1000);
  function localInput(value) {
    if (!value) return '';
    const parts = Object.fromEntries(new Intl.DateTimeFormat('en-CA', {
      year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit',
      hourCycle: 'h23', timeZone: profile.timezone,
    }).formatToParts(value * 1000).map(({ type, value: part }) => [type, part]));
    return `${parts.year}-${parts.month}-${parts.day}T${parts.hour}:${parts.minute}`;
  }

  return (
    <div className="service-landing lunex-workspace">
      <header className="service-wrap service-nav">
        <a className="service-brand" href="/">lunex.ai</a>
        {data && <button className="service-outline" disabled={busy} onClick={() => action('/logout', 'POST', () => { setData(null); setTab('Overview'); setEditing(null); })}>Log out</button>}
      </header>
      <main className="service-wrap service-section">
        {problem && <p className="lunex-error" role="alert">{problem}</p>}
        {notice && <p className="lunex-notice" role="status">{notice}</p>}
        {loading ? <p role="status">Loading workspace…</p> : !data ? (
          <section className="service-panel lunex-auth">
            <h1>{register ? 'Create your workspace' : 'Sign in to Lunex.ai'}</h1>
            <form key={String(register)} onSubmit={(event) => submit(event, register ? '/register' : '/login', 'POST', null, () => { setTab(register ? 'Business setup' : 'Overview'); })}>
              {register && <label>Business name<input name="business" required minLength={2} maxLength={100} /></label>}
              <label>Email<input name="email" type="email" autoComplete="email" required maxLength={254} /></label>
              <label>Password<input name="password" type="password" autoComplete={register ? 'new-password' : 'current-password'} required minLength={12} maxLength={128} /></label>
              <button className="service-primary" disabled={busy}>{register ? 'Create account' : 'Sign in'}</button>
            </form>
            {(register || registrationOpen) && <button type="button" className="service-outline" onClick={() => { setRegister(!register); setProblem(''); }}>{register ? 'Back to sign in' : 'Create an account'}</button>}
            {!register && <a className="service-outline ml-2" href="/forgot-password">Forgot password?</a>}
          </section>
        ) : (
          <>
            <h1>{profile.name}</h1>
            <nav className="lunex-workspace-tabs" aria-label="Workspace">
              {tabs.map(item => (
                <button key={item} type="button" disabled={busy} className={tab === item ? 'service-primary' : 'service-outline'} aria-current={tab === item ? 'page' : undefined}
                  onClick={() => openTab(item)}>{item}</button>
              ))}
            </nav>
            {tab === 'Overview' && <div className="lunex-metrics">{Object.entries(data.metrics).map(([name, count]) => (
              <article className="service-panel" key={name}><p>{name}</p><strong>{count}</strong></article>
            ))}</div>}
            {tab === 'Activity' && <LunexAnalytics />}
            {tab === 'Overview' && manager && (
              <section className="service-panel mt-4" aria-labelledby="workspace-setup">
                <h2 id="workspace-setup">Set up your receptionist</h2>
                <ol className="lunex-metrics mt-3">
                  {[
                    ['Business setup', 'Add your services, opening hours, and answers to common questions.'],
                    ['Playground', 'Try a conversation privately using your business settings.'],
                    ['Requests', 'Enable your customer link and open the receptionist as a visitor.'],
                  ].map(([destination, description]) => (
                    <li key={destination}>
                      <p className="mb-2">{description}</p>
                      <button type="button" className="service-outline" onClick={() => openTab(destination)}>{destination}</button>
                    </li>
                  ))}
                </ol>
              </section>
            )}
            {tab === 'Business setup' && manager && <form className="service-panel lunex-fields" key={JSON.stringify(profile)}
              onSubmit={(event) => submit(event, '/profile', 'PUT', ({ open_days, closed_dates, ...values }, formData) => {
                const dates = closed_dates.split(/\s+/).filter(Boolean);
                if (dates.length > 90 || dates.some(day => {
                  const parsed = new Date(`${day}T00:00:00Z`);
                  return !/^\d{4}-\d{2}-\d{2}$/.test(day) || day.startsWith('0000')
                    || Number.isNaN(parsed.getTime()) || !parsed.toISOString().startsWith(`${day}T`);
                })) {
                  throw new Error('Enter up to 90 valid closure dates in YYYY-MM-DD format.');
                }
                return {
                  ...values, open_days: formData.getAll('open_days').map(Number), closed_dates: dates,
                  opens: Number(values.opens), closes: Number(values.closes),
                  public_booking: values.public_booking === 'on', booking_minutes: Number(values.booking_minutes),
                  public_chat: values.public_chat === 'on',
                };
              }, () => setChatRevision(value => value + 1))}>
              {fields.map(([name, label, type]) => <label key={name}>{label}<input name={name} defaultValue={profile[name]} required={['name', 'timezone', 'opens', 'closes', 'assistant'].includes(name)} type={type || 'text'} /></label>)}
              <fieldset className="lunex-full lunex-opening-days">
                <legend>Opening days</legend>
                <div>
                  {weekdays.map((day, index) => (
                    <label key={day}>
                      <input type="checkbox" name="open_days" value={index} defaultChecked={(profile.open_days ?? defaultOpenDays).includes(index)} />
                      {day}
                    </label>
                  ))}
                </div>
              </fieldset>
              <label className="lunex-full">Closure dates
                <textarea name="closed_dates" rows={3} maxLength={990} defaultValue={(profile.closed_dates ?? []).join('\n')}
                  placeholder="YYYY-MM-DD (one date per line)" aria-describedby="lunex-closure-help" />
                <small id="lunex-closure-help">Enter dates in the business timezone. Existing appointments stay booked.</small>
              </label>
              <label className="lunex-full">Business knowledge<textarea name="knowledge" rows={6} maxLength={8000} defaultValue={profile.knowledge} placeholder="Services and prices, policies, location, and FAQs" /></label>
              <label>Bookable service<input name="booking_service" required maxLength={100} defaultValue={profile.booking_service ?? 'Consultation'} /></label>
              <label>Booking duration (minutes)<input name="booking_minutes" type="number" min={15} max={120} required defaultValue={profile.booking_minutes ?? 30} /></label>
              <label className="lunex-full"><span><input type="checkbox" name="public_booking" defaultChecked={profile.public_booking ?? false} /> Allow customers with the request link to book directly</span></label>
              <label className="lunex-full"><span><input type="checkbox" name="public_chat" defaultChecked={profile.public_chat ?? false} /> Enable the customer AI receptionist on the request link</span></label>
              <label className="lunex-full">Customer-facing FAQ<textarea name="public_faq" rows={4} maxLength={4000} defaultValue={profile.public_faq ?? ''} placeholder="Only add information customers may see, such as services, public prices, and location." /></label>
              <label className="lunex-full">Public welcome message
                <textarea name="public_welcome" rows={2} maxLength={240} defaultValue={profile.public_welcome ?? ''}
                  placeholder="For example: Welcome. How can we help today?" />
                <small>Shown before a visitor sends their first message.</small>
              </label>
              <label>Reply tone
                <select name="reply_tone" aria-label="Reply tone" defaultValue={profile.reply_tone ?? 'professional'}>
                  <option value="professional">Professional</option>
                  <option value="friendly">Friendly</option>
                  <option value="direct">Direct</option>
                </select>
              </label>
              <label className="lunex-full">Customer callback message
                <textarea name="public_callback_note" rows={2} maxLength={300} defaultValue={profile.public_callback_note ?? ''}
                  placeholder="For example: Our team returns calls during business hours." />
                <small>Shown to visitors in the receptionist’s callback form.</small>
              </label>
              <div><button className="service-primary" disabled={busy}>Save business setup</button></div>
            </form>}
            {tab === 'Requests' && (
              <section className="service-panel">
                <h2>Customer requests</h2>
                {!intake ? <p>{problem ? 'Could not load requests.' : 'Loading requests…'}</p> : (
                  <>
                    {manager && <p>{intake.slug ? 'Customers with the link can send a request. Disabling it revokes this link and keeps existing requests.' : 'Enable a shareable request form for this business.'}</p>}
                    {manager && <div className="lunex-row-actions mt-3">
                      <button className="service-outline" type="button" disabled={busy} onClick={async () => {
                        setBusy(true);
                        setProblem('');
                        try {
                          await lunexRequest('/intake', { method: 'PUT', body: { enabled: !intake.slug } });
                          await loadIntake();
                        } catch (reason) { setProblem(reason.message); }
                        finally { setBusy(false); }
                      }}>{intake.slug ? 'Disable request link' : 'Enable request link'}</button>
                      {intake.slug && <a className="service-outline" href={`/request/${intake.slug}`}>Open request form</a>}
                      {intake.slug && profile.public_chat && <a className="service-outline" href={`/receptionist/${intake.slug}`}>Open receptionist</a>}
                    </div>}
                    {intake.slug && profile.public_chat && (
                      <label className="lunex-fields mt-3">
                        Receptionist embed code
                        <textarea readOnly rows={3} value={`<iframe title="AI receptionist" src="${window.location.origin}/receptionist/${intake.slug}" width="100%" height="640" loading="lazy" sandbox="allow-scripts allow-same-origin allow-forms allow-popups allow-popups-to-escape-sandbox" referrerpolicy="no-referrer"></iframe>`} />
                      </label>
                    )}
                    <div className="lunex-row-actions mt-3" role="group" aria-label="Filter requests">
                      {[
                        ['all', 'All requests'],
                        ['unhandled', 'Needs follow-up'],
                        ['handled', 'Handled'],
                      ].map(([status, label]) => (
                        <button key={status} type="button" className={intake.status === status ? 'service-primary' : 'service-outline'}
                          aria-pressed={intake.status === status} disabled={busy}
                          onClick={() => changeRequestPage(0, [], status)}>{label}</button>
                      ))}
                    </div>
                    <div className="lunex-records">
                      {!intake.requests.length && <p>{{
                        all: 'No requests yet.', unhandled: 'No requests need follow-up.', handled: 'No handled requests yet.',
                      }[intake.status]}</p>}
                      {intake.requests.map(item => (
                        <article className="service-panel" key={item.id}>
                          <div className="min-w-0 break-words"><strong>{item.name}</strong><p>{item.contact} · {formatTime(item.created)}</p><p>{item.details}</p></div>
                          <div className="lunex-row-actions">
                            {item.conversation && <button className="service-outline" disabled={busy} onClick={() => action(
                              `/conversations/${item.conversation}`, 'GET', async response => {
                                setConversation(await response.json());
                                setTab('Conversations');
                              }
                            )}>Read linked chat</button>}
                            {item.lead_id ? (
                              <button className="service-outline" type="button" disabled={busy} onClick={() => action(
                                `/leads/${item.lead_id}`, 'GET', async response => {
                                  const lead = await response.json();
                                  openTab('Leads');
                                  setEditing(lead);
                                }
                              )}>Open existing lead</button>
                            ) : (
                              <button className="service-outline" type="button" disabled={busy} onClick={() => {
                                openTab('Leads');
                                setEditing({ name: item.name, contact: item.contact, notes: item.details, source: 'request' });
                              }}>Create lead</button>
                            )}
                            {item.handled ? <span>Handled</span> : <button className="service-outline" disabled={busy} onClick={() => action(`/intake/requests/${item.id}/handled`, 'PUT', () => loadIntake())}>Mark handled</button>}
                          </div>
                        </article>
                      ))}
                    </div>
                    {(intake.previousOffsets.length > 0 || intake.next_offset !== undefined) && (
                      <nav className="lunex-row-actions mt-3" aria-label="Request pages">
                        <button className="service-outline" type="button" disabled={busy || intake.previousOffsets.length === 0}
                          onClick={() => changeRequestPage(intake.previousOffsets.at(-1), intake.previousOffsets.slice(0, -1))}>
                          Previous page
                        </button>
                        <span role="status">Page {intake.previousOffsets.length + 1}</span>
                        <button className="service-outline" type="button" disabled={busy || intake.next_offset === undefined}
                          onClick={() => changeRequestPage(intake.next_offset, [...intake.previousOffsets, intake.offset])}>
                          Next page
                        </button>
                      </nav>
                    )}
                  </>
                )}
              </section>
            )}
            {tab === 'Leads' && <>
              <form className="service-panel lunex-fields" key={editing?.id || (editing ? 'draft-lead' : 'new-lead')}
                onSubmit={(event) => submit(event, editing?.id ? `/leads/${editing.id}` : '/leads', editing?.id ? 'PUT' : 'POST', null, (form) => { form.reset(); setEditing(null); setLeadSearch(null); setQuery(''); })}>
                {editing && !editing.id && <p className="lunex-full">{editing.source === 'request' ? 'Review the customer request before saving it as a lead.' : 'Review the AI draft and correct missing or inaccurate fields before saving.'}</p>}
                <label>Name<input name="name" defaultValue={editing?.name} required maxLength={100} /></label>
                <label>Email or phone<input name="contact" defaultValue={editing?.contact} required maxLength={150} /></label>
                <label>Service<input name="service" defaultValue={editing?.service} maxLength={160} /></label>
                <label>Status<select aria-label="Status" name="status" defaultValue={editing?.status || 'New'}>{leadStatuses.map(status => <option key={status}>{status}</option>)}</select></label>
                <label className="lunex-full">Notes<textarea name="notes" defaultValue={editing?.notes} rows={2} maxLength={2000} /></label>
                <div><button className="service-primary" disabled={busy}>{editing?.id ? 'Update lead' : 'Add lead'}</button></div>
              </form>
              <div className="lunex-row-actions items-end">
                <form className="lunex-row-actions items-end" onSubmit={findLeads}>
                  <label className="lunex-search">Search all leads<input value={query} maxLength={150} onChange={(event) => setQuery(event.target.value)} /></label>
                  <button className="service-outline" disabled={busy || !query.trim()}>Search</button>
                  {leadSearch && <button className="service-outline" type="button" disabled={busy}
                    onClick={() => { setQuery(''); setLeadSearch(null); }}>Clear search</button>}
                </form>
                {owner && <a className="service-outline mb-[15px]" href={`${apiRoot}/lunex/leads/export`} download>Export leads CSV</a>}
              </div>
              {leadSearch?.more && <p role="status">Showing the first 100 matches. Narrow your search to see fewer results.</p>}
              <div className="lunex-records">{(leadSearch?.leads ?? data.leads).map(lead => (
                <article className="service-panel" key={lead.id}><div><strong>{lead.name}</strong><p>{lead.contact} · {lead.status}</p></div><button className="service-outline" type="button" onClick={() => setEditing(lead)}>Edit</button></article>
              ))}{(leadSearch?.leads ?? data.leads).length === 0 && <p>{leadSearch ? 'No matching leads.' : 'No leads yet.'}</p>}</div>
            </>}
            {tab === 'Appointments' && <>
              <form className="service-panel lunex-fields" key={editing?.id || 'new-appointment'}
                onSubmit={(event) => submit(event, editing ? `/appointments/${editing.id}` : '/appointments', editing ? 'PUT' : 'POST',
                  (values) => ({ ...values, minutes: Number(values.minutes) }), (form) => { form.reset(); setEditing(null); })}>
                <label>Customer name<input name="name" required maxLength={100} defaultValue={editing?.name} /></label>
                <label>Service<input name="service" required maxLength={150} defaultValue={editing?.service} /></label>
                <label>Start ({profile.timezone})<input name="start" type="datetime-local" required defaultValue={localInput(editing?.starts)} /></label>
                <label>Duration (minutes)<input name="minutes" type="number" min={5} max={240} required defaultValue={editing ? (editing.ends - editing.starts) / 60 : 30} /></label>
                <div><button className="service-primary" disabled={busy}>{editing ? 'Reschedule' : 'Book appointment'}</button></div>
              </form>
              <div className="lunex-records">{data.appointments.map(item => (
                <article className="service-panel" key={item.id}>
                  <div><strong>{item.name} · {item.service}</strong><p>{formatTime(item.starts)} · {item.status}</p></div>
                  {item.status === 'confirmed' && <div className="lunex-row-actions"><button className="service-outline" onClick={() => setEditing(item)}>Reschedule</button>
                    <button className="service-outline" disabled={busy} onClick={() => {
                      if (window.confirm('Cancel this appointment?')) action(`/appointments/${item.id}`, 'DELETE', () => { setEditing(null); return load(); });
                    }}>Cancel</button></div>}
                </article>
              ))}{data.appointments.length === 0 && <p>No appointments yet.</p>}</div>
            </>}
            {tab === 'Conversations' && <div className="lunex-records">
              {data.conversations.map(item => <article className="service-panel" key={item.id}><div><strong>{formatTime(item.created)}</strong><p>{item.messages} messages</p></div>
                <div className="lunex-row-actions">
                  <button className="service-outline" disabled={busy} onClick={() => action(`/conversations/${item.id}`, 'GET', async (response) => setConversation(await response.json()))}>Read transcript</button>
                  {owner && <button className="service-outline" disabled={busy} onClick={() => {
                    if (window.confirm('Permanently delete this transcript from the workspace? Linked requests and bookings will remain.')) {
                      action(`/conversations/${item.id}`, 'DELETE', async () => {
                        setConversation(null);
                        await load();
                        setNotice('Conversation deleted.');
                      });
                    }
                  }}>Delete transcript</button>}
                  <button className="service-outline" disabled={busy || !item.messages} onClick={() => action(`/conversations/${item.id}/lead-draft`, 'POST', async (response) => {
                    setEditing(await response.json());
                    setQuery('');
                    setTab('Leads');
                  })}>Draft lead</button>
                </div></article>)}
              {data.conversations.length === 0 && <p>No conversations yet. Start one from the playground.</p>}
              {conversation && <section className="service-panel"><h2>Transcript</h2>{conversation.length === 0 && <p>No messages in this conversation.</p>}{conversation.map((line, index) => <p className="service-message" key={index}><strong>{line.role}: </strong>{line.text}</p>)}</section>}
            </div>}
            {tab === 'Playground' && manager && <section className="service-panel"><h2>Assistant playground</h2><LunexChat key={chatRevision} welcome={profile.public_welcome?.trim()} onComplete={load} /></section>}
            {tab === 'Team' && owner && <LunexTeam />}
            {tab === 'Privacy' && owner && <section className="service-panel">
              <h2>Workspace data</h2>
              <p>Download a JSON copy of your workspace settings, team roster, requests, appointments, leads, and conversations. The export can contain customer information. Keep it private.</p>
              <a className="service-outline mt-3" href={`${apiRoot}/lunex/privacy/export`} download>Export workspace data</a>
              <p className="mt-4">To delete a transcript, open Conversations. Linked requests and bookings stay in the workspace.</p>
              <LunexRetention />
            </section>}
          </>
        )}
      </main>
    </div>
  );
}
