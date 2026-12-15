import { useEffect, useRef, useState } from 'react';
import { ArrowUpRight, AudioLines, CalendarDays, ChevronDown, ChevronLeft, ChevronRight, ClipboardList, Languages, MessageCircle, Mic, Phone, Users, X } from 'lucide-react';
import { HeroEqualizer } from './HeroEqualizer.jsx';
import { LunexChat } from './LunexChat.jsx';
import './landing.css';

const brand = import.meta.env.VITE_DENTAI_BRAND || 'NEXU';
const WHATSAPP_DEMO_URL = 'https://api.whatsapp.com/message/UXO4H74EK3VXP1?autoload=1&app_absent=0';
const sectors = [
  ['Déménagement', 'Moving companies'],
  ['Garages', 'Auto repair'],
  ['Services à domicile', 'Home services'],
  ['Immobilier', 'Real estate'],
  ['Lieux de réception', 'Wedding venues'],
  ['Autres services', 'Other services'],
];

function Capabilities({ t }) {
  const rail = useRef(null);
  const [active, setActive] = useState(-1);
  const cards = [
    [Phone, t('Toujours disponible', 'Always available'), '24/7', t('Accueil téléphonique IA', 'AI call answering')],
    [Users, t('Chaque opportunité', 'Every opportunity'), t('Capture de prospects', 'Lead Capture'), t('Transformez les appels en clients', 'Turn callers into customers')],
    [CalendarDays, t('Planification simplifiée', 'Effortless scheduling'), t('Réservation intelligente', 'Smart Booking'), t('Collecte des disponibilités', 'Capture preferred times')],
    [Languages, t('Sans barrière de langue', 'No language barriers'), t('Multilingue', 'Multilingual'), t('Conversations naturelles', 'Natural conversations')],
  ];

  function move(direction) {
    const track = rail.current;
    const items = Array.from(track.children);
    const scrollable = track.scrollWidth > track.clientWidth + 1;
    const lastOffset = track.scrollWidth - track.clientWidth;
    const index = scrollable
      ? track.scrollLeft >= lastOffset - 2 ? items.length - 1
        : items.reduce((nearest, item, i) => Math.abs(item.offsetLeft - track.scrollLeft) < Math.abs(items[nearest].offsetLeft - track.scrollLeft) ? i : nearest, 0)
      : active;
    const next = index < 0 ? (direction > 0 ? 0 : items.length - 1) : (index + direction + items.length) % items.length;
    setActive(next);
    if (scrollable) track.scrollTo({ left: items[next].offsetLeft, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
  }

  return (
    <section className="service-capabilities" id="features" aria-labelledby="capabilities-title">
      <div className="service-wrap service-section">
        <div className="service-capabilities-head">
          <h2 id="capabilities-title">{t('Ne manquez aucun appel.', 'Never miss a call.')}<br />{t('Ne laissez passer aucune opportunité.', 'Never miss an opportunity.')}</h2>
          <div className="service-capabilities-controls">
            <button type="button" onClick={() => move(-1)} aria-label={t('Fonctionnalité précédente', 'Previous capability')}><ChevronLeft size={20} aria-hidden="true" /></button>
            <button type="button" onClick={() => move(1)} aria-label={t('Fonctionnalité suivante', 'Next capability')}><ChevronRight size={20} aria-hidden="true" /></button>
          </div>
        </div>
        <ul className="service-capabilities-rail" ref={rail}>
          {cards.map(([Icon, kicker, title, detail], i) => (
            <li className="service-capability" key={title} data-active={active === i}>
              <span className="service-capability-corners" aria-hidden="true" />
              <p>{kicker}</p>
              <div><Icon className="service-capability-icon" strokeWidth={1.5} aria-hidden="true" /><h3>{title}</h3></div>
              <p>{detail}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

function CallWorkflow({ t }) {
  const cards = [
    [AudioLines, t('Accueil vocal naturel', 'Natural voice answering'), t('NEXU répond avec les informations de votre entreprise et demande ce dont le client a besoin.', 'NEXU answers using your business information and asks what the caller needs.')],
    [Phone, t('Répondez même quand vous êtes occupé', 'Answer while you’re busy'), t('Prenez les appels pendant vos interventions, après la fermeture ou quand votre équipe est déjà en ligne.', 'Cover calls while you’re on a job, after hours, or when your team is already on the phone.')],
    [Users, t('Recueillez les bons détails', 'Capture qualified leads'), t('Recueillez les coordonnées, le service recherché et les détails utiles pour préparer un devis ou un rappel.', 'Collect contact details, the service requested, and the context your team needs to quote or call back.')],
    [CalendarDays, t('Facilitez la prise de rendez-vous', 'Collect appointment requests'), t('Notez les disponibilités du client pour que votre équipe puisse confirmer un créneau.', 'Capture the caller’s preferred times so your team can confirm an appointment.')],
    [ClipboardList, t('Transmettez le contexte', 'Hand off with context'), t('Donnez à votre équipe un résumé de l’appel et la prochaine action à effectuer.', 'Give your team a call summary and a clear next step before they pick up the phone.')],
  ];

  return (
    <section className="service-call-workflow" aria-labelledby="call-workflow-title">
      <div className="service-wrap service-section service-call-grid">
        <div className="service-call-intro">
          <h2 id="call-workflow-title">{t('De chaque appel à la prochaine action.', 'Give every call a next step.')}</h2>
          <p>{t('Découvrez le parcours prévu pour les appels, du premier bonjour au rappel.', 'Preview the planned phone workflow, from the first hello to the callback.')}</p>
        </div>
        {cards.map(([Icon, title, copy], i) => (
          <article className="service-call-card" key={title} data-warm={i === 0 || i === 2}>
            <span className="service-call-icon"><Icon size={28} strokeWidth={1.7} aria-hidden="true" /></span>
            <h3>{title}</h3>
            <p>{copy}</p>
          </article>
        ))}
      </div>
    </section>
  );
}

function Industries({ t, onPick }) {
  const [expanded, setExpanded] = useState(false);
  const photos = ['industry-moving.jpg', 'industry-garage.jpg', 'industry-home.jpg', 'industry-realty.jpg', 'industry-wedding.jpg', 'service-team.jpg'];
  const card = (i) => (
    <a className="service-industry-card" href={WHATSAPP_DEMO_URL} onClick={() => onPick(i)}>
      <img src={`/${photos[i]}`} alt="" loading="lazy" />
      <span>{t(sectors[i][0], sectors[i][1])}</span>
    </a>
  );
  return (
    <section className="service-industry-showcase" id="industries" aria-labelledby="industries-title">
      <div className="service-wrap service-section">
        <div className="service-industry-head">
          <h2 id="industries-title">{t('Des solutions pour les métiers de service', 'Solutions for service businesses')}</h2>
          <button type="button" className="service-primary" aria-expanded={expanded} aria-controls="more-industries" onClick={() => setExpanded(!expanded)}>
            {expanded ? t('Voir moins de secteurs', 'Show fewer industries') : t('Voir tous les secteurs', 'View all industries')}
          </button>
        </div>
        <div className="service-industry-row service-industry-with-copy">
          {card(0)}
          <div className="service-industry-copy">
            <h3>{t('Captez les demandes de devis en déplacement.', 'Capture quote requests while you’re on the move.')}</h3>
            <p>{t('Recueillez la date, les adresses et les coordonnées pendant que votre équipe est en intervention.', 'Collect move dates, addresses, and contact details while your crew is on a job.')}</p>
            <a className="service-outline" href={WHATSAPP_DEMO_URL} onClick={() => onPick(0)}>{t('Essayer la démo', 'Try the demo')} <ArrowUpRight size={16} aria-hidden="true" /></a>
          </div>
          {card(1)}
        </div>
        <div className="service-industry-row service-industry-with-copy">
          {card(2)}
          <div className="service-industry-copy">
            <h3>{t('Organisez le suivi dès le premier appel.', 'Set up follow-up on the first call.')}</h3>
            <p>{t('Recueillez les détails de la réparation et les disponibilités du client pour que votre équipe sache quoi faire au moment du rappel.', 'Capture repair details and the customer’s availability so your team knows what to do when they call back.')}</p>
          </div>
          {card(3)}
        </div>
        <div className="service-industry-row" id="more-industries" hidden={!expanded}>
          {card(4)}
          {card(5)}
        </div>
      </div>
    </section>
  );
}

function Integrations({ t }) {
  const apps = [['zapier', 'Zapier'], ['hubspot', 'HubSpot'], ['whatsapp', 'WhatsApp'], ['slack', 'Slack']];
  return (
    <section className="service-wrap service-section service-integrations" id="integrations" aria-labelledby="integrations-title">
      <ul className="service-integration-apps">
        {apps.map(([id, name]) => (
          <li key={id} className={`service-integration-app service-integration-${id}`}>
            {id === 'hubspot' || id === 'zapier'
              ? <img className="service-integration-wordmark" src={`/integration-${id}-wordmark.svg`} alt={name} loading="lazy" />
              : <><img src={`/integration-${id}.svg`} alt="" width={48} height={48} loading="lazy" /><span>{name}</span></>}
          </li>
        ))}
      </ul>
      <div className="service-integration-copy">
        <p className="service-kicker service-integration-pill">
          <span className="service-kicker-icon" aria-hidden="true"><AudioLines size={13} /></span>
          {t('Intégrations prévues', 'Planned integrations')}
        </p>
        <h2 id="integrations-title">{t('Reliez vos appels aux outils de votre équipe.', 'Bring call follow-up into the tools you use.')}</h2>
        <p>{t('Nous prévoyons de transmettre les demandes à HubSpot, d’alerter votre équipe dans Slack, de faciliter le suivi via WhatsApp et d’automatiser les étapes suivantes avec Zapier.', 'We’re planning to send leads to HubSpot, notify your team in Slack, follow up via WhatsApp, and automate next steps with Zapier.')}</p>
        <a className="service-primary" href={WHATSAPP_DEMO_URL}>{t('Voir le parcours en démo', 'See the demo workflow')} <ArrowUpRight size={16} aria-hidden="true" /></a>
      </div>
    </section>
  );
}

export function Landing() {
  const [english, setEnglish] = useState(true);
  const [sector, setSector] = useState(0);
  const [demoOpen, setDemoOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const menuButton = useRef(null);
  useEffect(() => {
    if (!menuOpen) return;
    const dismissOutside = event => {
      if (!menuButton.current?.closest('header')?.contains(event.target)) setMenuOpen(false);
    };
    document.addEventListener('pointerdown', dismissOutside);
    return () => document.removeEventListener('pointerdown', dismissOutside);
  }, [menuOpen]);
  const demoDialog = useRef(null);
  const industryPicker = useRef(null);
  const t = (fr, en) => english ? en : fr;
  const demo = sectors[sector];
  useEffect(() => { document.documentElement.lang = english ? 'en' : 'fr'; }, [english]);
  return (
    <div className="service-landing" id="top" onClick={(event) => {
      if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (!event.target.closest('a[href="#demo"]')) return;
      event.preventDefault();
      if (!demoDialog.current.open) demoDialog.current.showModal();
      setDemoOpen(true);
    }}>
      <div className="service-ambient-glow" aria-hidden="true" />
      <div className="service-hero-backdrop">
      <header className="service-wrap service-nav" data-open={menuOpen}
        onClick={event => { if (event.target.closest('a')) setMenuOpen(false); }}
        onKeyDown={event => { if (menuOpen && event.key === 'Escape') { setMenuOpen(false); menuButton.current.focus(); } }}>
        <a className="service-brand service-nav-brand" href="#top"><AudioLines size={22} aria-hidden="true" /><span>{brand}</span></a>
        <button className="service-menu-toggle" type="button" ref={menuButton} aria-label={t('Menu principal', 'Main menu')}
          aria-expanded={menuOpen} aria-controls="header-menu" onClick={() => setMenuOpen(!menuOpen)}>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
            <path d={menuOpen ? 'M5 5l14 14M19 5L5 19' : 'M3 5h18M3 12h18M3 19h18'} />
          </svg>
        </button>
        <div className="service-menu-panel" id="header-menu">
        <nav id="header-links" aria-label={t('Navigation principale', 'Main navigation')}>
          <a className="service-nav-home" href="#top">{t('Accueil', 'Home')}</a>
          <a href="#features">{t('Fonctionnalités', 'Features')}</a><a href="#industries">{t('Secteurs', 'Industries')}</a><a href="#integrations">{t('Intégrations', 'Integrations')}</a>
        </nav>
        <div className="service-nav-actions" id="header-actions">
          <a className="lunex-login-link" href="mailto:hello@nexu.studio">{t('Contact', 'Contact')}</a>
          <a className="service-primary" href={WHATSAPP_DEMO_URL}>{t('Essayer la démo WhatsApp', 'Try the WhatsApp demo')}</a>
        </div>
        </div>
      </header>
        <section className="service-hero">
          <div className="service-wrap">
            <p className="service-kicker"><span className="service-kicker-icon service-whatsapp-icon" aria-hidden="true"><img src="/integration-whatsapp.svg" alt="" /></span>{t('Réceptionniste IA sur WhatsApp', 'WhatsApp AI receptionist')}</p>
            <h1>{t('Chaque message peut devenir un rendez-vous.', 'Turn every WhatsApp message into a booked appointment.')}</h1>
            <p>{t('NEXU répond à vos clients sur WhatsApp, qualifie leur demande et réserve les créneaux disponibles, même quand votre équipe est occupée.', 'NEXU answers customers on WhatsApp, qualifies the request, and books available appointments while your team is busy.')}</p>
            <div className="service-actions"><a className="service-primary" href="https://api.whatsapp.com/message/UXO4H74EK3VXP1?autoload=1&app_absent=0">{t('Voir la démo WhatsApp', 'Try the WhatsApp demo')} <ArrowUpRight size={17} /></a><a className="service-outline" href="#contact">{t('Nous contacter', 'Contact us')}</a></div>
          </div>
          <HeroEqualizer />
        </section>
      </div>
      <main>
        <Capabilities t={t} />
        <CallWorkflow t={t} />
        <section className="service-wrap service-section service-split service-handoff" aria-labelledby="handoff-title">
          <div className="service-handoff-copy">
            <p className="service-kicker service-integration-pill">
              <span className="service-kicker-icon" aria-hidden="true"><AudioLines size={13} /></span>
              {t('De l’appel à votre équipe', 'From call to callback')}
            </p>
            <h2 id="handoff-title">{t('L’IA accueille vos clients. Votre équipe prend le relais.', 'The AI greets your customers. Your team takes it from there.')}</h2>
            <p>{t('Les visiteurs peuvent poser des questions ou demander un rappel. Votre équipe retrouve la demande et la conversation dans son espace de travail.', 'Visitors can ask questions or request a callback. Your team can review the request and conversation together in the workspace.')}</p>
            <a className="service-primary" href={WHATSAPP_DEMO_URL}>{t('Voir la démo', 'See it in action')} <ArrowUpRight size={16} aria-hidden="true" /></a>
          </div>
          <img className="service-handoff-photo" src="/lunex-handoff.jpg" alt={t('Une conseillère portant un casque à son bureau', 'A customer service representative wearing a headset at her desk')} width={1600} height={1068} loading="lazy" decoding="async" />
        </section>
        <Industries t={t} onPick={setSector} />
        <Integrations t={t} />
        <section className="service-wrap service-section" aria-labelledby="final-cta-title">
          <div className="service-panel service-final">
            <h2 id="final-cta-title">{t('Transformez les appels manqués en prospects.', 'Turn unanswered calls into leads.')}<br />{t(`Essayez ${brand} dès aujourd’hui.`, `Try ${brand} today.`)}</h2>
            <p>{t('Testez la réception IA sur le web, les demandes de rappel et la prise de rendez-vous en ligne.', 'Try the web receptionist, callback requests, and online booking.')}</p>
            <div className="service-actions">
              <a className="service-primary" href={WHATSAPP_DEMO_URL}>{t('Essayer la démo', 'Try the demo')}</a>
              <a className="service-outline" href="#features">{t('En savoir plus', 'Learn more')}</a>
            </div>
          </div>
        </section>
      </main>
      <section className="service-wrap service-section service-contact" id="contact" aria-labelledby="contact-title">
        <div>
          <p className="service-kicker">{t('Parlons de votre activité', 'Let’s talk about your business')}</p>
          <h2 id="contact-title">{t('Voyez comment NEXU peut capter plus de demandes.', 'See how NEXU can capture more enquiries.')}</h2>
          <p>{t('Écrivez-nous directement depuis cette page.', 'Write to us directly from this page.')}</p>
        </div>
        <form className="service-contact-form" onSubmit={(event) => {
          event.preventDefault();
          const data = new FormData(event.currentTarget);
          const subject = encodeURIComponent(`NEXU enquiry from ${data.get('name') || 'website visitor'}`);
          const body = encodeURIComponent(`Name: ${data.get('name')}\nEmail: ${data.get('email')}\n\n${data.get('message')}`);
          window.location.href = `mailto:hello@nexu.studio?subject=${subject}&body=${body}`;
        }}>
          <input name="name" required placeholder={t('Votre nom', 'Your name')} aria-label={t('Votre nom', 'Your name')} />
          <input name="email" type="email" required placeholder={t('Votre email', 'Your email')} aria-label={t('Votre email', 'Your email')} />
          <textarea name="message" required rows="4" placeholder={t('Comment pouvons-nous vous aider ?', 'How can we help?')} aria-label={t('Comment pouvons-nous vous aider ?', 'How can we help?')} />
          <button className="service-primary" type="submit">{t('Envoyer le message', 'Send message')} <ArrowUpRight size={16} aria-hidden="true" /></button>
        </form>
      </section>
      <footer className="service-wrap service-footer">
        <div className="service-footer-brand">
          <a className="service-brand" href="#top">{brand}</a>
          <p>© 2026 {brand}<br />{t('Tous droits réservés', 'All rights reserved')}</p>
        </div>
        <nav className="service-footer-links" aria-label={t('Liens de pied de page', 'Footer navigation')}>
          <a href="#features">{t('Fonctionnalités', 'Features')}</a>
          <a href="#industries">{t('Secteurs', 'Industries')}</a>
          <a href="#integrations">{t('Intégrations', 'Integrations')}</a>
          <a href={WHATSAPP_DEMO_URL}>{t('Démo', 'Demo')}</a>
        </nav>
        <button type="button" className="service-outline" onClick={() => setEnglish(!english)}>{english ? 'Français' : 'English'}</button>
      </footer>
        <dialog className="service-demo-dialog service-section" id="demo" ref={demoDialog} aria-labelledby="demo-title" onClose={() => setDemoOpen(false)}>
          <div className="service-demo-header">
            <div><p className="service-kicker"><AudioLines size={17} aria-hidden="true" /> {t('Démo avec Ollama', 'Live Ollama demo')}</p>
            <h2 id="demo-title">{t('Parlez à votre assistant IA.', 'Meet your AI receptionist.')}</h2></div>
            <form method="dialog"><button className="service-outline service-demo-close" aria-label={t('Fermer', 'Close')}><X size={20} aria-hidden="true" /></button></form>
          </div>
          <div className="service-demo-controls">
            <div className="service-demo-industry">
              <span>{t('Secteur', 'Industry')}</span>
              <details className="service-demo-select" ref={industryPicker} onKeyDown={(event) => {
                if (event.key !== 'Escape' || !industryPicker.current.open) return;
                event.preventDefault();
                industryPicker.current.open = false;
                industryPicker.current.querySelector('summary').focus();
              }} onBlur={(event) => {
                if (event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) event.currentTarget.open = false;
              }}>
                <summary>{t(demo[0], demo[1])}<ChevronDown size={16} aria-hidden="true" /></summary>
                <fieldset aria-label={t('Secteur', 'Industry')}>
                  {sectors.map((row, i) => (
                    <button type="button" className="service-demo-option" key={row[0]} aria-pressed={sector === i} onClick={() => {
                        setSector(i);
                        industryPicker.current.open = false;
                        industryPicker.current.querySelector('summary').focus();
                      }}>
                      <span className="service-demo-option-dot" aria-hidden="true" />
                      {t(row[0], row[1])}
                    </button>
                  ))}
                </fieldset>
              </details>
            </div>
          </div>
          {demoOpen && <LunexChat key={`${sector}-${english}`} example={sector} english={english} />}
        </dialog>
    </div>
  );
}
