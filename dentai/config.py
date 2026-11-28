"""Central settings. Everything is read from environment variables / .env."""
import os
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
# Checked 2026-11-28:
#  - cheap (gemini-3.5-flash-lite): $0.30 in / $2.50 out, Gemini API standard paid tier (several sources agree).
#  - strong (gemini-3.6-flash): $0.75 in / $3.75 out is the INTRODUCTORY Vertex AI price, valid until
#    31 Dec 2026, and NOT confirmed on the Gemini API pricing page. Re-check https://ai.google.dev/pricing.
PRICES = {
    CHEAP_MODEL: (0.30, 2.50),
    STRONG_MODEL: (0.75, 3.75),
    "local": (0.0, 0.0),
    "mock": (0.0, 0.0),
}
