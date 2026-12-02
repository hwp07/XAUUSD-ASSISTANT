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


def test_default_symbol_aligns_with_settings():
    from app.core.config import settings
    from app.schemas.research import HypothesisCreate, MarketStateCreate

    hyp = HypothesisCreate(title="Default symbol test", thesis="Verify default symbol matches mt5_symbol")
    ms = MarketStateCreate(summary="Verify default symbol")
    assert hyp.symbol == settings.mt5_symbol == "XAUUSDm"
    assert ms.symbol == settings.mt5_symbol == "XAUUSDm"

    with TestClient(app) as client:
        ms_resp = client.post("/market-state", json={"summary": "Baseline state"})
        assert ms_resp.status_code == 201
        assert ms_resp.json()["symbol"] == settings.mt5_symbol

        latest_resp = client.get("/market-state/latest")
        assert latest_resp.status_code == 200
        assert latest_resp.json()["symbol"] == settings.mt5_symbol

        hyp_resp = client.post(
            "/hypotheses",
            json={"title": "Symbol alignment", "thesis": "Listed under default mt5_symbol"},
        )
        assert hyp_resp.status_code == 201
        created_id = hyp_resp.json()["id"]

        list_resp = client.get("/hypotheses")
        assert list_resp.status_code == 200
        assert any(item["id"] == created_id for item in list_resp.json())


def test_candles_and_ingest_error_paths(monkeypatch):
    from app.router import market_data

    def failing_ingest(_db, _tf, _count):
        raise RuntimeError("MT5 unavailable")

    monkeypatch.setattr(market_data, "ingest_timeframe", failing_ingest)

    with TestClient(app) as client:
        assert client.get("/candles", params={"timeframe": "H1", "limit": 10}).status_code == 200
        assert client.get("/candles", params={"timeframe": "H1", "limit": 0}).status_code == 400
        resp = client.post("/ingest/H1")
        assert resp.status_code == 503
        assert "MT5 unavailable" in resp.json()["detail"]
