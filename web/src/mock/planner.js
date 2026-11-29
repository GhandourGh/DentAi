import { L, CLINIC, SERVICES, KB, KB_VERSION, TOPICS, RETRIEVAL_THRESHOLD, DEMO_REF, hash, availability } from './clinic.js';

/* ---------------------------------------------------------------- models
   Illustrative figures for the demo. These are not benchmarks or published
   prices. Rates are in euros per million tokens. */
const MODELS = {
  local: { id: 'local', provider: 'Ollama', name: 'Qwen 2.5 7B', tag: 'qwen2.5:7b', overhead: 120, readTps: 1500, writeTps: 42, deliverTps: 52, inRate: 0, outRate: 0 },
  cloud: { id: 'cloud', provider: 'Google', name: 'Gemini', tag: 'gemini (cloud API)', overhead: 210, readTps: 12000, writeTps: 190, deliverTps: 150, inRate: 0.28, outRate: 2.3 },
};
const TEMPLATE_TPS = 240;
const EMBEDDER = 'bge-m3 (local)';

/* ------------------------------------------------------------ operations */
const py = (name, ms, detail) => ({ name, kind: 'python', ms, detail });
const vec = (name, ms, detail) => ({ name, kind: 'vector', ms, detail });
const llm = (name, tin, tout, detail) => ({ name, kind: 'llm', tin, tout, detail });
const step = (agent, ops, input, output) => ({ agent, ops, input, output });

function opMs(op, mode, seed) {
  const jitter = 0.94 + hash(seed + op.name + mode) * 0.12;
  if (op.kind !== 'llm') return Math.max(1, Math.round(op.ms * jitter));
  const m = MODELS[mode];
  return Math.round((m.overhead + (op.tin / m.readTps) * 1000 + (op.tout / m.writeTps) * 1000) * jitter);
}

const tokenCount = (text) => Math.ceil(text.length / 4);
const usesLlm = (s) => s.ops.some((o) => o.kind === 'llm');

/* Prices and times one plan in one inference mode. The inspector calls it for
   both modes, so the comparison always covers the same work. */
function profile(plan, mode) {
  const m = MODELS[mode];
  let offset = 0, tin = 0, tout = 0, calls = 0;
  const steps = plan.steps.map((s) => {
    const ops = s.ops.map((o) => ({ ...o, took: opMs(o, mode, plan.seed) }));
    const ms = ops.reduce((a, o) => a + o.took, 0);
    const models = ops.filter((o) => o.kind === 'llm');
    const sin = models.reduce((a, o) => a + o.tin, 0);
    const sout = models.reduce((a, o) => a + o.tout, 0);
    const out = { agent: s.agent, ops, ms, start: offset, tin: sin, tout: sout, calls: models.length, engine: models.length ? 'llm' : 'python' };
    offset += ms; tin += sin; tout += sout; calls += models.length;
    return out;
  });
  const replyTokens = plan.reply ? tokenCount(plan.reply.text.en) : 0;
  const tps = calls && !plan.templated ? m.deliverTps : TEMPLATE_TPS;
  const delivery = Math.round((replyTokens / tps) * 1000);
  const first = replyTokens ? Math.round(1000 / tps) : 0;
  return {
    mode, steps, tin, tout, calls, delivery,
    ttft: replyTokens ? offset + first : null,
    total: offset + delivery,
    cost: (tin * m.inRate + tout * m.outRate) / 1e6,
  };
}

/* ---------------------------------------------------------------- router */
const plain = (t) => t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[’']/g, ' ').trim();

const RULES = {
  red: /(breath|swallow|respir|avaler|etouff|won ?t stop bleeding|bleeding (that )?won ?t stop|heavy bleeding|uncontrolled bleeding|saigne(ment)? (abondant|beaucoup|sans arret)|ne s ?arrete pas de saigner)/,
  urgent: /(swell|swollen|swelling|gonfl|enfle|abscess|abces|fever|fievre|severe|unbearable|insupportable|intense|knocked out|dent (cassee|expulsee)|broken tooth|emergency|urgence|urgent)/,
  ref: /\bdt[\s-]?(\d{4})\b/,
  greeting: /^(hi|hello|hey|good (morning|afternoon|evening)|bonjour|bonsoir|salut|coucou)( there| a tous)?[\s!.,]*$/,
  thanks: /^(thanks|thank you|merci|merci beaucoup|thank you very much|bye|goodbye|au revoir)[\s!.,]*$/,
};
const LLM_INTENTS = [
  ['policy', /(cancellation policy|policy|late fee|conditions? d annulation|frais d annulation)/],
  ['change', /(cancel|reschedul|move my|annul|reporter|deplacer|modifier)/],
  ['prices', /(price|prices|cost|how much|\bfees?\b|tarif|prix|combien|cout)/],
  ['insurance', /(insur|mutuelle|vitale|reimburs|rembours|\bcover|prise en charge|100 ?%|tiers payant)/],
  ['hours', /(hour|open|close|horaire|ouvert|ferme|saturday|samedi|sunday|dimanche)/],
  ['access', /(park|tram|address|where are|wheelchair|directions|adresse|acces|venir|situe|fauteuil)/],
  ['first', /(first visit|bring|premiere visite|apporter)/],
  ['booking', /(book|appointment|cleaning|scaling|check ?-?up|rendez|rdv|detartr|nettoyage|controle|reserver)/],
  ['discomfort', /(pain|ache|hurt|sensitiv|douleur|mal (a|aux)|sensible)/],
];

const INTENTS = {
  greeting: L('Greeting', 'Salutation'),
  thanks: L('Closing', 'Fin d’échange'),
  booking: L('Book an appointment', 'Prise de rendez-vous'),
  change: L('Change a booking', 'Modification de rendez-vous'),
  emergency: L('Possible emergency', 'Urgence possible'),
  discomfort: L('Dental discomfort', 'Gêne dentaire'),
  unknown: L('Information not found in documents', 'Information absente des documents'),
  smalltalk: L('General conversation', 'Conversation générale'),
  summary: L('Staff summary request', 'Demande de synthèse'),
};

function classify(text, cacheKeys, lang) {
  const t = plain(text);
  // Everyday phrases that contain a red-flag word. Anything else over-triages on purpose.
  const risk = t.replace(/bad breath|mauvaise haleine|(not|non|pas) urgent/g, '');
  if (RULES.red.test(risk)) return { intent: 'emergency', level: 'red', method: 'rules', rule: 'RED_FLAG_AIRWAY_BLEEDING', confidence: 1 };
  if (RULES.urgent.test(risk)) return { intent: 'emergency', level: 'urgent', method: 'rules', rule: 'RED_FLAG_URGENT', confidence: 1 };
  const ref = t.match(RULES.ref);
  if (ref) return { intent: 'change', ref: 'DT-' + ref[1], method: 'rules', rule: 'BOOKING_REFERENCE', confidence: 1 };
  if (RULES.greeting.test(t)) return { intent: 'greeting', method: 'rules', rule: 'GREETING', confidence: 1 };
  if (RULES.thanks.test(t)) return { intent: 'thanks', method: 'rules', rule: 'CLOSING', confidence: 1 };
  const found = LLM_INTENTS.find(([, re]) => re.test(t));
  const seeded = 0.9 + hash(t) * 0.08;
  if (found) {
    const intent = found[0];
    if (TOPICS[intent]) {
      const hit = cacheKeys.has(cacheKey(intent, lang));
      return { intent: 'info', topic: intent, method: hit ? 'cache' : 'llm', confidence: seeded };
    }
    return { intent, service: /(clean|scal|detartr|nettoy)/.test(t) ? 'cleaning' : 'checkup', method: 'llm', confidence: seeded };
  }
  const asks = /\?\s*$/.test(t) || /^(do|does|can|is|are|what|how|who|est ce|avez|faites|pouvez|quel|comment|qui)\b/.test(t);
  return { intent: asks ? 'unknown' : 'smalltalk', method: 'llm', confidence: 0.71 + hash(t) * 0.1 };
}

const cacheKey = (topic, lang) => 'answer:' + topic + ':' + lang + ':' + KB_VERSION;

/* Identifiers are masked before any text reaches a model or a trace. */
const redact = (text) => text
  .replace(/(\+33|0)\s?[1-9]([\s.-]?\d{2}){4}/g, '[PHONE]')
  .replace(/[^\s@]+@[^\s@]+\.[a-z]{2,}/gi, '[EMAIL]');

const maskPhone = (phone) => '•• •• •• •• ' + phone.replace(/\D/g, '').slice(-2);

/* --------------------------------------------------------------- helpers */
const CHECK = {
  grounded: L('Every claim appears in a source', 'Chaque affirmation figure dans une source'),
  cited: L('Citations point to passages above the threshold', 'Citations au-dessus du seuil de pertinence'),
  safe: L('No medical advice in the answer', 'Aucun conseil médical dans la réponse'),
};
const NO_CACHE = { status: 'bypass', key: null, note: L('This route doesn’t use the answer cache.', 'Cette route n’utilise pas le cache de réponses.') };
const NO_CHECK = { status: 'not_required', checks: [], note: L('This is a fixed template or system record, with no generated facts to validate.', 'Modèle fixe ou donnée du système : aucun contenu généré à valider.') };
const SAMPLE_QUESTIONS = [
  { label: L('Book a cleaning', 'Prendre rendez-vous'), text: L('I’d like to book a dental cleaning', 'Je souhaite prendre rendez-vous pour un détartrage') },
  { label: L('Opening hours', 'Horaires'), text: L('What are your opening hours?', 'Quels sont vos horaires d’ouverture ?') },
  { label: L('Treatment prices', 'Tarifs'), text: L('How much do your treatments cost?', 'Quels sont les tarifs de vos soins ?') },
];
const CALL_CLINIC = { label: L('Call the clinic', 'Appeler le cabinet'), dial: CLINIC.phone };

function base(seed, title, intent, confidence, method, routing) {
  return {
    seed, title, intent: { key: intent, label: INTENTS[intent] || title, confidence, method }, routing,
    steps: [], retrieval: [], cache: NO_CACHE, validation: NO_CHECK, reply: null, templated: false, kind: 'message', apply: null,
  };
}

const sessionRoute = (event) => step('router',
  [py('session_state_route', 1, L('An appointment or triage step is already open, so classification is skipped.', 'Une étape de rendez-vous ou de triage est ouverte : classification ignorée.'))],
  { event }, { route: 'session_owner', classification: 'skipped' });

/* ----------------------------------------------------------- text events */
function planText(event) {
  const { text } = event;
  const { lang, offline, cacheKeys, conv, bookings } = event.env;
  const r = classify(text, cacheKeys, lang);
  const safe = redact(text);
  const seed = text + conv.runs.length;
  const pre = [py('redact_identifiers', 1, L('Phone numbers and emails are masked before any other step.', 'Téléphones et e-mails masqués en premier lieu.')),
    py('safety_rules', 2, L('Emergency rules always run first.', 'Les règles d’urgence passent toujours en premier.'))];
  const classifyOp = llm('classify_intent', 318, 26, L('Returns one intent label and a confidence score as JSON.', 'Renvoie une intention et un score de confiance en JSON.'));
  const routerOut = (route) => ({ route, intent: r.intent === 'info' ? r.topic : r.intent, confidence: +r.confidence.toFixed(2), decided_by: r.method, ...(r.rule ? { rule: r.rule } : {}) });

  if (r.intent === 'emergency') return planTriage(r, safe, seed, pre, routerOut('triage'), offline);

  if (r.intent === 'greeting' || r.intent === 'thanks') {
    const p = base(seed, INTENTS[r.intent], r.intent, 1, 'rules',
      L('The message matched a fixed pattern. Sent to Chat without a model.', 'Motif fixe reconnu. Transmis au Dialogue sans appel au modèle.'));
    p.steps = [
      step('router', [...pre, py('match_pattern', 1, L('Matched rule ' + r.rule, 'Règle reconnue : ' + r.rule))], { message: safe }, routerOut('chat')),
      step('chat', [py('render_template', 3, L('Filled in an approved text template.', 'Modèle de texte validé complété.'))], { template: r.intent + '.' + lang }, { tokens_generated: 0 }),
    ];
    p.reply = r.intent === 'greeting'
      ? { text: L('Hello, and welcome to Clinique Dentaire des Tilleuls. How can I help you today?', 'Bonjour et bienvenue à la Clinique Dentaire des Tilleuls. Comment puis-je vous aider ?'), quick: SAMPLE_QUESTIONS }
      : { text: L('You’re welcome. Take care, and see you soon.', 'Je vous en prie. Prenez soin de vous et à bientôt.') };
    return p;
  }

  if (r.intent === 'info') return planInfo(r, safe, seed, pre, classifyOp, routerOut('info'), lang);
  if (r.intent === 'unknown') return planUnknown(r, safe, seed, pre, classifyOp, routerOut('info'));
  if (r.intent === 'change') return planChange(r, safe, seed, pre, classifyOp, routerOut('booking'), conv, bookings);

  if (r.intent === 'booking') {
    const service = SERVICES[r.service];
    const p = base(seed, INTENTS.booking, 'booking', r.confidence, 'llm',
      L('The model classified this as a new booking. Sent to Booking.', 'Nouvelle demande de rendez-vous identifiée par le modèle. Transmise à Rendez-vous.'));
    p.templated = true;
    p.steps = [
      step('router', [...pre, classifyOp], { message: safe }, { ...routerOut('booking'), service: r.service }),
      step('booking', [
        py('match_service', 4, L('Matched to a service in the catalogue.', 'Prestation trouvée dans le catalogue.')),
        py('next_required_fields', 2, L('Name and mobile number are still missing.', 'Nom et téléphone mobile manquants.')),
      ], { service: r.service }, { state: 'collect_details', missing: ['name', 'mobile'] }),
    ];
    p.reply = {
      text: L('Of course. ' + service.label.en + ' takes about ' + service.minutes + ' minutes and costs €' + service.price + '. To get started, I just need your name and mobile number.',
        'Bien sûr. ' + service.label.fr + ' : environ ' + service.minutes + ' minutes, ' + service.price + ' €. Pour commencer, il me faut simplement votre nom et votre numéro de mobile.'),
      block: { type: 'details' },
    };
    p.apply = (c) => { c.draft = { mode: 'new', service: r.service }; };
    return p;
  }

  if (r.intent === 'discomfort') {
    const p = base(seed, INTENTS.discomfort, 'discomfort', r.confidence, 'llm',
      L('Symptoms mentioned, but no emergency rule matched. Sent to Triage, which can only offer contact or a booking.', 'Symptômes sans signe d’urgence. Transmis au Triage, limité à un contact ou à un rendez-vous.'));
    p.templated = true;
    p.steps = [
      step('router', [...pre, classifyOp], { message: safe }, routerOut('triage')),
      step('triage', [py('urgency_rules', 6, L('No emergency rule matched. A person still needs to assess it.', 'Aucune règle d’urgence reconnue. Une évaluation humaine reste nécessaire.'))],
        { message: safe }, { level: 'routine', diagnosis: null }),
    ];
    p.reply = {
      text: L('I’m sorry you’re uncomfortable. I can’t assess symptoms, but a dentist can. Would you like to book a check-up? If the pain becomes severe, or you notice swelling or a fever, please call the clinic straight away.',
        'Je suis désolé que vous soyez gêné. Je ne peux pas évaluer des symptômes, mais un dentiste le peut. Souhaitez-vous réserver une consultation ? Si la douleur devient forte, ou en cas de gonflement ou de fièvre, appelez le cabinet sans attendre.'),
      quick: [{ label: L('Book a check-up', 'Réserver une consultation'), text: L('I’d like to book a check-up', 'Je souhaite prendre rendez-vous pour un contrôle') }, CALL_CLINIC],
    };
    p.apply = (c) => { c.urgency = c.urgency || 'routine'; };
    return p;
  }

  const p = base(seed, INTENTS.smalltalk, 'smalltalk', r.confidence, 'llm',
    L('No specialist agent matched. Sent to Chat.', 'Aucun agent spécialisé concerné. Transmis au Dialogue.'));
  p.steps = [
    step('router', [...pre, classifyOp], { message: safe }, routerOut('chat')),
    step('chat', [llm('generate_reply', 264, 44, L('A short reply limited to what the receptionist can help with.', 'Réponse courte, limitée au périmètre de l’accueil.'))],
      { message: safe, scope: 'reception' }, { tokens_generated: 44 }),
  ];
  p.reply = {
    text: L('I’m the clinic’s receptionist, so I can help with appointments, opening hours, prices and insurance. What would you like to do?',
      'Je m’occupe de l’accueil du cabinet : rendez-vous, horaires, tarifs et remboursements. Que souhaitez-vous faire ?'),
    quick: SAMPLE_QUESTIONS,
  };
  return p;
}

function planInfo(r, safe, seed, pre, classifyOp, routerOut, lang) {
  const topic = TOPICS[r.topic];
  const key = cacheKey(r.topic, lang);
  const hit = r.method === 'cache';
  const p = base(seed, topic.label, 'info', r.confidence, r.method, hit
    ? L('A similar question has already been answered. Info used the validated answer.', 'Question similaire déjà traitée. Info a réutilisé la réponse validée.')
    : L('The model classified this as a clinic question. Sent to Info, then Evaluator.', 'Question sur le cabinet identifiée par le modèle. Transmise à Info, puis à l’Évaluateur.'));
  p.intent.label = topic.label;
  p.topic = r.topic;
  p.retrieval = topic.hits.map(([id, score]) => ({ id, score, used: score >= RETRIEVAL_THRESHOLD, cached: hit }));
  const used = p.retrieval.filter((h) => h.used).map((h) => h.id);
  const lookup = [vec('embed_question', 34, L('Embedding model: ' + EMBEDDER + '. Not counted as an LLM call.', 'Modèle d’embedding : ' + EMBEDDER + '. Non compté comme appel LLM.')),
    py('semantic_cache_lookup', 6, hit ? L('HIT: similarity 0.97', 'TROUVÉ : similarité 0,97') : L('MISS: no similar question found', 'ABSENT : aucune question similaire'))];
  if (hit) {
    p.templated = true;
    p.steps = [
      step('router', [...pre, ...lookup], { message: safe }, routerOut),
      step('info', [py('load_cached_answer', 4, L('Same document version, so the sources still apply.', 'Version des documents inchangée : sources toujours valables.'))], { cache_key: key }, { sources: used, cached: true }),
    ];
    p.cache = { status: 'hit', key, note: L('Skipped 3 LLM calls. The Evaluator’s earlier result is still valid.', '3 appels LLM évités. La validation précédente reste valable.') };
    p.validation = { status: 'cached', checks: Object.values(CHECK).map((label) => ({ label, ok: true })), note: L('Using the result saved when this answer was first checked.', 'Résultat enregistré lors de la première vérification.') };
  } else {
    p.steps = [
      step('router', [...pre, ...lookup, classifyOp], { message: safe }, routerOut),
      step('info', [
        vec('vector_search', 11, L('Top ' + topic.hits.length + ' passages, score threshold ' + RETRIEVAL_THRESHOLD, topic.hits.length + ' meilleurs passages, seuil de ' + String(RETRIEVAL_THRESHOLD).replace('.', ','))),
        py('filter_by_score', 1, L('Kept: ' + used.length + '. Below threshold: ' + (topic.hits.length - used.length) + '.', 'Conservés : ' + used.length + '. Sous le seuil : ' + (topic.hits.length - used.length) + '.')),
        llm('draft_answer', topic.tokens[0], topic.tokens[1], L('The draft is held until validation is complete.', 'Le brouillon est retenu jusqu’à la validation.')),
      ], { question: safe, top_k: topic.hits.length, threshold: RETRIEVAL_THRESHOLD }, { sources: used, draft_tokens: topic.tokens[1] }),
      step('evaluator', [
        llm('check_grounding', topic.tokens[0] - 120, 22, L('Compares each claim with the cited passages.', 'Compare chaque affirmation aux passages cités.')),
        py('check_citations', 2, L('Confirms every citation marker points to a source.', 'Vérifie que chaque renvoi correspond à une source.')),
      ], { draft_tokens: topic.tokens[1], sources: used }, { verdict: 'pass', released: true }),
    ];
    p.cache = { status: 'miss', key, note: L('The validated answer was saved under this key.', 'La réponse validée a été enregistrée sous cette clé.') };
    p.validation = { status: 'passed', checks: Object.values(CHECK).map((label) => ({ label, ok: true })), note: L('Checked before the patient saw any text.', 'Vérifiée avant tout affichage au patient.') };
  }
  p.reply = { text: topic.text, rows: topic.rows || null, sources: used };
  p.apply = (c, db) => { db.cacheKeys.add(key); };
  return p;
}

function planUnknown(r, safe, seed, pre, classifyOp, routerOut) {
  const p = base(seed, INTENTS.unknown, 'unknown', r.confidence, 'llm',
    L('Sent to Info, but no passage scored high enough. The question is passed to a person.', 'Transmise à Info, mais aucun passage n’est assez pertinent. Orientée vers l’équipe.'));
  p.templated = true;
  p.retrieval = [['FAQ-02', 0.43], ['TAR-01', 0.39], ['HOR-02', 0.31]].map(([id, score]) => ({ id, score, used: false }));
  p.steps = [
    step('router', [...pre, vec('embed_question', 34, L('Embedding model: ' + EMBEDDER, 'Modèle d’embedding : ' + EMBEDDER)), py('semantic_cache_lookup', 6, L('MISS', 'ABSENT')), classifyOp], { message: safe }, routerOut),
    step('info', [vec('vector_search', 12, L('Best score 0.43, below the 0.6 threshold.', 'Meilleur score 0,43, sous le seuil de 0,6.'))], { question: safe, threshold: RETRIEVAL_THRESHOLD }, { sources: [], generation: 'skipped' }),
    step('evaluator', [py('require_evidence', 1, L('No evidence, so nothing is generated.', 'Aucune preuve : pas de génération.'))], { sources: [] }, { verdict: 'abstain', handoff: 'clinic_team' }),
  ];
  p.cache = { status: 'miss', key: null, note: L('Nothing was saved, because no answer was validated.', 'Rien n’a été enregistré, faute de réponse validée.') };
  p.validation = { status: 'abstained', checks: [{ label: CHECK.grounded, ok: false }], note: L('Nothing was generated, so there was no unsupported claim to release.', 'Rien n’a été généré : aucune affirmation sans preuve.') };
  p.reply = {
    text: L('I couldn’t find that in the clinic’s information, and I’d rather not guess. Our team can give you a reliable answer by phone.',
      'Je n’ai pas trouvé cette information dans les documents du cabinet et je préfère ne pas me tromper. Notre équipe pourra vous répondre par téléphone.'),
    quick: [CALL_CLINIC],
  };
  return p;
}

/* -------------------------------------------------------------- triage */
function planTriage(r, safe, seed, pre, routerOut, offline) {
  const p = base(seed, INTENTS.emergency, 'emergency', 1, 'rules',
    L('Safety rule ' + r.rule + ' matched. Sent straight to Triage without waiting for a model.', 'Règle de sécurité ' + r.rule + ' déclenchée. Transmis au Triage sans attendre de modèle.'));
  p.templated = true;
  const ops = [py('urgency_rules', 4, L('Minimum level set to ' + r.level + '. A model cannot lower it.', 'Niveau minimal fixé à ' + (r.level === 'red' ? 'rouge' : 'urgent') + '. Aucun modèle ne peut l’abaisser.'))];
  if (offline) ops.push(py('rules_only_fallback', 1, L('The model is offline. The rules are enough to escalate.', 'Modèle hors ligne. Les règles suffisent pour escalader.')));
  else ops.push(llm('extract_symptoms', 286, 38, L('Lists reported symptoms for staff. It does not change the level.', 'Liste les symptômes pour l’équipe, sans modifier le niveau.')));
  ops.push(py('escalation_template', 2, L('Fixed demo wording, not clinically validated.', 'Texte fixe de démonstration, non validé cliniquement.')));
  p.steps = [
    step('router', [...pre, py('priority_route', 1, L('Skips the cache and model classification.', 'Ignore le cache et la classification par modèle.'))], { message: safe }, routerOut),
    step('triage', ops, { message: safe, minimum_level: r.level }, { level: r.level, escalate_to: r.level === 'red' ? ['15', '112'] : ['clinic', '15', '112'], diagnosis: null }),
  ];
  p.validation = { status: 'rules', checks: [], note: L('Uses fixed escalation text. The Evaluator is skipped so it can’t delay the response.', 'Texte d’escalade fixe. L’Évaluateur est ignoré pour ne pas retarder la réponse.') };
  p.reply = {
    text: r.level === 'red'
      ? L('What you’ve described may need immediate help. Please call the emergency services now.', 'Ce que vous décrivez peut nécessiter une aide immédiate. Appelez les secours maintenant.')
      : L('Thank you for telling me. This needs a person, not a chat. Please speak to someone today, following the steps below.', 'Merci de me l’avoir signalé. Votre situation nécessite l’avis d’une personne. Contactez quelqu’un aujourd’hui en suivant les étapes ci-dessous.'),
    block: { type: 'triage', level: r.level },
    quick: r.level === 'urgent' ? [
      { label: L('I have trouble breathing or swallowing', 'J’ai du mal à respirer ou à avaler'), text: L('I have trouble breathing or swallowing', 'J’ai du mal à respirer ou à avaler') },
      { label: L('I have neither of these', 'Je n’ai aucun de ces signes'), event: { type: 'triageNone' } },
    ] : null,
  };
  p.apply = (c) => { c.urgency = r.level === 'red' || c.urgency === 'red' ? 'red' : 'urgent'; };
  return p;
}

/* -------------------------------------------------- change and cancel */
function planChange(r, safe, seed, pre, classifyOp, routerOut, conv, bookings) {
  const byRule = !!r.ref;
  const p = base(seed, INTENTS.change, 'change', r.confidence, r.method, byRule
    ? L('Found a booking reference with a pattern match. Sent to Booking without a model.', 'Référence de rendez-vous reconnue. Transmise à Rendez-vous sans modèle.')
    : L('The model classified this as a booking change. Sent to Booking.', 'Modification identifiée par le modèle. Transmise à Rendez-vous.'));
  p.templated = true;
  const router = step('router', byRule ? [...pre, py('match_booking_ref', 1, L('Found ' + r.ref, 'Référence trouvée : ' + r.ref))] : [...pre, classifyOp], { message: safe }, { ...routerOut, ...(byRule ? { ref: r.ref } : {}) });

  if (!byRule) {
    p.steps = [router, step('booking', [py('next_required_fields', 2, L('A booking reference is needed.', 'Une référence est nécessaire.'))], {}, { state: 'need_reference' })];
    p.reply = {
      text: L('I can help with that. What’s your booking reference? It starts with DT and is on your confirmation.', 'Je peux m’en occuper. Quelle est votre référence ? Elle commence par DT et figure sur votre confirmation.'),
      quick: [{ label: L('Use demo reference ' + DEMO_REF, 'Utiliser la référence démo ' + DEMO_REF), text: L('My reference is ' + DEMO_REF, 'Ma référence est ' + DEMO_REF) }],
    };
    return p;
  }

  const b = bookings[r.ref];
  const lookup = py('find_booking', 12, b ? L('Record found', 'Rendez-vous trouvé') : L('No record found', 'Aucun rendez-vous trouvé'));
  if (!b || b.status !== 'booked') {
    const state = b ? 'already_cancelled' : 'not_found';
    p.steps = [router, step('booking', [lookup], { ref: r.ref }, { state })];
    p.reply = {
      text: b ? L('Booking ' + r.ref + ' has already been cancelled, so there’s nothing more to do. Would you like to book a new appointment?', 'Le rendez-vous ' + r.ref + ' est déjà annulé, vous n’avez rien d’autre à faire. Souhaitez-vous en prendre un nouveau ?')
        : L('I couldn’t find booking ' + r.ref + '. Please check the four digits on your confirmation, or call the clinic.', 'Je ne trouve pas le rendez-vous ' + r.ref + '. Vérifiez les quatre chiffres sur votre confirmation ou appelez le cabinet.'),
      quick: b ? [SAMPLE_QUESTIONS[0]] : [CALL_CLINIC],
      tone: b ? null : 'notice',
    };
    return p;
  }
  if ((conv.tries[r.ref] || 0) >= 3) {
    p.steps = [router, step('booking', [lookup, py('check_attempts', 1, L('Locked after 3 failed attempts in this conversation.', 'Bloqué après 3 échecs dans cette conversation.'))], { ref: r.ref }, { state: 'locked', details_disclosed: false })];
    p.reply = {
      text: L('For your security, this booking can’t be changed in this conversation. Please call the clinic.', 'Pour votre sécurité, ce rendez-vous ne peut plus être modifié dans cette conversation. Appelez le cabinet.'),
      quick: [CALL_CLINIC], tone: 'notice',
    };
    return p;
  }
  const trusted = b.convId === conv.id || conv.verified.includes(r.ref);
  p.steps = [router, step('booking', [lookup, py('check_identity', 2, trusted ? L('Already verified in this conversation.', 'Déjà vérifiée dans cette conversation.') : L('Must be verified before any details are shown.', 'Vérification requise avant tout affichage.'))],
    { ref: r.ref }, { state: trusted ? 'manage' : 'verify_identity', details_disclosed: trusted })];
  p.reply = trusted
    ? { text: L('Here’s your appointment. What would you like to do?', 'Voici votre rendez-vous. Que souhaitez-vous faire ?'), block: { type: 'manage', ref: r.ref } }
    : { text: L('I found that booking. To protect your privacy, please enter the last two digits of the mobile number used to book.', 'J’ai trouvé ce rendez-vous. Pour protéger vos données, saisissez les deux derniers chiffres du mobile utilisé lors de la réservation.'), block: { type: 'verify', ref: r.ref } };
  if (!trusted) p.apply = (c) => { c.verify = { ref: r.ref, tries: c.tries[r.ref] || 0, error: false }; };
  return p;
}

/* ------------------------------------------- button and form events
   None of these calls a model. The open session step decides the route. */
function planAction(event) {
  const { conv, bookings } = event.env;
  const action = (title, routing, ops, input, output) => {
    const p = base(event.type + conv.runs.length, title, 'booking', 1, 'session', routing);
    p.kind = 'action';
    p.intent.label = title;
    p.templated = true;
    p.steps = [sessionRoute(event.type), step('booking', ops, input, output)];
    return p;
  };
  /* Online changes close 24 hours before the appointment. */
  const tooLate = (ref) => {
    const b = bookings[ref];
    if (new Date(b.date + 'T' + b.time) - Date.now() >= 86400000) return null;
    const p = action(L('Change declined', 'Modification refusée'),
      L('An appointment is in progress. Booking applied the 24-hour rule without a model.', 'Rendez-vous en cours. La règle des 24 heures a été appliquée sans modèle.'),
      [py('check_policy', 3, L('Starts in less than 24 hours. No change made.', 'Début dans moins de 24 heures. Aucune modification.'))],
      { ref }, { allowed: false, status: 'booked' });
    p.reply = {
      text: L('Your appointment starts in less than 24 hours, so it can’t be changed online. It’s still booked. Please call the clinic and the team will help.',
        'Votre rendez-vous débute dans moins de 24 heures et ne peut plus être modifié en ligne. Il est toujours réservé. Appelez le cabinet, l’équipe vous aidera.'),
      quick: [CALL_CLINIC], tone: 'notice',
    };
    return p;
  };
  const direct = L('An appointment is in progress. Sent to Booking without a model.', 'Rendez-vous en cours. Transmis à Rendez-vous sans modèle.');

  switch (event.type) {
    case 'details': {
      const p = action(L('Contact details', 'Coordonnées'), direct,
        [py('validate_contact', 3, L('Checked the name and the French mobile number format.', 'Nom et format du mobile français vérifiés.')), py('read_calendar', 21, L('Read availability for the next six opening days.', 'Disponibilités lues pour six jours d’ouverture.'))],
        { name: '[NAME]', mobile: maskPhone(event.phone) }, { state: 'choose_slot', days: 6 });
      p.reply = {
        text: L('Thank you, ' + event.name.trim().split(/\s+/)[0] + '. Choose a day, then a time that suits you.', 'Merci, ' + event.name.trim().split(/\s+/)[0] + '. Choisissez un jour, puis une heure.'),
        block: { type: 'slots' },
      };
      p.apply = (c) => { c.draft = { ...c.draft, name: event.name.trim(), phone: event.phone.trim(), date: null, time: null }; };
      return p;
    }
    case 'date': {
      const day = availability(bookings, conv.draft && conv.draft.ref).find((d) => d.date === event.date);
      const p = action(L('Date selected', 'Date choisie'), direct,
        [py('read_calendar', 14, L('Read the free times for ' + event.date, 'Créneaux libres lus pour le ' + event.date))], { date: event.date }, { free_slots: day ? day.slots.length : 0 });
      p.apply = (c) => { c.draft = { ...c.draft, date: event.date, time: null }; };
      return p;
    }
    case 'time': {
      const p = action(L('Time selected', 'Heure choisie'), direct,
        [py('check_slot', 6, L('The time is still available.', 'Le créneau est toujours libre.')), py('hold_slot', 8, L('Time held during confirmation (demo).', 'Créneau bloqué le temps de confirmer (démo).'))],
        { date: conv.draft.date, time: event.time }, { state: 'awaiting_confirmation', held: true });
      p.apply = (c) => { c.draft = { ...c.draft, time: event.time }; };
      return p;
    }
    case 'confirm': {
      const d = conv.draft;
      const moving = d.mode === 'reschedule';
      let n = 5000 + Math.floor(hash(d.date + d.time + conv.id) * 4000);
      while (!moving && bookings['DT-' + n]) n += 1;
      const ref = moving ? d.ref : 'DT-' + n;
      const p = action(moving ? L('Appointment moved', 'Rendez-vous déplacé') : L('Appointment confirmed', 'Rendez-vous confirmé'), direct,
        [py('check_slot', 5, L('Checked availability again before saving.', 'Disponibilité revérifiée avant l’enregistrement.')), py(moving ? 'update_booking' : 'create_booking', 18, L('Saved as one transaction.', 'Enregistré en une seule transaction.'))],
        { date: d.date, time: d.time }, { state: 'confirmed', ref });
      p.reply = {
        text: moving ? L('Your appointment has been moved. Your reference hasn’t changed.', 'Votre rendez-vous a été déplacé. Votre référence reste la même.')
          : L('You’re all set. Please keep your reference in case you need to make a change.', 'C’est confirmé. Conservez votre référence si vous devez modifier le rendez-vous.'),
        block: { type: 'confirmation', ref, moved: moving },
      };
      p.apply = (c, db) => {
        db.bookings[ref] = moving ? { ...db.bookings[ref], date: d.date, time: d.time }
          : { ref, service: d.service, date: d.date, time: d.time, phone: d.phone, status: 'booked', convId: c.id };
        if (!c.refs.includes(ref)) c.refs.push(ref);
        c.draft = null;
      };
      return p;
    }
    case 'verify': {
      const b = bookings[event.ref];
      const ok = b.phone.replace(/\D/g, '').slice(-2) === event.digits;
      const tries = (conv.tries[event.ref] || 0) + 1;
      const locked = !ok && tries >= 3;
      const p = action(ok ? L('Identity verified', 'Identité vérifiée') : L('Verification failed', 'Échec de la vérification'), direct,
        [py('compare_digits', 3, ok ? L('The digits match.', 'Les chiffres correspondent.') : L('Attempt ' + tries + ' of 3 failed.', 'Échec de l’essai ' + tries + ' sur 3.'))],
        { ref: event.ref, digits: '••' }, { verified: ok, attempts: tries });
      if (ok) p.reply = { text: L('Thank you, that matches. What would you like to do with this appointment?', 'Merci, c’est bien cela. Que souhaitez-vous faire de ce rendez-vous ?'), block: { type: 'manage', ref: event.ref } };
      else if (locked) p.reply = { text: L('Those digits don’t match either. For your security, please call the clinic to change this booking.', 'Ces chiffres ne correspondent pas non plus. Pour votre sécurité, appelez le cabinet pour modifier ce rendez-vous.'), quick: [CALL_CLINIC], tone: 'notice' };
      p.apply = (c) => {
        if (ok) { c.verified.push(event.ref); c.refs.push(event.ref); c.verify = null; delete c.tries[event.ref]; }
        else { c.tries[event.ref] = tries; c.verify = locked ? null : { ref: event.ref, tries, error: true }; }
      };
      return p;
    }
    case 'cancel': {
      const declined = tooLate(event.ref);
      if (declined) return declined;
      const p = action(L('Appointment cancelled', 'Rendez-vous annulé'), direct,
        [py('check_policy', 3, L('More than 24 hours away, so changes are allowed.', 'Plus de 24 heures avant : modification autorisée.')), py('cancel_booking', 16, L('Status updated and time released.', 'Statut mis à jour et créneau libéré.'))],
        { ref: event.ref }, { status: 'cancelled', slot_released: true });
      p.reply = {
        text: L('Your appointment has been cancelled. Is there anything else I can help with?', 'Votre rendez-vous est annulé. Puis-je vous aider pour autre chose ?'),
        block: { type: 'cancelled', ref: event.ref }, quick: [SAMPLE_QUESTIONS[0]],
      };
      p.apply = (c, db) => { db.bookings[event.ref] = { ...db.bookings[event.ref], status: 'cancelled' }; };
      return p;
    }
    case 'keep': {
      const p = action(L('Appointment kept', 'Rendez-vous conservé'), direct,
        [py('close_request', 2, L('No change made.', 'Aucune modification.'))], { ref: event.ref }, { status: 'booked' });
      p.reply = { text: L('No problem. Your appointment hasn’t changed.', 'Aucun problème. Votre rendez-vous reste inchangé.') };
      return p;
    }
    case 'reschedule': {
      const declined = tooLate(event.ref);
      if (declined) return declined;
      const p = action(L('Move appointment', 'Déplacer le rendez-vous'), direct,
        [py('check_policy', 3, L('More than 24 hours away, so changes are allowed.', 'Plus de 24 heures avant : modification autorisée.')), py('read_calendar', 19, L('Read availability for the next six opening days.', 'Disponibilités lues pour six jours d’ouverture.'))],
        { ref: event.ref }, { state: 'choose_slot', days: 6 });
      p.reply = { text: L('Choose a new day and time. Your current appointment stays booked until you confirm.', 'Choisissez un nouveau créneau. Votre rendez-vous actuel est conservé jusqu’à votre confirmation.'), block: { type: 'slots' } };
      p.apply = (c, db) => { c.draft = { mode: 'reschedule', ref: event.ref, service: db.bookings[event.ref].service, date: null, time: null }; };
      return p;
    }
    case 'triageNone':
    case 'callback': {
      const asked = event.type === 'callback';
      const p = action(asked ? L('Callback request', 'Demande de rappel') : L('Triage follow-up', 'Suivi du triage'),
        L('Triage is in progress. Sent to Triage without a model.', 'Triage en cours. Transmis au Triage sans modèle.'), [], {}, {});
      p.intent = { key: 'emergency', label: INTENTS.emergency, confidence: 1, method: 'session' };
      p.steps[1] = asked
        ? step('triage', [py('create_staff_alert', 9, L('Added to the staff callback list (demo).', 'Ajouté à la liste de rappel de l’équipe (démo).'))], { mobile: maskPhone(event.phone) }, { alert: 'created', level: conv.urgency })
        : step('triage', [py('urgency_rules', 3, L('The level stays urgent. An answer can raise it, but not lower it.', 'Niveau urgent maintenu. Une réponse peut l’élever, jamais l’abaisser.'))], { new_signs: false }, { level: conv.urgency });
      p.validation = { status: 'rules', checks: [], note: L('Uses fixed escalation text.', 'Texte d’escalade fixe.') };
      p.reply = asked
        ? { text: L('Your callback request has been logged in this demo. Please don’t wait for the call if you get worse: call 15 or 112.', 'Votre demande de rappel est enregistrée dans cette démo. N’attendez pas l’appel si votre état s’aggrave : appelez le 15 ou le 112.') }
        : { text: L('Thank you. Please still call the clinic today. I can also ask the team to call you back. If breathing or swallowing becomes difficult, call 15 or 112 immediately.', 'Merci. Appelez tout de même le cabinet aujourd’hui. Je peux aussi demander à l’équipe de vous rappeler. Si vous avez du mal à respirer ou à avaler, appelez immédiatement le 15 ou le 112.'), block: { type: 'callback' } };
      if (asked) p.apply = (c) => { c.callback = event.phone; };
      return p;
    }
    default:
      throw new Error('Unknown event: ' + event.type);
  }
}

/* --------------------------------------------------------- staff summary */
function planSummary(conv) {
  const turns = conv.messages.filter((m) => m.role === 'patient').length;
  const tin = 240 + conv.messages.reduce((a, m) => a + tokenCount(typeof m.text === 'string' ? m.text : m.text.en), 0);
  const p = base('summary' + conv.runs.length, L('Staff summary', 'Synthèse pour l’équipe'), 'summary', 1, 'staff',
    L('Requested by a staff member. The patient-facing agents were not used.', 'Demandée par l’équipe. Les agents dédiés aux patients n’ont pas été utilisés.'));
  p.kind = 'staff';
  p.steps = [step('summary', [
    py('load_session', 5, L('Loaded ' + turns + ' patient messages and the session record.', turns + ' messages patient et données de session chargés.')),
    py('mask_identifiers', 2, L('Phone numbers masked and names removed.', 'Téléphones masqués et noms retirés.')),
    llm('write_summary', tin, 148, L('Writes the summary in a fixed structure.', 'Rédige la synthèse selon une structure fixe.')),
    py('validate_schema', 2, L('All required sections are present.', 'Toutes les rubriques requises sont présentes.')),
  ], { requested_by: 'staff', messages: conv.messages.length }, { format: 'handover.v1', identifiers: 'masked' })];
  p.validation = { status: 'rules', checks: [], note: L('Checked against a fixed structure. Staff must review it before use.', 'Structure contrôlée. Relecture par l’équipe indispensable.') };
  return p;
}

function buildSummary(conv, bookings) {
  const done = conv.runs.filter((r) => r.status === 'done' && r.plan.kind !== 'staff');
  const seen = new Set();
  const unique = (runs) => runs.filter((r) => !seen.has(r.plan.intent.label.en) && seen.add(r.plan.intent.label.en)).map((r) => r.plan.intent.label);
  const intents = unique(done.filter((r) => r.plan.kind === 'message'));
  const topics = done.filter((r) => r.plan.topic).map((r) => r.plan.topic);
  const appointments = conv.refs.map((ref) => bookings[ref]).filter(Boolean);
  const urgency = conv.urgency || 'none';
  const actions = [];
  if (urgency === 'red') actions.push(L('Contact the patient now and confirm they’ve reached 15 or 112.', 'Contacter le patient maintenant et vérifier qu’il a joint le 15 ou le 112.'));
  if (urgency === 'urgent') actions.push(conv.callback
    ? L('Call back today on ' + maskPhone(conv.callback) + '. A clinician must assess the symptoms.', 'Rappeler aujourd’hui au ' + maskPhone(conv.callback) + '. Les symptômes doivent être évalués par un praticien.')
    : L('Check whether the patient has called. A clinician must assess the symptoms.', 'Vérifier si le patient a appelé. Les symptômes doivent être évalués par un praticien.'));
  if (urgency === 'routine') actions.push(L('Offer a check-up for the discomfort mentioned.', 'Proposer une consultation pour la gêne signalée.'));
  appointments.filter((b) => b.status === 'cancelled').forEach((b) => actions.push(L('Offer the time released by ' + b.ref + ' to the waiting list.', 'Proposer le créneau libéré par ' + b.ref + ' à la liste d’attente.')));
  if (appointments.some((b) => b.status === 'booked')) actions.push(L('Check the patient’s Carte Vitale and mutuelle card when they arrive.', 'Vérifier la Carte Vitale et la carte de mutuelle à l’arrivée.'));
  if (done.some((r) => r.plan.intent.key === 'unknown')) actions.push(L('Answer the question that wasn’t covered by the clinic documents.', 'Répondre à la question absente des documents du cabinet.'));
  if (!actions.length) actions.push(L('No follow-up needed.', 'Aucun suivi nécessaire.'));
  return {
    intents, appointments, urgency, actions,
    info: [...new Set(topics)].map((t) => TOPICS[t].label),
    callback: conv.callback ? maskPhone(conv.callback) : null,
  };
}

function planTurn(event) {
  return event.type === 'text' ? planText(event) : planAction(event);
}

/* --------------------------------------------------------- demo scenarios */
const SCENARIOS = [
  { id: 'hello', icon: 'chat', label: L('Say hello', 'Dire bonjour'), path: L('Router → Chat', 'Routeur → Dialogue'), text: L('Hello', 'Bonjour') },
  { id: 'info', icon: 'info', label: L('Ask about insurance', 'Prise en charge'), path: L('Router → Info → Evaluator', 'Routeur → Info → Évaluateur'), text: L('Is my treatment covered by my mutuelle?', 'Mes soins sont-ils remboursés par ma mutuelle ?') },
  { id: 'booking', icon: 'booking', label: L('Book a cleaning', 'Réserver un détartrage'), path: L('Router → Booking', 'Routeur → Rendez-vous'), text: L('I’d like to book a dental cleaning', 'Je souhaite prendre rendez-vous pour un détartrage') },
  { id: 'emergency', icon: 'triage', label: L('Report an emergency', 'Signaler une urgence'), path: L('Router → Triage', 'Routeur → Triage'), text: L('I have severe tooth pain, my cheek is swollen and I have a fever', 'J’ai une douleur dentaire intense, la joue gonflée et de la fièvre') },
  { id: 'cancel', icon: 'cancel', label: L('Cancel a booking', 'Annuler un rendez-vous'), path: L('Router → Booking', 'Routeur → Rendez-vous'), text: L('I need to cancel my appointment, reference ' + DEMO_REF, 'Je dois annuler mon rendez-vous, référence ' + DEMO_REF) },
];

export { MODELS, SCENARIOS, SAMPLE_QUESTIONS, profile, usesLlm, classify, planTurn, planSummary, buildSummary, maskPhone, tokenCount };
