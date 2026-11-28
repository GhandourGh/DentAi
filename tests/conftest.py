import pytest


@pytest.fixture(autouse=True)
def fresh_calendar(tmp_path, monkeypatch):
    """Each test gets its own empty calendar, so tests never depend on slots booked by earlier runs."""
    from dentai.tools import calendar
    monkeypatch.setattr(calendar, "DB", tmp_path / "calendar.db")
