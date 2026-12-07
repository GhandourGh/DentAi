"""Time local mode (local model only, never Gemini) on 15 practice messages and print every reply for review.

    python scripts/local_mode_bench.py --model qwen2.5:7b

Uses a temporary calendar and no answer cache. "key fact" is a simple text check: read the replies as well.
"""
import argparse
import statistics
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# (conversation, list of acceptable agents for the LAST message, words of which one must be in the last reply)
CASES = [
    (["How much is a teeth cleaning, and does insurance cover it?"], ["Info"], ["60"]),
    (["wat does it cost to get my teef cleand"], ["Info"], ["60"]),
    (["combien coûte un détartrage ?"], ["Info"], ["60"]),
    (["vous êtes ouverts le samedi ?"], ["Info"], ["13:00", "13h"]),
    (["where are you located?"], ["Info"], ["12 Rue des Sourires"]),
    (["how much is a root canal?"], ["Info"], ["450"]),
    (["i might be 10 min late is that ok"], ["Info"], []),
    (["can I pay a big bill in several times?"], ["Info"], ["3 inst", "three inst"]),
    (["Do you offer Botox injections?"], ["Info"], ["not certain", "don't offer", "do not offer"]),
    (["how much is a crown?", "and is it covered?"], ["Info"], ["100% Sant", "artly", "partially"]),
    (["I love you"], ["Chat"], []),
    (["I want to book a filling", "Lina Haddad"], ["Booking"], ["day"]),
    (["My face is swollen and I have a fever"], ["Triage"], ["01 43 37 51 00"]),
    (["I fell off my bike and half my front tooth is gone"], ["Triage"], ["01 43 37 51 00"]),
    (["My cheek looks like a balloon since last night"], ["Triage"], ["01 43 37 51 00", "112"]),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="Ollama model (default: the one in the settings)")
    args = ap.parse_args()
    from dentai import config
    from dentai.llm import providers
    from dentai.orchestrator import Receptionist
    from dentai.tools import calendar

    def no_gemini(*a, **k):
        raise SystemExit("BUG: local mode tried to call Gemini")

    providers.call_gemini = no_gemini
    config.MOCK = False          # the benchmark needs the local model, whatever the environment says
    if args.model:
        for name in ("LOCAL_MODEL", "FREE_MODEL"):
            if hasattr(config, name):
                setattr(config, name, args.model)
    if not providers.ollama_available():
        sys.exit("Ollama is not running, or the model is not installed.")
    calendar.DB = Path(tempfile.mkdtemp()) / "calendar.db"
    model = getattr(config, "FREE_MODEL", "") or config.LOCAL_MODEL
    providers.call_ollama(model, "hi")   # load the model first, so loading time is not counted

    times, calls, bad = [], [], []
    for turns, agents, facts in CASES:
        bot = Receptionist()
        bot.llm.local_only, bot.llm.cache_enabled = True, False
        for msg in turns:
            before, t0 = len(bot.llm.session_log), time.time()
            out = bot.chat(msg)
            dt = time.time() - t0
        n = sum(r.tier == "local" for r in bot.llm.session_log[before:])
        if agents == ["Triage"] and bot.state.urgency not in ("urgent", "life-threatening"):
            out = {**out, "reply": f"[WRONG URGENCY: {bot.state.urgency}] " + out["reply"]}
        ok = "[WRONG URGENCY" not in out["reply"] and out["agent"] in agents and (not facts or any(f.lower() in out["reply"].lower() for f in facts))
        times.append(dt)
        calls.append(n)
        if not ok:
            bad.append(turns[-1])
        print(f"{'ok ' if ok else 'BAD'} {dt:5.1f}s {n} AI calls {out['agent']:8} {' / '.join(turns)}\n      {out['reply'][:330]}"
              .replace("\n\n", " "), flush=True)
    info = [t for t, c in zip(times, CASES) if c[1] == ["Info"]]
    print(f"\nMODEL {model}: median {statistics.median(times):.1f}s (clinic questions {statistics.median(info):.1f}s), "
          f"slowest {max(times):.1f}s, {sum(calls)} AI calls, failed checks {len(bad)}/{len(CASES)}: {bad}")


if __name__ == "__main__":
    main()
