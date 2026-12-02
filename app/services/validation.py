"""Boundary validation for incoming candle records (Phase 1 — A1.1).

Rejects malformed rows with structured diagnostics; never silently repairs invalid values.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from app.services.mt5_feed import TIMEFRAMES

REQUIRED_FIELDS = (
    "symbol",
    "timeframe",
    "time",
    "open",
    "high",
    "low",
    "close",
    "tick_volume",
    "source",
)


@dataclass(frozen=True)
class ValidationFailure:
    """Structured diagnostic for a rejected candle record."""

    index: int
    reason: str
    field: str
    detail: str
    time: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "reason": self.reason,
            "field": self.field,
            "detail": self.detail,
            "time": self.time,
        }


def _is_real_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_candle(
    row: dict[str, Any],
    *,
    expected_symbol: str,
    expected_timeframe: str,
    index: int = 0,
) -> tuple[dict[str, Any] | None, ValidationFailure | None]:
    """Validate a single candle dict against the A1.1 Data Contract."""
    if not isinstance(row, dict):
        return None, ValidationFailure(index, "invalid_type", "row", "Candle must be a dict")

    for field in REQUIRED_FIELDS:
        if field not in row or row[field] is None:
            return None, ValidationFailure(index, "missing_field", field, f"Missing required field '{field}'")

    symbol = row["symbol"]
    if not isinstance(symbol, str) or symbol != expected_symbol:
        return None, ValidationFailure(
            index, "symbol_mismatch", "symbol", f"Expected '{expected_symbol}', got {symbol!r}"
        )

    timeframe = row["timeframe"]
    if not isinstance(timeframe, str) or timeframe not in TIMEFRAMES or timeframe != expected_timeframe:
        return None, ValidationFailure(
            index, "timeframe_mismatch", "timeframe", f"Expected '{expected_timeframe}', got {timeframe!r}"
        )

    source = row["source"]
    if not isinstance(source, str) or not source.strip():
        return None, ValidationFailure(index, "invalid_source", "source", "Source must be a non-empty string")

    raw_time = row["time"]
    if not isinstance(raw_time, datetime) or raw_time.tzinfo is None or raw_time.utcoffset() is None:
        return None, ValidationFailure(
            index, "invalid_timestamp", "time", "Timestamp must be a timezone-aware datetime"
        )
    utc_time = raw_time.astimezone(timezone.utc)
    time_iso = utc_time.isoformat()

    ohlc: dict[str, float] = {}
    for price_field in ("open", "high", "low", "close"):
        val = row[price_field]
        if not _is_real_number(val):
            return None, ValidationFailure(
                index, "non_finite_price", price_field, f"'{price_field}' must be a finite number", time_iso
            )
        fval = float(val)
        if fval <= 0.0:
            return None, ValidationFailure(
                index, "non_positive_price", price_field, f"'{price_field}' must be > 0", time_iso
            )
        ohlc[price_field] = fval

    if ohlc["low"] > ohlc["high"]:
        return None, ValidationFailure(
            index, "ohlc_invariant", "low", f"low ({ohlc['low']}) > high ({ohlc['high']})", time_iso
        )
    if not (ohlc["low"] <= ohlc["open"] <= ohlc["high"]):
        return None, ValidationFailure(
            index, "ohlc_invariant", "open", "open must lie within [low, high]", time_iso
        )
    if not (ohlc["low"] <= ohlc["close"] <= ohlc["high"]):
        return None, ValidationFailure(
            index, "ohlc_invariant", "close", "close must lie within [low, high]", time_iso
        )

    tick_volume = row["tick_volume"]
    if not _is_int(tick_volume) or tick_volume < 0:
        return None, ValidationFailure(
            index, "invalid_volume", "tick_volume", "tick_volume must be an integer >= 0", time_iso
        )

    normalized = {
        "symbol": symbol,
        "timeframe": timeframe,
        "time": utc_time,
        "open": ohlc["open"],
        "high": ohlc["high"],
        "low": ohlc["low"],
        "close": ohlc["close"],
        "tick_volume": tick_volume,
        "source": source.strip(),
    }
    return normalized, None


def validate_candle_batch(
    rows: list[dict[str, Any]],
    *,
    expected_symbol: str,
    expected_timeframe: str,
) -> tuple[list[dict[str, Any]], list[ValidationFailure], dict[str, Any]]:
    """Validate a batch of candle dicts, rejecting invalid rows and in-batch duplicates."""
    accepted: list[dict[str, Any]] = []
    rejected: list[ValidationFailure] = []
    seen_keys: set[tuple[str, str, datetime]] = set()
    reason_counts: dict[str, int] = {}

    for idx, row in enumerate(rows):
        valid_row, failure = validate_candle(
            row,
            expected_symbol=expected_symbol,
            expected_timeframe=expected_timeframe,
            index=idx,
        )
        if failure is not None:
            rejected.append(failure)
            reason_counts[failure.reason] = reason_counts.get(failure.reason, 0) + 1
            continue

        assert valid_row is not None
        key = (valid_row["symbol"], valid_row["timeframe"], valid_row["time"])
        if key in seen_keys:
            dup_failure = ValidationFailure(
                idx,
                "duplicate_in_batch",
                "time",
                f"Duplicate key {key} within batch",
                valid_row["time"].isoformat(),
            )
            rejected.append(dup_failure)
            reason_counts[dup_failure.reason] = reason_counts.get(dup_failure.reason, 0) + 1
            continue

        seen_keys.add(key)
        accepted.append(valid_row)

    fetched = len(rows)
    if fetched == 0:
        status = "empty"
    elif not rejected:
        status = "ok"
    elif accepted:
        status = "partial_invalid"
    else:
        status = "all_invalid"

    diagnostics = {
        "status": status,
        "fetched": fetched,
        "accepted": len(accepted),
        "rejected": len(rejected),
        "rejection_reasons": reason_counts,
    }
    return accepted, rejected, diagnostics
