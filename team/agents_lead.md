# Agents lead

**You own:** `dentai/agents/`, `dentai/orchestrator.py`, `data/templates/`.

**How it works now:** `orchestrator.py` sends each message to the Router agent, then to Info (RAG), Booking or Triage.
Info answers go through the Evaluator; if they fail, Info retries with the strong model. The Summary agent fills
`call_summary.md` at the end. Triage urgency is decided by fixed rules from `triage_script.md`; the LLM only writes the words.

## To do
- [ ] Test the live (Gemini) version of each agent and fix the prompts.
- [ ] Booking: understand "tomorrow", "next week", reject Sundays and times outside opening hours (read `02_opening_hours.md`).
- [ ] Use the `appointment_reminder.md` template (e.g. show the reminder text after a booking).
- [ ] Add a few more red-flag phrases to triage, and make sure nothing urgent can be missed.
- [ ] Draw the agent diagram for the report and slides.
