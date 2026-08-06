from __future__ import annotations

from decimal import Decimal
from typing import Any

import clickhouse_connect
from clickhouse_connect.driver.client import Client

from app.config import settings
from app.models.schemas import OHLCVBar, QuoteResponse, VWAPResponse


class ClickHouseClient:
    def __init__(self) -> None:
        self._client: Client | None = None

    def open(self) -> None:
        """Mark client as ready; connection is created lazily on first query."""
        return

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None

    def _ensure_client(self) -> Client:
        if self._client is None:
            self._client = clickhouse_connect.get_client(
                host=settings.clickhouse_host,
                port=settings.clickhouse_port,
                username=settings.clickhouse_user,
                password=settings.clickhouse_password,
                database=settings.clickhouse_database,
            )
        return self._client

    @property
    def client(self) -> Client:
        return self._ensure_client()

    def ping(self) -> bool:
        try:
            result = self._ensure_client().query("SELECT 1")
            return result.result_rows == [(1,)]
        except Exception:  # noqa: BLE001 — health probe must never raise
            return False

    def get_latest_quote(self, symbol: str, exchange: str = "NSE") -> QuoteResponse | None:
        rows = self.client.query(
            """
            SELECT
                symbol,
                exchange,
                timestamp,
                bid_price,
                ask_price,
                last_trade_price,
                last_trade_volume
            FROM nse_bse_ticks
            WHERE symbol = {symbol:String} AND exchange = {exchange:String}
            ORDER BY timestamp DESC, sequence_number DESC
            LIMIT 1
            """,
            parameters={"symbol": symbol.upper(), "exchange": exchange.upper()},
        ).named_results()
        rows = list(rows)

        if not rows:
            return None

        row = rows[0]
        vwap = self.get_session_vwap(symbol, exchange)
        return QuoteResponse(
            symbol=row["symbol"],
            exchange=row["exchange"],
            timestamp=row["timestamp"],
            bid_price=Decimal(str(row["bid_price"])),
            ask_price=Decimal(str(row["ask_price"])),
            last_trade_price=Decimal(str(row["last_trade_price"])),
            last_trade_volume=int(row["last_trade_volume"]),
            vwap=vwap.vwap if vwap else None,
        )

    def get_latest_quotes(self, symbols: list[str], exchange: str = "NSE") -> list[QuoteResponse]:
        if not symbols:
            return []

        normalized = [s.upper() for s in symbols]
        rows = self.client.query(
            """
            SELECT
                symbol,
                exchange,
                argMax(timestamp, sequence_number) AS timestamp,
                argMax(bid_price, sequence_number) AS bid_price,
                argMax(ask_price, sequence_number) AS ask_price,
                argMax(last_trade_price, sequence_number) AS last_trade_price,
                argMax(last_trade_volume, sequence_number) AS last_trade_volume
            FROM nse_bse_ticks
            WHERE exchange = {exchange:String} AND symbol IN {symbols:Array(String)}
            GROUP BY symbol, exchange
            """,
            parameters={"exchange": exchange.upper(), "symbols": normalized},
        ).named_results()
        rows = list(rows)

        quotes: list[QuoteResponse] = []
        for row in rows:
            vwap = self.get_session_vwap(row["symbol"], row["exchange"])
            quotes.append(
                QuoteResponse(
                    symbol=row["symbol"],
                    exchange=row["exchange"],
                    timestamp=row["timestamp"],
                    bid_price=Decimal(str(row["bid_price"])),
                    ask_price=Decimal(str(row["ask_price"])),
                    last_trade_price=Decimal(str(row["last_trade_price"])),
                    last_trade_volume=int(row["last_trade_volume"]),
                    vwap=vwap.vwap if vwap else None,
                )
            )
        return sorted(quotes, key=lambda q: q.symbol)

    def get_ohlcv(
        self,
        symbol: str,
        exchange: str = "NSE",
        interval: str = "1m",
        limit: int = 100,
    ) -> list[OHLCVBar]:
        if interval != "1m":
            raise ValueError("Only 1m interval is supported in MVP")

        rows = self.client.query(
            """
            SELECT symbol, exchange, timestamp, open, high, low, close, volume, vwap
            FROM ohlcv_1m_bars
            WHERE symbol = {symbol:String} AND exchange = {exchange:String}
            ORDER BY timestamp DESC
            LIMIT {limit:UInt32}
            """,
            parameters={
                "symbol": symbol.upper(),
                "exchange": exchange.upper(),
                "limit": limit,
            },
        ).named_results()
        rows = list(rows)

        bars = [
            OHLCVBar(
                symbol=row["symbol"],
                exchange=row["exchange"],
                timestamp=row["timestamp"],
                open=Decimal(str(row["open"])),
                high=Decimal(str(row["high"])),
                low=Decimal(str(row["low"])),
                close=Decimal(str(row["close"])),
                volume=int(row["volume"]),
                vwap=Decimal(str(row["vwap"])) if row["vwap"] is not None else None,
            )
            for row in rows
        ]
        return list(reversed(bars))

    def get_session_vwap(self, symbol: str, exchange: str = "NSE") -> VWAPResponse | None:
        rows = self.client.query(
            """
            SELECT
                sum(last_trade_price * last_trade_volume)
                    / nullIf(sum(last_trade_volume), 0) AS vwap,
                sum(last_trade_volume) AS total_volume,
                count() AS tick_count
            FROM nse_bse_ticks
            WHERE symbol = {symbol:String}
              AND exchange = {exchange:String}
              AND last_trade_price > 0
              AND last_trade_volume > 0
              AND toDate(timestamp, 'Asia/Kolkata') = toDate(now(), 'Asia/Kolkata')
            """,
            parameters={"symbol": symbol.upper(), "exchange": exchange.upper()},
        ).named_results()
        rows = list(rows)

        if not rows or rows[0]["tick_count"] == 0 or rows[0]["vwap"] is None:
            return None

        row = rows[0]
        return VWAPResponse(
            symbol=symbol.upper(),
            exchange=exchange.upper(),
            window="session",
            vwap=Decimal(str(row["vwap"])),
            total_volume=int(row["total_volume"] or 0),
            tick_count=int(row["tick_count"]),
        )

    def run_readonly_query(self, sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        forbidden = ("INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "CREATE")
        upper = sql.upper()
        if not upper.strip().startswith("SELECT"):
            raise ValueError("Only SELECT queries are permitted")
        if any(token in upper for token in forbidden):
            raise ValueError("Mutation statements are not permitted")

        result = self.client.query(sql, parameters=params or {})
        columns = result.column_names
        return [dict(zip(columns, row, strict=True)) for row in result.result_rows]


clickhouse_client = ClickHouseClient()
