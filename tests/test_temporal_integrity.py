import os
os.environ["DATABASE_URL"] = "sqlite:///./test_research.db"

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.session import Base
from app.main import app
from app.models.entities import Candle
from app.services import key_zone_engine as kz
from app.services.market_state_engine import build_market_snapshot


def _bar(i: int, open_p: float, high: float, low: float, close: float):
    return SimpleNamespace(
        time=datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(hours=i),
        open=open_p,
        high=high,
        low=low,
        close=close,
    )


def test_atr14_series_is_point_in_time():
    rows = [_bar(i, 100.0, 101.0 + (i % 3), 99.0, 100.5) for i in range(40)]
    full = kz.compute_atr14_series(rows)
    truncated = kz.compute_atr14_series(rows[:25])

    assert all(v is None for v in full[:14])
    assert full[:25] == truncated


def test_analyze_zones_is_invariant_to_future_volatility_shock(monkeypatch):
    # Build 46 calm bars; touch/reaction episode at bar 32..37
    rows = [_bar(i, 105.0, 106.0, 104.0, 105.0) for i in range(46)]
    rows[31] = _bar(31, 105.0, 106.0, 104.0, 105.0)  # wholly above zone [99.8, 101.2]
    rows[32] = _bar(32, 101.0, 101.5, 100.0, 100.5)  # touch
    for j in range(33, 38):
        rows[j] = _bar(j, 102.0, 104.0, 101.5, 103.0)

    def fixed_pivots(_rows):
        # Confirmed at bar 22 and 24 (formed_index = 24); gap 0.5 <= 0.35 * 2.0 = 0.70
        return (
            [
                {"time": rows[20].time.isoformat(), "price": 100.0},
                {"time": rows[22].time.isoformat(), "price": 100.5},
            ],
            [],
        )

    monkeypatch.setattr(kz, "_swing_points", fixed_pivots)

    base = kz.analyze_zones(rows, "H1")
    assert len(base["zones"]) == 1
    base_zone = base["zones"][0]

    # Append 15 high-volatility future bars that would massively inflate endpoint ATR14
    future_shock = [_bar(46 + k, 120.0, 150.0, 100.0, 140.0) for k in range(15)]
    extended = kz.analyze_zones(rows + future_shock, "H1")
    ext_zone = extended["zones"][0]

    assert extended["atr14"] > base["atr14"] * 5
    assert ext_zone["lower"] == base_zone["lower"]
    assert ext_zone["upper"] == base_zone["upper"]
    assert ext_zone["formed_after"] == base_zone["formed_after"]
    assert ext_zone["formation_atr14"] == base_zone["formation_atr14"]
    assert (
        ext_zone["reaction_evidence"]["episodes"][0]["reaction_atr"]
        == base_zone["reaction_evidence"]["episodes"][0]["reaction_atr"]
    )


def test_as_of_reconstruction_ignores_future_db_candles():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()

    start = datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc)
    for i in range(50):
        price = 2600.0 + (i % 7) * 2.0
        db.add(
            Candle(
                symbol="XAUUSDm",
                timeframe="H1",
                time=start + timedelta(hours=i),
                open=price,
                high=price + 3.0,
                low=price - 2.0,
                close=price + 1.0,
                tick_volume=100,
                source="MT5",
            )
        )
    db.commit()

    as_of = start + timedelta(hours=49)
    ms_before = build_market_snapshot(db, as_of=as_of)
    kz_before = kz.build_key_zone_snapshot(db, as_of=as_of)

    # Insert 20 future candles after as_of with extreme prices
    for i in range(50, 70):
        db.add(
            Candle(
                symbol="XAUUSDm",
                timeframe="H1",
                time=start + timedelta(hours=i),
                open=2800.0,
                high=2850.0,
                low=2750.0,
                close=2820.0,
                tick_volume=500,
                source="MT5",
            )
        )
    db.commit()

    ms_after = build_market_snapshot(db, as_of=as_of)
    kz_after = kz.build_key_zone_snapshot(db, as_of=as_of)

    assert ms_after["timeframes"]["H1"] == ms_before["timeframes"]["H1"]
    assert kz_after["timeframes"]["H1"] == kz_before["timeframes"]["H1"]
    assert ms_after["as_of_utc"] == as_of.isoformat()
    assert kz_after["as_of_utc"] == as_of.isoformat()


def test_research_endpoints_accept_as_of_query_param():
    as_of = "2026-02-01T12:00:00Z"
    with TestClient(app) as client:
        ms_resp = client.get("/research/market-snapshot", params={"as_of": as_of})
        assert ms_resp.status_code == 200
        assert ms_resp.json()["as_of_utc"] == "2026-02-01T12:00:00+00:00"

        kz_resp = client.get("/research/key-zones", params={"as_of": as_of})
        assert kz_resp.status_code == 200
        assert kz_resp.json()["as_of_utc"] == "2026-02-01T12:00:00+00:00"


def test_key_zone_gap_warning_and_symbol_validation():
    rows = [_bar(i, 100.0, 101.0, 99.0, 100.5) for i in range(20)]
    rows += [_bar(23 + i, 100.0, 101.0, 99.0, 100.5) for i in range(25)]  # 3-hour gap
    res = kz.analyze_zones(rows, "H1")
    assert any("suspicious_gap" in w for w in res["warnings"])

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    try:
        kz.build_key_zone_snapshot(db, symbol="EURUSD")
        assert False, "Expected ValueError for unsupported symbol"
    except ValueError as exc:
        assert "MT5 symbol" in str(exc)
