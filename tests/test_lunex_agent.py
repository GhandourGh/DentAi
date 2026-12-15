"""AI receptionist tool calling, with a scripted model so the tests run offline."""

import json
from zoneinfo import ZoneInfo

import requests
from fastapi.testclient import TestClient

from api import lunex, lunex_agent, lunex_llm
from tests.test_lunex import api, events, register  # noqa: F401  (pytest fixture)


def call(tool, **arguments):
    return {"content": "", "tool_calls": [{"id": f"c-{tool}", "name": tool, "arguments": arguments}]}


def say(text):
    return {"content": text, "tool_calls": []}


class ScriptedModel:
    def __init__(self, monkeypatch):
        self.turns, self.seen, self.outputs = [], [], []
        monkeypatch.setattr(lunex.provider, "complete", self.complete)
        real = lunex_agent.run_tool

        def recorded(*args):
            output, events = real(*args)
            self.outputs.append(dict(output))
            return output, events

        monkeypatch.setattr(lunex_agent, "run_tool", recorded)

    def complete(self, messages, tools):
        if not self.seen or messages[-1]["role"] == "user":
            self.outputs = []  # new customer turn
        self.seen.append(([dict(message) for message in messages], [tool["function"]["name"] for tool in tools]))
        return self.turns.pop(0)

    def tool_results(self):
        return self.outputs


def business(client, name, booking=True):
    register(client, name)
    profile = client.get("/lunex/workspace").json()["profile"]
    assert client.put("/lunex/profile", json={**profile, "public_chat": True, "public_booking": booking}).status_code == 200
    assert client.put("/lunex/intake", json={"enabled": True}).status_code == 200
    return client.get("/lunex/intake").json()["slug"]


def test_ai_books_only_offered_slots_and_only_after_customer_confirms(api, monkeypatch):
    owner, other, guest = TestClient(api), TestClient(api), TestClient(api)
    slug, other_slug = business(owner, "Alpha"), business(other, "Bravo")
    model = ScriptedModel(monkeypatch)
    cid = guest.post("/lunex/conversations", json={"public_link": slug}).json()["id"]
    send = lambda text: events(guest.post(f"/lunex/conversations/{cid}/messages",
                                          json={"public_link": slug, "message": text}))

    model.turns = [call("check_availability", part_of_day="any"), say("I have Monday at 10:00. Which suits you?")]
    result = send("Je voudrais un rendez-vous")
    # A successful tool answers with a ready-made reply in the customer's language, without a second model call.
    assert result[-2]["text"].startswith("Voici les prochains créneaux") and result[-1] == {"done": True}
    offered = model.tool_results()[0]
    assert offered["service"] == "Consultation" and 1 <= len(offered["slots"]) <= 6
    assert set(model.seen[0][1]) == {"check_availability", "book_appointment", "request_callback", "capture_lead"}
    slot = offered["slots"][0]["slot_id"]

    # Invented slot ids, names and contacts are refused by code, whatever the model claims.
    model.turns = [call("book_appointment", slot_id="S99", name="Marie Curie", contact="marie@example.test"),
                   call("book_appointment", slot_id=slot, name="Marie Curie", contact="other@example.test"),
                   call("book_appointment", slot_id=slot, name="Someone Else", contact="marie@example.test"),
                   say("Could you check your details?")]
    send("I am Marie Curie, marie@example.test")
    errors = [item["error"] for item in model.tool_results()]
    assert "Unknown slot id" in errors[0] and "not typed" in errors[1] and "name" in errors[2]

    model.turns = [call("book_appointment", slot_id=slot, name="Marie Curie", contact="Marie@Example.test"),
                   say("Please press Confirm booking.")]
    result = send("Yes please book it")
    proposal = next(item["proposal"] for item in result if "proposal" in item)
    assert proposal["name"] == "Marie Curie" and proposal["service"] == "Consultation"
    assert owner.get("/lunex/workspace").json()["appointments"] == []  # nothing booked before the click

    confirm = {"proposal": proposal["id"], "conversation": cid}
    assert guest.post(f"/lunex/intake/public/{other_slug}/agent-bookings", json=confirm).status_code == 404
    assert guest.post(f"/lunex/intake/public/{slug}/agent-bookings",
                      json={**confirm, "conversation": "x" * 32}).status_code == 404
    booked = guest.post(f"/lunex/intake/public/{slug}/agent-bookings", json=confirm)
    assert booked.status_code == 201 and booked.json()["management_key"]
    assert guest.post(f"/lunex/intake/public/{slug}/agent-bookings", json=confirm).status_code == 409

    appointments = owner.get("/lunex/workspace").json()["appointments"]
    assert [(item["name"], item["starts"]) for item in appointments] == [("Marie Curie", proposal["starts"])]
    requests_ = owner.get("/lunex/intake").json()["requests"]
    assert requests_[0]["contact"] == "marie@example.test" and requests_[0]["conversation"] == cid
    assert "via AI receptionist" in requests_[0]["details"]
    transcript = owner.get(f"/lunex/conversations/{cid}").json()
    assert transcript[-1]["text"].startswith("Booking confirmed by the customer")
    assert other.get("/lunex/workspace").json()["appointments"] == []

    # The booked time is no longer offered.
    model.turns = [call("check_availability"), say("ok")]
    send("Any other times?")
    booked_time = lunex_agent._when(proposal["starts"], ZoneInfo(proposal["timezone"]))
    assert booked_time not in {item["time"] for item in model.tool_results()[0]["slots"]}


def test_callback_and_lead_are_recorded_once_and_need_the_customers_own_contact(api, monkeypatch):
    owner, guest = TestClient(api), TestClient(api)
    slug = business(owner, "Alpha", booking=False)
    model = ScriptedModel(monkeypatch)
    cid = guest.post("/lunex/conversations", json={"public_link": slug}).json()["id"]
    send = lambda text: events(guest.post(f"/lunex/conversations/{cid}/messages",
                                          json={"public_link": slug, "message": text}))

    model.turns = [call("check_availability"), say("Booking is not available online.")]
    send("Can I book?")
    assert model.tool_results() == [{"error": "Unknown tool."}]
    assert "check_availability" not in model.seen[0][1]

    batch = [call("request_callback", name="Paul", contact="06 12 34 56 78", reason="Quote for a move"),
             call("request_callback", name="Paul", contact="0612345678", reason="Again"),
             call("capture_lead", name="Paul", contact="+33 6 99 99 99 99", service="Moving")]
    model.turns = [{"content": "", "tool_calls": [item["tool_calls"][0] for item in batch]},
                   say("The team will call you back.")]
    result = send("I'm Paul, call me on 06 12 34 56 78 for a moving quote")
    assert {"recorded": "callback"} in result
    outcome = model.tool_results()
    assert outcome[0]["status"] == "recorded" and outcome[1]["status"] == "already_requested"
    assert "not typed" in outcome[2]["error"]
    inbox = owner.get("/lunex/intake").json()["requests"]
    assert len(inbox) == 1 and inbox[0]["contact"] == "0612345678" and inbox[0]["conversation"] == cid

    model.turns = [call("capture_lead", name="Paul", contact="0612345678", service="Moving", notes="Two-room flat"),
                   say("Noted.")]
    send("Also interested in packing help")
    leads = owner.get("/lunex/workspace").json()["leads"]
    assert [(lead["name"], lead["contact"], lead["service"]) for lead in leads] == [("Paul", "0612345678", "Moving")]


def test_model_failure_and_endless_tool_loops_end_cleanly(api, monkeypatch):
    owner, guest = TestClient(api), TestClient(api)
    slug = business(owner, "Alpha")
    cid = guest.post("/lunex/conversations", json={"public_link": slug}).json()["id"]
    url = f"/lunex/conversations/{cid}/messages"
    monkeypatch.setattr(lunex.provider, "complete", lambda *_: call("book_appointment", slot_id="S0", name="x", contact="y"))
    result = events(guest.post(url, json={"public_link": slug, "message": "Hello"}))
    assert result[-1] == {"done": True} and "could not complete" in result[-2]["text"]

    def offline(*_):
        raise requests.ConnectionError("down")

    monkeypatch.setattr(lunex.provider, "complete", offline)
    assert "error" in events(guest.post(url, json={"public_link": slug, "message": "Hello"}))[-1]


def test_providers_translate_tool_messages(monkeypatch):
    sent = {}

    class Reply:
        def __init__(self, data):
            self.data = data

        def raise_for_status(self):
            pass

        def json(self):
            return self.data

    history = [{"role": "user", "content": "hi"},
               {"role": "assistant", "content": "", "tool_calls": [{"id": "a1", "name": "check_availability",
                                                                    "arguments": {"date": "2026-12-09"}}]},
               {"role": "tool", "tool_call_id": "a1", "name": "check_availability", "content": "{}"}]

    def openai_post(url, headers, json, **_):
        sent.update(url=url, headers=headers, body=json)
        return Reply({"choices": [{"message": {"content": None, "tool_calls": [
            {"id": "x", "type": "function", "function": {"name": "book_appointment", "arguments": '{"slot_id": "S1"}'}}]}}]})

    monkeypatch.setattr(lunex_llm.requests, "post", openai_post)
    provider = lunex_llm.OpenAICompatibleProvider("m", "https://llm.example.test/v1/", "test-key")
    result = provider.complete(history, [])
    assert sent["url"] == "https://llm.example.test/v1/chat/completions"
    assert sent["headers"] == {"Authorization": "Bearer test-key"}
    assert sent["body"]["messages"][1]["tool_calls"][0]["function"]["arguments"] == '{"date": "2026-12-09"}'
    assert sent["body"]["messages"][2] == {"role": "tool", "tool_call_id": "a1", "content": "{}"}
    assert result == {"content": "", "tool_calls": [{"id": "x", "name": "book_appointment", "arguments": {"slot_id": "S1"}}]}

    def ollama_post(url, json, **_):
        sent.update(url=url, body=json)
        return Reply({"message": {"content": "", "tool_calls": [
            {"function": {"name": "check_availability", "arguments": {"part_of_day": "morning"}}}]}})

    monkeypatch.setattr(lunex_llm.requests, "post", ollama_post)
    result = lunex_llm.OllamaProvider("m", "http://ollama.test").complete(history, [])
    assert sent["body"]["messages"][2] == {"role": "tool", "content": "{}", "tool_name": "check_availability"}
    assert result["tool_calls"][0]["arguments"] == {"part_of_day": "morning"}


def test_provider_is_chosen_from_settings(monkeypatch):
    monkeypatch.setenv("LUNEX_LLM_PROVIDER", "openai")
    monkeypatch.setenv("LUNEX_LLM_BASE_URL", "https://llm.example.test/v1")
    monkeypatch.setenv("LUNEX_LLM_MODEL", "small-model")
    provider = lunex_llm.configured_provider("default")
    assert provider.name == "openai" and provider.model == "small-model"
    monkeypatch.delenv("LUNEX_LLM_PROVIDER")
    monkeypatch.delenv("LUNEX_LLM_MODEL")
    assert lunex_llm.configured_provider("default").model == "default"
