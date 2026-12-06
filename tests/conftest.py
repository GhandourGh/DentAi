"""Shared test setup. Tests run offline: mock mode is forced before any DentAi module reads its settings,
and network connections fail, so no test can reach Gemini or a local Ollama server by accident."""
import os
import socket

os.environ["DENTAI_MOCK"] = "1"
os.environ["GOOGLE_API_KEY"] = ""   # load_dotenv never overrides a variable that is already set

import pytest


def _no_network(self, address):
    raise ConnectionRefusedError(f"tests run offline (tried to connect to {address})")


socket.socket.connect = _no_network


@pytest.fixture(autouse=True)
def fresh_calendar(tmp_path, monkeypatch):
    """Each test gets its own empty calendar, so tests never depend on slots booked by earlier runs."""
    from dentai.tools import calendar
    monkeypatch.setattr(calendar, "DB", tmp_path / "calendar.db")


@pytest.fixture(autouse=True)
def private_logs_and_caches(tmp_path, monkeypatch):
    """Tests must not write fake calls or answers into the app's own log and caches."""
    from dentai.llm import cache, costs, semantic_cache
    monkeypatch.setattr(costs, "LOG_FILE", tmp_path / "calls.jsonl")
    monkeypatch.setattr(costs, "REQUESTS_FILE", tmp_path / "requests.jsonl")
    monkeypatch.setattr(cache, "_DB", tmp_path / "cache.db")
    semantic_cache.flush()
    semantic_cache._col.cache_clear()
    monkeypatch.setattr(semantic_cache, "DIR", tmp_path / "semantic")
    yield
    semantic_cache.flush()
    semantic_cache._col.cache_clear()
