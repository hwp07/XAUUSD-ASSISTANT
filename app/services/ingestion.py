from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.entities import Candle
from app.services.mt5_feed import fetch_closed_candles

def ingest_timeframe(db: Session, timeframe: str, count: int = 300) -> dict:
    rows = fetch_closed_candles(timeframe, count)
    inserted = 0
    for row in rows:
        existing = db.scalar(select(Candle.id).where(Candle.symbol == row["symbol"], Candle.timeframe == row["timeframe"], Candle.time == row["time"]))
        if existing is None:
            db.add(Candle(**row))
            inserted += 1
    db.commit()
    return {"timeframe": timeframe, "fetched": len(rows), "inserted": inserted, "skipped": len(rows) - inserted}
