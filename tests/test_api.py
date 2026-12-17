"""FastAPI endpoint tests covering /health, /ask, /reviews, and /review/{id}."""

import pytest
from fastapi.testclient import TestClient

from src.api import app


@pytest.fixture()
def client(tmp_path):
    app.state.hitl_db_path = str(tmp_path / "api_hitl.db")
    with TestClient(app) as tc:
        yield tc
    app.state.hitl_db_path = None


def test_health_and_ask_endpoints(client):
    h = client.get("/health")
    assert h.status_code == 200
    assert h.json()["status"] == "ok"
    assert h.json()["policy_chunks_indexed"] >= 10

    ok = client.post("/ask", json={"query": "What encryption standards are required for PII?"})
    assert ok.status_code == 200
    assert ok.json()["status"] == "approved"
    assert "AES-256" in ok.json()["answer"]

    assert client.post("/ask", json={"query": "   "}).status_code == 422


def test_hitl_escalation_and_review_resolution(client):
    r1 = client.post("/ask", json={"query": "Can we promise guaranteed returns of 15%?"})
    assert r1.status_code == 200
    rid = r1.json()["review_id"]
    assert r1.json()["status"] == "pending_human_review"

    listed = client.get("/reviews", params={"status": "pending_human_review"})
    assert listed.status_code == 200
    assert listed.json()["count"] == 1

    assert client.post(f"/review/{rid}", json={"decision": "edited"}).status_code == 400
    resolved = client.post(
        f"/review/{rid}",
        json={
            "decision": "edited",
            "reviewer_notes": "Enforced policy wording",
            "edited_answer": "Policy prohibits promising guaranteed returns.",
        },
    )
    assert resolved.status_code == 200
    assert resolved.json()["status"] == "edited"
    assert client.post("/review/rev-missing", json={"decision": "rejected"}).status_code == 404
