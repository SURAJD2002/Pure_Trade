"""Global Market Overview bar — indices + breadth snapshot."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from app.db.clickhouse import clickhouse_client
from app.models.schemas import MarketBarQuote, MarketOverviewResponse
from app.services.instruments import INDEX_UNIVERSE
from app.services.market_breadth import compute_breadth

IST = ZoneInfo("Asia/Kolkata")


def _market_status(now: datetime) -> str:
    weekday = now.weekday() < 5
    minutes = now.hour * 60 + now.minute
    open_ = weekday and 9 * 60 + 15 <= minutes <= 15 * 60 + 30
    return "Market Open" if open_ else "Market Closed"


def _change_pct(symbol: str, exchange: str) -> tuple[str, float | None]:
    bars = clickhouse_client.get_ohlcv(symbol, exchange=exchange, interval="1m", limit=400)
    if bars:
        first = float(bars[0].open)
        last = float(bars[-1].close)
        pct = ((last - first) / first * 100) if first else None
        return f"{last:.2f}", round(pct, 3) if pct is not None else None
    q = clickhouse_client.get_latest_quote(symbol, exchange)
    if q:
        return f"{float(q.last_trade_price):.2f}", None
    return "—", None


def build_market_overview() -> MarketOverviewResponse:
    now = datetime.now(IST)
    quotes: list[MarketBarQuote] = []
    for inst in INDEX_UNIVERSE:
        if not inst.market_bar:
            continue
        last, pct = _change_pct(inst.symbol, inst.exchange)
        quotes.append(
            MarketBarQuote(
                symbol=inst.symbol,
                display_name=inst.display_name,
                exchange=inst.exchange,
                last=last,
                change_pct=pct,
                instrument_type=inst.instrument_type,
            )
        )

    breadth = compute_breadth()
    return MarketOverviewResponse(
        quotes=quotes,
        market_status=_market_status(now),
        as_of=now.strftime("%H:%M:%S IST"),
        data_source="DEMO",
        live_badge="DEMO",
        advances=breadth.advances,
        declines=breadth.declines,
        advance_decline_ratio=breadth.advance_decline_ratio,
        global_sentiment=breadth.global_sentiment,
        breadth=breadth,
    )
