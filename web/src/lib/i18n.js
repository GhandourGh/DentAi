/* Interface text, European formatting and text streaming helpers. */

const UI = {
  en: {
    newChat: 'New conversation', conversations: 'Conversations', emptyChat: 'New conversation', scenarios: 'Demo scenarios', staffSummary: 'Staff summary',
    inference: 'AI inference', local: 'Free', localSub: 'Local Ollama', cloud: 'Cloud', cloudSub: 'Gemini',
    connected: 'Connected', connecting: 'Connecting…', offline: 'Disconnected',
    simulateLoss: 'Simulate a lost connection', reconnect: 'Reconnect', switchLocal: 'Switch to Local', switchCloud: 'Switch to Cloud',
    localProcessing: 'Processed on this computer', cloudProcessing: 'Processed in the cloud',
    sessionCost: 'This session', totalCost: 'All sessions', costNote: 'Estimated API cost, demo data',
    resetDemo: 'Reset demo', collapse: 'Collapse navigation', expand: 'Expand navigation', openMenu: 'Open navigation', closeMenu: 'Close navigation', navigation: 'Navigation and demo controls',
    online: 'Receptionist online 24/7', clinicOpen: 'Clinic open', clinicClosed: 'Clinic closed', language: 'Language', privacy: 'Privacy',
    inspector: 'Behind the scenes', openInspector: 'Show Behind the scenes', closeInspector: 'Hide Behind the scenes', demoData: 'Simulated demo data',
    morning: 'Good morning.', afternoon: 'Good afternoon.', evening: 'Good evening.', welcome: 'How can we help?',
    welcomeSub: 'Book or change an appointment, or ask about our hours, prices and insurance.',
    emergencyLine: 'For a life-threatening emergency, call 15 or 112.',
    suggest: ['I’d like to book a dental cleaning', 'What are your opening hours?', 'How much do your treatments cost?', 'Is my treatment covered by my mutuelle?'],
    placeholder: 'Write your message', send: 'Send message', stop: 'Stop response', messageLabel: 'Your message',
    composerNote: 'Demo with fictional data. Please don’t enter real health information.',
    you: 'You', assistant: 'DentAi', loading: 'Opening reception…', chatLog: 'Conversation', latest: 'Latest messages',
    understanding: 'Understanding your request…', searching: 'Searching clinic information…', availability: 'Checking appointment availability…', preparing: 'Preparing your response…',
    stopped: 'Response stopped.', failed: 'We couldn’t prepare a response.', failedSub: 'Your message is still here. Reconnect or switch models, then try again.', retry: 'Try again',
    offlineTitle: 'The AI model is disconnected.', offlineSub: 'Appointment buttons and emergency guidance still work.',
    connectingTitle: 'Reconnecting to the AI model…',
    sourcesOne: '1 source', sourcesMany: '{n} sources', updated: 'Updated', viewRun: 'View trace', from: 'from',
    name: 'Full name', mobile: 'Mobile number', namePh: 'Camille Laurent', mobilePh: '06 39 98 24 61', continue: 'See available times', fillDemo: 'Use demo details',
    nameError: 'Enter your first and last name.', mobileError: 'Enter a French mobile number, such as 06 39 98 24 61.',
    detailsWhy: 'These details are used only for your appointment. In this demo, they’re cleared when you close or reload the page.', detailsSent: 'My details have been entered.',
    chooseDay: 'Choose a day', chooseTime: 'Choose a time', full: 'Full', noTimes: 'This day is full. Please choose another.', pickDayFirst: 'Choose a day to see the available times.',
    freeOne: '1 time', freeMany: '{n} times', confirmBooking: 'Confirm appointment', confirmMove: 'Confirm new time', confirmText: 'Please confirm this appointment.',
    booked: 'Appointment confirmed', moved: 'Appointment moved', cancelled: 'Appointment cancelled', yourAppointment: 'Your appointment',
    reference: 'Reference', when: 'Date and time', treatment: 'Treatment', dentist: 'Dentist', place: 'Address', at: 'at', minutes: 'min',
    reschedule: 'Reschedule', cancel: 'Cancel appointment', keep: 'Keep appointment', cancelText: 'Please cancel my appointment.', rescheduleText: 'I’d like to choose another time.', keepText: 'I’ll keep my appointment.',
    released: 'This time is available to other patients again.',
    digits: 'Last two digits', verify: 'Verify', digitsHint: 'For the demo booking, enter 47.', digitsHintOwn: 'Use the mobile number from this booking.', digitsError: 'Those digits don’t match. Attempt {n} of 3.', digitsFormat: 'Enter two digits.', verifySent: 'I’ve entered the digits.',
    levels: ['Routine', 'Urgent', 'Emergency'], urgencyLevel: 'Urgency level',
    urgentTitle: 'Speak to someone today', redTitle: 'Call 15 or 112 now', nextSteps: 'What to do next',
    urgentSteps: ['Call the clinic and say your symptoms are urgent.', 'If breathing or swallowing becomes difficult, the swelling spreads quickly or bleeding won’t stop, call 15 or 112 immediately.', 'If the clinic is closed or doesn’t answer, call 15. They can tell you where to get care.'],
    redSteps: ['Call 15 (SAMU) or 112 now. If you can’t speak or hear, text 114.', 'Tell them your symptoms and your exact location.', 'Follow the operator’s instructions. If you can, ask someone to stay with you.'],
    callClinic: 'Call the clinic', call15: 'Call 15', call112: 'Call 112', text114: 'Text 114',
    notDiagnosis: 'This is guidance on who to contact, not a medical diagnosis. The demo wording hasn’t been clinically validated.',
    noneText: 'I have neither of these.', callbackLabel: 'Number to call back', requestCallback: 'Request a callback', callbackText: 'Please ask the team to call me back.',
    close: 'Close', dialTitle: 'No call will be made', dialTitleText: 'No message will be sent',
    dialBody: 'This is a prototype. In the live service, this button would call {n}.', dialBodyText: 'This is a prototype. In the live service, this button would open a text message to {n}.', dialReal: 'If you have a real emergency, use your phone now.', understood: 'Got it',
    resetTitle: 'Reset the demo?', resetBody: 'This clears your conversations, bookings, cache and costs, and restores the sample data.', resetConfirm: 'Reset demo', goBack: 'Go back',
    privacyTitle: 'Your privacy in this demo',
    privacyItems: [
      ['Only what’s needed', 'Booking asks only for a name and mobile number. It doesn’t ask for medical history.'],
      ['Temporary storage', 'Conversations stay in this page’s memory and disappear when you close or reload it.'],
      ['Masked identifiers', 'The simulated pipeline masks phone numbers and emails before the model step. Names typed in free text are not detected.'],
      ['Local or cloud', 'In the live service, Free mode would process messages locally and Cloud mode would send them to an external provider. This demo sends neither.'],
    ],
    privacyLive: 'A live service would need its own GDPR, health-data hosting (HDS) and clinical safety reviews.',
    deleteChat: 'Delete this conversation',
    summaryTitle: 'Staff summary', summaryLoading: 'Preparing the summary…', summaryLoadingSub: 'Only the Summary Agent is running.',
    summaryEmpty: 'Nothing to summarise yet', summaryEmptySub: 'Start a conversation or run a demo scenario, then request a summary.',
    summaryError: 'The summary couldn’t be prepared', summaryErrorSub: 'The AI model is disconnected. Reconnect or switch models, then try again.', summaryStopped: 'Summary stopped',
    sIntent: 'Patient intent', sAppointments: 'Appointments', sInfo: 'Information provided', sUrgency: 'Urgency', sActions: 'Follow-up', none: 'None', sCallback: 'Callback number',
    urgencyNames: { none: 'None reported', routine: 'Routine', urgent: 'Urgent, contact today', red: 'Emergency, contact now' },
    statusNames: { booked: 'Booked', cancelled: 'Cancelled' },
    summaryReview: 'Simulated AI summary. Identifiers are masked. Check it against the conversation before acting.', copy: 'Copy summary', copied: 'Copied', copyFailed: 'Copy failed. Select the text instead.',
    tabs: ['Execution trace', 'RAG sources', 'Performance'],
    noRun: 'No trace yet', noRunSub: 'Send a message or run a scenario to see which agents respond and why.',
    runOf: '{n} of {m}', prevRun: 'Previous trace', nextRun: 'Next trace', runPicker: 'Selected trace',
    running: 'Running', done: 'Completed', stoppedS: 'Stopped', error: 'Failed', queued: 'Queued', skipped: 'Skipped', idle: 'Idle', unreached: 'Not reached', notReached: 'The run ended before this agent started.',
    intent: 'Detected intent', confidence: 'confidence', decidedBy: 'Decided by',
    methods: { rules: 'Python rules', llm: 'LLM classifier', cache: 'Semantic cache', session: 'Session state', staff: 'Staff request' },
    agentMap: 'Agent route', selectAgent: 'Select an agent to see its details.', onRequest: 'On request',
    timeline: 'Execution timeline', delivery: 'Delivery', llmWork: 'Includes LLM', pyWork: 'Python only', deliveryWork: 'Text display',
    measures: 'Measurements', llmCalls: 'LLM calls', tokens: 'Tokens in / out', ttft: 'Time to first token', latency: 'Total latency', cost: 'Cost per message', cache: 'Answer cache', validation: 'Validation',
    cacheNames: { hit: 'Hit', miss: 'Miss', bypass: 'Not used' },
    validationNames: { passed: 'Passed', cached: 'Passed (cached)', abstained: 'No answer generated', rules: 'Fixed rules', not_required: 'Not required', pending: 'Pending' },
    purpose: 'Purpose', engine: 'Engine', model: 'Model', time: 'Time', operations: 'Operations', input: 'Input', output: 'Output', notRun: 'This agent wasn’t needed for this message.', waitingRun: 'This agent hasn’t finished yet.', noModel: 'No LLM', deterministic: 'Deterministic Python', llmPlus: 'LLM + Python',
    kinds: { python: 'Python', vector: 'Vector', llm: 'LLM' },
    retrieved: 'Retrieved passages', threshold: 'Threshold', usedS: 'Used in answer', belowS: 'Below threshold', reusedS: 'Used, from cache',
    noRag: 'No documents used', noRagSub: 'This route doesn’t need RAG, so retrieval was skipped.', cacheKey: 'Cache key', ragPending: 'Retrieval hasn’t finished yet.', ragFailed: 'Retrieval didn’t finish in this run.',
    compare: 'Same message in each mode', metric: 'Metric', used: 'Used', estimate: 'Estimate', sessionTokens: 'Session tokens', responseLatency: 'Response latency', tokenTotal: 'Total tokens',
    chartTitle: 'Response latency by trace', chartSub: 'Up to 6 completed traces, local and cloud', sessionCostRow: 'Session cost', assumptions: 'Simulation settings',
    assumptionsBody: 'Local: reads 1,500 tokens/s and writes 42 tokens/s. Cloud: reads 12,000 tokens/s and writes 190 tokens/s. Illustrative cloud rates: €0.28 input and €2.30 output per million tokens.',
    notBenchmark: 'Every figure is simulated demo data, not a live benchmark. Local API cost excludes hardware and electricity.',
    reasoningNote: 'Shows routing decisions and tool activity, not a model’s private reasoning.',
  },
  fr: {
    newChat: 'Nouvelle conversation', conversations: 'Conversations', emptyChat: 'Nouvelle conversation', scenarios: 'Scénarios de démo', staffSummary: 'Synthèse équipe',
    inference: 'Inférence IA', local: 'Gratuit', localSub: 'Ollama local', cloud: 'Cloud', cloudSub: 'Gemini',
    connected: 'Connecté', connecting: 'Connexion…', offline: 'Déconnecté',
    simulateLoss: 'Simuler une perte de connexion', reconnect: 'Reconnecter', switchLocal: 'Passer en local', switchCloud: 'Passer au cloud',
    localProcessing: 'Traitement sur cet ordinateur', cloudProcessing: 'Traitement dans le cloud',
    sessionCost: 'Cette session', totalCost: 'Toutes les sessions', costNote: 'Coût API estimé, données de démo',
    resetDemo: 'Réinitialiser', collapse: 'Réduire la navigation', expand: 'Développer la navigation', openMenu: 'Ouvrir la navigation', closeMenu: 'Fermer la navigation', navigation: 'Navigation et commandes de démo',
    online: 'Accueil en ligne 24 h/24', clinicOpen: 'Cabinet ouvert', clinicClosed: 'Cabinet fermé', language: 'Langue', privacy: 'Confidentialité',
    inspector: 'En coulisses', openInspector: 'Afficher En coulisses', closeInspector: 'Masquer En coulisses', demoData: 'Données simulées',
    morning: 'Bonjour.', afternoon: 'Bonjour.', evening: 'Bonsoir.', welcome: 'Comment pouvons-nous vous aider ?',
    welcomeSub: 'Prenez ou modifiez un rendez-vous, ou renseignez-vous sur nos horaires, tarifs et remboursements.',
    emergencyLine: 'En cas d’urgence vitale, appelez le 15 ou le 112.',
    suggest: ['Je souhaite prendre rendez-vous pour un détartrage', 'Quels sont vos horaires d’ouverture ?', 'Quels sont les tarifs de vos soins ?', 'Mes soins sont-ils remboursés par ma mutuelle ?'],
    placeholder: 'Écrivez votre message', send: 'Envoyer le message', stop: 'Arrêter la réponse', messageLabel: 'Votre message',
    composerNote: 'Démo avec données fictives. N’indiquez aucune information de santé réelle.',
    you: 'Vous', assistant: 'DentAi', loading: 'Ouverture de l’accueil…', chatLog: 'Conversation', latest: 'Derniers messages',
    understanding: 'Analyse de votre demande…', searching: 'Recherche dans les informations du cabinet…', availability: 'Vérification des disponibilités…', preparing: 'Préparation de la réponse…',
    stopped: 'Réponse interrompue.', failed: 'Nous n’avons pas pu préparer de réponse.', failedSub: 'Votre message est conservé. Reconnectez-vous ou changez de modèle, puis réessayez.', retry: 'Réessayer',
    offlineTitle: 'Le modèle d’IA est déconnecté.', offlineSub: 'Les boutons de rendez-vous et les consignes d’urgence restent disponibles.',
    connectingTitle: 'Reconnexion au modèle d’IA…',
    sourcesOne: '1 source', sourcesMany: '{n} sources', updated: 'Mis à jour le', viewRun: 'Voir la trace', from: 'à partir de',
    name: 'Nom complet', mobile: 'Téléphone mobile', namePh: 'Camille Laurent', mobilePh: '06 39 98 24 61', continue: 'Voir les disponibilités', fillDemo: 'Utiliser des données de démo',
    nameError: 'Saisissez votre prénom et votre nom.', mobileError: 'Saisissez un mobile français, par exemple 06 39 98 24 61.',
    detailsWhy: 'Ces données servent uniquement à votre rendez-vous. Dans cette démo, elles sont effacées à la fermeture ou au rechargement de la page.', detailsSent: 'Mes coordonnées sont saisies.',
    chooseDay: 'Choisissez un jour', chooseTime: 'Choisissez une heure', full: 'Complet', noTimes: 'Cette journée est complète. Choisissez-en une autre.', pickDayFirst: 'Choisissez un jour pour voir les horaires disponibles.',
    freeOne: '1 créneau', freeMany: '{n} créneaux', confirmBooking: 'Confirmer le rendez-vous', confirmMove: 'Confirmer le nouveau créneau', confirmText: 'Je confirme ce rendez-vous.',
    booked: 'Rendez-vous confirmé', moved: 'Rendez-vous déplacé', cancelled: 'Rendez-vous annulé', yourAppointment: 'Votre rendez-vous',
    reference: 'Référence', when: 'Date et heure', treatment: 'Soin', dentist: 'Praticien', place: 'Adresse', at: 'à', minutes: 'min',
    reschedule: 'Déplacer', cancel: 'Annuler le rendez-vous', keep: 'Conserver', cancelText: 'Je confirme l’annulation.', rescheduleText: 'Je souhaite choisir un autre créneau.', keepText: 'Je conserve mon rendez-vous.',
    released: 'Ce créneau est de nouveau disponible pour les autres patients.',
    digits: 'Deux derniers chiffres', verify: 'Vérifier', digitsHint: 'Pour le rendez-vous de démo, saisissez 47.', digitsHintOwn: 'Utilisez le mobile associé à ce rendez-vous.', digitsError: 'Ces chiffres ne correspondent pas. Essai {n} sur 3.', digitsFormat: 'Saisissez deux chiffres.', verifySent: 'J’ai saisi les chiffres.',
    levels: ['Courant', 'Urgent', 'Urgence vitale'], urgencyLevel: 'Niveau d’urgence',
    urgentTitle: 'Contactez quelqu’un aujourd’hui', redTitle: 'Appelez le 15 ou le 112 maintenant', nextSteps: 'Que faire maintenant',
    urgentSteps: ['Appelez le cabinet et précisez que vos symptômes sont urgents.', 'Si vous avez du mal à respirer ou à avaler, si le gonflement s’étend rapidement ou si un saignement ne s’arrête pas, appelez immédiatement le 15 ou le 112.', 'Si le cabinet est fermé ou ne répond pas, appelez le 15 pour savoir où vous faire soigner.'],
    redSteps: ['Appelez le 15 (SAMU) ou le 112 maintenant. Si vous ne pouvez ni parler ni entendre, envoyez un SMS au 114.', 'Indiquez vos symptômes et votre adresse exacte.', 'Suivez les consignes de l’opérateur. Si possible, demandez à quelqu’un de rester avec vous.'],
    callClinic: 'Appeler le cabinet', call15: 'Appeler le 15', call112: 'Appeler le 112', text114: 'SMS au 114',
    notDiagnosis: 'Ces consignes vous indiquent qui contacter. Elles ne constituent pas un diagnostic médical. Texte de démonstration non validé cliniquement.',
    noneText: 'Je n’ai aucun de ces signes.', callbackLabel: 'Numéro à rappeler', requestCallback: 'Demander un rappel', callbackText: 'Je souhaite être rappelé par l’équipe.',
    close: 'Fermer', dialTitle: 'Aucun appel ne sera passé', dialTitleText: 'Aucun SMS ne sera envoyé',
    dialBody: 'Ceci est un prototype. Dans le service réel, ce bouton appellerait le {n}.', dialBodyText: 'Ceci est un prototype. Dans le service réel, ce bouton ouvrirait un SMS destiné au {n}.', dialReal: 'En cas d’urgence réelle, utilisez votre téléphone maintenant.', understood: 'J’ai compris',
    resetTitle: 'Réinitialiser la démo ?', resetBody: 'Vos conversations, rendez-vous, cache et coûts seront effacés. Les données d’exemple seront rétablies.', resetConfirm: 'Réinitialiser', goBack: 'Retour',
    privacyTitle: 'Vos données dans cette démo',
    privacyItems: [
      ['Le strict nécessaire', 'Un rendez-vous ne demande qu’un nom et un mobile, aucun antécédent médical.'],
      ['Stockage temporaire', 'Les conversations restent dans la mémoire de la page et disparaissent à sa fermeture ou à son rechargement.'],
      ['Identifiants masqués', 'Le pipeline simulé masque les téléphones et e-mails avant l’étape du modèle. Les noms saisis en texte libre ne sont pas détectés.'],
      ['Local ou cloud', 'En service réel, le mode Gratuit traiterait les messages en local et le mode Cloud les enverrait à un prestataire. Cette démo n’envoie rien.'],
    ],
    privacyLive: 'Un service réel exigerait ses propres vérifications RGPD, hébergement HDS et sécurité clinique.',
    deleteChat: 'Supprimer cette conversation',
    summaryTitle: 'Synthèse pour l’équipe', summaryLoading: 'Préparation de la synthèse…', summaryLoadingSub: 'Seul l’agent Synthèse s’exécute.',
    summaryEmpty: 'Rien à résumer pour l’instant', summaryEmptySub: 'Démarrez une conversation ou lancez un scénario, puis demandez une synthèse.',
    summaryError: 'La synthèse n’a pas pu être préparée', summaryErrorSub: 'Le modèle d’IA est déconnecté. Reconnectez-vous ou changez de modèle, puis réessayez.', summaryStopped: 'Synthèse interrompue',
    sIntent: 'Demande du patient', sAppointments: 'Rendez-vous', sInfo: 'Informations fournies', sUrgency: 'Urgence', sActions: 'Suivi', none: 'Aucun élément', sCallback: 'Numéro à rappeler',
    urgencyNames: { none: 'Aucune signalée', routine: 'Courant', urgent: 'Urgent, contacter aujourd’hui', red: 'Urgence vitale, contacter maintenant' },
    statusNames: { booked: 'Réservé', cancelled: 'Annulé' },
    summaryReview: 'Synthèse IA simulée. Identifiants masqués. Vérifiez-la dans la conversation avant d’agir.', copy: 'Copier la synthèse', copied: 'Copié', copyFailed: 'Échec de la copie. Sélectionnez le texte.',
    tabs: ['Trace', 'Sources RAG', 'Performances'],
    noRun: 'Aucune trace', noRunSub: 'Envoyez un message ou lancez un scénario pour voir quels agents répondent et pourquoi.',
    runOf: '{n} sur {m}', prevRun: 'Trace précédente', nextRun: 'Trace suivante', runPicker: 'Trace sélectionnée',
    running: 'En cours', done: 'Terminé', stoppedS: 'Interrompu', error: 'Échec', queued: 'En attente', skipped: 'Ignoré', idle: 'Inactif', unreached: 'Non atteint', notReached: 'L’exécution s’est terminée avant le démarrage de cet agent.',
    intent: 'Intention détectée', confidence: 'de confiance', decidedBy: 'Décidé par',
    methods: { rules: 'Règles Python', llm: 'Classifieur LLM', cache: 'Cache sémantique', session: 'État de session', staff: 'Demande de l’équipe' },
    agentMap: 'Parcours des agents', selectAgent: 'Sélectionnez un agent pour voir ses détails.', onRequest: 'Sur demande',
    timeline: 'Chronologie d’exécution', delivery: 'Affichage', llmWork: 'Avec LLM', pyWork: 'Python seul', deliveryWork: 'Affichage du texte',
    measures: 'Mesures', llmCalls: 'Appels LLM', tokens: 'Tokens entrée / sortie', ttft: 'Délai du premier token', latency: 'Latence totale', cost: 'Coût par message', cache: 'Cache de réponses', validation: 'Validation',
    cacheNames: { hit: 'Trouvé', miss: 'Absent', bypass: 'Non utilisé' },
    validationNames: { passed: 'Validée', cached: 'Validée (cache)', abstained: 'Aucune réponse générée', rules: 'Règles fixes', not_required: 'Non requise', pending: 'En attente' },
    purpose: 'Rôle', engine: 'Moteur', model: 'Modèle', time: 'Durée', operations: 'Opérations', input: 'Entrée', output: 'Sortie', notRun: 'Cet agent n’était pas nécessaire pour ce message.', waitingRun: 'Cet agent n’a pas encore terminé.', noModel: 'Aucun LLM', deterministic: 'Python déterministe', llmPlus: 'LLM + Python',
    kinds: { python: 'Python', vector: 'Vecteur', llm: 'LLM' },
    retrieved: 'Passages trouvés', threshold: 'Seuil', usedS: 'Utilisé', belowS: 'Sous le seuil', reusedS: 'Utilisé, depuis le cache',
    noRag: 'Aucun document utilisé', noRagSub: 'Ce parcours ne nécessite pas de RAG : la recherche a été ignorée.', cacheKey: 'Clé de cache', ragPending: 'La recherche n’est pas encore terminée.', ragFailed: 'La recherche n’a pas abouti lors de cette exécution.',
    compare: 'Le même message dans chaque mode', metric: 'Mesure', used: 'Utilisé', estimate: 'Estimation', sessionTokens: 'Tokens de la session', responseLatency: 'Latence de réponse', tokenTotal: 'Total de tokens',
    chartTitle: 'Latence de réponse par trace', chartSub: 'Jusqu’à 6 traces terminées, local et cloud', sessionCostRow: 'Coût de la session', assumptions: 'Paramètres de simulation',
    assumptionsBody: 'Local : lecture à 1 500 tokens/s, écriture à 42 tokens/s. Cloud : lecture à 12 000 tokens/s, écriture à 190 tokens/s. Tarifs cloud indicatifs : 0,28 € en entrée et 2,30 € en sortie par million de tokens.',
    notBenchmark: 'Tous les chiffres sont simulés, sans mesure réelle. Le coût API local exclut le matériel et l’électricité.',
    reasoningNote: 'Affiche les décisions de routage et l’activité des outils, pas le raisonnement privé d’un modèle.',
  },
};

const locale = (lang) => (lang === 'fr' ? 'fr-FR' : 'en-GB');
const tr = (value, lang) => (value == null ? '' : typeof value === 'string' ? value : value[lang]);
const fill = (text, values) => text.replace(/\{(\w+)\}/g, (_, k) => values[k]);

/* The mock prices everything in euros; the real backend reports API cost in US dollars. */
let currency = 'EUR';
const setCurrency = (code) => { currency = code; };

function money(value, lang, whole) {
  const digits = whole ? 0 : value > 0 ? 5 : 2;
  return new Intl.NumberFormat(lang === 'fr' ? 'fr-FR' : 'en-IE', { style: 'currency', currency, minimumFractionDigits: digits, maximumFractionDigits: digits }).format(value);
}
const number = (value, lang, digits) => new Intl.NumberFormat(locale(lang), { minimumFractionDigits: digits || 0, maximumFractionDigits: digits || 0 }).format(value);
const duration = (ms, lang) => (ms == null ? '—' : ms < 1000 ? number(Math.round(ms), lang) + ' ms' : number(ms / 1000, lang, 2) + ' s');
const clock = (at, lang) => new Intl.DateTimeFormat(locale(lang), { hour: '2-digit', minute: '2-digit', hour12: false }).format(at);
const asDate = (iso) => new Date(iso + 'T12:00:00');
const longDate = (iso, lang) => new Intl.DateTimeFormat(locale(lang), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(asDate(iso));
const numericDate = (iso, lang) => new Intl.DateTimeFormat(locale(lang), { day: '2-digit', month: '2-digit', year: 'numeric' }).format(asDate(iso));
const dayParts = (iso, lang) => ({
  weekday: new Intl.DateTimeFormat(locale(lang), { weekday: 'short' }).format(asDate(iso)),
  day: new Intl.DateTimeFormat(locale(lang), { day: 'numeric' }).format(asDate(iso)),
  month: new Intl.DateTimeFormat(locale(lang), { month: 'short' }).format(asDate(iso)),
});
function listStamp(at, lang) {
  if (new Date(at).toDateString() === new Date().toDateString()) return clock(at, lang);
  return new Intl.DateTimeFormat(locale(lang), { day: '2-digit', month: '2-digit' }).format(at);
}

/* Cuts text at a token boundary, then splits out [n] citation markers. */
function segments(text, progress) {
  const tokens = text.match(/\[\d+\]|\s+|[^\s[]{1,5}|\[/g) || [];
  const shown = progress >= 1 ? text : tokens.slice(0, Math.ceil(tokens.length * progress)).join('');
  return shown.split('\n\n').map((p) => ({
    parts: p.split(/(\[\d+\])/).filter(Boolean).map((s) => {
      const m = s.match(/^\[(\d+)\]$/);
      return m ? { cite: Number(m[1]), text: null } : { cite: null, text: s };
    }),
  }));
}

const validName = (v) => /^\S{2,}(\s+\S{2,})+$/.test(v.trim());
const validMobile = (v) => /^(\+33\s?|0)[67]([\s.-]?\d{2}){4}$/.test(v.trim());

/* Plain-text version of the summary for the clipboard. */
function summaryText(data, lang) {
  const t = UI[lang];
  const list = (items) => (items.length ? items.map((x) => '- ' + x).join('\n') : '- ' + t.none);
  const out = [t.summaryTitle.toUpperCase(),
    t.sUrgency + '\n- ' + t.urgencyNames[data.urgency],
    t.sIntent + '\n' + list(data.intents.map((x) => tr(x, lang))),
    t.sAppointments + '\n' + list(data.appointments.map((b) => b.ref + ', ' + numericDate(b.date, lang) + ' ' + b.time + ', ' + t.statusNames[b.status])),
    t.sInfo + '\n' + list(data.info.map((x) => tr(x, lang)))];
  if (data.callback) out.push(t.sCallback + '\n- ' + data.callback);
  out.push(t.sActions + '\n' + list(data.actions.map((x) => tr(x, lang))), t.summaryReview);
  return out.join('\n\n');
}

export { UI, tr, fill, setCurrency, money, number, duration, clock, longDate, numericDate, dayParts, listStamp, segments, validName, validMobile, summaryText };
