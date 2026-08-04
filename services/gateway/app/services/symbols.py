from __future__ import annotations

from app.db.postgres import postgres_pool
from app.models.schemas import SymbolResponse


class SymbolService:
    def list_symbols(self, exchange: str | None = None, active_only: bool = True) -> list[SymbolResponse]:
        clauses = ["TRUE"]
        params: list[object] = []

        if exchange:
            clauses.append("exchange_code = %s")
            params.append(exchange.upper())
        if active_only:
            clauses.append("is_active = TRUE")

        query = f"""
            SELECT id, symbol, exchange_code, company_name, sector, isin, is_active
            FROM symbols
            WHERE {' AND '.join(clauses)}
            ORDER BY symbol
        """

        with postgres_pool.connection() as conn:
            rows = conn.execute(query, params).fetchall()

        return [SymbolResponse.model_validate(row) for row in rows]

    def get_symbol(self, symbol: str, exchange: str = "NSE") -> SymbolResponse | None:
        with postgres_pool.connection() as conn:
            row = conn.execute(
                """
                SELECT id, symbol, exchange_code, company_name, sector, isin, is_active
                FROM symbols
                WHERE symbol = %s AND exchange_code = %s
                """,
                (symbol.upper(), exchange.upper()),
            ).fetchone()

        return SymbolResponse.model_validate(row) if row else None


symbol_service = SymbolService()
