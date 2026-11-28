"""Log every LLM call (model, tokens, cost, cache hit) to logs/calls.jsonl."""
import json
import time
from dataclasses import asdict, dataclass

from dentai import config

LOG_FILE = config.LOGS_DIR / "calls.jsonl"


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


def cost_of(model_key: str, tin: int, tout: int) -> float:
    pin, pout = config.PRICES.get(model_key, (0.0, 0.0))
    return round(tin / 1e6 * pin + tout / 1e6 * pout, 6)


def log(rec: CallRecord) -> None:
    rec.timestamp = time.time()
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(rec)) + "\n")


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)  # rough rule: ~4 characters per token
