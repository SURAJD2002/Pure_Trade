"""Orchestrate Pure Trade Core + Gemini Research without mixing authorities."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from app.config import settings
from app.models.schemas import (
    AIStatusBlock,
    AgentAgreementBlock,
    CompanionAnalysisResponse,
    CompanionIntelligenceResponse,
    GeminiResearchReport,
    IndexIntelligencePanel,
)
from app.services.companion_analyzer import analyze_symbol
from app.services.gemini_research import run_gemini_research
from app.services.instruments import is_index_like
from app.services.market_breadth import compute_breadth
from app.services.market_overview import build_market_overview
from app.services.trade_management import build_trade_management

IST = ZoneInfo("Asia/Kolkata")


def build_agreement(
    core: CompanionAnalysisResponse,
    research: GeminiResearchReport,
) -> AgentAgreementBlock:
    agreement: list[str] = []
    disagreement: list[str] = []
    missing: list[str] = []

    core_bias = (core.bias or core.trend or "Neutral").lower()
    stance = (research.research_stance or "Neutral").lower()

    bullish_core = "bull" in core_bias or core.decision == "BUY"
    bearish_core = "bear" in core_bias or core.decision == "SELL"
    bullish_res = stance == "bullish"
    bearish_res = stance == "bearish"
    cautious_res = stance in {"cautious", "neutral"}

    score = 50.0
    if bullish_core and bullish_res:
        agreement.append("✔ Directional lean aligns — Pure Trade bullish + Gemini bullish research.")
        score += 25
    elif bearish_core and bearish_res:
        agreement.append("✔ Directional lean aligns — Pure Trade bearish + Gemini bearish research.")
        score += 25
    elif core.decision in {"WAIT", "INSUFFICIENT DATA"} and cautious_res:
        agreement.append("✔ Both agents favor patience / incomplete evidence.")
        score += 20
    else:
        agreement.append("✔ Agents evaluated independently (Core=technicals, Gemini=research).")

    if bullish_core and bearish_res:
        disagreement.append("✘ Pure Trade Core bullish vs Gemini research bearish.")
        score -= 30
    elif bearish_core and bullish_res:
        disagreement.append("✘ Pure Trade Core bearish vs Gemini research bullish.")
        score -= 30
    elif core.decision == "BUY" and stance == "cautious":
        disagreement.append("✘ Pure Trade BUY stance vs Gemini cautious research tone.")
        score -= 15
    elif core.decision == "SELL" and stance == "cautious":
        disagreement.append("✘ Pure Trade SELL stance vs Gemini cautious research tone.")
        score -= 15
    elif core.decision in {"WAIT", "INSUFFICIENT DATA"} and (bullish_res or bearish_res):
        disagreement.append("✘ Pure Trade incomplete/wait vs Gemini directional research narrative.")
        score -= 10

    if research.mode in {"demo", "disabled", "error"}:
        missing.append("Live Gemini Google Search research")
        score -= 5
    if research.status != "ready":
        missing.append("Verified live news grounding")
    if not research.news_timeline:
        missing.append("Categorized news timeline depth")
    if core.data_quality.options == 0:
        missing.append("Options OI / PCR / Max Pain (future module)")
    if not core.long_term_confirmation_available:
        missing.append("Long-term EMA200 / Daily confirmation in Core")

    if not disagreement:
        disagreement.append("✘ No hard stance conflict detected — still validate headlines vs levels.")

    score = max(0.0, min(100.0, round(score, 1)))
    pt_view = core.bias if core.decision not in {"WAIT", "INSUFFICIENT DATA"} else core.decision
    gem_view = research.research_stance
    if score >= 65 and bullish_core:
        final_view = f"Bullish with {gem_view} macro tone"
    elif score >= 65 and bearish_core:
        final_view = f"Bearish with {gem_view} macro tone"
    elif core.decision == "INSUFFICIENT DATA":
        final_view = "Insufficient technical data — research is context only"
    elif core.decision == "WAIT":
        final_view = f"Wait — Core incomplete; Gemini={gem_view}"
    elif bullish_core and cautious_res:
        final_view = "Bullish with Macro Caution"
    elif bearish_core and cautious_res:
        final_view = "Bearish with Macro Caution"
    else:
        final_view = f"Core={pt_view} · Research={gem_view} — user decides"

    final_note = (
        f"Pure Trade Core decision={core.decision} (technical authority). "
        f"Gemini research stance={research.research_stance} (narrative only). "
        "Gemini never overwrites VWAP/EMA/RSI/ATR/entry/stop/target. User decides."
    )
    return AgentAgreementBlock(
        agreement=agreement,
        disagreement=disagreement,
        missing=missing,
        final_note=final_note,
        agreement_pct=score,
        pure_trade_view=str(pt_view),
        gemini_view=gem_view,
        final_view=final_view,
    )


def build_ai_status(
    core: CompanionAnalysisResponse,
    research: GeminiResearchReport,
) -> AIStatusBlock:
    gemini_label = {
        "ready": f"Online · {research.model}",
        "demo": "Demo (no API key)",
        "unavailable": "Disabled",
        "error": f"Error · {research.model}",
    }.get(research.status, research.status)

    return AIStatusBlock(
        pure_trade_engine=f"Online · {core.model}",
        gemini_research=gemini_label,
        data_source=core.data_source,
        last_update=datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST"),
    )


def build_index_panel(
    core: CompanionAnalysisResponse,
    breadth_summary: str,
    strongest: str,
) -> IndexIntelligencePanel:
    return IndexIntelligencePanel(
        trend=core.trend,
        momentum=core.momentum or "—",
        strength=core.strength,
        breadth=breadth_summary,
        sector_leadership=strongest,
        volatility=core.volatility or "—",
        risk=core.risk_level or "—",
        market_regime=core.market_regime,
        market_bias=core.bias,
    )


def build_intelligence(
    symbol: str,
    exchange: str = "NSE",
    tradingview_notes: str | None = None,
    bar_limit: int = 500,
) -> CompanionIntelligenceResponse:
    """Run Agent 1 then Agent 2. Core output is immutable after computation."""
    pure_trade = analyze_symbol(
        symbol=symbol,
        exchange=exchange,
        tradingview_notes=tradingview_notes,
        bar_limit=bar_limit,
    )
    gemini = run_gemini_research(symbol=symbol, exchange=pure_trade.exchange, pure_trade=pure_trade)
    trade = build_trade_management(pure_trade)
    agreement = build_agreement(pure_trade, gemini)
    status = build_ai_status(pure_trade, gemini)

    breadth = None
    overview = None
    index_panel = None
    try:
        breadth = compute_breadth()
        overview = build_market_overview()
    except Exception:  # noqa: BLE001
        breadth = None
        overview = None

    if is_index_like(symbol) or pure_trade.instrument_type in {"INDEX", "VOLATILITY"}:
        breadth_txt = (
            f"A/D {breadth.advances}/{breadth.declines} (ratio {breadth.advance_decline_ratio})"
            if breadth
            else "Breadth unavailable"
        )
        strongest = breadth.strongest_sector if breadth else "—"
        index_panel = build_index_panel(pure_trade, breadth_txt, strongest)

    if gemini.research_risks and trade.plan_active:
        trade.risk_changes = (
            f"{trade.risk_changes} · Research flags: {'; '.join(gemini.research_risks[:2])}"
        )
    elif gemini.research_risks:
        trade.risk_changes = (
            f"{trade.risk_changes} · Research: {'; '.join(gemini.research_risks[:2])}"
        )

    return CompanionIntelligenceResponse(
        symbol=pure_trade.symbol,
        exchange=pure_trade.exchange,
        pure_trade=pure_trade,
        gemini_research=gemini,
        agreement=agreement,
        trade_management=trade,
        news_timeline=gemini.news_timeline,
        ai_status=status,
        index_panel=index_panel,
        breadth=breadth,
        market_overview=overview,
    )


def gemini_status_dict() -> dict[str, str | bool]:
    return {
        "gemini_research_enabled": settings.gemini_research_enabled,
        "gemini_api_configured": settings.gemini_enabled,
        "gemini_model": settings.gemini_model,
        "role": "research_and_summarization_only",
        "overwrites_pure_trade_technicals": False,
    }
