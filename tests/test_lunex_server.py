from threading import Event

import requests
from fastapi.testclient import TestClient

from api import lunex, lunex_server
from api.lunex_server import create_app


def test_staging_serves_frontend_without_legacy_endpoints(tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<html>Lunex UI</html>")
    (dist / "assets" / "entry-abc.js").write_text("export {};")
    client = TestClient(create_app(dist, origin="https://lunex.example.test"))
    assert client.get("/healthz").json() == {"status": "ok"}
    for path in ("/", "/workspace", "/manage-booking", "/join-team", "/request/" + "a" * 32):
        response = client.get(path)
        assert response.status_code == 200 and "Lunex UI" in response.text
        assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
        assert response.headers["x-frame-options"] == "DENY"
        assert response.headers["cache-control"] == ("no-cache" if path == "/" else "no-store")
    embed = client.get("/receptionist/" + "a" * 32)
    assert embed.status_code == 200 and "frame-ancestors" not in embed.headers["content-security-policy"]
    assert embed.headers["cache-control"] == "no-store"
    assert "x-frame-options" not in embed.headers and embed.headers["referrer-policy"] == "no-referrer"
    assert "immutable" in client.get("/assets/entry-abc.js").headers["cache-control"]
    assert client.get("/api/lunex/workspace").headers["cache-control"] == "no-store"
    assert client.get("/api/lunex/workspace").status_code == 401
    for path in ("/api/knowledge", "/api/health", "/api/chat", "/docs", "/chat"):
        assert client.get(path).status_code == 404
    rejected = client.post("/api/lunex/logout", headers={"Origin": "https://other.example.test"})
    assert rejected.status_code == 403
    assert rejected.headers["cache-control"] == "no-store"
    assert client.post("/api/lunex/logout", headers={"Origin": "https://lunex.example.test"}).status_code == 200


def test_authenticated_workspace_and_downloads_are_not_cacheable(tmp_path, monkeypatch):
    monkeypatch.setattr(lunex, "DB", tmp_path / "cache-test.sqlite3")
    monkeypatch.setenv("LUNEX_PUBLIC_REGISTRATION", "1")
    client = TestClient(create_app(tmp_path))
    created = client.post("/api/lunex/register", json={
        "business": "Cache Test", "email": "cache@example.test", "password": "test-cache-password",
    })
    assert created.status_code == 201
    assert created.headers["cache-control"] == "no-store"
    for path in ("/workspace", "/intake", "/leads/export"):
        response = client.get("/api/lunex" + path)
        assert response.status_code == 200
        assert response.headers["cache-control"] == "no-store"


def test_missing_build_reports_unavailable(tmp_path):
    client = TestClient(create_app(tmp_path / "missing"))
    assert client.get("/").status_code == 503
    assert client.get("/assets/missing.js").status_code == 404


def test_staging_lifespan_starts_retention_worker(tmp_path, monkeypatch):
    observed = Event()

    def purge():
        observed.set()
        return 0

    monkeypatch.setattr("api.lunex_server.purge_expired_public_transcripts", purge)
    with TestClient(create_app(tmp_path / "missing")) as client:
        assert client.get("/healthz").status_code == 200
        assert observed.wait(timeout=2)


def test_readiness_distinguishes_build_database_and_assistant_failures(tmp_path, monkeypatch):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text('<script src="/assets/app.js"></script><link href="/assets/app.css">')
    (dist / "assets" / "app.js").write_text("export {};")
    (dist / "assets" / "app.css").touch()
    monkeypatch.setattr(lunex, "DB", tmp_path / "lunex.sqlite3")
    monkeypatch.setattr(lunex, "MODEL", "sample")
    response = requests.Response()
    response.status_code = 200
    response._content = b'{"models":[{"model":"sample:latest"}]}'
    monkeypatch.setattr(lunex_server.requests, "get", lambda *_, **__: response)
    client = TestClient(create_app(dist))
    missing = client.get("/readyz")
    assert missing.status_code == 503
    assert missing.json()["checks"] == {"web": True, "database": False, "assistant": True}
    assert not lunex.DB.exists()
    with lunex.db():
        pass
    ready = client.get("/readyz")
    assert ready.status_code == 200 and ready.headers["cache-control"] == "no-store"
    (dist / "assets" / "app.css").unlink()
    response._content = b'{"models":[{"model":"different:latest"}]}'
    degraded = client.get("/readyz")
    assert degraded.status_code == 503
    assert degraded.json()["checks"] == {"web": False, "database": True, "assistant": False}
    assert client.get("/healthz").status_code == 200


def test_unreachable_or_invalid_model_registry_is_not_ready(monkeypatch):
    def offline(*args, **kwargs):
        assert kwargs["timeout"] == (.6, 1)
        raise requests.ConnectionError("private endpoint unavailable")

    monkeypatch.setattr(lunex_server.requests, "get", offline)
    assert not lunex_server.model_ready()
