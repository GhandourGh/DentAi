"""Central settings. Everything is read from environment variables / .env."""
import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

CORPUS_DIR = ROOT / "data" / "corpus"
TEMPLATES_DIR = ROOT / "data" / "templates"
VECTORSTORE_DIR = ROOT / "vectorstore"
LOGS_DIR = ROOT / "logs"
LOGS_DIR.mkdir(exist_ok=True)

COLLECTION_NAME = "dentai_corpus"

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
CHEAP_MODEL = os.getenv("CHEAP_MODEL", "gemini-3.5-flash-lite")
STRONG_MODEL = os.getenv("STRONG_MODEL", "gemini-3.6-flash")
LOCAL_MODEL = os.getenv("LOCAL_MODEL", "").strip()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
# "fallback": Ollama answers only when Gemini fails (quota, offline).  "intent": Ollama also does intent detection.
LOCAL_ROLE = os.getenv("LOCAL_ROLE", "fallback")
# Which models answer patients, chosen by whoever runs the server (never by the patient):
#   "local": the Ollama model below only, so no message leaves this machine and nothing is paid for.
#   "cloud": routed Gemini (cheap + strong), with Ollama and offline rules as fallbacks.
MODEL_MODE = os.getenv("DENTAI_MODEL_MODE", "local").strip().lower()
if MODEL_MODE not in ("local", "cloud"):
    raise ValueError(f"DENTAI_MODEL_MODE must be 'local' or 'cloud', not {MODEL_MODE!r}")
# Developer tools: the API adds traces, model calls, timings and costs to each reply, and the web app shows its
# "Behind the scenes" inspector. Off by default.
DEV_TOOLS = os.getenv("DENTAI_DEV_TOOLS", "0") == "1"

# Local mode: its model (default: LOCAL_MODEL) and how many chunks to read. On a laptop,
# reading the prompt takes longer than writing the reply, so local mode reads at most 4 chunks + the clinic card
# (3 missed "is it expensive to fix a cavity" in the hard retrieval set).
FREE_MODEL = os.getenv("FREE_MODEL", "").strip() or LOCAL_MODEL
FREE_TOP_K = int(os.getenv("FREE_TOP_K", "4"))
OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE", "30m")  # keep the model in memory between messages

# Local model time limits (seconds). Connect: is Ollama there? Silence: longest wait without any data (it must cover
# reading a long prompt on a busy Mac). Total: longest whole call. Queue: longest wait for DentAi's own turn.
OLLAMA_CONNECT_TIMEOUT = 3
OLLAMA_SILENCE_TIMEOUT = 60
OLLAMA_TOTAL_TIMEOUT = 90
OLLAMA_QUEUE_TIMEOUT = 60
GEMINI_TIMEOUT = 45
# Longer Gemini deadlines for tasks that write long answers, in seconds (the deadline is sent to Google with the
# request, so a short one ends in "504 DEADLINE_EXCEEDED"). Tasks not listed use GEMINI_TIMEOUT.
GEMINI_TIMEOUT_TASK: dict[str, int] = {}

# Saved answers are dropped after this long. They also stop matching as soon as a clinic document, the prompt,
# the mode (local/cloud) or the model changes.
CACHE_TTL_S = int(os.getenv("CACHE_TTL_HOURS", "24")) * 3600

# Longest reply per task for the local model, in tokens: about 2-3 times the longest seen in the latency audit,
# so it only stops runaway answers. Not applied to Gemini, whose limit would also count hidden thinking tokens.
MAX_TOKENS = {"intent": 40, "rewrite": 40, "booking": 120, "chat": 120, "info": 220, "evaluate": 120,
              "triage": 400, "summary": 300}

# Mock mode = no model calls at all, only offline rules. Forced with DENTAI_MOCK=1, and on automatically in cloud
# mode without a Gemini key. Local mode needs no key: it only talks to Ollama.
MOCK = os.getenv("DENTAI_MOCK", "0") == "1" or (MODEL_MODE == "cloud" and not GOOGLE_API_KEY)

# Placeholder bookings in a new calendar day (dentai/tools/calendar.py), so availability looks realistic while the
# clinic data is sample data. Set DENTAI_SAMPLE_BOOKINGS=0 for a real calendar.
SAMPLE_BOOKINGS = os.getenv("DENTAI_SAMPLE_BOOKINGS", "1") == "1"

# Retrieval settings
CHUNK_SIZE = 600       # characters per chunk
CHUNK_OVERLAP = 100
TOP_K = 4
# Chroma returns cosine *distance* (0 = identical). Above this, a chunk counts as "not relevant".
MAX_DISTANCE = 0.75    # tuned with eval/retrieval_eval.py
MIN_BM25 = 4.0         # BM25 score above which a keyword match counts as relevant
RETRIEVAL_MODE = "hybrid"  # or "vector"
QUERY_REWRITE = os.getenv("QUERY_REWRITE", "1") == "1"  # one cheap LLM call to clean the query before search

# Price per 1M tokens in USD (input, output) on the PAID tier. On the free tier the real cost is 0,
# but the call log still records what it would cost.
# Checked 2026-11-28 on the official Gemini API pricing page (standard paid tier; output includes thinking tokens):
#  - cheap (gemini-3.5-flash-lite): $0.30 in / $2.50 out.
#  - strong (gemini-3.6-flash): $0.75 in / $3.75 out until 31 Dec 2026, then $1.50 / $7.50.
PRICES = {
    CHEAP_MODEL: (0.30, 2.50),
    STRONG_MODEL: (0.75, 3.75) if date.today() < date(2027, 1, 1) else (1.50, 7.50),
    "local": (0.0, 0.0),
    "mock": (0.0, 0.0),
}
