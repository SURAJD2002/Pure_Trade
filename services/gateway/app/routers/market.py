from fastapi import APIRouter, HTTPException, Query

from app.db.clickhouse import clickhouse_client
from app.models.schemas import OHLCVBar, QuoteResponse, VWAPResponse

router = APIRouter(prefix="/api/v1", tags=["market"])


@router.get("/quotes/{symbol}", response_model=QuoteResponse)
def get_quote(symbol: str, exchange: str = Query(default="NSE")) -> QuoteResponse:
    quote = clickhouse_client.get_latest_quote(symbol, exchange)
    if quote is None:
        raise HTTPException(status_code=404, detail=f"No quote found for {symbol} on {exchange}")
    return quote


@router.get("/quotes", response_model=list[QuoteResponse])
def get_quotes(
    symbols: str = Query(..., description="Comma-separated symbols e.g. RELIANCE,TCS"),
    exchange: str = Query(default="NSE"),
) -> list[QuoteResponse]:
    symbol_list = [s.strip() for s in symbols.split(",") if s.strip()]
    if not symbol_list:
        raise HTTPException(status_code=400, detail="At least one symbol is required")
    return clickhouse_client.get_latest_quotes(symbol_list, exchange)


@router.get("/ohlcv/{symbol}", response_model=list[OHLCVBar])
def get_ohlcv(
    symbol: str,
    exchange: str = Query(default="NSE"),
    interval: str = Query(default="1m"),
    limit: int = Query(default=100, ge=1, le=500),
) -> list[OHLCVBar]:
    try:
        return clickhouse_client.get_ohlcv(symbol, exchange, interval, limit)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/analytics/{symbol}/vwap", response_model=VWAPResponse)
def get_vwap(symbol: str, exchange: str = Query(default="NSE"), window: str = Query(default="session")) -> VWAPResponse:
    if window != "session":
        raise HTTPException(status_code=400, detail="Only session window is supported in MVP")
    vwap = clickhouse_client.get_session_vwap(symbol, exchange)
    if vwap is None:
        raise HTTPException(status_code=404, detail=f"No VWAP data for {symbol} on {exchange}")
    return vwap
