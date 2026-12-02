from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from app.services.market_state_engine import analyze_candles

def test_insufficient():
    assert analyze_candles([], "H1")["status"] == "insufficient_data"

def test_constant_price():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = [SimpleNamespace(time=start+timedelta(hours=i), open=100, high=100, low=100, close=100) for i in range(40)]
    result = analyze_candles(rows, "H1")
    assert result["status"] == "observed"
    assert result["last_candle"]["body_to_range"] is None
    assert result["close_breakout_previous_20"]["observation"] == "none"
    assert result["warnings"]

def test_breakout():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    rows = [SimpleNamespace(time=start+timedelta(hours=i),open=100,high=101,low=99,close=100) for i in range(39)]
    rows.append(SimpleNamespace(time=start+timedelta(hours=39),open=100,high=105,low=100,close=104))
    assert analyze_candles(rows,"H1")["close_breakout_previous_20"]["observation"] == "above_previous_20_high"


def test_zero_atr_forces_undetermined_structure_and_gap_warning():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    # 25 volatile bars followed by 15 flat bars (ATR14 == 0) with a 3-hour gap
    rows = [
        SimpleNamespace(time=start + timedelta(hours=i), open=100, high=102 + (i % 3), low=98, close=100)
        for i in range(25)
    ]
    rows += [
        SimpleNamespace(time=start + timedelta(hours=27 + i), open=100, high=100, low=100, close=100)
        for i in range(15)
    ]
    res = analyze_candles(rows, "H1")
    assert res["structure"] == "undetermined"
    assert any("ATR is zero" in w for w in res["warnings"])
    assert any("suspicious_gap" in w for w in res["warnings"])
