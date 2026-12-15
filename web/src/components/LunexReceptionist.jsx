import { useEffect, useRef, useState } from 'react';
import { LunexChat, lunexRequest } from './LunexChat.jsx';
import { LunexIntakeForms } from './LunexIntake.jsx';
import './landing.css';

export default function LunexReceptionist({ slug }) {
  const [business, setBusiness] = useState(null);
  const [error, setError] = useState('');
  const [conversation, setConversation] = useState(null);
  const [suggestion, setSuggestion] = useState(null);
  const [bookingRequested, setBookingRequested] = useState(false);
  const intake = useRef(null);

  function openForm(action) {
    intake.current.open = true;
    if (action === 'booking') setBookingRequested(true);
    const heading = intake.current.querySelector(`[data-intake="${action}"] h2`);
    heading?.focus();
    setSuggestion(null);
  }
  useEffect(() => {
    const controller = new AbortController();
    lunexRequest(`/intake/public/${slug}`, { signal: controller.signal })
      .then(response => response.json())
      .then(data => {
        if (controller.signal.aborted) return;
        if (data.chat) setBusiness(data);
        else setError('This receptionist is unavailable.');
      })
      .catch(reason => {
        if (!controller.signal.aborted) setError(reason.message);
      });
    return () => controller.abort();
  }, [slug]);

  return (
    <div className="service-landing lunex-workspace">
      <main className="p-3 sm:p-5">
        <section className="service-panel">
          <h1>{business ? `${business.name} receptionist` : 'AI receptionist'}</h1>
          {error && <p className="lunex-error" role="alert">{error}</p>}
          {!business && !error && <p role="status">Loading receptionist…</p>}
          {business && (
            <>
              <p className="mb-3">You’re chatting with an AI assistant. The business can review this conversation.</p>
              <LunexChat publicLink={slug} welcome={business.welcome} onConversationChange={id => { setConversation(id); setSuggestion(null); }}
                onAction={action => {
                  setSuggestion(action ? (action === 'booking' && business.booking ? 'booking' : 'request') : null);
                }} />
              <div className="lunex-row-actions mt-3">
                {suggestion === 'booking' && (
                  <button type="button" className="service-primary" onClick={() => openForm('booking')}>
                    Choose an appointment time
                  </button>
                )}
                <button type="button" className={suggestion === 'request' ? 'service-primary' : 'service-outline'}
                  onClick={() => openForm('request')}>Request a callback</button>
              </div>
              <details ref={intake} className="mt-4">
                <summary className="cursor-pointer font-semibold">
                  {business.booking ? 'Book an appointment or send a request' : 'Send a request to the business'}
                </summary>
                <div className="lunex-auth mt-4">
                  {conversation && <p className="mb-3">If you send a request or book, staff can view this chat alongside it.</p>}
                  <LunexIntakeForms slug={slug} business={business} embedded bookingRequested={bookingRequested} conversation={conversation ?? undefined} />
                </div>
              </details>
            </>
          )}
        </section>
      </main>
    </div>
  );
}
