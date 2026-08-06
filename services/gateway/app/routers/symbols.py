from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import SymbolResponse
from app.services.symbols import symbol_service

router = APIRouter(prefix="/api/v1/symbols", tags=["symbols"])


@router.get("", response_model=list[SymbolResponse])
def list_symbols(
    exchange: str | None = Query(default=None),
    active_only: bool = Query(default=True),
    instrument_type: str | None = Query(
        default=None,
        description="EQUITY | INDEX | STOCK | VOLATILITY — INDEX includes volatility indices",
    ),
) -> list[SymbolResponse]:
    return symbol_service.list_symbols(
        exchange=exchange,
        active_only=active_only,
        instrument_type=instrument_type,
    )


@router.get("/{symbol}", response_model=SymbolResponse)
def get_symbol(symbol: str, exchange: str = Query(default="NSE")) -> SymbolResponse:
    result = symbol_service.get_symbol(symbol, exchange)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Symbol {symbol} not found on {exchange}")
    return result
