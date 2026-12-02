from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.models.entities import Candle
from app.services.ingestion import ingest_timeframe
from app.services.mt5_feed import TIMEFRAMES

router = APIRouter()


@router.post("/ingest/{timeframe}")
def ingest(timeframe: str, count: int = 300, db: Session = Depends(get_db)):
    if timeframe not in TIMEFRAMES:
        raise HTTPException(400, "Supported: M15, H1, H4, D1")
    try:
        return ingest_timeframe(db, timeframe, count)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(503, str(exc)) from exc


@router.get("/candles")
def candles(
    timeframe: str = "H1",
    symbol: str = settings.mt5_symbol,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    if timeframe not in TIMEFRAMES or not 1 <= limit <= 1000:
        raise HTTPException(400, "Invalid timeframe or limit")
    rows = db.scalars(
        select(Candle)
        .where(Candle.symbol == symbol, Candle.timeframe == timeframe)
        .order_by(Candle.time.desc())
        .limit(limit)
    ).all()
    return [
        {
            "time": r.time,
            "open": r.open,
            "high": r.high,
            "low": r.low,
            "close": r.close,
            "tick_volume": r.tick_volume,
        }
        for r in reversed(rows)
    ]

