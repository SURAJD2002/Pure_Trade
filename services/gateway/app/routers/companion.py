from uuid import UUID

from fastapi import APIRouter, HTTPException, Query

from app.config import settings
from app.models.schemas import (
    CompanionAnalysisResponse,
    CompanionAnalyzeRequest,
    CompanionIntelligenceResponse,
    CompanionPredictionCreate,
    CompanionPredictionOutcomeUpdate,
    CompanionPredictionResponse,
)
from app.services.companion_analyzer import analyze_symbol
from app.services.companion_predictions import companion_prediction_store
from app.services.dual_intelligence import build_intelligence, gemini_status_dict

router = APIRouter(prefix="/api/v1/companion", tags=["companion-test-mode"])


def _ensure_enabled() -> None:
    if not settings.companion_test_mode:
        raise HTTPException(
            status_code=404,
            detail="TradingView Companion Test Mode is disabled (COMPANION_TEST_MODE=false).",
        )


@router.get("/status")
def companion_status() -> dict[str, object]:
    return {
        "enabled": settings.companion_test_mode,
        "purpose": "local_tradingview_companion_test",
        "execution": False,
        "broker_integration": False,
        "agents": {
            "pure_trade_core": {
                "role": "technical_analysis",
                "authority": "VWAP_EMA_RSI_volume_structure_levels",
            },
            "gemini_research": gemini_status_dict(),
        },
    }


@router.post("/analyze", response_model=CompanionAnalysisResponse)
def companion_analyze(body: CompanionAnalyzeRequest) -> CompanionAnalysisResponse:
    """Agent 1 only — Pure Trade deterministic technical engine."""
    _ensure_enabled()
    try:
        return analyze_symbol(
            symbol=body.symbol,
            exchange=body.exchange,
            tradingview_notes=body.tradingview_notes,
            bar_limit=body.bar_limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Companion analysis failed: {exc}") from exc


@router.post("/intelligence", response_model=CompanionIntelligenceResponse)
def companion_intelligence(body: CompanionAnalyzeRequest) -> CompanionIntelligenceResponse:
    """Dual-agent: Pure Trade Core + Gemini Research (side-by-side, Core immutable)."""
    _ensure_enabled()
    try:
        return build_intelligence(
            symbol=body.symbol,
            exchange=body.exchange,
            tradingview_notes=body.tradingview_notes,
            bar_limit=body.bar_limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Intelligence bundle failed: {exc}") from exc


@router.get("/predictions", response_model=list[CompanionPredictionResponse])
def list_predictions(
    symbol: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[CompanionPredictionResponse]:
    _ensure_enabled()
    try:
        return companion_prediction_store.list_recent(symbol=symbol, limit=limit)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Prediction log unavailable: {exc}") from exc


@router.post("/predictions", response_model=CompanionPredictionResponse, status_code=201)
def create_prediction(body: CompanionPredictionCreate) -> CompanionPredictionResponse:
    _ensure_enabled()
    try:
        return companion_prediction_store.create(body)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Could not save prediction: {exc}") from exc


@router.patch("/predictions/{prediction_id}", response_model=CompanionPredictionResponse)
def update_prediction_outcome(
    prediction_id: UUID,
    body: CompanionPredictionOutcomeUpdate,
) -> CompanionPredictionResponse:
    _ensure_enabled()
    try:
        row = companion_prediction_store.update_outcome(prediction_id, body)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Could not update outcome: {exc}") from exc
    if row is None:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return row
