import os
os.environ["DATABASE_URL"] = "sqlite:///./test_research.db"

from datetime import datetime, timedelta, timezone
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.session import Base
from app.main import app
from app.models.entities import Candle
from app.services.data_health import (
    assess_timeframe_health,
    build_data_health_report,
    classify_gap,
    detect_gaps,
)


def _make_memory_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine)()


def test_contiguous_series_has_no_gaps():
    start = datetime(2026, 11, 23, 0, 0, tzinfo=timezone.utc)
    h1_times = [start + timedelta(hours=i) for i in range(6)]
    assert detect_gaps(h1_times, "H1") == []

    m15_times = [start + timedelta(minutes=15 * i) for i in range(6)]
    assert detect_gaps(m15_times, "M15") == []


def test_weekend_close_classified_as_session_gap():
    # Friday 21:00 UTC -> Sunday 22:00 UTC (49 hours)
    fri = datetime(2026, 11, 20, 21, 0, tzinfo=timezone.utc)
    sun = datetime(2026, 11, 22, 22, 0, tzinfo=timezone.utc)
    gap = classify_gap(fri, sun, "H1")
    assert gap is not None
    assert gap["gap_type"] == "session_gap"
    assert gap["reason"] == "weekend_close"

    # D1 Friday -> Sunday/Monday
    fri_d1 = datetime(2026, 11, 20, 0, 0, tzinfo=timezone.utc)
    mon_d1 = datetime(2026, 11, 23, 0, 0, tzinfo=timezone.utc)
    d1_gap = classify_gap(fri_d1, mon_d1, "D1")
    assert d1_gap is not None
    assert d1_gap["gap_type"] == "session_gap"
    assert d1_gap["reason"] == "weekend_close"


def test_daily_rollover_classified_as_session_gap():
    t1 = datetime(2026, 11, 24, 21, 45, tzinfo=timezone.utc)
    t2 = datetime(2026, 11, 24, 23, 0, tzinfo=timezone.utc)
    m15_gap = classify_gap(t1, t2, "M15")
    assert m15_gap is not None
    assert m15_gap["gap_type"] == "session_gap"
    assert m15_gap["reason"] == "daily_rollover"

    h1_prev = datetime(2026, 11, 24, 21, 0, tzinfo=timezone.utc)
    h1_curr = datetime(2026, 11, 24, 23, 0, tzinfo=timezone.utc)
    h1_gap = classify_gap(h1_prev, h1_curr, "H1")
    assert h1_gap is not None
    assert h1_gap["gap_type"] == "session_gap"
    assert h1_gap["reason"] == "daily_rollover"


def test_suspicious_mid_session_and_sub_interval_gaps():
    t1 = datetime(2026, 11, 24, 10, 0, tzinfo=timezone.utc)
    t2 = datetime(2026, 11, 24, 13, 0, tzinfo=timezone.utc)
    gap = classify_gap(t1, t2, "H1")
    assert gap is not None
    assert gap["gap_type"] == "suspicious_gap"
    assert gap["reason"] == "missing_bars"
    assert gap["missing_bars"] == 2

    sub = classify_gap(t1, datetime(2026, 11, 24, 10, 30, tzinfo=timezone.utc), "H1")
    assert sub is not None
    assert sub["gap_type"] == "suspicious_gap"
    assert sub["reason"] == "sub_interval_step"


def test_unsupported_timeframe_raises_value_error():
    t = datetime(2026, 11, 24, 10, 0, tzinfo=timezone.utc)
    with pytest.raises(ValueError):
        classify_gap(t, t + timedelta(minutes=5), "M5")


def test_empty_and_freshness_boundaries():
    db = _make_memory_session()
    as_of = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)

    empty_health = assess_timeframe_health(db, "H1", as_of=as_of)
    assert empty_health["freshness_status"] == "empty"
    assert empty_health["candle_count"] == 0
    assert empty_health["data_through"] is None

    # Insert H1 candles ending at 10:00 UTC -> age 7200s == max_stale_seconds (fresh boundary)
    for hour in (9, 10):
        db.add(
            Candle(
                symbol="XAUUSDm",
                timeframe="H1",
                time=datetime(2026, 11, 24, hour, 0, tzinfo=timezone.utc),
                open=2650.0,
                high=2655.0,
                low=2648.0,
                close=2652.0,
                tick_volume=100,
                source="MT5",
            )
        )
    db.commit()

    at_boundary = assess_timeframe_health(db, "H1", as_of=as_of)
    assert at_boundary["freshness_status"] == "fresh"
    assert at_boundary["age_seconds"] == 7200.0
    assert at_boundary["suspicious_gaps"] == 0

    stale = assess_timeframe_health(db, "H1", as_of=as_of + timedelta(seconds=1))
    assert stale["freshness_status"] == "stale"

    future_ref = assess_timeframe_health(db, "H1", as_of=datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc))
    assert future_ref["freshness_status"] == "stale"


def test_report_overall_status_and_api_endpoint():
    db = _make_memory_session()
    as_of = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)

    assert build_data_health_report(db, as_of=as_of)["status"] == "empty"

    # Populate H1 with fresh data, leave others empty -> partial
    db.add(
        Candle(
            symbol="XAUUSDm",
            timeframe="H1",
            time=datetime(2026, 11, 24, 11, 0, tzinfo=timezone.utc),
            open=2650.0,
            high=2655.0,
            low=2648.0,
            close=2652.0,
            tick_volume=100,
            source="MT5",
        )
    )
    db.commit()
    assert build_data_health_report(db, as_of=as_of)["status"] == "partial"

    # Add suspicious gap on H1 -> degraded
    db.add(
        Candle(
            symbol="XAUUSDm",
            timeframe="H1",
            time=datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc),
            open=2640.0,
            high=2645.0,
            low=2638.0,
            close=2642.0,
            tick_volume=80,
            source="MT5",
        )
    )
    db.commit()
    degraded = build_data_health_report(db, as_of=as_of)
    assert degraded["status"] == "degraded"
    assert degraded["timeframes"]["H1"]["suspicious_gaps"] == 1
    assert len(degraded["timeframes"]["H1"]["recent_suspicious_gaps"]) == 1

    with TestClient(app) as client:
        resp = client.get("/health/data")
        assert resp.status_code == 200
        payload = resp.json()
        assert payload["symbol"] == "XAUUSDm"
        assert set(payload["timeframes"].keys()) == {"M15", "H1", "H4", "D1"}

