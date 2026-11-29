/* Real-backend counterpart of src/mock/clinic.js. Components import "../mock/clinic.js";
   in live mode (the default) vite.config.js points that import here. Facts match data/corpus/. */

const L = (en, fr) => ({ en, fr: fr ?? en });

const CLINIC = {
  name: 'DentAi Dental Clinic',
  address: '12 Rue des Sourires, 75011 Paris',
  phone: '+33 1 23 45 67 89',
  // Day index (0 = Sunday) -> opening ranges in minutes after midnight (data/corpus/02_opening_hours.md).
  hours: {
    0: [],
    1: [[540, 780], [840, 1140]],
    2: [[540, 780], [840, 1140]],
    3: [[540, 780]],
    4: [[540, 780], [840, 1140]],
    5: [[540, 780], [840, 1080]],
    6: [[540, 780]],
  },
  holidays: ['01-01', '05-01', '05-08', '07-14', '08-15', '11-01', '11-11', '12-25'],
};

/* Filled at run time with the chunks the backend retrieved, keyed by a stable id. */
const KB = {};
const KB_VERSION = 'data/corpus';
const TOPICS = {};
const SERVICES = {};

/* Chroma cosine distance above config.MAX_DISTANCE (0.75) is "not relevant"; the UI shows 1 - distance. */
const RETRIEVAL_THRESHOLD = 0.25;

const AGENTS = [
  { id: 'router', name: L('Router', 'Routeur'), role: L('Guardrails, intent and routing', 'Garde-fous, intention et routage'),
    purpose: L('Screens for prompt injection and medical advice, then routes with safety rules and patterns. It calls a model only when the rules don’t settle the intent.',
      'Filtre les injections et les demandes d’avis médical, puis route avec des règles. N’appelle un modèle que si les règles ne suffisent pas.') },
  { id: 'info', name: L('Info', 'Info'), role: L('RAG clinic information', 'Informations du cabinet (RAG)'),
    purpose: L('Rewrites the question, retrieves clinic documents (vector + BM25) and answers only from them. Sources are chosen by code, not the model.',
      'Reformule la question, cherche dans les documents (vecteurs + BM25) et répond uniquement à partir d’eux.') },
  { id: 'booking', name: L('Booking', 'Rendez-vous'), role: L('Appointment requests', 'Demandes de rendez-vous'),
    purpose: L('Fills the booking slots (treatment, date, time, name, phone) step by step and offers free days and times.',
      'Remplit les informations de rendez-vous étape par étape et propose les jours et horaires libres.') },
  { id: 'triage', name: L('Triage', 'Triage'), role: L('Emergency assessment', 'Évaluation de l’urgence'),
    purpose: L('Sets the urgency level from safety rules and the triage script, and says who to call. It never diagnoses.',
      'Fixe le niveau d’urgence à partir de règles et du script de triage. Ne pose aucun diagnostic.') },
  { id: 'chat', name: L('Chat', 'Dialogue'), role: L('General conversation', 'Conversation générale'),
    purpose: L('Handles greetings and small talk, and brings the patient back to a pending booking question.',
      'Gère les salutations et ramène le patient à une question de rendez-vous en attente.') },
  { id: 'evaluator', name: L('Evaluator', 'Évaluateur'), role: L('Answer validation', 'Validation des réponses'),
    purpose: L('Checks a RAG answer against its sources. A failed check retries with the strong model; a second failure gives “I don’t know” and the clinic’s number.',
      'Compare la réponse RAG à ses sources. En cas d’échec, nouvel essai avec le modèle fort, sinon « je ne sais pas » et le numéro du cabinet.') },
  { id: 'summary', name: L('Summary', 'Synthèse'), role: L('Staff summary', 'Synthèse pour l’équipe'),
    purpose: L('Runs only when staff ask. Turns the conversation into a call summary for the team.',
      'Ne s’exécute qu’à la demande de l’équipe. Produit une synthèse d’appel.') },
];

const DEMO_REF = '';
const DEMO_DIGITS = '';
const pad = (n) => String(n).padStart(2, '0');
const isoDay = (d) => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());

function hash(text) {
  let h = 2166136261;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 16777619);
  return (h >>> 0) / 4294967295;
}

/* Availability comes from the backend as clickable choices, not from here. */
const availability = () => [];

/* Clinic time is Paris time, whatever the viewer's time zone. */
function isOpen(now) {
  const parts = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Paris', weekday: 'short', hour: '2-digit', minute: '2-digit', month: '2-digit', day: '2-digit', hourCycle: 'h23' })
    .formatToParts(now || new Date()).map((p) => [p.type, p.value]));
  const day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(parts.weekday);
  if (CLINIC.holidays.includes(parts.month + '-' + parts.day)) return false;
  const m = Number(parts.hour) * 60 + Number(parts.minute);
  return (CLINIC.hours[day] || []).some(([a, b]) => m >= a && m < b);
}

const seedBookings = () => ({});

export { L, CLINIC, SERVICES, KB, KB_VERSION, TOPICS, RETRIEVAL_THRESHOLD, AGENTS, DEMO_REF, DEMO_DIGITS, hash, availability, isOpen, isoDay, seedBookings };
