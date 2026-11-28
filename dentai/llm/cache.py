"""Tiny SQLite cache: the same prompt to the same model is only paid for once."""
import hashlib
import sqlite3
import threading

from dentai import config

_DB = config.LOGS_DIR / "cache.db"
_lock = threading.Lock()


def _conn():
    c = sqlite3.connect(_DB, check_same_thread=False)
    c.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, value TEXT)")
    return c


def _key(model: str, prompt: str) -> str:
    return hashlib.sha256(f"{model}\n{prompt}".encode()).hexdigest()


def get(model: str, prompt: str) -> str | None:
    with _lock, _conn() as c:
        row = c.execute("SELECT value FROM cache WHERE key=?", (_key(model, prompt),)).fetchone()
    return row[0] if row else None


def put(model: str, prompt: str, value: str) -> None:
    with _lock, _conn() as c:
        c.execute("INSERT OR REPLACE INTO cache VALUES (?, ?)", (_key(model, prompt), value))


def clear() -> None:
    with _lock, _conn() as c:
        c.execute("DELETE FROM cache")
