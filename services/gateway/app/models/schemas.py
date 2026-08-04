from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class SymbolResponse(BaseModel):
    id: UUID
    symbol: str
    exchange_code: str
    company_name: str
    sector: str | None = None
    isin: str | None = None
    is_active: bool


class QuoteResponse(BaseModel):
    symbol: str
    exchange: str
    timestamp: datetime
    bid_price: Decimal
    ask_price: Decimal
    last_trade_price: Decimal
    last_trade_volume: int
    vwap: Decimal | None = None


class OHLCVBar(BaseModel):
    symbol: str
    exchange: str
    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int
    vwap: Decimal | None = None


class VWAPResponse(BaseModel):
    symbol: str
    exchange: str
    window: str
    vwap: Decimal
    total_volume: int
    tick_count: int


class ResearchQueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=4000)
    session_id: UUID | None = None


class ResearchSource(BaseModel):
    tool: str
    detail: dict[str, Any] = Field(default_factory=dict)


class ResearchQueryResponse(BaseModel):
    session_id: UUID
    answer: str
    sources: list[ResearchSource]
    model: str
    mode: str


class HealthResponse(BaseModel):
    status: str
    version: str
    dependencies: dict[str, str]
