import { useEffect, useState } from 'react';
import { lunexRequest } from './LunexChat.jsx';
import LunexCalendarDownload from './LunexCalendarDownload.jsx';
import './landing.css';

export default function LunexIntake({ slug }) {
  const [business, setBusiness] = useState(null);
  const [error, setError] = useState('');
  const endpoint = `/intake/public/${slug}`;

  useEffect(() => {
    const controller = new AbortController();
    lunexRequest(endpoint, { signal: controller.signal }).then(response => response.json())
      .then(data => { if (!controller.signal.aborted) setBusiness(data); }).catch(reason => {
        if (!controller.signal.aborted) setError(reason.message);
      });
    return () => controller.abort();
  }, [endpoint]);

  return (
    <div className="service-landing lunex-workspace">
      <main className="service-wrap service-section">
        <section className="service-panel lunex-auth">
          <h1>{business ? `Contact ${business.name}` : 'Customer request'}</h1>
          {error && <p className="lunex-error" role="alert">{error}</p>}
          {!business && !error && <p role="status">Loading request form…</p>}
          {business?.chat && <a className="service-outline mb-4" href={`/receptionist/${slug}`}>Chat with the AI receptionist</a>}
          {business && <LunexIntakeForms slug={slug} business={business} />}
        </section>
      </main>
    </div>
  );
}

export function LunexIntakeForms({ slug, business, embedded = false, bookingRequested = false, conversation }) {
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [received, setReceived] = useState(false);
  const [slots, setSlots] = useState(null);
  const [starts, setStarts] = useState('');
  const [slotRequest, setSlotRequest] = useState(0);
  const [loadingSlots, setLoadingSlots] = useState(false);
  const [confirmation, setConfirmation] = useState(null);
  const endpoint = `/intake/public/${slug}`;
  const displayTime = (starts, timezone) => new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium', timeStyle: 'short', timeZone: timezone,
  }).format(starts * 1000);

  useEffect(() => {
    if (!bookingRequested && slotRequest === 0) return;
    const controller = new AbortController();
    setLoadingSlots(true);
    setError('');
    lunexRequest(`${endpoint}/slots`, { signal: controller.signal })
      .then(response => response.json())
      .then(({ slots: available }) => {
        if (controller.signal.aborted) return;
        setSlots(available);
        setStarts(selected => available.includes(Number(selected)) ? selected : '');
      })
      .catch(reason => {
        if (!controller.signal.aborted) setError(reason.message);
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoadingSlots(false);
      });
    return () => controller.abort();
  }, [bookingRequested, endpoint, slotRequest]);

  const days = new Map();
  if (slots?.length) {
    const dayLabel = new Intl.DateTimeFormat(undefined, {
      weekday: 'long', month: 'long', day: 'numeric', timeZone: business.booking.timezone,
    });
    for (const slot of slots) {
      const day = dayLabel.format(slot * 1000);
      if (!days.has(day)) days.set(day, []);
      days.get(day).push(slot);
    }
  }

  async function book(event) {
    event.preventDefault();
    if (busy || loadingSlots) return;
    const body = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setError('');
    try {
      const response = await lunexRequest(`${endpoint}/bookings`, { method: 'POST', body: {
        ...body, conversation, starts: Number(body.starts), service: business.booking.service, minutes: business.booking.minutes,
      } });
      setConfirmation(await response.json());
    } catch (reason) { setError(reason.message); }
    finally { setBusy(false); }
  }

  async function send(event) {
    event.preventDefault();
    if (busy) return;
    const body = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setError('');
    try {
      await lunexRequest(endpoint, { method: 'POST', body: { ...body, conversation } });
      setReceived(true);
    } catch (reason) { setError(reason.message); }
    finally { setBusy(false); }
  }

  return (
    <>
      {error && <p className="lunex-error" role="alert">{error}</p>}
      {confirmation ? (
        <div role="status">
          <h2>Appointment confirmed</h2>
          <p>{confirmation.service} · {displayTime(confirmation.starts, confirmation.timezone)} ({confirmation.timezone})</p>
          <p>Reference: <strong className="break-all">{confirmation.reference}</strong></p>
          <div className="lunex-row-actions my-3">
            <a className="service-outline" href={`/manage-booking#${confirmation.management_key}`}
            target={embedded ? '_blank' : undefined} rel={embedded ? 'noopener noreferrer' : undefined}>
            {embedded ? 'Manage appointment (opens in a new tab)' : 'Manage appointment'}
            </a>
            {!embedded && <LunexCalendarDownload appointment={confirmation} />}
          </div>
          <p>Save the private management link. Anyone with it can reschedule or cancel this appointment.</p>
        </div>
      ) : received ? <p role="status">Request received. The business can follow up using your contact details. No appointment has been booked.</p> : (
        <>
        {business.booking && (
              <section className="mb-6" data-intake="booking">
                <h2 tabIndex={-1}>Book {business.booking.service}</h2>
            <p>{business.booking.minutes} minutes · {business.booking.timezone}</p>
            <button type="button" className="service-outline my-3" disabled={busy || loadingSlots} onClick={() => setSlotRequest(count => count + 1)}>{loadingSlots ? 'Loading available times…' : slots ? 'Refresh available times' : 'Show available times'}</button>
            {slots?.length === 0 && <p>No times are available in the next 14 days. Send a request below instead.</p>}
            {!!slots?.length && (
              <form onSubmit={book}>
                <label>Available times<select name="starts" required value={starts} onChange={event => setStarts(event.target.value)}>
                  <option value="" disabled>Choose a time</option>
                  {Array.from(days, ([day, times]) => (
                    <optgroup key={day} label={day}>
                      {times.map(start => <option key={start} value={start}>{displayTime(start, business.booking.timezone)}</option>)}
                    </optgroup>
                  ))}
                </select></label>
                <label>Name<input name="name" autoComplete="name" required maxLength={100} /></label>
                <label>Email or phone<input name="contact" required maxLength={150} /></label>
                <button className="service-primary" disabled={busy || loadingSlots}>Confirm booking</button>
              </form>
            )}
          </section>
        )}
            <form onSubmit={send} data-intake="request">
              <h2 tabIndex={-1}>{embedded ? 'Request a callback' : 'Send a request'}</h2>
          {embedded && business.callback_note && <p>{business.callback_note}</p>}
          <p>Share your contact details and what you need. Please leave out sensitive information.</p>
          <label>Name<input name="name" autoComplete="name" required maxLength={100} /></label>
          <label>Email or phone<input name="contact" required maxLength={150} /></label>
          <label>Your request<textarea name="details" required rows={4} maxLength={1000} /></label>
          <button className="service-primary" disabled={busy}>{busy ? 'Sending…' : 'Send request'}</button>
        </form>
        </>
      )}
    </>
  );
}
