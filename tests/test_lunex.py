import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
import requests
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api import lunex


@pytest.fixture
def api(tmp_path, monkeypatch):
    monkeypatch.setattr(lunex, "DB", tmp_path / "test.sqlite3")
    app = FastAPI()
    app.include_router(lunex.router)
    return app


def register(client, name):
    credentials = {"email": f"{name}@example.test", "password": "valid-test-password"}
    assert client.post("/lunex/register", json={**credentials, "business": name}).status_code == 201
    return credentials


def events(response):
    assert response.status_code == 200
    return [json.loads(line) for line in response.text.splitlines()]


def appointment():
    day = datetime.now(ZoneInfo("Europe/Paris")).date() + timedelta(days=7)
    while day.weekday() > 4:
        day += timedelta(days=1)
    return {"name": "Test Customer", "service": "Consultation", "start": f"{day}T10:00", "minutes": 60}


def test_rate_limit_is_atomic_and_expires_at_the_window_boundary(api, monkeypatch):
    stamp = [1000]
    monkeypatch.setattr(lunex, "now", lambda: stamp[0])
    separate_app = FastAPI()
    separate_app.include_router(lunex.router)
    clients = [TestClient(app) for app in (api, separate_app)]
    body = {"email": "unknown@example.test", "password": "valid-test-password"}
    with ThreadPoolExecutor(max_workers=8) as pool:
        responses = list(pool.map(lambda index: clients[index % 2].post("/lunex/login", json=body), range(8)))
    assert sorted(response.status_code for response in responses) == [401] * 6 + [429] * 2
    assert {response.headers["Retry-After"] for response in responses if response.status_code == 429} == {"60"}
    stamp[0] += 59
    assert clients[0].post("/lunex/login", json=body).headers["Retry-After"] == "1"
    stamp[0] += 1
    assert clients[1].post("/lunex/login", json=body).status_code == 401


def test_closed_registration_keeps_existing_owner_access(api, monkeypatch):
    client = TestClient(api)
    credentials = register(client, "Alpha")
    assert client.get("/lunex/registration").json() == {"open": True}
    monkeypatch.setenv("LUNEX_PUBLIC_REGISTRATION", "0")
    assert client.get("/lunex/registration").json() == {"open": False}
    assert client.post("/lunex/register", json={
        "business": "Bravo", "email": "bravo@example.test", "password": "valid-test-password",
    }).status_code == 403
    assert client.post("/lunex/logout").status_code == 200
    assert client.post("/lunex/login", json=credentials).status_code == 200
    assert client.get("/lunex/workspace").json()["profile"]["name"] == "Alpha"


def test_owner_sessions_and_tenant_isolation(api, monkeypatch):
    a, b = TestClient(api), TestClient(api)
    assert a.get("/lunex/workspace").status_code == 401
    credentials = register(a, "Alpha")
    register(b, "Bravo")
    assert "HttpOnly" in a.post("/lunex/login", json=credentials).headers["set-cookie"]
    profile = a.get("/lunex/workspace").json()["profile"]
    assert a.put("/lunex/profile", json={**profile, "timezone": "Bad/Zone"}).status_code == 422
    assert a.put("/lunex/profile", json={**profile, "knowledge": "Private Test Price €56"}).status_code == 200
    lead = {"name": "Test Customer", "contact": "example@example.test", "status": "Qualified"}
    saved = a.post("/lunex/leads", json=lead)
    assert saved.status_code == 201
    assert a.post("/lunex/leads", json=lead).status_code == 409
    assert b.put(f"/lunex/leads/{saved.json()['id']}", json=lead).status_code == 404
    assert b.get("/lunex/workspace").json()["leads"] == []
    assert "example@example.test" in a.get("/lunex/leads/export").text
    assert "example@example.test" not in b.get("/lunex/leads/export").text
    assert TestClient(api).get("/lunex/leads/export").status_code == 401

    def fake_stream(messages):
        assert "Private Test Price €56" in messages[0]["content"]
        yield "Test reply"

    monkeypatch.setattr(lunex.provider, "stream", fake_stream)
    cid = a.post("/lunex/conversations", json={}).json()["id"]
    endpoint = f"/lunex/conversations/{cid}"
    assert events(a.post(f"{endpoint}/messages", json={"message": "What is the price?"}))[-1] == {"done": True}
    assert a.get(endpoint).json()[1]["text"] == "Test reply"
    assert b.get(endpoint).status_code == 404
    monkeypatch.setattr(lunex.provider, "extract", lambda *_: json.dumps({
        "name": None, "contact": "invented@example.test", "service": "Price enquiry", "notes": None,
    }))
    assert b.post(f"{endpoint}/lead-draft").status_code == 404
    assert a.post(f"{endpoint}/lead-draft").json()["contact"] is None
    assert a.get("/lunex/workspace").json()["metrics"]["Leads"] == 1
    assert "error" in events(b.post(f"{endpoint}/messages", json={"message": "Hello"}))[0]
    assert a.post("/lunex/logout").status_code == 200
    assert a.get("/lunex/workspace").status_code == 401


def test_transactional_conflict_reschedule_and_cancel(api):
    a, b = TestClient(api), TestClient(api)
    register(a, "Alpha")
    register(b, "Bravo")
    original = appointment()
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _: a.post("/lunex/appointments", json=original), range(2)))
    assert sorted(response.status_code for response in responses) == [201, 409]
    booked = next(response.json()["id"] for response in responses if response.status_code == 201)
    assert b.post("/lunex/appointments", json=original).status_code == 201
    assert b.delete(f"/lunex/appointments/{booked}").status_code == 404
    assert a.put(f"/lunex/appointments/{booked}", json={**original, "start": original["start"].replace("10:00", "12:00")}).status_code == 200
    assert a.post("/lunex/appointments", json=original).status_code == 201
    assert a.delete(f"/lunex/appointments/{booked}").status_code == 200
    assert a.get("/lunex/workspace").json()["metrics"]["Confirmed appointments"] == 1


def test_demo_isolation_and_provider_failure(api, monkeypatch):
    client = TestClient(api)
    register(client, "Workspace")
    cid = client.post("/lunex/conversations", json={"example": 1}).json()["id"]
    url = f"/lunex/conversations/{cid}"

    def unavailable(messages):
        assert "Northside Auto" in messages[0]["content"]
        assert "Workspace" not in messages[0]["content"]
        raise requests.ConnectionError()

    monkeypatch.setattr(lunex.provider, "stream", unavailable)
    assert "error" in events(client.post(f"{url}/messages", json={"message": "Hours?"}))[0]
    assert client.get(url).status_code == 404
    assert client.get("/lunex/workspace").json()["metrics"]["Conversations"] == 0
    monkeypatch.setattr(lunex.provider, "stream", lambda _: iter(["We open at nine."]))
    assert events(client.post(f"{url}/messages", json={"message": "Hours?"}))[-1] == {"done": True}


def test_customer_intake_link_revocation_and_isolation(api):
    a, b, guest = TestClient(api), TestClient(api), TestClient(api)
    register(a, "Alpha")
    register(b, "Bravo")
    assert guest.put("/lunex/intake", json={"enabled": True}).status_code == 401
    assert a.get("/lunex/intake").json() == {"slug": None, "requests": []}
    assert a.put("/lunex/intake", json={"enabled": True}).status_code == 200
    slug = a.get("/lunex/intake").json()["slug"]
    endpoint = f"/lunex/intake/public/{slug}"
    assert guest.get(endpoint).json() == {"name": "Alpha"}
    body = {"name": "Test Customer", "contact": "visitor@example.test", "details": "Can I book a consultation?"}
    assert guest.post(endpoint, json={**body, "contact": "invalid"}).status_code == 422
    assert guest.post(endpoint, json=body).json() == {"received": True}
    assert guest.get("/lunex/intake").status_code == 401
    inbox = a.get("/lunex/intake").json()["requests"]
    assert len(inbox) == 1 and inbox[0]["details"] == body["details"]
    assert inbox[0]["lead_id"] is None
    lead_body = {"name": body["name"], "contact": " Visitor@Example.Test "}
    other_lead = b.post("/lunex/leads", json=lead_body).json()["id"]
    assert a.get("/lunex/intake").json()["requests"][0]["lead_id"] is None
    lead = a.post("/lunex/leads", json=lead_body).json()["id"]
    assert a.get("/lunex/intake").json()["requests"][0]["lead_id"] == lead
    assert a.get(f"/lunex/leads/{lead}").json()["contact"] == body["contact"]
    assert a.get(f"/lunex/leads/{other_lead}").status_code == 404
    assert b.get(f"/lunex/leads/{lead}").status_code == 404
    assert a.post("/lunex/leads", json=lead_body).status_code == 409
    handled = f"/lunex/intake/requests/{inbox[0]['id']}/handled"
    assert b.get("/lunex/intake").json()["requests"] == []
    assert b.put(handled).status_code == 404
    assert a.put(handled).status_code == 200
    assert a.put("/lunex/intake", json={"enabled": False}).status_code == 200
    assert guest.get(endpoint).status_code == 404
    assert guest.post(endpoint, json=body).status_code == 404
    assert a.get("/lunex/intake").json()["requests"][0]["handled"] == 1
    assert a.put("/lunex/intake", json={"enabled": True}).status_code == 200
    assert a.get("/lunex/intake").json()["slug"] != slug


def test_lead_search_finds_older_unicode_matches_only_in_the_current_workspace(api):
    owner, other = TestClient(api), TestClient(api)
    register(owner, "Alpha")
    register(other, "Bravo")
    with lunex.db() as connection:
        business = connection.execute("SELECT id FROM businesses WHERE name='Alpha'").fetchone()[0]
        connection.executemany("INSERT INTO leads VALUES (?,?,?,?,?,?,?,?)", [
            (f"lead-{i}", business, "Élodie" if i == 0 else "Visitor", f"visitor{i}@example.test",
             "", "New", "", i) for i in range(102)
        ])
    assert all(record["id"] != "lead-0" for record in owner.get("/lunex/workspace").json()["leads"])
    endpoint = "/lunex/leads/search"
    search = owner.post(endpoint, json={"query": " ÉLODIE "})
    assert search.headers["Cache-Control"] == "no-store"
    assert [row["id"] for row in search.json()["leads"]] == ["lead-0"]
    assert other.post(endpoint, json={"query": "Élodie"}).json()["leads"] == []
    assert owner.post(endpoint, json={"query": "%"}).json()["leads"] == []
    popular = owner.post(endpoint, json={"query": "visitor"}).json()
    assert len(popular["leads"]) == 100 and popular["more"]


def test_intake_pagination_has_stable_order_and_stays_in_workspace(api):
    owner, other = TestClient(api), TestClient(api)
    register(owner, "Alpha")
    register(other, "Bravo")
    with lunex.db() as connection:
        business = connection.execute("SELECT id FROM businesses WHERE name='Alpha'").fetchone()[0]
        connection.executemany(
            "INSERT INTO customer_requests (id,business,name,contact,details,created,handled) VALUES (?,?,?,?,?,?,?)",
            [(f"fixture-{index:03}", business, "Visitor", "visitor@example.test", "Test request", 10, int(index == 0))
             for index in range(102)],
        )
    first = owner.get("/lunex/intake").json()
    second = owner.get("/lunex/intake", params={"offset": first["next_offset"]}).json()
    assert [row["id"] for row in first["requests"]] == [f"fixture-{index:03}" for index in range(1, 101)]
    assert [row["id"] for row in second["requests"]] == ["fixture-101", "fixture-000"]
    assert "next_offset" not in second
    assert other.get("/lunex/intake", params={"offset": 100}).json()["requests"] == []
    assert owner.get("/lunex/intake", params={"offset": -1}).status_code == 422
    handled = owner.get("/lunex/intake", params={"status": "handled"}).json()
    assert [row["id"] for row in handled["requests"]] == ["fixture-000"]
    unhandled = owner.get("/lunex/intake", params={"status": "unhandled", "offset": 100}).json()
    assert [row["id"] for row in unhandled["requests"]] == ["fixture-101"]
    assert owner.get("/lunex/intake", params={"status": "unknown"}).status_code == 422


def test_intake_schema_migrates_existing_workspace(api):
    import sqlite3

    with sqlite3.connect(lunex.DB) as connection:
        connection.executescript(lunex.SCHEMA + "PRAGMA user_version=1;")
        connection.execute("INSERT INTO businesses VALUES (?,?,?)", ("legacy", "Existing", "{}"))
    with lunex.db() as connection:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == lunex.SCHEMA_VERSION
        assert connection.execute("SELECT name FROM businesses WHERE id='legacy'").fetchone()[0] == "Existing"
        assert connection.execute("SELECT count(*) FROM intake_links").fetchone()[0] == 0
        assert connection.execute("SELECT count(*) FROM booking_management").fetchone()[0] == 0


def test_public_booking_is_opt_in_atomic_and_tenant_scoped(api):
    a, b, guest = TestClient(api), TestClient(api), TestClient(api)
    register(a, "Alpha")
    register(b, "Bravo")
    assert a.put("/lunex/intake", json={"enabled": True}).status_code == 200
    slug = a.get("/lunex/intake").json()["slug"]
    endpoint = f"/lunex/intake/public/{slug}"
    assert guest.get(f"{endpoint}/slots").status_code == 404
    profile = a.get("/lunex/workspace").json()["profile"]
    profile.update(public_booking=True, booking_service="Bike check", booking_minutes=45)
    assert a.put("/lunex/profile", json=profile).status_code == 200
    assert guest.get(endpoint).json()["booking"]["minutes"] == 45
    starts = guest.get(f"{endpoint}/slots").json()["slots"][0]
    body = {"name": "Sample Visitor", "contact": "sample@example.test", "starts": starts,
            "service": "Bike check", "minutes": 45}
    assert guest.post(f"{endpoint}/bookings", json={**body, "minutes": 30}).status_code == 409
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _: guest.post(f"{endpoint}/bookings", json=body), range(2)))
    assert sorted(response.status_code for response in responses) == [201, 409]
    booked = next(response.json() for response in responses if response.status_code == 201)
    assert booked["ends"] - starts == 45 * 60
    assert starts not in guest.get(f"{endpoint}/slots").json()["slots"]
    a_data = a.get("/lunex/workspace").json()
    b_data = b.get("/lunex/workspace").json()
    assert a_data["appointments"][0]["id"] == booked["reference"]
    assert b_data["appointments"] == []
    assert a.get("/lunex/intake").json()["requests"][0]["contact"] == body["contact"]
    same_time = datetime.fromtimestamp(starts, ZoneInfo("Europe/Paris")).isoformat()
    assert a.post("/lunex/appointments", json={**appointment(), "start": same_time}).status_code == 409
    assert a.put("/lunex/intake", json={"enabled": False}).status_code == 200
    assert guest.get(f"{endpoint}/slots").status_code == 404
    assert guest.post(f"{endpoint}/bookings", json=body).status_code == 404


def test_opening_days_apply_to_public_and_manual_booking_and_receptionist(api, monkeypatch):
    monday = datetime(2026, 12, 7, 9, tzinfo=ZoneInfo("Europe/Paris"))
    monkeypatch.setattr(lunex, "now", lambda: int(monday.timestamp()))
    owner, guest = TestClient(api), TestClient(api)
    register(owner, "Alpha")
    profile = owner.get("/lunex/workspace").json()["profile"]
    assert profile["open_days"] == [0, 1, 2, 3, 4]
    legacy_profile = {key: value for key, value in profile.items() if key != "open_days"}
    assert lunex.opening_days(legacy_profile) == (0, 1, 2, 3, 4)

    profile.update(public_booking=True, public_chat=True)
    for invalid_days in ([], [5, 5], [7]):
        assert owner.put("/lunex/profile", json={**profile, "open_days": invalid_days}).status_code == 422
    assert owner.put("/lunex/profile", json={**profile, "open_days": [5]}).status_code == 200
    assert owner.put("/lunex/intake", json={"enabled": True}).status_code == 200
    slug = owner.get("/lunex/intake").json()["slug"]

    zone = ZoneInfo(profile["timezone"])
    slots = guest.get(f"/lunex/intake/public/{slug}/slots").json()["slots"]
    assert slots and all(datetime.fromtimestamp(slot, zone).weekday() == 5 for slot in slots)
    saturday = datetime.fromtimestamp(slots[0], zone)
    friday = saturday - timedelta(days=1)
    assert owner.post("/lunex/appointments", json={**appointment(), "start": friday.isoformat()}).status_code == 422
    assert owner.post("/lunex/appointments", json={**appointment(), "start": saturday.isoformat()}).status_code == 201
    with lunex.db() as connection:
        assert lunex.public_chat_business(connection, slug)[1]["opening_days"] == "Saturday"

    closure = saturday.date().isoformat()
    profile.update(open_days=[5], closed_dates=[closure])
    assert owner.put("/lunex/profile", json={**profile, "closed_dates": ["2026-02-30"]}).status_code == 422
    assert owner.put("/lunex/profile", json=profile).status_code == 200
    remaining = guest.get(f"/lunex/intake/public/{slug}/slots").json()["slots"]
    assert remaining and all(datetime.fromtimestamp(slot, zone).date() > saturday.date() for slot in remaining)
    closed_slot = saturday + timedelta(hours=2)
    assert owner.post("/lunex/appointments", json={**appointment(), "start": closed_slot.isoformat()}).status_code == 422
    record = owner.get("/lunex/workspace").json()["appointments"][0]
    assert record["status"] == "confirmed"
    with lunex.db() as connection:
        assert lunex.public_chat_business(connection, slug)[1]["closed_dates"] == [closure]


def test_private_booking_management_rejects_stale_and_conflicting_changes(api):
    owner, guest = TestClient(api), TestClient(api)
    register(owner, "Alpha")
    profile = owner.get("/lunex/workspace").json()["profile"]
    assert owner.put("/lunex/profile", json={**profile, "public_booking": True}).status_code == 200
    owner.put("/lunex/intake", json={"enabled": True})
    slug = owner.get("/lunex/intake").json()["slug"]
    path = f"/lunex/intake/public/{slug}"
    starts = guest.get(f"{path}/slots").json()["slots"][0]
    original = guest.post(f"{path}/bookings", json={
        "name": "Sample Visitor", "contact": "sample@example.test", "starts": starts,
        "service": "Consultation", "minutes": 30,
    }).json()
    key = original["management_key"]
    manage = "/lunex/booking-management"
    assert guest.post(f"{manage}/view", json={"key": original["reference"]}).status_code == 404
    with lunex.db() as connection:
        digest = connection.execute("SELECT digest FROM booking_management").fetchone()[0]
        assert digest == lunex.token_hash(key) and digest != key
    view = guest.post(f"{manage}/view", json={"key": key})
    assert view.headers["cache-control"] == "no-store"
    assert view.json()["starts"] == starts and "contact" not in view.json()
    assert owner.put("/lunex/intake", json={"enabled": False}).status_code == 200
    slots = guest.post(f"{manage}/slots", json={"key": key}).json()["slots"]
    assert starts not in slots
    taken, free = slots[:2]
    manual = datetime.fromtimestamp(taken, ZoneInfo("Europe/Paris")).isoformat()
    assert owner.post("/lunex/appointments", json={**appointment(), "start": manual, "minutes": 30}).status_code == 201
    data = {"key": key, "expected_starts": starts}
    assert guest.post(f"{manage}/change", json={**data, "starts": taken}).status_code == 409
    with ThreadPoolExecutor(max_workers=2) as pool:
        changes = list(pool.map(lambda _: guest.post(f"{manage}/change", json={**data, "starts": free}), range(2)))
    assert sorted(result.status_code for result in changes) == [200, 409]
    assert guest.post(f"{manage}/change", json=data).status_code == 409
    cancellation = {"key": key, "expected_starts": free}
    for _ in range(2):
        assert guest.post(f"{manage}/change", json=cancellation).json()["status"] == "cancelled"
    assert guest.post(f"{manage}/slots", json={"key": key}).status_code == 409
    inbox = owner.get("/lunex/intake").json()["requests"]
    assert len(inbox) == 3
    assert sum("cancelled" in item["details"] for item in inbox) == 1
    assert owner.get("/lunex/workspace").json()["metrics"]["Confirmed appointments"] == 1


def test_embedded_chat_uses_only_public_facts_and_revokes_existing_sessions(api, monkeypatch):
    a, b, guest = TestClient(api), TestClient(api), TestClient(api)
    register(a, "Alpha")
    register(b, "Bravo")
    a.put("/lunex/intake", json={"enabled": True})
    slug = a.get("/lunex/intake").json()["slug"]
    start = "/lunex/conversations"
    assert guest.post(start, json={"public_link": slug}).status_code == 404
    profile = a.get("/lunex/workspace").json()["profile"]
    assert a.put("/lunex/profile", json={**profile, "public_chat": True, "public_faq": "Bike check costs €39.",
                                         "knowledge": "Owner-only information", "escalation": "private@example.test",
                                         "public_callback_note": "We return calls during business hours.",
                                         "public_welcome": "  Welcome to Alpha.  ", "reply_tone": "friendly"}).status_code == 200
    public = guest.get(f"/lunex/intake/public/{slug}").json()
    assert public == {"name": "Alpha", "chat": True, "callback_note": "We return calls during business hours.",
                      "welcome": "Welcome to Alpha."}
    cid = guest.post(start, json={"public_link": slug}).json()["id"]
    private_cid = a.post(start, json={}).json()["id"]

    def fake_complete(messages, tools):
        system = messages[0]["content"]
        assert "Bike check costs €39." in system
        assert "Use a warm, friendly tone." in system
        assert "Owner-only" not in system and "private@example.test" not in system
        # Booking is off for this business, so the model is not offered booking tools.
        assert {tool["function"]["name"] for tool in tools} == {"request_callback", "capture_lead"}
        return {"content": "A bike check costs €39.", "tool_calls": []}

    monkeypatch.setattr(lunex.provider, "complete", fake_complete)
    body = {"public_link": slug, "message": "What does a bike check cost?"}
    assert "error" in events(guest.post(f"{start}/{private_cid}/messages", json=body))[0]
    assert "error" in events(guest.post(f"{start}/{cid}/messages", json={"message": "Hi"}))[0]
    assert events(guest.post(f"{start}/{cid}/messages", json=body))[-1] == {"done": True}
    assert a.get(f"{start}/{cid}").json()[-1]["text"] == "A bike check costs €39."
    assert b.get(f"{start}/{cid}").status_code == 404
    assert guest.get(f"{start}/{cid}").status_code == 401
    assert a.put("/lunex/intake", json={"enabled": False}).status_code == 200
    assert "unavailable" in events(guest.post(f"{start}/{cid}/messages", json=body))[0]["error"]
    assert len(a.get(f"{start}/{cid}").json()) == 2


def test_chat_suggests_booking_and_links_only_its_own_submissions(api, monkeypatch):
    monkeypatch.setenv("LUNEX_AGENT", "0")  # form-suggestion mode, without AI tools
    a, b, guest = TestClient(api), TestClient(api), TestClient(api)
    register(a, "Alpha")
    register(b, "Bravo")
    slugs = []
    for owner in (a, b):
        profile = owner.get("/lunex/workspace").json()["profile"]
        assert owner.put("/lunex/profile", json={**profile, "public_chat": True, "public_booking": True}).status_code == 200
        assert owner.put("/lunex/intake", json={"enabled": True}).status_code == 200
        slugs.append(owner.get("/lunex/intake").json()["slug"])
    slug, other_slug = slugs
    cid = guest.post("/lunex/conversations", json={"public_link": slug}).json()["id"]
    monkeypatch.setattr(lunex.provider, "stream", lambda _: iter(["Use the available booking controls."]))
    url = f"/lunex/conversations/{cid}/messages"
    result = events(guest.post(url, json={"public_link": slug, "message": "Je veux un rendez-vous."}))
    assert result[0] == {"action": "booking"} and result[-1] == {"done": True}
    result = events(guest.post(url, json={"public_link": slug, "message": "Can someone call me back?"}))
    assert result[0] == {"action": "request"}
    assert a.get("/lunex/workspace").json()["appointments"] == []
    assert a.get("/lunex/intake").json()["requests"] == []
    details = {"name": "Sample Visitor", "contact": "sample@example.test", "conversation": cid}
    other = f"/lunex/intake/public/{other_slug}"
    assert guest.post(other, json={**details, "details": "Callback please"}).status_code == 422
    assert b.get("/lunex/intake").json()["requests"] == []
    endpoint = f"/lunex/intake/public/{slug}"
    assert guest.post(endpoint, json={**details, "details": "Callback please"}).status_code == 201
    starts = guest.get(f"{endpoint}/slots").json()["slots"][0]
    booking = {**details, "starts": starts, "service": "Consultation", "minutes": 30}
    assert guest.post(f"{endpoint}/bookings", json=booking).status_code == 201
    analytics = a.get("/lunex/analytics", params={"days": 7})
    assert analytics.status_code == 200 and analytics.headers["Cache-Control"] == "no-store"
    totals = analytics.json()
    assert totals["web_conversations"] == totals["web_conversations_with_booking"] == 1
    assert totals["online_bookings"] == totals["conversations"] == 1
    timing = totals["reply_timing"]
    assert timing["timed_replies"] == 2
    assert 0 <= timing["first_text_ms"] <= timing["total_ms"]
    assert b.get("/lunex/analytics").json()["reply_timing"]["timed_replies"] == 0
    assert len(totals["daily"]) == 7
    assert sum(day["conversations"] for day in totals["daily"]) == 1
    assert b.get("/lunex/analytics").json()["web_conversations_with_booking"] == 0
    assert a.get("/lunex/analytics", params={"days": 8}).status_code == 422
    assert guest.post(f"{other}/bookings", json=booking).status_code == 422
    assert b.get("/lunex/workspace").json()["appointments"] == []
    assert len(a.get("/lunex/intake").json()["requests"]) == 2
    assert all(item["conversation"] == cid for item in a.get("/lunex/intake").json()["requests"])
    assert lunex.public_chat_action("Any appointments available?", False) == "request"
    assert lunex.public_chat_action("What are your hours?", True) is None


def test_team_invites_roles_and_session_revocation(api):
    a, b, staff, stranger = (TestClient(api) for _ in range(4))
    register(a, "Alpha")
    register(b, "Bravo")
    profile = a.get("/lunex/workspace").json()["profile"]
    assert a.put("/lunex/profile", json={**profile, "knowledge": "Owner-only notes"}).status_code == 200
    invitation = {"email": "staff@example.test", "role": "staff"}
    original = a.post("/lunex/team/invites", json=invitation).json()
    current = a.post("/lunex/team/invites", json=invitation).json()
    assert len(a.get("/lunex/team").json()["invites"]) == 1
    credentials = {"email": invitation["email"], "password": "valid-test-password"}
    assert stranger.post("/lunex/team/join", json={**credentials, "key": original["key"]}).status_code == 404
    payload = {**credentials, "key": current["key"]}
    assert stranger.post("/lunex/team/join", json={**payload, "email": "wrong@example.test"}).status_code == 404
    assert staff.post("/lunex/team/join", json=payload).status_code == 201
    assert stranger.post("/lunex/team/join", json=payload).status_code == 404
    member = a.get("/lunex/team").json()["members"][0]
    target = f"/lunex/team/members/{member['id']}"
    assert b.put(target, json={"role": "admin"}).status_code == 404
    assert b.delete(target).status_code == 404
    workspace = staff.get("/lunex/workspace").json()
    assert workspace["role"] == "staff" and workspace["profile"]["name"] == "Alpha"
    assert "knowledge" not in workspace["profile"]
    assert staff.get("/lunex/team").status_code == 403
    assert staff.post("/lunex/team/invites", json=invitation).status_code == 403
    assert staff.get("/lunex/leads/export").status_code == 403
    assert staff.put("/lunex/profile", json=profile).status_code == 403
    assert staff.put("/lunex/intake", json={"enabled": True}).status_code == 403
    assert staff.post("/lunex/conversations", json={}).status_code == 403
    assert staff.post("/lunex/leads", json={"name": "Sample Visitor", "contact": "sample@example.test"}).status_code == 201
    assert a.get("/lunex/workspace").json()["metrics"]["Leads"] == 1
    assert b.get("/lunex/workspace").json()["metrics"]["Leads"] == 0
    assert a.put(target, json={"role": "admin"}).status_code == 200
    assert staff.get("/lunex/workspace").json()["role"] == "admin"
    assert staff.put("/lunex/profile", json=profile).status_code == 200
    assert staff.put("/lunex/intake", json={"enabled": True}).status_code == 200
    assert staff.post("/lunex/team/invites", json=invitation).status_code == 403
    assert staff.get("/lunex/leads/export").status_code == 403
    assert a.put(target, json={"role": "staff"}).status_code == 200
    assert staff.get("/lunex/intake").json()["slug"] is None
    assert a.delete(target).status_code == 200
    assert staff.get("/lunex/workspace").status_code == 401
    assert staff.post("/lunex/login", json=credentials).status_code == 401
    assert b.post(target + "/restore").status_code == 404
    assert a.post(target + "/restore").status_code == 200
    assert staff.get("/lunex/workspace").status_code == 401
    assert staff.post("/lunex/login", json=credentials).status_code == 200
    assert staff.get("/lunex/workspace").json()["role"] == "staff"


def test_pending_team_invites_expire_or_can_be_revoked(api, monkeypatch):
    owner, guest = TestClient(api), TestClient(api)
    register(owner, "Alpha")
    invite = {"email": "member@example.test", "role": "admin"}
    issued = owner.post("/lunex/team/invites", json=invite).json()
    record = owner.get("/lunex/team").json()["invites"][0]
    assert "key" not in record and "digest" not in record
    assert owner.delete(f"/lunex/team/invites/{record['id']}").status_code == 200
    credentials = {"email": invite["email"], "password": "valid-test-password"}
    assert guest.post("/lunex/team/join", json={**credentials, "key": issued["key"]}).status_code == 404
    issued = owner.post("/lunex/team/invites", json=invite).json()
    monkeypatch.setattr(lunex, "now", lambda: issued["expires"])
    assert guest.post("/lunex/team/join", json={**credentials, "key": issued["key"]}).status_code == 404
    assert owner.get("/lunex/team").json()["invites"] == []


def test_password_reset_is_single_use_and_revokes_sessions(api, monkeypatch):
    a, b, guest = TestClient(api), TestClient(api), TestClient(api)
    original = register(a, "Alpha")
    other = register(b, "Bravo")
    base = "/lunex/auth/password-reset"
    monkeypatch.setattr(lunex, "reset_mailer", lambda: None)
    assert guest.get("/lunex/auth/capabilities").json() == {"password_recovery": False}
    assert guest.post(base + "/request", json={"email": original["email"]}).status_code == 503

    delivered = []

    class Mailer:
        def send(self, email, key):
            delivered.append((email, key))

    monkeypatch.setattr(lunex, "reset_mailer", Mailer)
    assert guest.get("/lunex/auth/capabilities").json() == {"password_recovery": True}
    missing = guest.post(base + "/request", json={"email": "missing@example.test"})
    known = guest.post(base + "/request", json={"email": original["email"]})
    assert missing.status_code == known.status_code == 202
    assert missing.json() == known.json() == {"accepted": True}
    assert guest.post(base + "/request", json={"email": original["email"]}).status_code == 202
    assert len(delivered) == 1
    email, key = delivered[0]
    assert email == original["email"].lower()
    with lunex.db() as connection:
        assert connection.execute("SELECT digest FROM password_resets").fetchone()[0] == lunex.token_hash(key)
    payload = {"key": key, "password": "new-demo-password"}
    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = list(pool.map(lambda _: guest.post(base + "/complete", json=payload), range(2)))
    assert sorted(result.status_code for result in attempts) == [200, 404]
    assert delivered[-1] == (email, None)
    assert a.get("/lunex/workspace").status_code == 401
    assert b.get("/lunex/workspace").status_code == 200
    assert a.post("/lunex/login", json=original).status_code == 401
    assert a.post("/lunex/login", json={**original, "password": payload["password"]}).status_code == 200
    assert b.post("/lunex/login", json=other).status_code == 200


def test_password_reset_expiration(api, monkeypatch):
    owner, guest = TestClient(api), TestClient(api)
    credentials = register(owner, "Alpha")
    keys = []

    class Mailer:
        def send(self, email, key):
            keys.append(key)

    monkeypatch.setattr(lunex, "reset_mailer", Mailer)
    issued = lunex.now()
    assert guest.post("/lunex/auth/password-reset/request", json={"email": credentials["email"]}).status_code == 202
    monkeypatch.setattr(lunex, "now", lambda: issued + 1801)
    assert guest.post("/lunex/auth/password-reset/complete", json={
        "key": keys[0], "password": "new-demo-password",
    }).status_code == 404
    assert owner.get("/lunex/workspace").status_code == 200


def test_privacy_export_and_delete_preserve_linked_appointments(api, monkeypatch):
    monkeypatch.setenv("LUNEX_AGENT", "0")  # form-suggestion mode, without AI tools
    a, b, guest = TestClient(api), TestClient(api), TestClient(api)
    register(a, "Alpha")
    register(b, "Bravo")
    profile = a.get("/lunex/workspace").json()["profile"]
    a.put("/lunex/profile", json={**profile, "public_chat": True, "public_booking": True})
    a.put("/lunex/intake", json={"enabled": True})
    slug = a.get("/lunex/intake").json()["slug"]
    cid = guest.post("/lunex/conversations", json={"public_link": slug}).json()["id"]
    monkeypatch.setattr(lunex.provider, "stream", lambda _: iter(["Use the booking form."]))
    path = f"/lunex/conversations/{cid}"
    assert events(guest.post(path + "/messages", json={"public_link": slug, "message": "I want to book."}))[-1] == {"done": True}
    endpoint = f"/lunex/intake/public/{slug}"
    starts = guest.get(endpoint + "/slots").json()["slots"][0]
    booking = guest.post(endpoint + "/bookings", json={"name": "Sample Guest", "contact": "sample@example.test",
                         "starts": starts, "service": "Consultation", "minutes": 30, "conversation": cid}).json()
    exported = a.get("/lunex/privacy/export")
    assert exported.headers["cache-control"] == "no-store"
    assert exported.json()["requests"][0]["conversation"] == cid
    assert exported.json()["messages"][0]["text"] == "I want to book."
    assert booking["management_key"] not in exported.text and slug not in exported.text
    assert b.get("/lunex/privacy/export").json()["messages"] == []
    assert guest.get("/lunex/privacy/export").status_code == 401
    assert b.delete(path).status_code == 404
    with lunex.db() as connection:
        connection.execute("UPDATE conversations SET busy=? WHERE id=?", (lunex.now(), cid))
    assert a.delete(path).status_code == 409
    with lunex.db() as connection:
        connection.execute("UPDATE conversations SET busy=0 WHERE id=?", (cid,))
    assert a.delete(path).json() == {"deleted": True}
    assert a.get(path).status_code == 404
    assert a.get("/lunex/privacy/export").json()["messages"] == []
    assert a.get("/lunex/intake").json()["requests"][0]["conversation"] is None
    assert a.get("/lunex/workspace").json()["appointments"][0]["id"] == booking["reference"]
    assert guest.post("/lunex/booking-management/view", json={"key": booking["management_key"]}).status_code == 200


def test_public_transcript_retention_is_opt_in_and_preserves_active_or_private_chats(api):
    a, b = TestClient(api), TestClient(api)
    register(a, "Alpha")
    register(b, "Bravo")
    path = "/lunex/privacy/retention"
    assert a.get(path).json() == {"days": None}
    assert a.put(path, json={"days": 0}).status_code == 422
    assert a.put(path, json={"days": 7}).json() == {"days": 7}
    assert TestClient(api).put(path, json={"days": 7}).status_code == 401
    timestamp = lunex.now()
    with lunex.db() as connection:
        businesses = dict(connection.execute("SELECT name,id FROM businesses"))
        for cid, business, age, busy, public in (
            ("expired", "Alpha", 8, 0, True),
            ("recent", "Alpha", 2, 0, True),
            ("busy", "Alpha", 9, timestamp, True),
            ("private", "Alpha", 8, 0, False),
            ("opt-out", "Bravo", 8, 0, True),
        ):
            connection.execute("INSERT INTO conversations (id,business,created,busy) VALUES (?,?,?,?)",
                               (cid, businesses[business], timestamp - age * 86400, busy))
            connection.execute("INSERT INTO messages (conversation,role,text) VALUES (?,'user','fictional')", (cid,))
            if public:
                connection.execute("INSERT INTO public_chats VALUES (?,?)", (cid, "sample-slug"))
        connection.execute("INSERT INTO customer_requests VALUES (?,?,?,?,?,?,?)", (
            "linked-request", businesses["Alpha"], "Sample", "sample@example.test", "Callback", timestamp, 0,
        ))
        connection.execute("INSERT INTO request_chats VALUES (?,?)", ("linked-request", "expired"))
    assert lunex.purge_expired_public_transcripts() == 1
    assert a.get("/lunex/conversations/expired").status_code == 404
    assert set(row["id"] for row in a.get("/lunex/workspace").json()["conversations"]) == {"recent", "busy", "private"}
    assert b.get("/lunex/conversations/opt-out").status_code == 200
    assert a.get("/lunex/intake").json()["requests"][0]["conversation"] is None
    with lunex.db() as connection:
        assert connection.execute("SELECT COUNT(*) FROM messages WHERE conversation='expired'").fetchone()[0] == 0
    assert a.put(path, json={"days": None}).json() == {"days": None}
    assert lunex.purge_expired_public_transcripts() == 0
