/* Interface text that differs when the app talks to the real backend (the design's text describes the mock). */
const EN = {
  cloudSub: 'Gemini (paid)', switchCloud: 'Switch to Cloud (paid)', usedS: 'Given to the agent',
  stopped: 'You stopped waiting, but DentAi may still have handled this message (for example, a booking). Check before sending it again.',
  demoData: 'Live data from the DentAi API',
  costNote: 'Estimated Gemini cost (USD). Free mode is $0.',
  welcomeSub: 'Ask about our hours, prices, treatments and insurance, request an appointment, or get help with a dental emergency.',
  emergencyLine: 'For a life-threatening emergency, call 15 (SAMU) or 112.',
  suggest: ['How much is a teeth cleaning, and does insurance cover it?', 'Are you open on Saturday?', 'I want to book a filling', 'My face is swollen and I have a fever'],
  composerNote: 'DentAi is an AI. Course demo with an invented clinic: please don’t enter real health information.',
  failedSub: 'Your message is still here. Check that the API is running (uvicorn api.main:app), then try again.',
  offlineTitle: 'The selected model isn’t available.',
  offlineSub: 'Answers fall back to simple offline rules. Free mode needs Ollama running; Cloud needs GOOGLE_API_KEY in .env.',
  connectingTitle: 'Checking the DentAi API…',
  simulateLoss: 'Check the connection again',
  resetBody: 'This ends every conversation on the server and clears the costs shown here.',
  privacyItems: [
    ['Only what’s needed', 'Booking asks only for a name and phone number. It doesn’t ask for medical history.'],
    ['Temporary storage', 'Conversations live in the API server’s memory and are dropped when you delete them, reset or restart it.'],
    ['Masked identifiers', 'Phone numbers and emails are masked before anything is cached or logged.'],
    ['Local or cloud', 'Free mode sends messages only to Ollama on this computer. Cloud mode sends them to Google Gemini.'],
  ],
  summaryReview: 'AI-written summary for staff. Check it against the conversation before acting.',
  summaryLoadingSub: 'Only the Summary agent is running.',
  summaryErrorSub: 'The API didn’t answer. Check that it is running, then try again.',
  assumptionsBody: 'The column for the mode a message ran in shows measured times, tokens and cost from the backend. The other column is an estimate from the same tokens: local ~400 tokens/s read and ~20 tokens/s write; cloud ~8,000 / ~180 tokens/s at $0.30 / $2.50 per million tokens.',
  notBenchmark: 'Model latency is measured per call; the rest of the server time is counted as Python (rules, retrieval). Replies are not streamed yet, so time to first token equals the full response time.',
  reasoningNote: 'Shows routing decisions, model calls and tool activity, not a model’s private reasoning.',
  notDiagnosis: 'This is guidance on who to contact, not a medical diagnosis.',
  dialBody: 'This is a course demo. In a live service, this button would call {n}.',
  dialBodyText: 'This is a course demo. In a live service, this button would open a text message to {n}.',
};
const FR = {
  cloudSub: 'Gemini (payant)', switchCloud: 'Passer au cloud (payant)', usedS: 'Transmis à l’agent',
  stopped: 'Vous avez arrêté d’attendre, mais DentAi a peut-être quand même traité ce message (par exemple, un rendez-vous). Vérifiez avant de le renvoyer.',
  demoData: 'Données réelles de l’API DentAi',
  costNote: 'Coût Gemini estimé (USD). Le mode gratuit coûte 0 $.',
  welcomeSub: 'Posez vos questions sur nos horaires, tarifs, soins et remboursements, demandez un rendez-vous ou de l’aide en cas d’urgence.',
  emergencyLine: 'En cas d’urgence vitale, appelez le 15 (SAMU) ou le 112.',
  suggest: ['Combien coûte un détartrage, et est-il remboursé ?', 'Êtes-vous ouverts le samedi ?', 'Je voudrais prendre rendez-vous pour un plombage', 'J’ai le visage gonflé et de la fièvre'],
  composerNote: 'DentAi est une IA. Démo de cours avec un cabinet fictif : n’indiquez aucune information de santé réelle.',
  failedSub: 'Votre message est conservé. Vérifiez que l’API tourne (uvicorn api.main:app), puis réessayez.',
  offlineTitle: 'Le modèle choisi n’est pas disponible.',
  offlineSub: 'Les réponses passent par des règles hors ligne. Le mode gratuit demande Ollama ; le cloud demande GOOGLE_API_KEY.',
  connectingTitle: 'Vérification de l’API DentAi…',
  simulateLoss: 'Vérifier à nouveau la connexion',
  resetBody: 'Cela termine toutes les conversations sur le serveur et remet les coûts à zéro.',
  summaryReview: 'Synthèse rédigée par l’IA pour l’équipe. Vérifiez-la avant d’agir.',
  notDiagnosis: 'Ces consignes indiquent qui contacter, ce n’est pas un diagnostic médical.',
};

export function applyLiveText(UI) {
  Object.assign(UI.en, EN);
  Object.assign(UI.fr, FR);
}
