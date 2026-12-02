from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.models.entities import Hypothesis, HypothesisEvent, MarketState
from app.schemas.research import HypothesisCreate, HypothesisUpdate, MarketStateCreate
from app.services.key_zone_engine import build_key_zone_snapshot
from app.services.market_state_engine import build_market_snapshot

router = APIRouter()


@router.post("/market-state", status_code=201)
def create_market_state(payload: MarketStateCreate, db: Session = Depends(get_db)):
    state = MarketState(**payload.model_dump())
    db.add(state)
    db.commit()
    db.refresh(state)
    return {"id": state.id, "symbol": state.symbol, "status": state.status, "as_of": state.as_of}


@router.get("/market-state/latest")
def latest_market_state(symbol: str = settings.mt5_symbol, db: Session = Depends(get_db)):
    state = db.scalar(
        select(MarketState).where(MarketState.symbol == symbol).order_by(MarketState.id.desc())
    )
    if state is None:
        raise HTTPException(404, "No market state recorded yet")
    return {
        "id": state.id,
        "symbol": state.symbol,
        "as_of": state.as_of,
        "data_through": state.data_through,
        "status": state.status,
        "summary": state.summary,
        "evidence": state.evidence,
        "unknowns": state.unknowns,
    }


@router.post("/hypotheses", status_code=201)
def create_hypothesis(payload: HypothesisCreate, db: Session = Depends(get_db)):
    hyp = Hypothesis(**payload.model_dump())
    db.add(hyp)
    db.flush()
    db.add(HypothesisEvent(hypothesis_id=hyp.id, new_status=hyp.status, reason="Hypothesis created"))
    db.commit()
    db.refresh(hyp)
    return {"id": hyp.id, "status": hyp.status, "title": hyp.title}


@router.get("/hypotheses")
def list_hypotheses(symbol: str = settings.mt5_symbol, db: Session = Depends(get_db)):
    rows = db.scalars(
        select(Hypothesis).where(Hypothesis.symbol == symbol).order_by(Hypothesis.id.desc())
    ).all()
    return [
        {
            "id": h.id,
            "title": h.title,
            "thesis": h.thesis,
            "status": h.status,
            "supporting_evidence": h.supporting_evidence,
            "contradicting_evidence": h.contradicting_evidence,
            "invalidation_conditions": h.invalidation_conditions,
            "created_at": h.created_at,
        }
        for h in rows
    ]


@router.patch("/hypotheses/{hypothesis_id}")
def update_hypothesis(hypothesis_id: int, payload: HypothesisUpdate, db: Session = Depends(get_db)):
    hyp = db.get(Hypothesis, hypothesis_id)
    if hyp is None:
        raise HTTPException(404, "Hypothesis not found")
    previous = hyp.status
    hyp.status = payload.status
    db.add(
        HypothesisEvent(
            hypothesis_id=hyp.id,
            previous_status=previous,
            new_status=payload.status,
            reason=payload.reason,
            evidence=payload.evidence,
        )
    )
    db.commit()
    return {"id": hyp.id, "previous_status": previous, "status": hyp.status}


@router.get("/hypotheses/{hypothesis_id}/events")
def hypothesis_events(hypothesis_id: int, db: Session = Depends(get_db)):
    if db.get(Hypothesis, hypothesis_id) is None:
        raise HTTPException(404, "Hypothesis not found")
    rows = db.scalars(
        select(HypothesisEvent)
        .where(HypothesisEvent.hypothesis_id == hypothesis_id)
        .order_by(HypothesisEvent.id)
    ).all()
    return [
        {
            "timestamp": e.timestamp,
            "previous_status": e.previous_status,
            "new_status": e.new_status,
            "reason": e.reason,
            "evidence": e.evidence,
        }
        for e in rows
    ]


@router.get("/research/market-snapshot")
def research_market_snapshot(limit: int = 300, as_of: datetime | None = None, db: Session = Depends(get_db)):
    try:
        return build_market_snapshot(db, limit=limit, as_of=as_of)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/research/key-zones")
def research_key_zones(
    limit: int = 300,
    max_zones: int = 6,
    as_of: datetime | None = None,
    db: Session = Depends(get_db),
):
    try:
        return build_key_zone_snapshot(db, limit=limit, max_zones=max_zones, as_of=as_of)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc

