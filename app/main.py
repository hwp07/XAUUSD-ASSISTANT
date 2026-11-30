from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import Base, engine, get_db
from app.models.entities import Candle, MarketState, Hypothesis, HypothesisEvent
from app.schemas.research import HypothesisCreate, HypothesisUpdate, MarketStateCreate
from app.services.ingestion import ingest_timeframe
from app.services.mt5_feed import TIMEFRAMES
from app.core.config import settings
from app.services.market_state_engine import build_market_snapshot

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)  # Phase 1 bootstrap; migrations later
    yield

app = FastAPI(title="XAUUSD Continuous Research Assistant", version="1.0.0-phase1", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "ok", "execution_enabled": False}

@app.post("/ingest/{timeframe}")
def ingest(timeframe: str, count: int = 300, db: Session = Depends(get_db)):
    if timeframe not in TIMEFRAMES:
        raise HTTPException(400, "Supported: M15, H1, H4, D1")
    try:
        return ingest_timeframe(db, timeframe, count)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(503, str(exc)) from exc

@app.get("/candles")
def candles(timeframe: str = "H1", symbol: str = settings.mt5_symbol, limit: int = 100, db: Session = Depends(get_db)):
    if timeframe not in TIMEFRAMES or not 1 <= limit <= 1000:
        raise HTTPException(400, "Invalid timeframe or limit")
    rows = db.scalars(select(Candle).where(Candle.symbol == symbol, Candle.timeframe == timeframe).order_by(Candle.time.desc()).limit(limit)).all()
    return [{"time": r.time, "open": r.open, "high": r.high, "low": r.low, "close": r.close, "tick_volume": r.tick_volume} for r in reversed(rows)]

@app.post("/market-state", status_code=201)
def create_market_state(payload: MarketStateCreate, db: Session = Depends(get_db)):
    state = MarketState(**payload.model_dump())
    db.add(state); db.commit(); db.refresh(state)
    return {"id": state.id, "symbol": state.symbol, "status": state.status, "as_of": state.as_of}

@app.get("/market-state/latest")
def latest_market_state(symbol: str = settings.mt5_symbol, db: Session = Depends(get_db)):
    state = db.scalar(select(MarketState).where(MarketState.symbol == symbol).order_by(MarketState.id.desc()))
    if state is None:
        raise HTTPException(404, "No market state recorded yet")
    return {"id": state.id, "symbol": state.symbol, "as_of": state.as_of, "data_through": state.data_through, "status": state.status, "summary": state.summary, "evidence": state.evidence, "unknowns": state.unknowns}

@app.post("/hypotheses", status_code=201)
def create_hypothesis(payload: HypothesisCreate, db: Session = Depends(get_db)):
    hyp = Hypothesis(**payload.model_dump())
    db.add(hyp); db.flush()
    db.add(HypothesisEvent(hypothesis_id=hyp.id, new_status=hyp.status, reason="Hypothesis created"))
    db.commit(); db.refresh(hyp)
    return {"id": hyp.id, "status": hyp.status, "title": hyp.title}

@app.get("/hypotheses")
def list_hypotheses(symbol: str = settings.mt5_symbol, db: Session = Depends(get_db)):
    rows = db.scalars(select(Hypothesis).where(Hypothesis.symbol == symbol).order_by(Hypothesis.id.desc())).all()
    return [{"id": h.id, "title": h.title, "thesis": h.thesis, "status": h.status, "supporting_evidence": h.supporting_evidence, "contradicting_evidence": h.contradicting_evidence, "invalidation_conditions": h.invalidation_conditions, "created_at": h.created_at} for h in rows]

@app.patch("/hypotheses/{hypothesis_id}")
def update_hypothesis(hypothesis_id: int, payload: HypothesisUpdate, db: Session = Depends(get_db)):
    hyp = db.get(Hypothesis, hypothesis_id)
    if hyp is None:
        raise HTTPException(404, "Hypothesis not found")
    previous = hyp.status
    hyp.status = payload.status
    db.add(HypothesisEvent(hypothesis_id=hyp.id, previous_status=previous, new_status=payload.status, reason=payload.reason, evidence=payload.evidence))
    db.commit()
    return {"id": hyp.id, "previous_status": previous, "status": hyp.status}

@app.get("/hypotheses/{hypothesis_id}/events")
def hypothesis_events(hypothesis_id: int, db: Session = Depends(get_db)):
    if db.get(Hypothesis, hypothesis_id) is None:
        raise HTTPException(404, "Hypothesis not found")
    rows = db.scalars(select(HypothesisEvent).where(HypothesisEvent.hypothesis_id == hypothesis_id).order_by(HypothesisEvent.id)).all()
    return [{"timestamp": e.timestamp, "previous_status": e.previous_status, "new_status": e.new_status, "reason": e.reason, "evidence": e.evidence} for e in rows]

@app.get("/research/market-snapshot")
def research_market_snapshot(limit: int = 300, db: Session = Depends(get_db)):
    try:
        return build_market_snapshot(db, limit=limit)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc

from app.services.key_zone_engine import build_key_zone_snapshot

@app.get("/research/key-zones")
def research_key_zones(limit: int = 300, max_zones: int = 6, db: Session = Depends(get_db)):
    try:
        return build_key_zone_snapshot(db, limit=limit, max_zones=max_zones)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
