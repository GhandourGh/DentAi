import { useEffect, useState } from 'react';
import { lunexRequest } from './LunexChat.jsx';
import LunexCalendarDownload from './LunexCalendarDownload.jsx';
import './landing.css';

function formatTime(starts, timeZone) {
  return new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short', timeZone }).format(starts * 1000);
}

export default function LunexBooking() {
  const [key] = useState(() => window.location.hash.slice(1));
  const [appointment, setAppointment] = useState(null);
  const [slots, setSlots] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [confirmCancel, setConfirmCancel] = useState(false);

  async function run(action, fields, onSuccess) {
    setBusy(true);
    setError('');
    setNotice('');
    try {
      const response = await lunexRequest(`/booking-management/${action}`, { method: 'POST', body: { key, ...fields } });
      onSuccess(await response.json());
    } catch (reason) { setError(reason.message); }
    finally { setBusy(false); }
  }

  useEffect(() => {
    if (!/^[A-Za-z0-9_-]{32}$/.test(key)) {
      setError('Open the private management link from your booking confirmation.');
      return;
    }
    const controller = new AbortController();
    lunexRequest('/booking-management/view', {
      method: 'POST', body: { key }, signal: controller.signal,
    }).then(response => response.json()).then(setAppointment).catch(reason => {
      if (!controller.signal.aborted) setError(reason.message);
    });
    return () => controller.abort();
  }, [key]);

  function change(starts) {
    run('change', { starts, expected_starts: appointment.starts }, updated => {
      setAppointment(updated);
      setSlots(null);
      setConfirmCancel(false);
      setNotice(starts === null ? 'Appointment cancelled.' : 'Appointment rescheduled.');
    });
  }

  return (
    <div className="service-landing lunex-workspace">
      <main className="service-wrap service-section">
        <section className="service-panel lunex-auth">
          <h1>Manage appointment</h1>
          {error && <p className="lunex-error" role="alert">{error}</p>}
          {notice && <p role="status">{notice}</p>}
          {!appointment && !error && <p role="status">Loading appointment…</p>}
          {appointment && (
            <>
              <p><strong>{appointment.service}</strong></p>
              <p>{formatTime(appointment.starts, appointment.timezone)} ({appointment.timezone})</p>
              <p>Reference: <strong className="break-all">{appointment.reference}</strong></p>
              <p>Status: {appointment.status === 'cancelled' ? 'Cancelled' : 'Confirmed'}</p>
              {appointment.status === 'confirmed' && (
                <div className="lunex-row-actions my-3"><LunexCalendarDownload appointment={appointment} /></div>
              )}
              {appointment.changeable && (
                <div className="lunex-row-actions my-3">
                  <button type="button" className="service-outline" disabled={busy} onClick={() => run('slots', {}, data => {
                    setSlots(data.slots);
                    setConfirmCancel(false);
                  })}>Show other times</button>
                  <button type="button" className="service-outline" disabled={busy} onClick={() => {
                    setConfirmCancel(true);
                    setSlots(null);
                  }}>Cancel appointment</button>
                </div>
              )}
              {error && <button type="button" className="service-outline my-3" disabled={busy} onClick={() => run('view', {}, updated => {
                setAppointment(updated);
                setSlots(null);
                setConfirmCancel(false);
              })}>Reload appointment</button>}
              {appointment.changeable && confirmCancel && (
                <div>
                  <p>This will release your slot. Do you want to cancel?</p>
                  <div className="lunex-row-actions my-3">
                    <button type="button" className="service-primary" disabled={busy} onClick={() => change(null)}>Confirm cancellation</button>
                    <button type="button" className="service-outline" disabled={busy} onClick={() => setConfirmCancel(false)}>Keep appointment</button>
                  </div>
                </div>
              )}
              {appointment.changeable && slots?.length === 0 && <p>No other times are available in the next 14 days.</p>}
              {appointment.changeable && !!slots?.length && (
                <form key={slots.join(',')} onSubmit={event => {
                  event.preventDefault();
                  change(Number(new FormData(event.currentTarget).get('starts')));
                }}>
                  <label>New time<select name="starts" required defaultValue="">
                    <option value="" disabled>Choose a time</option>
                    {slots.map(start => <option key={start} value={start}>{formatTime(start, appointment.timezone)}</option>)}
                  </select></label>
                  <button className="service-primary" disabled={busy}>Confirm new time</button>
                </form>
              )}
            </>
          )}
        </section>
      </main>
    </div>
  );
}
