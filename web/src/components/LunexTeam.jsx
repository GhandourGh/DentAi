import { useState, useEffect } from 'react';
import { lunexRequest } from './LunexChat.jsx';

export default function LunexTeam() {
  const [team, setTeam] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [invite, setInvite] = useState(null);

  async function load() {
    const response = await lunexRequest('/team');
    setTeam(await response.json());
  }

  useEffect(() => { load().catch(reason => setError(reason.message)); }, []);

  async function change(path, method, body, after) {
    setBusy(true);
    setError('');
    try {
      const response = await lunexRequest(path, { method, body });
      if (after) after(await response.json());
      await load();
    } catch (reason) { setError(reason.message); }
    finally { setBusy(false); }
  }

  return (
    <section className="service-panel">
      <h2>Team access</h2>
      <p>Admins manage business settings and the public receptionist. Staff handle customer requests, leads, appointments, and conversations. Only the owner manages team access and exports leads.</p>
      {error && <p className="lunex-error" role="alert">{error}</p>}
      <form className="lunex-fields mt-4" onSubmit={(event) => {
        event.preventDefault();
        const form = event.currentTarget;
        const body = Object.fromEntries(new FormData(form));
        setInvite(null);
        change('/team/invites', 'POST', body, created => {
          setInvite({ ...created, email: body.email });
          form.reset();
        });
      }}>
        <label>Email<input name="email" type="email" required maxLength={254} /></label>
        <label>Role<select name="role" defaultValue="staff"><option value="staff">Staff</option><option value="admin">Admin</option></select></label>
        <div className="self-end"><button className="service-primary" disabled={busy}>Create invitation</button></div>
      </form>
      {invite && (
        <label className="lunex-fields mt-4">
          Share this private link with {invite.email}. It expires in 24 hours and is not emailed automatically.
          <textarea readOnly rows={2} value={`${window.location.origin}/join-team#${invite.key}`} />
        </label>
      )}
      {!team && !error && <p role="status">Loading team…</p>}
      {team && (
        <>
          <div className="lunex-records">
            <h3>Pending invitations</h3>
            {!team.invites.length && <p>No pending invitations.</p>}
            {team.invites.map(item => (
              <article className="service-panel" key={item.id}>
                <p>{item.email} · {item.role}</p>
                <button className="service-outline" disabled={busy} onClick={() => change(`/team/invites/${item.id}`, 'DELETE', undefined, () => {
                  if (invite?.email.toLowerCase() === item.email) setInvite(null);
                })}>Revoke invitation</button>
              </article>
            ))}
          </div>
          <div className="lunex-records">
            <h3>Team members</h3>
            {!team.members.length && <p>No team members yet.</p>}
            {team.members.map(item => (
              <article className="service-panel" key={item.id}>
                <p>{item.email} · {item.role}{item.disabled ? ' · Access removed' : ''}</p>
                {item.disabled ? (
                  <button className="service-outline" disabled={busy} onClick={() => change(`/team/members/${item.id}/restore`, 'POST')}>Restore access</button>
                ) : (
                  <div className="lunex-row-actions">
                    <button className="service-outline" disabled={busy} onClick={() => change(`/team/members/${item.id}`, 'PUT', {
                      role: item.role === 'admin' ? 'staff' : 'admin',
                    })}>{item.role === 'admin' ? 'Change to staff' : 'Change to admin'}</button>
                    <button className="service-outline" disabled={busy} onClick={() => {
                      if (window.confirm(`Remove workspace access for ${item.email}?`)) change(`/team/members/${item.id}`, 'DELETE');
                    }}>Remove access</button>
                  </div>
                )}
              </article>
            ))}
          </div>
        </>
      )}
    </section>
  );
}
