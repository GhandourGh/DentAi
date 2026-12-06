import numpy as np
import pytest
from fastapi.testclient import TestClient

from api.main import app
from dentai import config
from dentai.rag import retriever as clinic
from dentai.rag.index import CorpusIndex


@pytest.fixture
def library(tmp_path, monkeypatch):
    folder = tmp_path / "corpus"
    folder.mkdir()
    (folder / "main.md").write_text("# Main\n\n## Benefits\n\nCleaning policy explains coverage.\n\n## Old topic\n\nArchive note.\n", encoding="utf-8")
    (folder / "other.md").write_text("# Other\n\nAppointment availability.\n", encoding="utf-8")
    monkeypatch.setattr(config, "CORPUS_DIR", folder)
    monkeypatch.setattr(config, "VECTORSTORE_DIR", tmp_path / "vectorstore")
    client = TestClient(app, base_url="http://localhost", client=("127.0.0.1", 50000))
    return client


def test_save_refreshes_the_live_index(library):
    retrieve = clinic.retrieve
    base = "/knowledge/receptionist"
    url = f"{base}/document?name=main.md"
    original = library.get(url).json()
    before = library.get(base).json()
    old_chunks = [chunk for chunk in before["chunks"] if chunk["source"] == "main.md"]
    old_vector = library.post(f"{base}/compare", json={"chunk_id": old_chunks[1]["id"]}).json()["vector"]
    assert retrieve("Archive note")  # warm the keyword cache before saving

    replacement = "# Main\n\n## New topic\n\nAsk about zirconite.\n"
    saved = library.put(url, json={"text": replacement, "revision": original["revision"]})
    assert saved.status_code == 200
    assert saved.json()["chunks"] < len(old_chunks)
    reopened = library.get(url).json()
    assert reopened == {"text": replacement, "revision": saved.json()["revision"]}
    after = library.get(base).json()
    assert after["revision"] != before["revision"]
    current_chunks = [chunk for chunk in after["chunks"] if chunk["source"] == "main.md"]
    assert any("zirconite" in chunk["text"] for chunk in current_chunks)
    assert all("Archive note" not in chunk["text"] for chunk in after["chunks"])
    new_vector = library.post(f"{base}/compare", json={"chunk_id": current_chunks[-1]["id"]}).json()["vector"]
    assert len(new_vector) == 384 and new_vector != old_vector
    assert any("zirconite" in hit["text"] and hit["bm25"] > 0 for hit in retrieve("zirconite"))
    assert library.put(url, json=original).status_code == 409
    assert library.get("/knowledge/plan").status_code == 422    # only the receptionist's collection exists


def test_similarity_matches_the_saved_vectors(library):
    url = "/knowledge/receptionist"
    snapshot = library.get(url).json()
    first, second = snapshot["chunks"][:2]
    assert all(0 <= coordinate <= 1 for chunk in snapshot["chunks"] for coordinate in chunk["point"])
    a = library.post(f"{url}/compare", json={"chunk_id": first["id"]}).json()
    b = library.post(f"{url}/compare", json={"chunk_id": second["id"]}).json()
    left, right = np.array(a["vector"]), np.array(b["vector"])
    cosine = np.dot(left, right) / (np.linalg.norm(left) * np.linalg.norm(right))
    pair = next(hit for hit in a["neighbors"] if hit["id"] == second["id"])
    assert pair["similarity"] == pytest.approx(cosine) and pair["distance"] == pytest.approx(1 - cosine)
    assert all(hit["id"] != first["id"] for hit in a["neighbors"])
    matches = library.post(f"{url}/compare", json={"query": second["text"]}).json()["neighbors"]
    assert matches[0]["id"] == second["id"]
    assert matches[0]["similarity"] == pytest.approx(1.0, abs=1e-5)
    assert library.post(f"{url}/compare", json={}).status_code == 422


def test_editor_rejects_external_origins_unknown_paths_and_empty_text(library, tmp_path):
    url = "/knowledge/receptionist/document"
    revision = library.get(url, params={"name": "main.md"}).json()["revision"]
    edit = {"text": "# Edited", "revision": revision}
    external = library.put(url, params={"name": "main.md"}, json=edit, headers={"Origin": "https://example.org"})
    assert external.status_code == 403
    assert library.get(url, params={"name": "main.md"}, headers={"Host": "example.org"}).status_code == 403
    proxy = library.get(url, params={"name": "main.md"}, headers={"X-Forwarded-For": "192.0.2.1"})
    assert proxy.status_code == 403
    remote = TestClient(app, base_url="http://localhost", client=("192.0.2.1", 50000))
    assert remote.get(url, params={"name": "main.md"}).status_code == 403
    assert library.put(url, params={"name": "../main.md"}, json=edit).status_code == 404
    outside = tmp_path / "outside.md"
    outside.write_text("Outside", encoding="utf-8")
    (config.CORPUS_DIR / "symlink.md").symlink_to(outside)
    assert library.put(url, params={"name": "symlink.md"}, json=edit).status_code == 404
    assert library.put(url, params={"name": "main.md"}, json={**edit, "text": "<!-- comment only -->"}).status_code == 422


def test_failed_index_write_preserves_the_document_and_recovers(library, monkeypatch):
    base = "/knowledge/receptionist"
    url = f"{base}/document?name=main.md"
    original = library.get(url).json()
    before = library.get(base).json()
    replace = CorpusIndex._replace_source

    def interrupt(index, name, chunks):
        replace(index, name, chunks)
        if any("new draft" in chunk["text"] for chunk in chunks):
            raise RuntimeError("simulated index write failure")

    monkeypatch.setattr(CorpusIndex, "_replace_source", interrupt)
    result = library.put(url, json={**original, "text": "# Main\n\nThe new draft."})
    assert result.status_code == 503
    assert library.get(url).json() == original
    assert library.get(base).json() == before


def test_receptionist_uses_the_updated_pinned_clinic_card(library, monkeypatch):
    from dentai.agents import info_agent
    from dentai.agents.state import ConversationState
    from dentai.llm.router import LLMRouter

    monkeypatch.setattr(config, "MOCK", True)
    source = config.CORPUS_DIR / "01_clinic_info.md"
    source.write_text("# About the clinic\n\nThe front entrance is violet.\n", encoding="utf-8")
    url = f"/knowledge/receptionist/document?name={source.name}"
    original = library.get(url).json()
    llm = LLMRouter(local_only=True, cache_enabled=False)
    assert "violet" in info_agent.answer("Appointment availability", ConversationState(), llm)["context"]
    result = library.put(url, json={**original, "text": original["text"].replace("violet", "green")})
    assert result.status_code == 200
    context = info_agent.answer("Appointment availability", ConversationState(), llm)["context"]
    assert "green" in context and "violet" not in context
