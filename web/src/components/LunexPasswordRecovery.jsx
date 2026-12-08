import { useEffect, useState } from 'react';
import { lunexRequest } from './LunexChat.jsx';
import './landing.css';

export default function LunexPasswordRecovery({ complete }) {
  const [capable, setCapable] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [done, setDone] = useState(false);
  const key = window.location.hash.slice(1);
  const valid = !complete || /^[A-Za-z0-9_-]{32}$/.test(key);

  useEffect(() => {
    const controller = new AbortController();
    lunexRequest('/auth/capabilities', { signal: controller.signal }).then(response => response.json())
      .then(data => { if (!controller.signal.aborted) setCapable(data.password_recovery); })
      .catch(reason => { if (!controller.signal.aborted) setError(reason.message); });
    return () => controller.abort();
  }, []);

  async function submit(event) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    if (complete && values.password !== values.confirm) {
      setError('The passwords do not match.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      await lunexRequest(`/auth/password-reset/${complete ? 'complete' : 'request'}`, {
        method: 'POST', body: complete ? { key, password: values.password } : { email: values.email },
      });
      if (complete) window.history.replaceState(null, '', '/reset-password');
      setDone(true);
    } catch (reason) { setError(reason.message); }
    finally { setBusy(false); }
  }

  return (
    <div className="service-landing lunex-workspace">
      <main className="service-wrap service-section">
        <section className="service-panel lunex-auth">
          <h1>{complete ? 'Set a new password' : 'Recover your account'}</h1>
          {error && <p className="lunex-error" role="alert">{error}</p>}
          {done ? <p role="status">{complete ? 'Password updated. Sign in with your new password.' : 'If an active account uses that email, a private reset link will be sent.'}</p>
            : capable === false ? <p>Password recovery isn’t enabled on this installation.</p>
              : capable === null ? (!error && <p role="status">Checking recovery availability…</p>)
                : !valid ? <p>Open the private reset link from your email.</p>
                  : <form onSubmit={submit}>
                    {complete ? <>
                      <label>New password<input name="password" type="password" autoComplete="new-password" required minLength={12} maxLength={128} /></label>
                      <label>Confirm password<input name="confirm" type="password" autoComplete="new-password" required minLength={12} maxLength={128} /></label>
                    </> : <label>Email<input name="email" type="email" autoComplete="email" required maxLength={254} /></label>}
                    <button className="service-primary" disabled={busy}>{complete ? 'Update password' : 'Send reset link'}</button>
                  </form>}
          <a className="service-outline mt-3" href="/workspace">Back to sign in</a>
        </section>
      </main>
    </div>
  );
}
