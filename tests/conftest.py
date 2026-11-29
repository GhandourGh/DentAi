import pytest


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
