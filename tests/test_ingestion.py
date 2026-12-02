from datetime import datetime, timezone
import math
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.db.session import Base
from app.models.entities import Candle
from app.services import ingestion


def _make_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)()


def test_ingest_persists_only_valid_rows_and_is_idempotent(monkeypatch):
    t1 = datetime(2026, 11, 2, 10, 0, tzinfo=timezone.utc)
    t2 = datetime(2026, 11, 2, 11, 0, tzinfo=timezone.utc)
    sample_rows = [
        {
            "symbol": "XAUUSDm",
            "timeframe": "H1",
            "time": t1,
            "open": 2650.0,
            "high": 2655.0,
            "low": 2648.0,
            "close": 2653.0,
            "tick_volume": 100,
            "source": "MT5",
        },
        {
            "symbol": "XAUUSDm",
            "timeframe": "H1",
            "time": t2,
            "open": 2653.0,
            "high": 2658.0,
            "low": 2652.0,
            "close": math.nan,  # invalid: must not be persisted
            "tick_volume": 50,
            "source": "MT5",
        },
    ]
    monkeypatch.setattr(ingestion, "fetch_closed_candles", lambda tf, count: sample_rows)

    db = _make_db()
    first = ingestion.ingest_timeframe(db, "H1", count=2)
    assert first["fetched"] == 2
    assert first["accepted"] == 1
    assert first["rejected"] == 1
    assert first["inserted"] == 1
    assert first["skipped"] == 0
    assert first["status"] == "partial_invalid"
    assert first["rejection_reasons"] == {"non_finite_price": 1}

    stored = db.scalars(select(Candle)).all()
    assert len(stored) == 1
    assert stored[0].close == 2653.0

    # Repeated ingestion must be idempotent
    second = ingestion.ingest_timeframe(db, "H1", count=2)
    assert second["inserted"] == 0
    assert second["skipped"] == 1
    assert len(db.scalars(select(Candle)).all()) == 1


def test_ingest_empty_feed(monkeypatch):
    monkeypatch.setattr(ingestion, "fetch_closed_candles", lambda tf, count: [])
    db = _make_db()
    res = ingestion.ingest_timeframe(db, "M15", count=10)
    assert res["status"] == "empty"
    assert res["fetched"] == 0
    assert res["inserted"] == 0
    assert res["rejected"] == 0
