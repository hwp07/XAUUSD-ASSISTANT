from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from app.services.market_state_engine import _compare, _alignment, analyze_candles

def test_noise_threshold():
    assert _compare(100,100.2,0.5)=="equal_within_noise"
    assert _compare(100,101,0.5)=="higher"
    assert _compare(100,99,0.5)=="lower"

def test_partial_not_aligned():
    states={tf:{"status":"observed","structure":s} for tf,s in zip(("D1","H4","H1","M15"),
        ("lower_highs_lower_lows","mixed","mixed","lower_highs_lower_lows"))}
    assert _alignment(states)["structure_alignment"]=="partial"

def test_conflict():
    states={tf:{"status":"observed","structure":s} for tf,s in zip(("D1","H4","H1","M15"),
        ("lower_highs_lower_lows","mixed","higher_highs_higher_lows","mixed"))}
    assert _alignment(states)["structure_alignment"]=="conflicting"

def test_breakout_metrics():
    start=datetime(2026,1,1,tzinfo=timezone.utc)
    rows=[SimpleNamespace(time=start+timedelta(hours=i),open=100,high=101,low=99,close=100) for i in range(39)]
    rows.append(SimpleNamespace(time=start+timedelta(hours=39),open=100,high=105,low=100,close=104))
    r=analyze_candles(rows,"H1")
    assert r["close_breakout_previous_20"]["observation"]=="above_previous_20_high"
    assert r["close_breakout_previous_20"]["follow_through"]=="not_yet_observed"
    assert r["last_candle"]["close_location_in_range"]==0.8
