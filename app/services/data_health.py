"""Deterministic gap detection and per-timeframe freshness diagnostics (A2)."""
from collections.abc import Sequence
from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.entities import Candle
from app.services.mt5_feed import TIMEFRAMES

TIMEFRAME_INTERVALS: dict[str, timedelta] = {
    "M15": timedelta(minutes=15),
    "H1": timedelta(hours=1),
    "H4": timedelta(hours=4),
    "D1": timedelta(days=1),
}


def _ensure_utc(dt: datetime) -> datetime:
    """Normalize a datetime to UTC, attaching UTC if naive (e.g. SQLite reads)."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _is_weekend_close(prev_utc: datetime, curr_utc: datetime, timeframe: str, delta: timedelta) -> bool:
    """Return True if the gap matches a normal weekend market closure."""
    if prev_utc.weekday() != 4:
        return False
    if timeframe == "D1":
        return curr_utc.weekday() in (6, 0) and delta <= timedelta(hours=72)
    is_sunday_open = curr_utc.weekday() == 6 and curr_utc.hour >= 21
    is_monday_early = curr_utc.weekday() == 0 and curr_utc.hour <= 1
    return prev_utc.hour >= 20 and (is_sunday_open or is_monday_early) and delta <= timedelta(hours=52)


def _is_daily_rollover(prev_utc: datetime, curr_utc: datetime, timeframe: str, delta: timedelta) -> bool:
    """Return True if an intraday M15/H1 gap matches the ~1h daily Exness rollover."""
    if timeframe not in ("M15", "H1"):
        return False
    return (
        prev_utc.hour in (20, 21, 22)
        and curr_utc.hour in (21, 22, 23)
        and delta <= timedelta(hours=2)
    )


def classify_gap(prev_time: datetime, curr_time: datetime, timeframe: str) -> dict | None:
    """Classify the interval between two consecutive candles; return None if contiguous."""
    if timeframe not in TIMEFRAME_INTERVALS:
        raise ValueError(f"Unsupported timeframe: {timeframe}")

    interval = TIMEFRAME_INTERVALS[timeframe]
    prev_utc = _ensure_utc(prev_time)
    curr_utc = _ensure_utc(curr_time)
    delta = curr_utc - prev_utc

    if delta == interval:
        return None

    if delta < interval:
        return {
            "prev_time": prev_utc,
            "curr_time": curr_utc,
            "delta_seconds": int(delta.total_seconds()),
            "missing_bars": 0,
            "gap_type": "suspicious_gap",
            "reason": "sub_interval_step",
        }

    missing_bars = max(0, int(delta.total_seconds() // interval.total_seconds()) - 1)
    if _is_weekend_close(prev_utc, curr_utc, timeframe, delta):
        gap_type, reason = "session_gap", "weekend_close"
    elif _is_daily_rollover(prev_utc, curr_utc, timeframe, delta):
        gap_type, reason = "session_gap", "daily_rollover"
    else:
        gap_type, reason = "suspicious_gap", "missing_bars"

    return {
        "prev_time": prev_utc,
        "curr_time": curr_utc,
        "delta_seconds": int(delta.total_seconds()),
        "missing_bars": missing_bars,
        "gap_type": gap_type,
        "reason": reason,
    }


def detect_gaps(times: Sequence[datetime], timeframe: str) -> list[dict]:
    """Detect and classify all non-contiguous intervals in a candle timestamp sequence."""
    if timeframe not in TIMEFRAME_INTERVALS:
        raise ValueError(f"Unsupported timeframe: {timeframe}")
    if len(times) < 2:
        return []

    ordered = sorted(_ensure_utc(t) for t in times)
    gaps: list[dict] = []
    for prev_t, curr_t in zip(ordered, ordered[1:]):
        gap = classify_gap(prev_t, curr_t, timeframe)
        if gap is not None:
            gaps.append(gap)
    return gaps


def assess_timeframe_health(
    db: Session,
    timeframe: str,
    symbol: str | None = None,
    as_of: datetime | None = None,
    recent_gap_limit: int = 10,
) -> dict:
    """Compute freshness and gap diagnostics for a single symbol/timeframe."""
    if timeframe not in TIMEFRAME_INTERVALS:
        raise ValueError(f"Unsupported timeframe: {timeframe}")

    target_symbol = symbol or settings.mt5_symbol
    ref_time = _ensure_utc(as_of) if as_of is not None else datetime.now(timezone.utc)
    max_stale_seconds = int(TIMEFRAME_INTERVALS[timeframe].total_seconds() * 2)

    raw_times = db.scalars(
        select(Candle.time)
        .where(Candle.symbol == target_symbol, Candle.timeframe == timeframe)
        .order_by(Candle.time.asc())
    ).all()

    if not raw_times:
        return {
            "timeframe": timeframe,
            "candle_count": 0,
            "data_through": None,
            "age_seconds": None,
            "max_stale_seconds": max_stale_seconds,
            "freshness_status": "empty",
            "session_gaps": 0,
            "suspicious_gaps": 0,
            "recent_suspicious_gaps": [],
        }

    ordered_times = [_ensure_utc(t) for t in raw_times]
    data_through = ordered_times[-1]
    age_seconds = round((ref_time - data_through).total_seconds(), 3)
    freshness_status = "fresh" if 0 <= age_seconds <= max_stale_seconds else "stale"

    gaps = detect_gaps(ordered_times, timeframe)
    session_gaps = sum(1 for g in gaps if g["gap_type"] == "session_gap")
    suspicious = [g for g in gaps if g["gap_type"] == "suspicious_gap"]

    recent_suspicious = [
        {
            "prev_time": g["prev_time"].isoformat(),
            "curr_time": g["curr_time"].isoformat(),
            "delta_seconds": g["delta_seconds"],
            "missing_bars": g["missing_bars"],
            "reason": g["reason"],
        }
        for g in suspicious[-recent_gap_limit:]
    ]

    return {
        "timeframe": timeframe,
        "candle_count": len(ordered_times),
        "data_through": data_through.isoformat(),
        "age_seconds": age_seconds,
        "max_stale_seconds": max_stale_seconds,
        "freshness_status": freshness_status,
        "session_gaps": session_gaps,
        "suspicious_gaps": len(suspicious),
        "recent_suspicious_gaps": recent_suspicious,
    }


def build_data_health_report(
    db: Session,
    symbol: str | None = None,
    as_of: datetime | None = None,
) -> dict:
    """Build a read-only data health report across all supported timeframes."""
    target_symbol = symbol or settings.mt5_symbol
    ref_time = _ensure_utc(as_of) if as_of is not None else datetime.now(timezone.utc)
    per_tf = {
        tf: assess_timeframe_health(db, tf, symbol=target_symbol, as_of=ref_time)
        for tf in TIMEFRAMES
    }

    statuses = [entry["freshness_status"] for entry in per_tf.values()]
    total_suspicious = sum(entry["suspicious_gaps"] for entry in per_tf.values())
    if total_suspicious > 0 or "stale" in statuses:
        overall = "degraded"
    elif all(s == "empty" for s in statuses):
        overall = "empty"
    elif any(s == "empty" for s in statuses):
        overall = "partial"
    else:
        overall = "ok"

    return {
        "symbol": target_symbol,
        "as_of": ref_time.isoformat(),
        "status": overall,
        "timeframes": per_tf,
    }

