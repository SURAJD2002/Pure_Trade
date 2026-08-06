from decimal import Decimal
from unittest.mock import patch

from app.models.schemas import (
    CompanionAnalysisResponse,
    CompanionCompareBlock,
    CompanionDataQuality,
    GeminiResearchReport,
)
from app.services.dual_intelligence import build_agreement, build_intelligence
from app.services.gemini_research import demo_gemini_research
from app.services.trade_management import build_trade_management


def _core(**overrides) -> CompanionAnalysisResponse:
    base = dict(
        symbol="RELIANCE",
        exchange="NSE",
        mode="local",
        model="companion-terminal-v1",
        data_source="DEMO",
        market_status="Market Open",
        as_of="10:00 IST",
        decision="WAIT",
        decision_reason="test",
        bias="Neutral",
        trend="Neutral",
        momentum="Weak",
        volatility="Medium",
        risk_level="Medium",
        market_structure="Ranging / mixed",
        support_levels=["2400"],
        resistance_levels=["2500"],
        entry_zone="—",
        stop_loss="—",
        target="—",
        target_2="—",
        trade_plan_active=False,
        confidence_pct=40.0,
        data_quality=CompanionDataQuality(
            market_data=70,
            indicators=50,
            higher_timeframes=0,
            news=0,
            options=0,
            portfolio_context=0,
            overall=28.5,
        ),
        rationale="test",
        comparison=CompanionCompareBlock(
            tradingview_indicators="notes",
            pure_trade_reasoning="core",
        ),
        reference_price=Decimal("2432.18"),
        reference_vwap=Decimal("2440"),
        bar_count=40,
        data_disclaimer="demo",
    )
    base.update(overrides)
    return CompanionAnalysisResponse(**base)


def test_demo_gemini_never_claims_live() -> None:
    report = demo_gemini_research("RELIANCE", "NSE")
    assert report.mode == "demo"
    assert report.status == "demo"
    assert report.news_timeline
    cats = {n.category for n in report.news_timeline}
    assert "Company" in cats
    assert "Macro" in cats


def test_agreement_does_not_prefer_gemini_over_core() -> None:
    core = _core(decision="BUY", bias="Bullish", trend="Bullish", trade_plan_active=True,
                 entry_zone="2430", stop_loss="2410", target="2460", target_2="2480")
    research = GeminiResearchReport(
        status="ready",
        model="gemini-test",
        mode="gemini",
        research_stance="Bearish",
    )
    block = build_agreement(core, research)
    assert any("bullish" in d.lower() and "bearish" in d.lower() for d in block.disagreement)
    assert "technical authority" in block.final_note.lower() or "Pure Trade Core" in block.final_note
    assert block.agreement_pct <= 50
    assert block.final_view


def test_trade_management_from_core_only() -> None:
    core = _core(
        decision="BUY",
        bias="Bullish",
        trend="Bullish",
        trade_plan_active=True,
        entry_zone="2400",
        stop_loss="2380",
        target="2460",
        target_2="2480",
        reference_price=Decimal("2430"),
    )
    panel = build_trade_management(core)
    assert panel.plan_active is True
    assert panel.progress_to_target_pct is not None
    assert panel.progress_to_target_pct > 0
    assert panel.thesis_validity in {"Valid", "Weakening", "Target zone reached", "Invalid — stop challenged"}


@patch("app.services.dual_intelligence.run_gemini_research")
@patch("app.services.dual_intelligence.analyze_symbol")
def test_build_intelligence_preserves_core(mock_analyze, mock_gemini) -> None:
    core = _core(decision="INSUFFICIENT DATA")
    mock_analyze.return_value = core
    mock_gemini.return_value = demo_gemini_research("RELIANCE")
    bundle = build_intelligence("RELIANCE")
    assert bundle.pure_trade.decision == "INSUFFICIENT DATA"
    assert bundle.pure_trade.entry_zone == core.entry_zone
    assert bundle.gemini_research.mode == "demo"
    assert bundle.ai_status.pure_trade_engine
    assert bundle.ai_status.gemini_research
    assert bundle.news_timeline
    # Gemini must not overwrite Core decision
    assert bundle.pure_trade.model == "companion-terminal-v1"
