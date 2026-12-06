/* The models behind each inference mode. The server picks the mode (DENTAI_MODEL_MODE); /health fills in the
   real model names from .env, so these are only placeholders until it answers. */
const MODELS = {
  local: { id: 'local', provider: 'Ollama', name: 'Local model', tag: 'local' },
  cloud: { id: 'cloud', provider: 'Google Gemini', name: 'Gemini (routed)', tag: 'gemini' },
};

/* Measured figures for a turn (the backend reports latency, tokens and cost per model call). */
const profile = (plan) => plan.measured;

const usesLlm = (plan) => plan.measured.calls > 0;

export { MODELS, profile, usesLlm };
