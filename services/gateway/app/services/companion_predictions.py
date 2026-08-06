from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from psycopg.types.json import Json

from app.db.postgres import postgres_pool
from app.models.schemas import (
    CompanionPredictionCreate,
    CompanionPredictionOutcomeUpdate,
    CompanionPredictionResponse,
)


def _row_to_response(row: dict[str, Any]) -> CompanionPredictionResponse:
    return CompanionPredictionResponse(
        id=row["id"],
        symbol=row["symbol"],
        exchange_code=row["exchange_code"],
        created_at=row["created_at"],
        mode=row["mode"],
        model=row["model"],
        trend=row["trend"],
        market_structure=row["market_structure"],
        support_levels=row["support_levels"] or [],
        resistance_levels=row["resistance_levels"] or [],
        entry_zone=row["entry_zone"],
        stop_loss=row["stop_loss"],
        target=row["target"],
        confidence_pct=row["confidence_pct"],
        rationale=row["rationale"],
        tradingview_notes=row["tradingview_notes"],
        pure_trade_reasoning=row["pure_trade_reasoning"],
        key_differences=row["key_differences"],
        reference_price=row["reference_price"],
        reference_vwap=row["reference_vwap"],
        data_disclaimer=row["data_disclaimer"],
        outcome_status=row["outcome_status"],
        outcome_notes=row["outcome_notes"],
        outcome_price=row["outcome_price"],
        outcome_at=row["outcome_at"],
    )


class CompanionPredictionStore:
    def create(self, payload: CompanionPredictionCreate) -> CompanionPredictionResponse:
        with postgres_pool.connection() as conn:
            row = conn.execute(
                """
                INSERT INTO companion_predictions (
                    symbol, exchange_code, mode, model, trend, market_structure,
                    support_levels, resistance_levels, entry_zone, stop_loss, target,
                    confidence_pct, rationale, tradingview_notes, pure_trade_reasoning,
                    key_differences, reference_price, reference_vwap, data_disclaimer
                ) VALUES (
                    %(symbol)s, %(exchange)s, %(mode)s, %(model)s, %(trend)s, %(market_structure)s,
                    %(support_levels)s, %(resistance_levels)s, %(entry_zone)s,
                    %(stop_loss)s, %(target)s, %(confidence_pct)s, %(rationale)s,
                    %(tradingview_notes)s, %(pure_trade_reasoning)s, %(key_differences)s,
                    %(reference_price)s, %(reference_vwap)s, %(data_disclaimer)s
                )
                RETURNING *
                """,
                {
                    "symbol": payload.symbol.upper(),
                    "exchange": payload.exchange.upper(),
                    "mode": payload.mode,
                    "model": payload.model,
                    "trend": payload.trend,
                    "market_structure": payload.market_structure,
                    "support_levels": Json(payload.support_levels),
                    "resistance_levels": Json(payload.resistance_levels),
                    "entry_zone": payload.entry_zone,
                    "stop_loss": payload.stop_loss,
                    "target": payload.target,
                    "confidence_pct": float(payload.confidence_pct),
                    "rationale": payload.rationale,
                    "tradingview_notes": payload.tradingview_notes,
                    "pure_trade_reasoning": payload.pure_trade_reasoning,
                    "key_differences": payload.key_differences,
                    "reference_price": payload.reference_price,
                    "reference_vwap": payload.reference_vwap,
                    "data_disclaimer": payload.data_disclaimer,
                },
            ).fetchone()
            conn.commit()
        assert row is not None
        return _row_to_response(row)

    def list_recent(self, symbol: str | None = None, limit: int = 50) -> list[CompanionPredictionResponse]:
        params: dict[str, Any] = {"limit": limit}
        sql = "SELECT * FROM companion_predictions"
        if symbol:
            sql += " WHERE symbol = %(symbol)s"
            params["symbol"] = symbol.upper()
        sql += " ORDER BY created_at DESC LIMIT %(limit)s"
        with postgres_pool.connection() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [_row_to_response(row) for row in rows]

    def update_outcome(
        self, prediction_id: UUID, payload: CompanionPredictionOutcomeUpdate
    ) -> CompanionPredictionResponse | None:
        with postgres_pool.connection() as conn:
            row = conn.execute(
                """
                UPDATE companion_predictions
                SET outcome_status = %(outcome_status)s,
                    outcome_notes = %(outcome_notes)s,
                    outcome_price = %(outcome_price)s,
                    outcome_at = %(outcome_at)s
                WHERE id = %(id)s
                RETURNING *
                """,
                {
                    "id": prediction_id,
                    "outcome_status": payload.outcome_status,
                    "outcome_notes": payload.outcome_notes,
                    "outcome_price": payload.outcome_price,
                    "outcome_at": datetime.now(UTC),
                },
            ).fetchone()
            conn.commit()
        if row is None:
            return None
        return _row_to_response(row)


companion_prediction_store = CompanionPredictionStore()
