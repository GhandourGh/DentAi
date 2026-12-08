import { useState } from 'react';
import { lunexRequest } from './LunexChat.jsx';
import './landing.css';

export default function LunexJoinTeam() {
  const [key] = useState(() => window.location.hash.slice(1));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const valid = /^[A-Za-z0-9_-]{32}$/.test(key);

  async function join(event) {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      const body = Object.fromEntries(new FormData(event.currentTarget));
      await lunexRequest('/team/join', { method: 'POST', body: { ...body, key } });
      window.location.replace('/workspace');
    } catch (reason) {
      setError(reason.message);
      setBusy(false);
    }
  }

  return (
    <div className="service-landing lunex-workspace">
      <main className="service-wrap service-section">
        <section className="service-panel lunex-auth">
          <h1>Join a Lunex.ai workspace</h1>
          {error && <p role="alert" className="lunex-error">{error}</p>}
          {valid ? (
            <form onSubmit={join}>
              <p>Use the email your workspace owner invited. Joining will sign you into the new account.</p>
              <label>Email<input name="email" type="email" autoComplete="email" required maxLength={254} /></label>
              <label>Password<input name="password" type="password" autoComplete="new-password" required minLength={12} maxLength={128} /></label>
              <button className="service-primary" disabled={busy}>{busy ? 'Joining…' : 'Join workspace'}</button>
            </form>
          ) : <p>Open the private invitation link shared by the workspace owner.</p>}
        </section>
      </main>
    </div>
  );
}
