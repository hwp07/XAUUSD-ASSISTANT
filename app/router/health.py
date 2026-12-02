from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.services.data_health import build_data_health_report

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok", "execution_enabled": False}


@router.get("/health/data")
def data_health(symbol: str = settings.mt5_symbol, db: Session = Depends(get_db)):
    return build_data_health_report(db, symbol=symbol)

