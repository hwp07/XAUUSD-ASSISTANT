"""Run as a separate process: python -m app.monitor. Read-only MT5 monitoring."""
import logging
import signal
import threading
from datetime import datetime, timezone
from sqlalchemy import select
from app.core.config import settings
from app.db.session import Base, SessionLocal, engine
from app.models.entities import Candle
from app.services.ingestion import ingest_timeframe
from app.services.mt5_feed import TIMEFRAMES

log = logging.getLogger("market-monitor")
stop_event = threading.Event()

def sync_once():
    """Poll every timeframe; overlapping history repairs recent missed candles."""
    results = []
    for tf in TIMEFRAMES:
        try:
            with SessionLocal() as db:
                result = ingest_timeframe(db, tf, settings.monitor_backfill_count)
                latest = db.scalar(select(Candle.time).where(
                    Candle.symbol == settings.mt5_symbol,
                    Candle.timeframe == tf
                ).order_by(Candle.time.desc()).limit(1))
            result["latest_utc"] = latest.isoformat() if latest else None
            results.append(result)
            log.info("%s status=%s fetched=%s accepted=%s rejected=%s inserted=%s skipped=%s latest=%s",
                     tf, result["status"], result["fetched"], result["accepted"], result["rejected"],
                     result["inserted"], result["skipped"], result["latest_utc"])
        except Exception:
            log.exception("Failed syncing %s; other timeframes continue", tf)
    return results

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if settings.monitor_interval_seconds < 10:
        raise ValueError("MONITOR_INTERVAL_SECONDS must be >= 10")
    if not 1 <= settings.monitor_backfill_count <= 5000:
        raise ValueError("MONITOR_BACKFILL_COUNT must be between 1 and 5000")
    Base.metadata.create_all(bind=engine)
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, lambda *_: stop_event.set())
        except (OSError, ValueError):
            pass
    log.info("Starting read-only monitoring: symbol=%s interval=%ss", settings.mt5_symbol, settings.monitor_interval_seconds)
    while not stop_event.is_set():
        sync_once()
        stop_event.wait(settings.monitor_interval_seconds)
    log.info("Monitoring stopped")

if __name__ == "__main__":
    main()
