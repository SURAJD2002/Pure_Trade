from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class SymbolResponse(BaseModel):
    id: UUID
    symbol: str
    exchange_code: str
    company_name: str
    sector: str | None = None
    isin: str | None = None
    is_active: bool
    instrument_type: str = "EQUITY"
    asset_class: str = "EQUITY"
    display_name: str | None = None
    quote_currency: str = "INR"
    tv_symbol: str | None = None


class QuoteResponse(BaseModel):
    symbol: str
    exchange: str
    timestamp: datetime
    bid_price: Decimal
    ask_price: Decimal
    last_trade_price: Decimal
    last_trade_volume: int
    vwap: Decimal | None = None


class OHLCVBar(BaseModel):
    symbol: str
    exchange: str
    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int
    vwap: Decimal | None = None


class VWAPResponse(BaseModel):
    symbol: str
    exchange: str
    window: str
    vwap: Decimal
    total_volume: int
    tick_count: int


class ResearchQueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=4000)
    session_id: UUID | None = None


class ResearchSource(BaseModel):
    tool: str
    detail: dict[str, Any] = Field(default_factory=dict)


class ResearchQueryResponse(BaseModel):
    session_id: UUID
    answer: str
    sources: list[ResearchSource]
    model: str
    mode: str


class HealthResponse(BaseModel):
    status: str
    version: str
    dependencies: dict[str, str]


class CompanionCompareBlock(BaseModel):
    tradingview_indicators: str
    pure_trade_reasoning: str
    key_differences: str = ""
    agreement: str = ""
    disagreement: str = ""
    missing_information: str = ""
    final_verdict: str = ""


class CompanionConfirmation(BaseModel):
    name: str
    passed: bool
    detail: str


class CompanionEvidenceItem(BaseModel):
    name: str
    value: str
    note: str = ""
    stars: int = Field(default=0, ge=0, le=5)


class CompanionDataQuality(BaseModel):
    market_data: float
    indicators: float
    higher_timeframes: float
    news: float = 0.0
    options: float = 0.0
    portfolio_context: float = 0.0
    overall: float


class CompanionAnalyzeRequest(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=32)
    exchange: str = Field(default="NSE", min_length=1, max_length=8)
    tradingview_notes: str | None = Field(default=None, max_length=4000)
    bar_limit: int = Field(default=500, ge=5, le=500)


class CompanionAnalysisResponse(BaseModel):
    symbol: str
    exchange: str
    mode: str
    model: str
    # Header / demo badge
    data_source: str = "DEMO"
    market_status: str = "UNKNOWN"
    as_of: str = ""
    # Decision — BUY | SELL | WAIT | INSUFFICIENT DATA
    decision: str
    decision_reason: str
    # Bias / summary (always consistent with decision)
    bias: str = "Neutral"
    trend: str
    momentum: str = "Weak"
    volatility: str = "Medium"
    risk_level: str = "Medium"
    current_position: str = ""
    long_term_trend: str = ""
    medium_term_trend: str = ""
    short_term_trend: str = ""
    current_momentum: str = ""
    market_structure: str
    long_term_confirmation_available: bool = False
    long_term_note: str = ""
    # Levels / plan
    support_levels: list[str]
    resistance_levels: list[str]
    entry_zone: str
    stop_loss: str
    target: str
    target_2: str = ""
    risk_reward: float | None = None
    expected_hold: str = "Intraday"
    invalidation: str = ""
    position_size_hint: str = ""
    trade_plan_active: bool = False
    # Scores
    confidence_pct: float
    data_quality: CompanionDataQuality
    confirmations: list[CompanionConfirmation] = Field(default_factory=list)
    why_for: list[str] = Field(default_factory=list)
    why_against: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    evidence: list[CompanionEvidenceItem] = Field(default_factory=list)
    risk_panel: dict[str, str] = Field(default_factory=dict)
    rationale: str
    comparison: CompanionCompareBlock
    reference_price: Decimal | None = None
    reference_vwap: Decimal | None = None
    bar_count: int
    timeframe_label: str = "MTF"
    data_disclaimer: str
    # Index / instrument dashboard fields (Core authority)
    instrument_type: str = "EQUITY"
    asset_class: str = "EQUITY"
    display_name: str = ""
    tv_symbol: str = ""
    session_open: str = ""
    session_high: str = ""
    session_low: str = ""
    previous_close: str = ""
    atr: str = ""
    strength: str = "Moderate"
    market_regime: str = "Sideways"
    hh_hl_state: str = ""
    market_context: str = ""


class HeatmapCell(BaseModel):
    symbol: str
    sector: str
    change_pct: float


class SectorBreadthRow(BaseModel):
    sector: str
    advances: int
    declines: int
    avg_change_pct: float
    count: int


class BreadthResponse(BaseModel):
    advances: int
    declines: int
    unchanged: int = 0
    advance_decline_ratio: float
    strongest_sector: str
    weakest_sector: str
    sector_breadth: list[SectorBreadthRow] = Field(default_factory=list)
    top_gainers: list[dict[str, Any]] = Field(default_factory=list)
    top_losers: list[dict[str, Any]] = Field(default_factory=list)
    heatmap: list[HeatmapCell] = Field(default_factory=list)
    global_sentiment: str = "Mixed"
    sample_size: int = 0


class MarketBarQuote(BaseModel):
    symbol: str
    display_name: str
    exchange: str
    last: str
    change_pct: float | None = None
    instrument_type: str = "INDEX"


class MarketOverviewResponse(BaseModel):
    quotes: list[MarketBarQuote]
    market_status: str
    as_of: str
    data_source: str
    live_badge: str  # LIVE | DEMO
    advances: int
    declines: int
    advance_decline_ratio: float
    global_sentiment: str
    breadth: BreadthResponse


class IndexIntelligencePanel(BaseModel):
    trend: str
    momentum: str
    strength: str
    breadth: str
    sector_leadership: str
    volatility: str
    risk: str
    market_regime: str
    market_bias: str


class NewsTimelineItem(BaseModel):
    category: str  # Company | Sector | Market | Macro | Global
    headline: str
    summary: str = ""
    source: str = ""
    published_at: str = ""
    url: str = ""
    impact: str = "Neutral"  # Positive | Negative | Neutral | Mixed


class GeminiResearchReport(BaseModel):
    """Agent 2 — research only. Must never mutate Pure Trade technical fields."""

    status: str  # ready | demo | unavailable | error
    model: str
    mode: str  # gemini | demo | offline
    research_stance: str = "Neutral"  # Bullish | Bearish | Neutral | Cautious
    company_summary: str = ""
    sector_summary: str = ""
    market_summary: str = ""
    macro_summary: str = ""
    global_summary: str = ""
    announcements: list[str] = Field(default_factory=list)
    earnings_notes: str = ""
    corporate_actions: list[str] = Field(default_factory=list)
    regulators: list[str] = Field(default_factory=list)  # RBI / SEBI mentions
    catalysts: list[str] = Field(default_factory=list)
    research_risks: list[str] = Field(default_factory=list)
    news_timeline: list[NewsTimelineItem] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)
    raw_summary: str = ""
    disclaimer: str = (
        "Gemini is used only for research and summarization. "
        "Pure Trade remains the source of technical calculations."
    )
    error: str | None = None


class AgentAgreementBlock(BaseModel):
    agreement: list[str] = Field(default_factory=list)
    disagreement: list[str] = Field(default_factory=list)
    missing: list[str] = Field(default_factory=list)
    final_note: str = ""
    agreement_pct: float = 0.0
    pure_trade_view: str = ""
    gemini_view: str = ""
    final_view: str = ""


class TradeManagementPanel(BaseModel):
    """Computed only from Pure Trade Core levels + live/reference price."""

    entry: str = "—"
    current_price: str = "—"
    stop_loss: str = "—"
    target_1: str = "—"
    target_2: str = "—"
    progress_to_target_pct: float | None = None
    progress_to_stop_pct: float | None = None
    suggested_review_level: str = "—"
    thesis_validity: str = "Not active"
    risk_changes: str = ""
    plan_active: bool = False
    notes: str = ""
    risk_reward: float | None = None
    trade_progress: str = "—"
    exit_strategy: str = ""
    suggested_action: str = ""
    suggested_action_reason: str = ""


class AIStatusBlock(BaseModel):
    pure_trade_engine: str
    gemini_research: str
    data_source: str
    last_update: str


class CompanionIntelligenceResponse(BaseModel):
    """Dual-agent intelligence payload. Pure Trade Core is never overwritten by Gemini."""

    symbol: str
    exchange: str
    pure_trade: CompanionAnalysisResponse
    gemini_research: GeminiResearchReport
    agreement: AgentAgreementBlock
    trade_management: TradeManagementPanel
    news_timeline: list[NewsTimelineItem] = Field(default_factory=list)
    ai_status: AIStatusBlock
    index_panel: IndexIntelligencePanel | None = None
    breadth: BreadthResponse | None = None
    market_overview: MarketOverviewResponse | None = None


class CompanionPredictionCreate(BaseModel):
    symbol: str = Field(..., min_length=1, max_length=32)
    exchange: str = Field(default="NSE", min_length=1, max_length=8)
    mode: str
    model: str
    trend: str
    market_structure: str
    support_levels: list[str] = Field(default_factory=list)
    resistance_levels: list[str] = Field(default_factory=list)
    entry_zone: str
    stop_loss: str
    target: str
    confidence_pct: float = Field(..., ge=0, le=100)
    rationale: str
    tradingview_notes: str | None = None
    pure_trade_reasoning: str
    key_differences: str | None = None
    reference_price: Decimal | None = None
    reference_vwap: Decimal | None = None
    data_disclaimer: str


class CompanionPredictionOutcomeUpdate(BaseModel):
    outcome_status: str = Field(
        ...,
        pattern="^(pending|hit_target|hit_stop|expired|skipped|other)$",
    )
    outcome_notes: str | None = Field(default=None, max_length=4000)
    outcome_price: Decimal | None = None


class CompanionPredictionResponse(BaseModel):
    id: UUID
    symbol: str
    exchange_code: str
    created_at: datetime
    mode: str
    model: str
    trend: str
    market_structure: str
    support_levels: list[Any]
    resistance_levels: list[Any]
    entry_zone: str
    stop_loss: str
    target: str
    confidence_pct: Decimal
    rationale: str
    tradingview_notes: str | None = None
    pure_trade_reasoning: str
    key_differences: str | None = None
    reference_price: Decimal | None = None
    reference_vwap: Decimal | None = None
    data_disclaimer: str
    outcome_status: str
    outcome_notes: str | None = None
    outcome_price: Decimal | None = None
    outcome_at: datetime | None = None
