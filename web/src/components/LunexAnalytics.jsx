import { useEffect, useState } from 'react';
import { lunexRequest } from './LunexChat.jsx';

export default function LunexAnalytics() {
  const [days, setDays] = useState(30);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    const controller = new AbortController();
    lunexRequest(`/analytics?days=${days}`, { signal: controller.signal })
      .then(response => response.json())
      .then(data => { if (!controller.signal.aborted) setResult(data); })
      .catch(reason => { if (!controller.signal.aborted) setError(reason.message); });
    return () => controller.abort();
  }, [days]);

  const metrics = result && [
    ['Conversations', result.conversations],
    ['Captured leads', result.leads],
    ['Leads now qualified or further along', result.qualified_or_later],
    ['Confirmed online bookings', result.online_bookings],
  ];
  const seconds = value => new Intl.NumberFormat(undefined, {
    style: 'unit', unit: 'second', maximumFractionDigits: 2,
  }).format(value / 1000);
  const peak = result && Math.max(1, ...result.daily.map(day => day.conversations));
  const conversion = result?.web_conversations
    ? new Intl.NumberFormat(undefined, { style: 'percent', maximumFractionDigits: 1 })
      .format(result.web_conversations_with_booking / result.web_conversations)
    : null;

  return (
    <section className="service-panel lunex-auth">
      <h2>Customer activity</h2>
      <label className="lunex-search">Reporting period
        <select aria-label="Reporting period" value={days} onChange={event => {
          setResult(null);
          setError('');
          setDays(Number(event.target.value));
        }}>
          {[7, 30, 90].map(value => <option key={value} value={value}>Last {value} days</option>)}
        </select>
      </label>
      {error && <p className="lunex-error" role="alert">{error}</p>}
      {!result && !error && <p role="status">Loading activity…</p>}
      {result && (
        <>
          <dl className="lunex-metrics my-4">{metrics.map(([label, count]) => (
            <div key={label} className="service-panel"><dt>{label}</dt><dd><strong>{count}</strong></dd></div>
          ))}</dl>
          <h3>Daily conversations</h3>
          <p>Dates use the business timezone ({result.timezone}).</p>
          {result.conversations > 0 ? (
            <div className="lunex-activity-chart" aria-hidden="true">
              {result.daily.map(day => <span key={day.date} title={`${day.date}: ${day.conversations}`}
                style={{ height: `${day.conversations / peak * 100}%` }} />)}
            </div>
          ) : <p>No conversations in this period.</p>}
          <details className="my-4">
            <summary>Show daily counts</summary>
            <table><thead><tr><th scope="col">Date</th><th scope="col">Conversations</th></tr></thead>
              <tbody>{result.daily.map(day => <tr key={day.date}><th scope="row">{day.date}</th><td>{day.conversations}</td></tr>)}</tbody>
            </table>
          </details>
          <h3>Web chat response times</h3>
          {result.reply_timing.timed_replies > 0 ? (
            <p>{seconds(result.reply_timing.first_text_ms)} to first text and {seconds(result.reply_timing.total_ms)} to complete, on average across {result.reply_timing.timed_replies} measured replies.</p>
          ) : <p>No measured customer replies in this period.</p>}
          <h3>Web chat booking conversion</h3>
          <p>{conversion === null
            ? 'No customer web chats started in this period.'
            : `${conversion} · ${result.web_conversations_with_booking} of ${result.web_conversations} web chats started in this period are linked to a confirmed booking.`}</p>
        </>
      )}
    </section>
  );
}
