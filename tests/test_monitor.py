import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import monitor
from app.db.session import Base


def test_sync_once_isolates_timeframe_failures(monkeypatch):
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    monkeypatch.setattr(monitor, "SessionLocal", sessionmaker(bind=engine))

    def fake_ingest(_db, tf, _count):
        if tf == "M15":
            raise RuntimeError("MT5 timeout")
        return {
            "timeframe": tf,
            "fetched": 1,
            "accepted": 1,
            "rejected": 0,
            "inserted": 1,
            "skipped": 0,
            "status": "ok",
            "rejection_reasons": {},
        }

    monkeypatch.setattr(monitor, "ingest_timeframe", fake_ingest)
    results = monitor.sync_once()
    assert [r["timeframe"] for r in results] == ["H1", "H4", "D1"]


def test_monitor_main_validates_config(monkeypatch):
    monkeypatch.setattr(monitor.settings, "monitor_interval_seconds", 5)
    with pytest.raises(ValueError, match="MONITOR_INTERVAL_SECONDS"):
        monitor.main()

    monkeypatch.setattr(monitor.settings, "monitor_interval_seconds", 60)
    monkeypatch.setattr(monitor.settings, "monitor_backfill_count", 0)
    with pytest.raises(ValueError, match="MONITOR_BACKFILL_COUNT"):
        monitor.main()

