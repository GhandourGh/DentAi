import { useEffect, useState } from 'react';
import { lunexRequest } from './LunexChat.jsx';

export default function LunexRetention() {
  const [days, setDays] = useState('');
  const [saved, setSaved] = useState(undefined);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState('');
  const [notice, setNotice] = useState('');

  useEffect(() => {
    const controller = new AbortController();
    lunexRequest('/privacy/retention', { signal: controller.signal }).then(response => response.json())
      .then(data => {
        if (controller.signal.aborted) return;
        setDays(data.days ?? '');
        setSaved(data.days);
      }).catch(reason => {
        if (!controller.signal.aborted) setProblem(reason.message);
      });
    return () => controller.abort();
  }, []);

  async function submit(event) {
    event.preventDefault();
    if (busy) return;
    const value = days === '' ? null : Number(days);
    if (value !== null && !window.confirm(`Automatically delete customer web chats older than ${value} days? This includes existing chats. Requests and bookings are kept.`)) return;
    setBusy(true);
    setProblem('');
    setNotice('');
    try {
      await lunexRequest('/privacy/retention', { method: 'PUT', body: { days: value } });
      setSaved(value);
      setNotice(value === null ? 'Automatic transcript deletion is off.' : 'Transcript retention saved.');
    } catch (reason) { setProblem(reason.message); }
    finally { setBusy(false); }
  }

  return (
    <div className="mt-6">
      <h3>Public chat retention</h3>
      <p>Set how long to keep customer web chats. Leave the field blank to turn automatic deletion off. Linked records, private playground chats, and backups are outside this policy.</p>
      {problem && <p className="lunex-error" role="alert">{problem}</p>}
      {notice && <p role="status">{notice}</p>}
      {saved !== undefined && <form className="lunex-fields mt-3" onSubmit={submit}>
        <label>Keep public chats for (days)<input type="number" min={7} max={365} value={days} placeholder="Off" onChange={event => setDays(event.target.value)} /></label>
        <div className="self-end"><button className="service-primary" disabled={busy || (days === '' ? null : Number(days)) === saved}>Save retention</button></div>
      </form>}
    </div>
  );
}
