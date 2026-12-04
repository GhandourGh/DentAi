"""Tiny SQLite cache: the same prompt to the same model, in the same mode, is only paid for once.

The prompt contains the document text it used, so a changed document gives a new key. Entries also expire.
"""
import hashlib
import sqlite3
import threading
import time
from contextlib import closing

from dentai import config

_DB = config.LOGS_DIR / "cache.db"
_lock = threading.Lock()
_next_cleanup = 0.0


def _conn():
    c = sqlite3.connect(_DB, check_same_thread=False)
    c.execute("CREATE TABLE IF NOT EXISTS responses (key TEXT PRIMARY KEY, value TEXT, created_at REAL)")
    return c


def _key(model: str, prompt: str, scope: str) -> str:
    return hashlib.sha256(f"{scope}\n{model}\n{prompt}".encode()).hexdigest()


def get(model: str, prompt: str, scope: str = "") -> str | None:
    with _lock, closing(_conn()) as c:
        row = c.execute("SELECT value FROM responses WHERE key=? AND created_at>=?",
                        (_key(model, prompt, scope), time.time() - config.CACHE_TTL_S)).fetchone()
    return row[0] if row else None


def put(model: str, prompt: str, value: str, scope: str = "") -> None:
    global _next_cleanup
    now = time.time()
    with _lock, closing(_conn()) as c, c:
        c.execute("INSERT OR REPLACE INTO responses VALUES (?, ?, ?)", (_key(model, prompt, scope), value, now))
        if now >= _next_cleanup:
            c.execute("DELETE FROM responses WHERE created_at<?", (now - config.CACHE_TTL_S,))
            _next_cleanup = now + 3600


def delete(model: str, prompt: str, scope: str = "") -> None:
    with _lock, closing(_conn()) as c, c:
        c.execute("DELETE FROM responses WHERE key=?", (_key(model, prompt, scope),))


def clear() -> None:
    with _lock, closing(_conn()) as c, c:
        c.execute("DELETE FROM responses")
        c.execute("DROP TABLE IF EXISTS cache")   # format used before entries had a mode and a date
