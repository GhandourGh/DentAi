import os
import sqlite3
import stat
from contextlib import closing

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api import lunex
from api.lunex_backup import copy_database


def test_snapshot_restore_preserves_committed_wal_and_revokes_sessions(tmp_path, monkeypatch):
    source = tmp_path / "live.sqlite3"
    backup = tmp_path / "backup.sqlite3"
    restored = tmp_path / "restored.sqlite3"
    monkeypatch.setattr(lunex, "DB", source)
    app = FastAPI()
    app.include_router(lunex.router)
    owner = TestClient(app)
    credentials = {"email": "backup@example.test", "password": "fictional-test-password"}
    assert owner.post("/lunex/register", json={**credentials, "business": "Sample Workshop"}).status_code == 201
    with closing(sqlite3.connect(source)) as live:
        assert live.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
        live.execute("BEGIN")
        live.execute("SELECT COUNT(*) FROM leads").fetchone()
        assert owner.post("/lunex/leads", json={"name": "Sample Lead", "contact": "sample@example.test"}).status_code == 201
        invitation = owner.post("/lunex/team/invites", json={"email": "staff@example.test", "role": "staff"}).json()
        assert os.path.getsize(str(source) + "-wal") > 0
        assert copy_database(source, backup, restoring=False) == backup
    assert stat.S_IMODE(backup.stat().st_mode) == 0o600
    assert copy_database(backup, restored, restoring=True) == restored
    assert owner.get("/lunex/workspace").status_code == 200
    monkeypatch.setattr(lunex, "DB", restored)
    assert owner.get("/lunex/workspace").status_code == 401
    assert owner.post("/lunex/team/join", json={
        "key": invitation["key"], "email": "staff@example.test", "password": credentials["password"],
    }).status_code == 404
    assert owner.post("/lunex/login", json=credentials).status_code == 200
    data = owner.get("/lunex/workspace").json()
    assert data["profile"]["name"] == "Sample Workshop"
    assert data["leads"][0]["contact"] == "sample@example.test"
    with pytest.raises(FileExistsError):
        copy_database(backup, restored, restoring=True)


def test_copy_refuses_unrelated_database_and_conflicting_destination(tmp_path):
    source = tmp_path / "unrelated.sqlite3"
    destination = tmp_path / "new.sqlite3"
    with closing(sqlite3.connect(source)) as connection, connection:
        connection.execute("CREATE TABLE unrelated (id INTEGER)")
    with pytest.raises(ValueError, match="not a Lunex"):
        copy_database(source, destination, restoring=True)
    assert not destination.exists()
    (tmp_path / "new.sqlite3-wal").touch()
    with pytest.raises(FileExistsError):
        copy_database(source, destination, restoring=True)
