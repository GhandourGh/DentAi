# Contributing

- `main` must always run. Work on a branch (`area/short-task`, for example `rag/better-chunking`) and open a pull
  request. Merge when `pytest -q` and `npm run build` (in `web/`) pass.
- **Never commit `.env` or any API key.** If a key leaks, delete it in Google AI Studio and make a new one.
- Tests run offline: `tests/conftest.py` forces mock mode and refuses network connections. A test that needs a model
  stubs the provider (see `tests/test_performance.py` for examples).
- Emergency rules and wording (`dentai/agents/triage_agent.py`, `data/templates/triage_script.md`) are fingerprinted in
  `tests/test_performance.py`. Changing them needs the owner's approval, then an updated fingerprint.
- Write `# Assumption:` in a comment when code relies on something not yet confirmed.
- Short, clear commit messages: what changed and why.
