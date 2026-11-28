"""Check that your Gemini key and model names work:  python scripts/check_key.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dentai import config  # noqa: E402

if not config.GOOGLE_API_KEY:
    sys.exit("No GOOGLE_API_KEY in .env. Get a free key at https://aistudio.google.com/apikey")

from dentai.llm.providers import call_gemini  # noqa: E402

ok = True
for model in [config.CHEAP_MODEL, config.STRONG_MODEL]:
    try:
        text, tin, tout = call_gemini(model, "Reply with the single word OK.")
        print(f"✅ {model}: {text!r} ({tin} in / {tout} out tokens)")
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"❌ {model}: {type(e).__name__}: {e}")
if not ok:
    print("\nCommon fixes: 400 API_KEY_INVALID -> copy the key again from AI Studio;"
          " 404 NOT_FOUND -> change CHEAP_MODEL/STRONG_MODEL in .env; 429 -> free-tier limit, wait a minute.")
