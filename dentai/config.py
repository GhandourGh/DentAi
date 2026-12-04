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

# Clinic plan page (staff view): the digital transformation framework papers (Wade 2015, Peter 2018/2024, Elia et al.
# 2024) and the clinic's business case have their own corpus and vector store, so the receptionist's index is untouched.
DT_CORPUS_DIR = ROOT / "data" / "dt_corpus"
DT_VECTORSTORE_DIR = ROOT / "vectorstore_dt"
# The framework papers themselves: put corpus.zip in data/ (or unzip it to data/corpus/). Not in Git.
DT_PAPERS = [ROOT / "data" / "corpus.zip", ROOT / "data" / "corpus"]
DT_COLLECTION_NAME = "dt_frameworks"
DT_TOP_K = 5

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
CHEAP_MODEL = os.getenv("CHEAP_MODEL", "gemini-3.5-flash-lite")
STRONG_MODEL = os.getenv("STRONG_MODEL", "gemini-3.6-flash")
LOCAL_MODEL = os.getenv("LOCAL_MODEL", "").strip()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
# "fallback": Ollama answers only when Gemini fails (quota, offline).  "intent": Ollama also does intent detection.
LOCAL_ROLE = os.getenv("LOCAL_ROLE", "fallback")
# Free mode (Streamlit switch): its model (default: LOCAL_MODEL) and how many chunks to read. On a laptop,
# reading the prompt takes longer than writing the reply, so Free mode reads at most 4 chunks + the clinic card
# (3 missed "is it expensive to fix a cavity" in the hard retrieval set).
FREE_MODEL = os.getenv("FREE_MODEL", "").strip() or LOCAL_MODEL
FREE_TOP_K = int(os.getenv("FREE_TOP_K", "4"))
OLLAMA_KEEP_ALIVE = os.getenv("OLLAMA_KEEP_ALIVE", "30m")  # keep the model in memory between messages

# Local model time limits (seconds). Connect: is Ollama there? Silence: longest wait without any data (it must cover
# reading a long prompt on a busy Mac). Total: longest whole call. Queue: longest wait for DentAi's own turn.
OLLAMA_CONNECT_TIMEOUT = 3
OLLAMA_SILENCE_TIMEOUT = 60
OLLAMA_TOTAL_TIMEOUT = 90
# The clinic plan steps write long JSON; a 7B model on a laptop needs a few minutes for them.
OLLAMA_TOTAL_TIMEOUT_TASK = {"plan": 150, "canvas": 300, "strategy": 300, "roadmap": 360, "critique": 300}
OLLAMA_QUEUE_TIMEOUT = 60
GEMINI_TIMEOUT = 45
# The clinic plan writes long JSON and the strong model thinks first: 45 s ended in "504 DEADLINE_EXCEEDED" (the
# deadline is sent to Google with the request). Plan steps get longer; the patient chat keeps 45 s.
GEMINI_TIMEOUT_TASK = {"plan": 60, "canvas": 120, "strategy": 120, "roadmap": 90, "critique": 120}

# Saved answers are dropped after this long. They also stop matching as soon as a clinic document, the prompt,
# the mode (Free/Gemini) or the model changes.
CACHE_TTL_S = int(os.getenv("CACHE_TTL_HOURS", "24")) * 3600

# Longest reply per task for the local model, in tokens: about 2-3 times the longest seen in the latency audit,
# so it only stops runaway answers. Not applied to Gemini, whose limit would also count hidden thinking tokens.
MAX_TOKENS = {"intent": 40, "rewrite": 40, "booking": 120, "chat": 120, "info": 220, "evaluate": 120,
              "triage": 400, "summary": 300,
              "plan": 400, "canvas": 1400, "strategy": 1000, "roadmap": 1600, "critique": 900}

# Clinic plan: after the code checks, a Critic agent (strong model) reviews the finished plan for inconsistencies,
# omissions, weak points and under-treated risks. One extra call per plan; PLAN_CRITIQUE=0 turns it off.
PLAN_CRITIQUE = os.getenv("PLAN_CRITIQUE", "1") == "1"

# Mock mode = no API calls at all. Turned on automatically when there is no key.
MOCK = os.getenv("DENTAI_MOCK", "0") == "1" or not GOOGLE_API_KEY

# Retrieval settings (RAG lead: tune these)
CHUNK_SIZE = 600       # characters per chunk
CHUNK_OVERLAP = 100
TOP_K = 4
# Chroma returns cosine *distance* (0 = identical). Above this, a chunk counts as "not relevant".
MAX_DISTANCE = 0.75    # tuned with eval/retrieval_eval.py
MIN_BM25 = 4.0         # BM25 score above which a keyword match counts as relevant
RETRIEVAL_MODE = "hybrid"  # or "vector"
QUERY_REWRITE = os.getenv("QUERY_REWRITE", "1") == "1"  # one cheap LLM call to clean the query before search

# Price per 1M tokens in USD (input, output) on the PAID tier. On the free tier we pay 0,
# but we still log what it WOULD cost, to compare routing strategies in the report.
# Checked 2026-11-28 on the official Gemini API pricing page (standard paid tier; output includes thinking tokens):
#  - cheap (gemini-3.5-flash-lite): $0.30 in / $2.50 out.
#  - strong (gemini-3.6-flash): $0.75 in / $3.75 out until 31 Dec 2026, then $1.50 / $7.50.
PRICES = {
    CHEAP_MODEL: (0.30, 2.50),
    STRONG_MODEL: (0.75, 3.75) if date.today() < date(2027, 1, 1) else (1.50, 7.50),
    "local": (0.0, 0.0),
    "mock": (0.0, 0.0),
}
