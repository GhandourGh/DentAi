"""Performance logs, without any message text.

logs/calls.jsonl     one line per model call (model, tokens, cost, cache hit, timings)
logs/requests.jsonl  one line per message (agents, number of calls, first text, total time)
Both have the same session_id and request_id, so calls can be grouped into real messages.
"""
import json
import time
from dataclasses import asdict, dataclass

from dentai import config

LOG_FILE = config.LOGS_DIR / "calls.jsonl"
REQUESTS_FILE = config.LOGS_DIR / "requests.jsonl"


@dataclass
class CallRecord:
    agent: str
    task: str
    model: str
    tier: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    cached: bool
    latency_s: float
    reason: str
    timestamp: float = 0.0
    session_id: str = ""
    request_id: str = ""
    mode: str = ""              # free / gemini / mock
    queue_s: float = 0.0        # waiting for another DentAi request (local model only, like the timings below)
    first_token_s: float = 0.0  # includes any wait inside Ollama caused by other apps
    load_s: float = 0.0
    read_s: float = 0.0         # reading the prompt
    write_s: float = 0.0        # writing the reply


def cost_of(model_key: str, tin: int, tout: int) -> float:
    pin, pout = config.PRICES.get(model_key, (0.0, 0.0))
    return round(tin / 1e6 * pin + tout / 1e6 * pout, 6)


def log(rec: CallRecord) -> None:
    rec.timestamp = time.time()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(rec)) + "\n")


def log_request(entry: dict) -> None:
    with open(REQUESTS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps({**entry, "timestamp": time.time()}) + "\n")


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)  # rough rule: ~4 characters per token
