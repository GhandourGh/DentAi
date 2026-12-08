import { useEffect, useRef, useState } from 'react';

const root = import.meta.env.VITE_DENTAI_API || '/api';

export async function lunexRequest(path, { method = 'GET', body, signal } = {}) {
  const response = await fetch(`${root}/lunex${path}`, {
    method, signal, credentials: 'same-origin',
    ...(body === undefined ? {} : { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }),
  });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(typeof data?.detail === 'string' ? data.detail : `Request failed (${response.status}).`);
  }
  return response;
}

export function LunexChat({ example, publicLink, welcome, onComplete, onConversationChange, onAction, english = true }) {
  const [lines, setLines] = useState([]);
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const current = useRef(null);
  const session = useRef(null);
  const log = useRef(null);
  const recognition = useRef(null);
  const spoken = useRef(null);
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [voiceStatus, setVoiceStatus] = useState('');
  const language = english ? 'en-US' : 'fr-FR';
  const Recognition = window.SpeechRecognition ?? window.webkitSpeechRecognition;
  const synthesis = window.speechSynthesis;
  const canDictate = example && typeof Recognition?.available === 'function'
    && 'processLocally' in Recognition.prototype;
  const lastReply = lines.at(-1)?.role === 'assistant' ? lines.at(-1).text : '';
  const t = (fr, en) => english ? en : fr;

  useEffect(() => () => current.current?.abort(), []);
  useEffect(() => {
    if (log.current) log.current.scrollTop = log.current.scrollHeight;
  }, [lines]);

  useEffect(() => () => {
    const active = recognition.current;
    recognition.current = null;
    active?.abort();
    if (spoken.current) {
      spoken.current = null;
      synthesis.cancel();
    }
  }, [synthesis]);

  async function dictate() {
    if (recognition.current) {
      const active = recognition.current;
      recognition.current = null;
      active.abort();
      setListening(false);
      return;
    }
    const active = new Recognition();
    recognition.current = active;
    setListening(true);
    setVoiceStatus('');
    try {
      const options = { langs: [language], processLocally: true };
      const availability = await Recognition.available(options);
      if (recognition.current !== active) return;
      if (availability !== 'available') {
        setVoiceStatus(t('La dictée locale est indisponible pour cette langue. Vous pouvez écrire votre message.', 'On-device dictation is unavailable for this language. You can type your message.'));
        recognition.current = null;
        setListening(false);
        return;
      }
      active.lang = language;
      active.processLocally = true;
      active.onresult = ({ results }) => {
        if (recognition.current !== active) return;
        const transcript = results[0]?.[0]?.transcript?.trim();
        if (transcript) {
          setMessage(transcript.slice(0, 1500));
          setVoiceStatus(t('Vérifiez votre message avant de l’envoyer.', 'Review your message before sending.'));
        }
      };
      active.onend = () => {
        if (recognition.current !== active) return;
        recognition.current = null;
        setListening(false);
      };
      active.onerror = () => {
        if (recognition.current !== active) return;
        setVoiceStatus(t('La dictée a échoué. Vous pouvez écrire votre message.', 'Dictation failed. You can type your message.'));
        active.onend();
      };
      active.start();
    } catch {
      if (recognition.current !== active) return;
      recognition.current = null;
      setListening(false);
      setVoiceStatus(t('La dictée est indisponible. Vous pouvez écrire votre message.', 'Dictation is unavailable. You can type your message.'));
    }
  }

  function readReply() {
    if (spoken.current) {
      spoken.current = null;
      synthesis.cancel();
      setSpeaking(false);
      return;
    }
    const voice = synthesis.getVoices().find(item => item.localService && item.lang.slice(0, 2) === language.slice(0, 2));
    if (!voice) {
      setVoiceStatus(t('Aucune voix locale n’est disponible pour cette langue.', 'No on-device voice is available for this language.'));
      return;
    }
    setVoiceStatus('');
    const utterance = new window.SpeechSynthesisUtterance(lastReply);
    utterance.lang = voice.lang;
    utterance.voice = voice;
    spoken.current = utterance;
    setSpeaking(true);
    utterance.onend = () => {
      if (spoken.current !== utterance) return;
      spoken.current = null;
      setSpeaking(false);
    };
    utterance.onerror = () => {
      if (spoken.current !== utterance) return;
      setVoiceStatus(t('La lecture audio a échoué.', 'Reply playback failed.'));
      utterance.onend();
    };
    synthesis.speak(utterance);
  }

  function reset() {
    if (recognition.current) dictate();
    if (spoken.current) readReply();
    setVoiceStatus('');
    current.current?.abort();
    current.current = null;
    session.current = null;
    onConversationChange?.(null);
    setLines([]);
    setMessage('');
    setError('');
    setBusy(false);
  }

  async function send(text) {
    if (!text.trim() || current.current || recognition.current) return;
    if (spoken.current) readReply();
    const controller = new AbortController();
    current.current = controller;
    const prior = lines;
    setMessage('');
    setError('');
    setBusy(true);
    onAction?.(null);
    setLines([...prior, { role: 'user', text }, { role: 'assistant', text: '' }]);
    try {
      if (!session.current) {
        const response = await lunexRequest('/conversations', { method: 'POST', body: { example, public_link: publicLink }, signal: controller.signal });
        const { id } = await response.json();
        if (controller.signal.aborted) return;
        session.current = id;
        onConversationChange?.(id);
      }
      const response = await lunexRequest(`/conversations/${session.current}/messages`, {
        method: 'POST', body: { message: text, public_link: publicLink }, signal: controller.signal,
      });
      const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
      let buffer = '';
      let reply = '';
      let finished = false;
      const cards = [];
      const show = () => setLines([...prior, { role: 'user', text }, { role: 'assistant', text: reply }, ...cards]);
      try {
        while (true) {
          const { value, done } = await reader.read();
          if (done) break;
          buffer += value;
          const events = buffer.split('\n');
          buffer = events.pop();
          for (const line of events) {
            if (!line) continue;
            const event = JSON.parse(line);
            if (event.error) throw new Error(event.error);
            if (event.done) finished = true;
            if (event.action && !controller.signal.aborted) onAction?.(event.action);
            if (event.proposal) {
              cards.push({ role: 'proposal', proposal: event.proposal });
              if (!controller.signal.aborted) show();
            }
            if (event.text) {
              reply += event.text;
              if (!controller.signal.aborted) show();
            }
          }
        }
      } finally {
        await reader.cancel().catch(() => {});
        reader.releaseLock();
      }
      if (!finished) throw new Error(t('Réponse interrompue. Réessayez.', 'The reply was interrupted. Try again.'));
      if (!controller.signal.aborted) onComplete?.();
    } catch (reason) {
      if (!controller.signal.aborted) {
        setError(reason.message);
        setLines(prior);
        setMessage(text);
      }
    } finally {
      if (current.current === controller) {
        current.current = null;
        setBusy(false);
      }
    }
  }

  return (
    <div className="lunex-chat">
      <div className="lunex-chat-log" ref={log} role="log" aria-label={t('Conversation', 'Conversation')} aria-live={busy ? 'off' : 'polite'}>
        {lines.length === 0 && (
          <div className="lunex-chat-empty">
            {welcome && <p className="font-semibold">{welcome}</p>}
            <p>{publicLink
              ? t('Posez une question à l’assistant IA. Évitez les informations sensibles.', 'Ask the AI receptionist a question. Please leave out sensitive information.')
              : t('Posez une question à l’assistant IA. Utilisez des informations fictives.', 'Ask the AI receptionist a question. Use fictional information in the demo.')}</p>
            <div className="lunex-chat-suggestions">
              {[t('Quels sont vos horaires ?', 'What are your opening hours?'), t('Quels services proposez-vous ?', 'What services do you offer?')].map(text => (
                <button className="service-outline" type="button" key={text} onClick={() => send(text)}>{text}</button>
              ))}
            </div>
          </div>
        )}
        {lines.map(({ role, text, proposal }, index) => role === 'proposal' ? (
          <BookingProposal key={proposal.id} proposal={proposal} publicLink={publicLink} conversation={session.current} english={!proposal.french} />
        ) : (
          <div key={index} className={`service-message${role === 'user' ? ' service-message-caller' : ''}`}>
            <strong>{role === 'user' ? t('Vous', 'You') : 'Lunex.ai'}</strong>
            <p>{text || t('Réponse en cours…', 'Working on a reply…')}</p>
          </div>
        ))}
      </div>
      {error && <p className="lunex-error" role="alert">{error}</p>}
      <form className="lunex-chat-compose" onSubmit={(event) => { event.preventDefault(); send(message); }}>
        <input aria-label={t('Votre message', 'Your message')} value={message} onChange={(event) => setMessage(event.target.value)} maxLength={1500} placeholder={t('Écrivez votre message…', 'Write a message…')} />
        <button className="service-primary" disabled={busy || listening || !message.trim()}>{t('Envoyer', 'Send')}</button>
        <button className="service-outline" type="button" onClick={reset}>{t('Réinitialiser', 'Reset')}</button>
      </form>
      {example && (canDictate || synthesis) && (
        <div className="lunex-chat-suggestions">
          {canDictate && <button className="service-outline" type="button" disabled={busy || speaking} onClick={dictate}>
            {listening ? t('Arrêter la dictée', 'Stop dictation') : t('Dicter un message', 'Dictate a message')}
          </button>}
          {synthesis && lastReply && <button className="service-outline" type="button" disabled={busy || listening} onClick={readReply}>
            {speaking ? t('Arrêter la lecture', 'Stop playback') : t('Écouter la réponse', 'Read reply aloud')}
          </button>}
          <span>{t('Voix dans le navigateur', 'Browser voice')}</span>
        </div>
      )}
      {voiceStatus && <p role="status">{voiceStatus}</p>}
    </div>
  );
}

function BookingProposal({ proposal, publicLink, conversation, english }) {
  const [state, setState] = useState('ready');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const t = (fr, en) => english ? en : fr;
  const when = new Intl.DateTimeFormat(english ? 'en-GB' : 'fr-FR', {
    weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit', timeZone: proposal.timezone,
  }).format(new Date(proposal.starts * 1000));

  async function confirm() {
    setState('saving');
    setError('');
    try {
      const response = await lunexRequest(`/intake/public/${publicLink}/agent-bookings`, {
        method: 'POST', body: { proposal: proposal.id, conversation },
      });
      setResult(await response.json());
      setState('booked');
    } catch (reason) {
      setError(reason.message);
      setState('ready');
    }
  }

  return (
    <div className="service-message lunex-proposal" role="group" aria-label={t('Confirmation du rendez-vous', 'Booking confirmation')}>
      <strong>{state === 'booked' ? t('Rendez-vous confirmé', 'Appointment confirmed') : t('À confirmer', 'Please confirm')}</strong>
      <p>{proposal.service} · {when} ({proposal.timezone})<br />{proposal.name}</p>
      {state === 'booked' ? (
        <p>
          {t('Référence', 'Reference')}: <span className="break-all">{result.reference}</span>{' '}
          <a href={`/manage-booking#${result.management_key}`} target="_blank" rel="noreferrer">
            {t('Gérer le rendez-vous', 'Manage appointment')}
          </a>
        </p>
      ) : (
        <button type="button" className="service-primary" disabled={state === 'saving'} onClick={confirm}>
          {state === 'saving' ? t('Confirmation…', 'Confirming…') : t('Confirmer le rendez-vous', 'Confirm booking')}
        </button>
      )}
      {error && <p className="lunex-error" role="alert">{error}</p>}
    </div>
  );
}
