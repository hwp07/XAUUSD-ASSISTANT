from datetime import datetime, timedelta, timezone
import math

from app.services.validation import validate_candle, validate_candle_batch


def _valid_row(**overrides):
    row = {
        "symbol": "XAUUSDm",
        "timeframe": "H1",
        "time": datetime(2026, 11, 1, 10, 0, tzinfo=timezone.utc),
        "open": 2650.0,
        "high": 2655.0,
        "low": 2648.0,
        "close": 2653.5,
        "tick_volume": 120,
        "source": "MT5",
    }
    row.update(overrides)
    return row


def test_valid_candle_and_zero_volume_passes():
    row = _valid_row(tick_volume=0)
    normalized, failure = validate_candle(row, expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert failure is None
    assert normalized is not None
    assert normalized["tick_volume"] == 0
    assert normalized["time"].tzinfo == timezone.utc


def test_non_utc_timezone_is_converted_to_utc():
    plus7 = timezone(timedelta(hours=7))
    row = _valid_row(time=datetime(2026, 11, 1, 17, 0, tzinfo=plus7))
    normalized, failure = validate_candle(row, expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert failure is None
    assert normalized["time"] == datetime(2026, 11, 1, 10, 0, tzinfo=timezone.utc)


def test_rejects_naive_timestamp():
    row = _valid_row(time=datetime(2026, 11, 1, 10, 0))
    normalized, failure = validate_candle(row, expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert normalized is None
    assert failure.reason == "invalid_timestamp"


def test_rejects_non_finite_and_non_positive_prices():
    for bad in (math.nan, math.inf, -math.inf, True):
        _, failure = validate_candle(_valid_row(close=bad), expected_symbol="XAUUSDm", expected_timeframe="H1")
        assert failure.reason == "non_finite_price"
    for bad in (0.0, -10.0):
        _, failure = validate_candle(_valid_row(low=bad), expected_symbol="XAUUSDm", expected_timeframe="H1")
        assert failure.reason == "non_positive_price"


def test_rejects_ohlc_invariant_violations():
    _, f1 = validate_candle(_valid_row(low=2660.0, high=2655.0), expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert f1.reason == "ohlc_invariant"
    _, f2 = validate_candle(_valid_row(open=2660.0), expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert f2.reason == "ohlc_invariant"
    _, f3 = validate_candle(_valid_row(close=2640.0), expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert f3.reason == "ohlc_invariant"


def test_rejects_negative_or_non_int_volume():
    for bad in (-1, 1.5, True):
        _, failure = validate_candle(_valid_row(tick_volume=bad), expected_symbol="XAUUSDm", expected_timeframe="H1")
        assert failure.reason == "invalid_volume"


def test_rejects_identity_mismatch_and_missing_fields():
    _, f_sym = validate_candle(_valid_row(symbol="EURUSDm"), expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert f_sym.reason == "symbol_mismatch"
    _, f_tf = validate_candle(_valid_row(timeframe="M1"), expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert f_tf.reason == "timeframe_mismatch"
    row = _valid_row()
    del row["close"]
    _, f_missing = validate_candle(row, expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert f_missing.reason == "missing_field"


def test_batch_rejects_in_batch_duplicates_and_classifies_status():
    t1 = datetime(2026, 11, 1, 10, 0, tzinfo=timezone.utc)
    t2 = datetime(2026, 11, 1, 11, 0, tzinfo=timezone.utc)
    rows = [
        _valid_row(time=t1),
        _valid_row(time=t1),  # duplicate in batch
        _valid_row(time=t2, close=math.nan),  # invalid price
    ]
    accepted, rejected, diag = validate_candle_batch(rows, expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert len(accepted) == 1
    assert len(rejected) == 2
    assert diag["status"] == "partial_invalid"
    assert diag["rejection_reasons"] == {"duplicate_in_batch": 1, "non_finite_price": 1}

    _, _, empty_diag = validate_candle_batch([], expected_symbol="XAUUSDm", expected_timeframe="H1")
    assert empty_diag["status"] == "empty"
