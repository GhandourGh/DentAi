# How we work together

## Branches
- `main` must always run. Never push broken code to `main`.
- Make one branch per task, named `role/short-task`, for example:
  `rag/better-chunking`, `agents/booking-dates`, `routing/cost-table`, `ui/demo-buttons`, `report/part2-gdpr`.

```bash
git checkout main && git pull            # start from the latest version
git checkout -b agents/booking-dates     # create your branch
# ...work...
git add -A && git commit -m "Booking: understand 'tomorrow' and 'next week'"
git push -u origin agents/booking-dates
```
Then open a Pull Request on GitHub and ask one teammate to look at it. Merge when `pytest -q` passes.

## Rules
- **Never commit `.env` or any API key.** `.env` is in `.gitignore`. If you leak a key, delete it in Google AI Studio and make a new one.
- Run `pytest -q` and `python scripts/demo.py` before opening a Pull Request.
- Stay inside your folder when possible (see `team/`). If you must change someone else's file, tell them in the group chat.
- If you assume something, write `# Assumption:` in a comment so we can list it in the report's "limits" section.
- Short, clear commit messages: what changed and why.
