from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field
from app.core.config import settings

HypothesisStatus = Literal["proposed", "observing", "supported", "weakened", "invalidated", "closed"]

class HypothesisCreate(BaseModel):
    symbol: str = Field(default_factory=lambda: settings.mt5_symbol)
    title: str = Field(min_length=3, max_length=200)
    thesis: str = Field(min_length=5)
    supporting_evidence: list[str] = Field(default_factory=list)
    contradicting_evidence: list[str] = Field(default_factory=list)
    invalidation_conditions: list[str] = Field(default_factory=list)

class HypothesisUpdate(BaseModel):
    status: HypothesisStatus
    reason: str = Field(min_length=3)
    evidence: dict = Field(default_factory=dict)

class MarketStateCreate(BaseModel):
    symbol: str = Field(default_factory=lambda: settings.mt5_symbol)
    data_through: datetime | None = None
    status: Literal["observing", "hypothesis", "validating", "review"] = "observing"
    summary: str = ""
    evidence: dict = Field(default_factory=dict)
    unknowns: list[str] = Field(default_factory=list)
