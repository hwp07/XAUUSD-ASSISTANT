from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.session import Base
from app.models.entities import Candle
from app.services.key_zone_engine import (
    DEFINITION_VERSION as KZ_VERSION,
    _confluence_groups,
    analyze_zones,
    build_key_zone_snapshot,
)
from app.services.market_state_engine import (
    DEFINITION_VERSION as MS_VERSION,
    analyze_candles,
    build_market_snapshot,
)
from app.services.mt5_feed import TIMEFRAMES


def _bar(i: int, open_p: float, high: float, low: float, close: float, tz=timezone.utc):
    return SimpleNamespace(
        time=datetime(2026, 1, 1, tzinfo=tz) + timedelta(hours=i),
        open=open_p,
        high=high,
        low=low,
        close=close,
    )


def test_provenance_and_all_timeframes_present():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()

    start = datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc)
    step = {"M15": timedelta(minutes=15), "H1": timedelta(hours=1), "H4": timedelta(hours=4), "D1": timedelta(days=1)}
    for tf in TIMEFRAMES:
        for i in range(45):
            p = 2600.0 + (i % 5) * 2.0
            db.add(
                Candle(
                    symbol="XAUUSDm",
                    timeframe=tf,
                    time=start + step[tf] * i,
                    open=p,
                    high=p + 3.0,
                    low=p - 2.0,
                    close=p + 1.0,
                    tick_volume=50,
                    source="MT5",
                )
            )
    db.commit()

    ms = build_market_snapshot(db)
    kz = build_key_zone_snapshot(db)
    assert ms["definition_version"] == MS_VERSION
    assert kz["definition_version"] == KZ_VERSION
    for tf in TIMEFRAMES:
        assert ms["timeframes"][tf]["definition_version"] == MS_VERSION
        assert ms["timeframes"][tf]["input_window"]["candle_count"] == 45
        assert kz["timeframes"][tf]["definition_version"] == KZ_VERSION
        assert kz["timeframes"][tf]["input_window"]["candle_count"] == 45


def test_naive_datetime_rows_normalize_to_utc_in_both_engines():
    rows = [_bar(i, 100.0, 102.0 + (i % 4), 98.0, 101.0, tz=None) for i in range(45)]
    ms = analyze_candles(rows, "H1")
    kz = analyze_zones(rows, "H1")
    assert ms["data_through"].endswith("+00:00")
    assert kz["data_through"].endswith("+00:00")
    assert ms["input_window"]["first_candle_utc"].endswith("+00:00")
    assert kz["input_window"]["last_candle_utc"].endswith("+00:00")


def test_equal_swings_within_noise_yields_undetermined(monkeypatch):
    from app.services import market_state_engine as mse

    rows = [_bar(i, 100.0, 102.0, 98.0, 100.0) for i in range(35)]

    def equal_swings(_rows):
        return (
            [
                {"time": rows[10].time.isoformat(), "price": 105.0},
                {"time": rows[20].time.isoformat(), "price": 105.1},
            ],
            [
                {"time": rows[12].time.isoformat(), "price": 95.0},
                {"time": rows[22].time.isoformat(), "price": 98.0},
            ],
        )

    monkeypatch.setattr(mse, "_swing_points", equal_swings)
    res = analyze_candles(rows, "H1")
    assert res["swing_comparison"]["highs"] == "equal_within_noise"
    assert res["structure"] == "undetermined"


def test_confluence_groups_have_valid_intersections_and_no_scores():
    states = {
        "H1": {"status": "observed", "zones": [{"lower": 100.0, "upper": 105.0, "center": 102.5}]},
        "H4": {"status": "observed", "zones": [{"lower": 103.0, "upper": 108.0, "center": 105.5}]},
        "D1": {"status": "observed", "zones": [{"lower": 104.0, "upper": 109.0, "center": 106.5}]},
    }
    groups = _confluence_groups(states)
    assert len(groups) == 1
    g = groups[0]
    assert g["lower"] <= g["upper"]
    assert (g["lower"], g["upper"]) == (104.0, 105.0)
    assert g["independent_timeframe_count"] == 3
    assert "score" not in g and "confidence" not in g

