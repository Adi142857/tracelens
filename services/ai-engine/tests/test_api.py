from fastapi.testclient import TestClient

from app.main import app
from app.config import get_settings

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_investigation_requires_internal_secret():
    response = client.post("/api/v1/investigations", json={
        "incident_id": "INC-1", "question": "Why is checkout slow?", "service": "checkout"
    })
    assert response.status_code == 401


def test_investigation_returns_evidence():
    secret = get_settings().ai_engine_secret
    response = client.post("/api/v1/investigations", headers={"X-Internal-Secret": secret}, json={
        "incident_id": "INC-1", "question": "Why is checkout slow?", "service": "checkout"
    })
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["evidence"]
    assert 0 <= body["confidence"] <= 1
