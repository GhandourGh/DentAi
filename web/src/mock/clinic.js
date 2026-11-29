/* Fictional clinic data, knowledge base and agent registry. Nothing here is a
   real clinic, tariff or clinical protocol. 04 65 71 xx xx and 06 39 98 xx xx
   are number ranges reserved in France for fiction. */

const L = (en, fr) => ({ en, fr });

const CLINIC = {
  name: 'Clinique Dentaire des Tilleuls',
  address: '18 allée des Tilleuls, 69000 Lyon',
  phone: '04 65 71 20 40',
  // Day index (0 = Sunday) -> opening ranges, in minutes after midnight.
  hours: {
    0: [],
    1: [[540, 750], [840, 1140]],
    2: [[540, 750], [840, 1140]],
    3: [[540, 750], [840, 1140]],
    4: [[540, 750], [840, 1140]],
    5: [[540, 750], [840, 1140]],
    6: [[540, 780]],
  },
  // Fixed-date French public holidays (MM-DD).
  holidays: ['01-01', '05-01', '05-08', '07-14', '08-15', '11-01', '11-11', '12-25'],
};

const SERVICES = {
  cleaning: { label: L('Scaling and polish', 'Détartrage et polissage'), minutes: 30, price: 30, dentist: 'Dr Hélène Vasseur' },
  checkup: { label: L('Dental check-up', 'Consultation de contrôle'), minutes: 30, price: 25, dentist: 'Dr Samir Kadri' },
};

const KB_VERSION = 'kb-2026.11';

const KB = {
  'HOR-01': { doc: 'horaires-et-acces.md', section: L('Opening hours', 'Horaires d’ouverture'), updated: '2026-11-03',
    text: L('Monday to Friday 09:00–12:30 and 14:00–19:00. Saturday 09:00–13:00. Closed on Sundays and public holidays. The last appointment starts 30 minutes before closing.',
      'Du lundi au vendredi de 9 h à 12 h 30 et de 14 h à 19 h. Le samedi de 9 h à 13 h. Fermé le dimanche et les jours fériés. Le dernier rendez-vous débute 30 minutes avant la fermeture.') },
  'HOR-02': { doc: 'horaires-et-acces.md', section: L('Getting here', 'Venir au cabinet'), updated: '2026-11-03',
    text: L('Tram stop Allée des Tilleuls, a 3-minute walk. Underground car park 150 m away. Step-free entrance, lift and adapted treatment room.',
      'Arrêt de tram Allée des Tilleuls, à 3 minutes à pied. Parking souterrain à 150 m. Entrée de plain-pied, ascenseur et salle de soins adaptée.') },
  'TAR-01': { doc: 'tarifs-des-soins.pdf', section: L('Common treatments', 'Soins courants'), updated: '2026-10-12',
    text: L('Check-up €25. Scaling and polish €30. Panoramic X-ray €22. Composite filling from €45. Ceramic crown from €500. Whitening from €390.',
      'Consultation 25 €. Détartrage et polissage 30 €. Radio panoramique 22 €. Composite à partir de 45 €. Couronne céramique à partir de 500 €. Éclaircissement à partir de 390 €.') },
  'TAR-02': { doc: 'tarifs-des-soins.pdf', section: L('Written quotes', 'Devis écrit'), updated: '2026-10-12',
    text: L('A free written quote (devis) is given before any crown, implant or whitening. Treatment starts only after the patient has signed it.',
      'Un devis écrit gratuit est remis avant toute couronne, tout implant ou éclaircissement. Le soin ne débute qu’après signature du patient.') },
  'ASS-01': { doc: 'remboursements.md', section: L('Carte Vitale and direct billing', 'Carte Vitale et tiers payant'), updated: '2026-09-28',
    text: L('The clinic accepts the Carte Vitale and offers direct billing for the Assurance Maladie share. Direct billing with a mutuelle depends on the insurer. Bring an up-to-date card.',
      'Le cabinet accepte la Carte Vitale et pratique le tiers payant sur la part Assurance Maladie. Le tiers payant mutuelle dépend de l’organisme. Apportez votre carte à jour.') },
  'ASS-02': { doc: 'remboursements.md', section: L('100% Santé', '100 % Santé'), updated: '2026-09-28',
    text: L('Some crowns, bridges and dentures belong to the 100% Santé basket and may be fully covered with an eligible mutuelle contract. Eligibility is confirmed on the written quote.',
      'Certaines couronnes, certains bridges et dentiers relèvent du panier 100 % Santé et peuvent être intégralement pris en charge avec un contrat éligible. L’éligibilité est confirmée sur le devis.') },
  'FAQ-01': { doc: 'faq-patients.md', section: L('Changes and cancellations', 'Modification et annulation'), updated: '2026-08-19',
    text: L('Appointments can be changed or cancelled free of charge up to 24 hours before the start time, online or by phone.',
      'Un rendez-vous peut être modifié ou annulé sans frais jusqu’à 24 heures avant, en ligne ou par téléphone.') },
  'FAQ-02': { doc: 'faq-patients.md', section: L('First visit', 'Première visite'), updated: '2026-08-19',
    text: L('Please arrive 10 minutes early with your Carte Vitale, mutuelle card, list of current medicines and any recent dental X-rays.',
      'Arrivez 10 minutes en avance avec votre Carte Vitale, votre carte de mutuelle, la liste de vos traitements en cours et vos radios dentaires récentes.') },
};

/* Each topic carries its demo answer and its scripted retrieval ranking.
   [n] in an answer points to the nth chunk that passed the threshold. */
const TOPICS = {
  hours: {
    label: L('Opening hours', 'Horaires'), tokens: [1184, 96],
    hits: [['HOR-01', 0.91], ['FAQ-01', 0.48], ['HOR-02', 0.44]],
    text: L('We’re open Monday to Friday, 09:00–12:30 and 14:00–19:00, and on Saturday from 09:00 to 13:00. We’re closed on Sundays and public holidays. [1]\n\nThe last appointment starts 30 minutes before closing. [1]',
      'Nous sommes ouverts du lundi au vendredi, de 9 h à 12 h 30 et de 14 h à 19 h, ainsi que le samedi de 9 h à 13 h. Le cabinet est fermé le dimanche et les jours fériés. [1]\n\nLe dernier rendez-vous débute 30 minutes avant la fermeture. [1]'),
  },
  prices: {
    label: L('Treatment prices', 'Tarifs des soins'), tokens: [1342, 118],
    hits: [['TAR-01', 0.93], ['TAR-02', 0.78], ['ASS-01', 0.51]],
    text: L('Here are the prices for our most requested treatments. [1]\n\nBefore a crown, implant or whitening, you’ll receive a free written quote, and nothing starts until you’ve signed it. [2]',
      'Voici les tarifs de nos soins les plus demandés. [1]\n\nAvant une couronne, un implant ou un éclaircissement, vous recevez un devis écrit gratuit. Rien ne commence avant votre signature. [2]'),
    rows: [
      [L('Dental check-up', 'Consultation de contrôle'), 25, false],
      [L('Scaling and polish', 'Détartrage et polissage'), 30, false],
      [L('Panoramic X-ray', 'Radio panoramique'), 22, false],
      [L('Composite filling', 'Composite'), 45, true],
      [L('Ceramic crown', 'Couronne céramique'), 500, true],
    ],
  },
  insurance: {
    label: L('Insurance coverage', 'Prise en charge'), tokens: [1406, 134],
    hits: [['ASS-01', 0.9], ['ASS-02', 0.84], ['TAR-02', 0.63], ['FAQ-02', 0.46]],
    text: L('Yes, we accept the Carte Vitale and bill the Assurance Maladie share directly. Direct billing with your mutuelle depends on your insurer, so please bring an up-to-date card. [1]\n\nSome crowns, bridges and dentures may be fully covered under 100% Santé. [2] We confirm what applies to you on your written quote. [3]',
      'Oui, nous acceptons la Carte Vitale et pratiquons le tiers payant sur la part Assurance Maladie. Pour la mutuelle, cela dépend de votre organisme : pensez à apporter une carte à jour. [1]\n\nCertaines couronnes, certains bridges et dentiers peuvent être entièrement pris en charge grâce au 100 % Santé. [2] Votre devis écrit précise ce qui s’applique à votre situation. [3]'),
  },
  access: {
    label: L('Getting here', 'Accès au cabinet'), tokens: [1096, 82],
    hits: [['HOR-02', 0.89], ['HOR-01', 0.52]],
    text: L('We’re at 18 allée des Tilleuls in Lyon, a 3-minute walk from the Allée des Tilleuls tram stop. There’s a car park 150 m away. The entrance is step-free and there’s a lift. [1]',
      'Le cabinet se trouve au 18 allée des Tilleuls à Lyon, à 3 minutes à pied de l’arrêt de tram Allée des Tilleuls. Un parking se situe à 150 m. L’entrée est de plain-pied, avec ascenseur. [1]'),
  },
  policy: {
    label: L('Cancellation policy', 'Conditions d’annulation'), tokens: [1072, 64],
    hits: [['FAQ-01', 0.92], ['TAR-02', 0.41]],
    text: L('You can change or cancel your appointment free of charge up to 24 hours beforehand. You can do it here with your booking reference, or by phone. [1]',
      'Vous pouvez modifier ou annuler votre rendez-vous sans frais jusqu’à 24 heures avant, ici avec votre référence ou par téléphone. [1]'),
  },
  first: {
    label: L('First visit', 'Première visite'), tokens: [1118, 78],
    hits: [['FAQ-02', 0.9], ['ASS-01', 0.67], ['HOR-02', 0.45]],
    text: L('Please arrive 10 minutes early. Bring your Carte Vitale, mutuelle card, a list of your current medicines and any recent dental X-rays. [1]\n\nMake sure your mutuelle card is up to date so we can check direct billing. [2]',
      'Merci d’arriver 10 minutes en avance avec votre Carte Vitale, votre carte de mutuelle, la liste de vos traitements en cours et vos radios dentaires récentes. [1]\n\nVérifiez que votre carte de mutuelle est à jour pour le tiers payant. [2]'),
  },
};

const RETRIEVAL_THRESHOLD = 0.6;

const AGENTS = [
  { id: 'router', name: L('Router', 'Routeur'), role: L('Intent classification and routing', 'Classification et routage'),
    purpose: L('Runs safety rules first, then deterministic patterns and the semantic cache. It calls a model only when none of these settles the route.',
      'Applique d’abord les règles de sécurité, puis les motifs déterministes et le cache sémantique. N’appelle un modèle que si aucun ne détermine la route.') },
  { id: 'info', name: L('Info', 'Info'), role: L('RAG clinic information', 'Informations du cabinet (RAG)'),
    purpose: L('Retrieves clinic documents and drafts an answer using only the passages above the score threshold.',
      'Recherche dans les documents du cabinet et rédige une réponse uniquement à partir des passages au-dessus du seuil.') },
  { id: 'booking', name: L('Booking', 'Rendez-vous'), role: L('Appointment management', 'Gestion des rendez-vous'),
    purpose: L('Runs the appointment state machine: validates details, reads availability, and creates, moves or cancels bookings. It is plain Python.',
      'Pilote la machine à états : valide les données, lit les disponibilités, crée, déplace ou annule. Tout est en Python.') },
  { id: 'triage', name: L('Triage', 'Triage'), role: L('Emergency assessment', 'Évaluation de l’urgence'),
    purpose: L('Sets an escalation level from safety rules. A model may pull out the symptoms mentioned, but it can never lower the level. It does not diagnose.',
      'Fixe un niveau d’escalade à partir de règles de sécurité. Un modèle peut extraire les symptômes cités, jamais abaisser le niveau. Ne pose aucun diagnostic.') },
  { id: 'chat', name: L('Chat', 'Dialogue'), role: L('General conversation', 'Conversation générale'),
    purpose: L('Handles greetings and small talk. Common greetings use templates; open questions use a model.',
      'Gère les salutations et les échanges simples. Modèles de texte pour les cas courants, modèle de langage sinon.') },
  { id: 'evaluator', name: L('Evaluator', 'Évaluateur'), role: L('Response validation', 'Validation des réponses'),
    purpose: L('Checks a RAG draft against its sources before the patient sees anything. Drafts without evidence are held back.',
      'Compare le brouillon RAG à ses sources avant tout affichage. Sans preuve, le brouillon est retenu.') },
  { id: 'summary', name: L('Summary', 'Synthèse'), role: L('Staff-facing summaries', 'Synthèses pour l’équipe'),
    purpose: L('Runs only when a staff member asks. It turns the session record into a structured handover with identifiers masked.',
      'Ne s’exécute qu’à la demande de l’équipe. Transforme la session en transmission structurée, identifiants masqués.') },
];

const DEMO_REF = 'DT-4821';
const DEMO_DIGITS = '47';

const pad = (n) => String(n).padStart(2, '0');
const isoDay = (d) => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
const hhmm = (min) => pad(Math.floor(min / 60)) + ':' + pad(min % 60);

function hash(text) {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619);
  return (h >>> 0) / 4294967295;
}

/* Next six opening days. Availability is seeded by date, so it is stable
   between renders. Every third day is full, to show the sold-out state. */
function availability(bookings, ignoreRef, from) {
  const days = [];
  const cursor = new Date(from || Date.now());
  cursor.setHours(12, 0, 0, 0);
  while (days.length < 6) {
    cursor.setDate(cursor.getDate() + 1);
    const iso = isoDay(cursor);
    const ranges = CLINIC.hours[cursor.getDay()];
    if (!ranges.length || CLINIC.holidays.includes(iso.slice(5))) continue;
    const slots = [];
    ranges.forEach(([start, end]) => {
      for (let t = start; t <= end - 30; t += 30) {
        const time = hhmm(t);
        const taken = Object.values(bookings).some((b) => b.status === 'booked' && b.ref !== ignoreRef && b.date === iso && b.time === time);
        if (!taken && hash(iso + time) > 0.45) slots.push(time);
      }
    });
    days.push({ date: iso, slots: days.length === 2 ? [] : slots.slice(0, 8) });
  }
  return days;
}

function isOpen(now) {
  const d = now || new Date();
  if (CLINIC.holidays.includes(isoDay(d).slice(5))) return false;
  const m = d.getHours() * 60 + d.getMinutes();
  return CLINIC.hours[d.getDay()].some(([a, b]) => m >= a && m < b);
}

function seedBookings() {
  const days = availability({});
  return {
    [DEMO_REF]: { ref: DEMO_REF, service: 'cleaning', date: days[3].date, time: '10:30', phone: '06 39 98 12 ' + DEMO_DIGITS, status: 'booked', convId: null },
  };
}

export { L, CLINIC, SERVICES, KB, KB_VERSION, TOPICS, RETRIEVAL_THRESHOLD, AGENTS, DEMO_REF, DEMO_DIGITS, hash, availability, isOpen, seedBookings };
