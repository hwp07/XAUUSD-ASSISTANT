from datetime import timezone
import logging
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.entities import Candle
from app.services.mt5_feed import fetch_closed_candles
from app.services.validation import validate_candle_batch

log = logging.getLogger(__name__)


def _to_utc(dt):
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def ingest_timeframe(db: Session, timeframe: str, count: int = 300) -> dict:
    """Fetch closed candles, validate against A1.1 contract, and persist unique rows."""
    rows = fetch_closed_candles(timeframe, count)
    accepted, rejected, diagnostics = validate_candle_batch(
        rows,
        expected_symbol=settings.mt5_symbol,
        expected_timeframe=timeframe,
    )
    if rejected:
        log.warning(
            "Rejected %d/%d candles for %s %s: %s",
            len(rejected),
            len(rows),
            settings.mt5_symbol,
            timeframe,
            diagnostics["rejection_reasons"],
        )

    inserted = 0
    if accepted:
        candidate_times = [row["time"] for row in accepted]
        existing_times = {
            _to_utc(t)
            for t in db.scalars(
                select(Candle.time).where(
                    Candle.symbol == settings.mt5_symbol,
                    Candle.timeframe == timeframe,
                    Candle.time.in_(candidate_times),
                )
            ).all()
        }
        for row in accepted:
            if row["time"] not in existing_times:
                db.add(Candle(**row))
                existing_times.add(row["time"])
                inserted += 1
        if inserted:
            db.commit()

    return {
        "timeframe": timeframe,
        "fetched": diagnostics["fetched"],
        "accepted": diagnostics["accepted"],
        "rejected": diagnostics["rejected"],
        "inserted": inserted,
        "skipped": len(accepted) - inserted,
        "status": diagnostics["status"],
        "rejection_reasons": diagnostics["rejection_reasons"],
    }
