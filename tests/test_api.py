import os
os.environ["DATABASE_URL"] = "sqlite:///./test_research.db"
from fastapi.testclient import TestClient
from app.main import app

def test_health_and_hypothesis_lifecycle():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["execution_enabled"] is False
        response = client.post("/hypotheses", json={"title": "Resistance hypothesis", "thesis": "Price may remain below a resistance zone", "invalidation_conditions": ["Sustained break above resistance"]})
        assert response.status_code == 201
        hypothesis_id = response.json()["id"]
        response = client.patch(f"/hypotheses/{hypothesis_id}", json={"status": "weakened", "reason": "New contradictory price evidence"})
        assert response.status_code == 200
        events = client.get(f"/hypotheses/{hypothesis_id}/events").json()
        assert len(events) == 2
        assert events[-1]["new_status"] == "weakened"

def test_invalid_timeframe():
    with TestClient(app) as client:
        assert client.post("/ingest/M1").status_code == 400
