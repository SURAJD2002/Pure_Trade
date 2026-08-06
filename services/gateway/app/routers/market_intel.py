"""Market overview, breadth, and index intelligence support APIs."""

from fastapi import APIRouter, HTTPException

from app.models.schemas import BreadthResponse, MarketOverviewResponse
from app.services.market_breadth import compute_breadth
from app.services.market_overview import build_market_overview

router = APIRouter(prefix="/api/v1/market", tags=["market-intelligence"])


@router.get("/overview", response_model=MarketOverviewResponse)
def market_overview() -> MarketOverviewResponse:
    try:
        return build_market_overview()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Market overview unavailable: {exc}") from exc


@router.get("/breadth", response_model=BreadthResponse)
def market_breadth() -> BreadthResponse:
    try:
        return compute_breadth()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Market breadth unavailable: {exc}") from exc
