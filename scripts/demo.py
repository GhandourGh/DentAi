"""Run the 4 demo scenarios in the terminal:  python scripts/demo.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dentai import config  # noqa: E402
from dentai.orchestrator import Receptionist  # noqa: E402

SCENARIOS = {
    "1. Info": ["How much is a teeth cleaning, and does insurance cover it?"],
    "2. Booking": ["I want to book a filling next Thursday.", "My name is Lina Haddad", "10:30"],
    "3. Emergency": ["My face is swollen and I have a fever."],
    "4. Unknown": ["Do you do implants on Sundays?"],
}

print(f"Configured: {'MOCK (offline)' if config.MOCK else f'{config.CHEAP_MODEL} / {config.STRONG_MODEL}'}"
      + (f" + local fallback {config.LOCAL_MODEL}" if config.LOCAL_MODEL else "") + "\n")
used = {}
for name, messages in SCENARIOS.items():
    bot = Receptionist()
    print("=" * 70, f"\n{name}")
    for m in messages:
        out = bot.chat(m)
        print(f"\nPatient: {m}\nDentAi [{out['agent']}]: {out['reply']}")
        for t in out["trace"]:
            print(f"   · {t}")
    print("\n--- Staff summary ---\n" + bot.summary())
    print(f"\nCost of this conversation: ${bot.total_cost()}")
    for r in bot.llm.session_log:
        print(f"   {r.agent:<10} {r.task:<9} {r.model:<18} cached={r.cached} ${r.cost_usd}")
        used[r.model] = used.get(r.model, 0) + 1

print("\nModels that actually answered:", ", ".join(f"{m} x{n}" for m, n in used.items()))
