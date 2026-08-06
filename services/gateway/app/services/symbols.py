from __future__ import annotations

from app.db.postgres import postgres_pool
from app.models.schemas import SymbolResponse
from app.services.instruments import INDEX_BY_SYMBOL, tv_symbol_for


def _row_to_symbol(row: dict) -> SymbolResponse:
    symbol = row["symbol"]
    exchange = row["exchange_code"]
    meta = INDEX_BY_SYMBOL.get(symbol)
    instrument_type = row.get("instrument_type") or (meta.instrument_type if meta else "EQUITY")
    asset_class = row.get("asset_class") or (meta.asset_class if meta else "EQUITY")
    display_name = row.get("display_name") or (meta.display_name if meta else row.get("company_name"))
    tv = row.get("tv_symbol") or (meta.tv_symbol if meta else tv_symbol_for(symbol, exchange))
    return SymbolResponse(
        id=row["id"],
        symbol=symbol,
        exchange_code=exchange,
        company_name=row["company_name"],
        sector=row.get("sector"),
        isin=row.get("isin"),
        is_active=row["is_active"],
        instrument_type=instrument_type,
        asset_class=asset_class,
        display_name=display_name,
        quote_currency=row.get("quote_currency") or "INR",
        tv_symbol=tv,
    )


class SymbolService:
    def list_symbols(
        self,
        exchange: str | None = None,
        active_only: bool = True,
        instrument_type: str | None = None,
    ) -> list[SymbolResponse]:
        clauses = ["TRUE"]
        params: list[object] = []

        if exchange:
            clauses.append("exchange_code = %s")
            params.append(exchange.upper())
        if active_only:
            clauses.append("is_active = TRUE")

        # Detect optional taxonomy columns
        with postgres_pool.connection() as conn:
            has_type = conn.execute(
                """
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'symbols' AND column_name = 'instrument_type'
                """
            ).fetchone()
            if has_type and instrument_type:
                if instrument_type.upper() == "INDEX":
                    clauses.append("instrument_type IN ('INDEX', 'VOLATILITY', 'SECTOR_INDEX')")
                elif instrument_type.upper() == "STOCK" or instrument_type.upper() == "EQUITY":
                    clauses.append("instrument_type = 'EQUITY'")
                else:
                    clauses.append("instrument_type = %s")
                    params.append(instrument_type.upper())

            cols = (
                "id, symbol, exchange_code, company_name, sector, isin, is_active, "
                "instrument_type, asset_class, display_name, quote_currency, tv_symbol"
                if has_type
                else "id, symbol, exchange_code, company_name, sector, isin, is_active"
            )
            query = f"""
                SELECT {cols}
                FROM symbols
                WHERE {' AND '.join(clauses)}
                ORDER BY
                  CASE COALESCE(instrument_type, 'EQUITY')
                    WHEN 'INDEX' THEN 0
                    WHEN 'VOLATILITY' THEN 1
                    ELSE 2
                  END,
                  symbol
            """ if has_type else f"""
                SELECT {cols}
                FROM symbols
                WHERE {' AND '.join(clauses)}
                ORDER BY symbol
            """
            rows = conn.execute(query, params).fetchall()

        return [_row_to_symbol(dict(row)) for row in rows]

    def get_symbol(self, symbol: str, exchange: str = "NSE") -> SymbolResponse | None:
        meta = INDEX_BY_SYMBOL.get(symbol.upper())
        if meta:
            exchange = meta.exchange
        with postgres_pool.connection() as conn:
            has_type = conn.execute(
                """
                SELECT 1 FROM information_schema.columns
                WHERE table_name = 'symbols' AND column_name = 'instrument_type'
                """
            ).fetchone()
            cols = (
                "id, symbol, exchange_code, company_name, sector, isin, is_active, "
                "instrument_type, asset_class, display_name, quote_currency, tv_symbol"
                if has_type
                else "id, symbol, exchange_code, company_name, sector, isin, is_active"
            )
            row = conn.execute(
                f"""
                SELECT {cols}
                FROM symbols
                WHERE symbol = %s AND exchange_code = %s
                """,
                (symbol.upper(), exchange.upper()),
            ).fetchone()

        return _row_to_symbol(dict(row)) if row else None


symbol_service = SymbolService()
