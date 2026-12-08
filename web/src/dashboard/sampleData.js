// SAMPLE DATA ONLY. Everything in this file is fictional and will be replaced by API data (salon plan, steps 1–2).
// Delete this file once every page reads from the backend.

let seed = 7;
const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const pick = list => list[Math.floor(rand() * list.length)];

export const business = { name: 'Skinova', type: 'Skincare clinic', owner: 'Dr Léa Fabre', timezone: 'Europe/Paris', currency: '€' };

export const branches = [
  { id: 'b1', name: 'Skinova Opéra', address: '22 rue Louis-le-Grand, 75002 Paris', phone: '+33 1 42 00 11 22',
    hours: [['Mon', '09:00–19:00'], ['Tue', '09:00–19:00'], ['Wed', '09:00–20:00'], ['Thu', '09:00–20:00'], ['Fri', '09:00–19:00'], ['Sat', '10:00–17:00'], ['Sun', null]],
    staff: 4, rooms: 5 },
  { id: 'b2', name: 'Skinova Passy', address: '8 rue de l’Annonciation, 75016 Paris', phone: '+33 1 43 00 33 44',
    hours: [['Mon', '10:00–19:00'], ['Tue', '10:00–19:00'], ['Wed', '10:00–19:00'], ['Thu', '10:00–20:00'], ['Fri', '10:00–19:00'], ['Sat', '10:00–16:00'], ['Sun', null]],
    staff: 2, rooms: 3 },
];

export const categories = ['Consultations', 'Facials', 'Peels', 'Laser & light', 'Injectables'];
export const services = [
  ['Skin consultation & analysis', 'Consultations', 60, 30], ['Acne treatment plan', 'Consultations', 90, 45], ['Mole check', 'Consultations', 80, 20],
  ['Hydrafacial', 'Facials', 150, 60], ['Deep-cleansing facial', 'Facials', 95, 60], ['LED light therapy', 'Facials', 55, 30],
  ['Microneedling', 'Facials', 220, 75],
  ['Glycolic peel', 'Peels', 110, 45], ['TCA medium peel', 'Peels', 250, 60], ['Dermaplaning', 'Peels', 85, 40],
  ['IPL photofacial', 'Laser & light', 280, 45], ['Laser hair removal (underarms)', 'Laser & light', 90, 20],
  ['Pigmentation laser', 'Laser & light', 320, 45], ['Anti-wrinkle injection (1 area)', 'Injectables', 250, 30],
  ['Lip filler (1 ml)', 'Injectables', 380, 45], ['Skin booster', 'Injectables', 300, 40],
].map(([name, category, price, minutes], index) => ({ id: `s${index + 1}`, name, category, price, minutes, active: index !== 2 }));

export const staff = [
  { id: 'e1', name: 'Dr Léa Fabre', role: 'Founder · Dermatologist', branch: 'b1', color: '#0a6b66', specialties: ['Consultations', 'Injectables', 'Laser & light'], days: 'Mon–Fri', utilisation: 88 },
  { id: 'e2', name: 'Dr Karim Benali', role: 'Aesthetic doctor', branch: 'b1', color: '#5a6fd6', specialties: ['Injectables', 'Laser & light'], days: 'Tue–Sat', utilisation: 82 },
  { id: 'e3', name: 'Camille Laurent', role: 'Skin therapist', branch: 'b1', color: '#b0603a', specialties: ['Facials', 'Peels'], days: 'Mon–Fri', utilisation: 91 },
  { id: 'e4', name: 'Inès Haddad', role: 'Laser technician', branch: 'b1', color: '#c0487a', specialties: ['Laser & light'], days: 'Wed–Sat', utilisation: 74 },
  { id: 'e5', name: 'Sofia Rossi', role: 'Aesthetic nurse', branch: 'b2', color: '#8a5cc2', specialties: ['Injectables', 'Peels'], days: 'Mon–Thu', utilisation: 77 },
  { id: 'e6', name: 'Hugo Bernard', role: 'Skin therapist', branch: 'b2', color: '#3f8f4e', specialties: ['Facials', 'Consultations'], days: 'Tue–Sat', utilisation: 70 },
];

const first = ['Chloé', 'Manon', 'Julie', 'Sarah', 'Emma', 'Léna', 'Nora', 'Lucas', 'Thomas', 'Alice', 'Zoé', 'Clara', 'Yasmine', 'Paul', 'Margaux', 'Anaïs', 'Louise', 'Jade', 'Hélène', 'Antoine'];
const last = ['Dubois', 'Petit', 'Durand', 'Leroy', 'Fournier', 'Girard', 'Bonnet', 'Lambert', 'Fontaine', 'Rousseau', 'Vincent', 'Muller', 'Faure', 'Mercier', 'Blanc', 'Guerin', 'Boyer', 'Garnier'];
export const customers = Array.from({ length: 48 }, (_, index) => {
  const name = `${pick(first)} ${pick(last)}`;
  const visits = 1 + Math.floor(rand() * 14);
  return {
    id: `c${index + 1}`, name, visits, spent: visits * (35 + Math.floor(rand() * 70)),
    phone: `+33 6 ${String(10 + Math.floor(rand() * 89))} ${String(10 + Math.floor(rand() * 89))} ${String(10 + Math.floor(rand() * 89))} ${String(10 + Math.floor(rand() * 89))}`,
    email: `${name.split(' ')[0].toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')}.${index}@example.test`,
    lastVisit: Math.floor(rand() * 90), tag: visits > 9 ? 'VIP' : visits === 1 ? 'New' : null,
    favourite: pick(services).name, branch: pick(branches).id,
  };
});

// Appointments from 30 days ago to 21 days ahead, relative to today.
const today = new Date(); today.setHours(0, 0, 0, 0);
export const appointments = [];
for (let day = -30; day <= 21; day += 1) {
  const date = new Date(today); date.setDate(today.getDate() + day);
  if (date.getDay() === 0) continue; // closed Sunday
  for (const person of staff) {
    let minute = 9 * 60 + Math.floor(rand() * 3) * 30;
    while (minute < 18 * 60) {
      if (rand() < (day < 0 ? 0.78 : day < 7 ? 0.7 : 0.38)) {
        const service = pick(services.filter(item => person.specialties.includes(item.category)));
        const starts = new Date(date); starts.setMinutes(minute);
        const roll = rand();
        const status = day < 0 ? (roll < 0.06 ? 'no-show' : roll < 0.13 ? 'cancelled' : 'completed') : roll < 0.06 ? 'cancelled' : 'confirmed';
        appointments.push({
          id: `a${appointments.length + 1}`, customer: pick(customers), service, staff: person, branch: person.branch,
          starts, minutes: service.minutes, price: service.price, status,
          source: roll < 0.42 ? 'AI receptionist' : roll < 0.7 ? 'Online' : roll < 0.9 ? 'Phone' : 'Walk-in',
        });
        minute += service.minutes + 15;
      } else minute += 30;
    }
  }
}

export const conversations = [
  { id: 'q1', customer: 'Chloé Dubois', channel: 'Web chat', status: 'AI handling', unread: true, at: '2 min ago', topic: 'Hydrafacial price and availability',
    messages: [['customer', 'Bonjour, combien coûte un Hydrafacial ?'], ['ai', 'Un Hydrafacial coûte 150 € et dure environ une heure. Souhaitez-vous que je vous propose des créneaux ?'], ['customer', 'Oui, samedi si possible']] },
  { id: 'q2', customer: 'Thomas Petit', channel: 'Web chat', status: 'Needs a human', unread: true, at: '14 min ago', topic: 'Reaction after a peel',
    messages: [['customer', 'My skin is still very red 3 days after my peel. Is that normal?'], ['ai', 'I can’t assess symptoms, so I have asked a practitioner to contact you today. If it gets worse, please call the clinic or seek medical care.']] },
  { id: 'q3', customer: 'Manon Leroy', channel: 'Web chat', status: 'Booked', unread: false, at: '1 h ago', topic: 'Skin consultation booked',
    messages: [['customer', 'I want a consultation about acne scars'], ['ai', 'Thursday 18:30 with Dr Fabre is free. Shall I book it?'], ['customer', 'Yes please, Manon Leroy, 06 22 41 18 90'], ['ai', 'Done. Press Confirm booking to finish.']] },
  { id: 'q4', customer: 'Nora Girard', channel: 'Request form', status: 'Human replied', unread: false, at: 'Yesterday', topic: 'Laser package for pigmentation',
    messages: [['customer', 'Do you offer a package of pigmentation laser sessions before summer?'], ['staff', 'Hello Nora, yes: we start with a consultation to check your skin type. Dr Fabre will call you tomorrow.']] },
  { id: 'q5', customer: 'Paul Lambert', channel: 'Web chat', status: 'AI handling', unread: false, at: 'Yesterday', topic: 'Reschedule LED session',
    messages: [['customer', 'Can I move my LED session to next week?'], ['ai', 'Of course. Tuesday 10:00 or Wednesday 17:30 are free with Hugo. Which one?']] },
];

export const leads = [
  ['Nora Girard', 'Pigmentation laser (course of 3)', 'Request form', 'new', 960, 'Today'],
  ['Thomas Petit', 'Acne treatment plan', 'AI receptionist', 'contacted', 90, 'Tomorrow'],
  ['Alice Fontaine', 'Microneedling', 'AI receptionist', 'new', 220, 'Today'],
  ['Clara Blanc', 'Lip filler (1 ml)', 'Instagram', 'qualified', 380, 'Fri'],
  ['Louise Mercier', 'Hydrafacial', 'AI receptionist', 'won', 150, '—'],
  ['Antoine Faure', 'Laser hair removal', 'Phone', 'lost', 90, '—'],
  ['Jade Boyer', 'IPL photofacial', 'AI receptionist', 'contacted', 280, 'Thu'],
  ['Hélène Garnier', 'Skin booster', 'Online', 'qualified', 300, 'Sat'],
].map(([name, service, source, status, value, followUp], index) => ({ id: `l${index + 1}`, name, service, source, status, value, followUp }));

export const integrations = [
  ['Webhooks', 'Send booking and lead events to any URL', 'available'],
  ['Calendar feed (ICS)', 'Subscribe from Google, Apple or Outlook calendar', 'available'],
  ['Google Calendar', 'Two-way sync per staff member', 'planned'],
  ['WhatsApp Business', 'Answer and book over WhatsApp', 'planned'],
  ['Zapier', 'Connect 6,000+ apps without code', 'planned'],
  ['Slack', 'Alerts for handovers and new leads', 'planned'],
  ['HubSpot', 'Sync customers and leads', 'planned'],
  ['Stripe', 'Deposits for long appointments', 'planned'],
];

export const agent = {
  name: 'Skinova assistant', tone: 'Professional', languages: ['French', 'English'],
  greeting: 'Bonjour ! Je suis l’assistante de Skinova. Je peux répondre à vos questions sur nos soins et réserver une consultation.',
  instructions: 'New clients must book a skin consultation before any peel, laser or injectable treatment. Never diagnose or give medical advice: for symptoms, reactions or side effects, hand over to a practitioner. Always mention aftercare when relevant.',
  knowledge: [['Cancellation policy', 'Free cancellation up to 48 h before. Later cancellations may be charged 50%.'],
    ['Before laser', 'No sun exposure or self-tan for 2 weeks before laser or IPL sessions.'],
    ['Aftercare', 'Use SPF 50 daily and avoid exfoliants for 7 days after a peel or microneedling.'],
    ['Payment', 'Card, cash or payment in 3 instalments for courses over 500 €.']],
  actions: { book: true, reschedule: true, cancel: true, callback: true, leads: true },
};
