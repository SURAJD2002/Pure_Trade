export interface Symbol {
  id: string;
  symbol: string;
  exchange_code: string;
  company_name: string;
  sector: string | null;
  is_active: boolean;
  instrument_type?: string;
  asset_class?: string;
  display_name?: string | null;
  quote_currency?: string;
  tv_symbol?: string | null;
}

export interface Quote {
  symbol: string;
  exchange: string;
  timestamp: string;
  bid_price: string;
  ask_price: string;
  last_trade_price: string;
  last_trade_volume: number;
  vwap: string | null;
}

export interface ResearchResponse {
  session_id: string;
  answer: string;
  sources: { tool: string; detail: Record<string, unknown> }[];
  model: string;
  mode: string;
}

export interface CompanionConfirmation {
  name: string;
  passed: boolean;
  detail: string;
}

export interface CompanionEvidenceItem {
  name: string;
  value: string;
  note: string;
  stars?: number;
}

export interface CompanionDataQuality {
  market_data: number;
  indicators: number;
  higher_timeframes: number;
  news: number;
  options: number;
  portfolio_context: number;
  overall: number;
}

export interface CompanionAnalysis {
  symbol: string;
  exchange: string;
  mode: string;
  model: string;
  data_source: string;
  market_status: string;
  as_of: string;
  decision: string;
  decision_reason: string;
  bias: string;
  trend: string;
  momentum?: string;
  volatility?: string;
  risk_level?: string;
  instrument_type?: string;
  asset_class?: string;
  display_name?: string;
  tv_symbol?: string;
  session_open?: string;
  session_high?: string;
  session_low?: string;
  previous_close?: string;
  atr?: string;
  strength?: string;
  market_regime?: string;
  hh_hl_state?: string;
  market_context?: string;
  current_position?: string;
  long_term_trend?: string;
  medium_term_trend?: string;
  short_term_trend?: string;
  current_momentum?: string;
  market_structure: string;
  long_term_confirmation_available?: boolean;
  long_term_note?: string;
  support_levels: string[];
  resistance_levels: string[];
  entry_zone: string;
  stop_loss: string;
  target: string;
  target_2?: string;
  risk_reward?: number | null;
  expected_hold?: string;
  invalidation?: string;
  position_size_hint?: string;
  trade_plan_active?: boolean;
  confidence_pct: number;
  data_quality: CompanionDataQuality;
  confirmations?: CompanionConfirmation[];
  why_for?: string[];
  why_against?: string[];
  risks?: string[];
  evidence?: CompanionEvidenceItem[];
  risk_panel?: Record<string, string>;
  rationale: string;
  comparison: {
    tradingview_indicators: string;
    pure_trade_reasoning: string;
    key_differences: string;
    agreement?: string;
    disagreement?: string;
    missing_information?: string;
    final_verdict?: string;
  };
  reference_price: string | null;
  reference_vwap: string | null;
  bar_count: number;
  timeframe_label?: string;
  data_disclaimer: string;
}

export interface CompanionPrediction {
  id: string;
  symbol: string;
  exchange_code: string;
  created_at: string;
  mode: string;
  model: string;
  trend: string;
  market_structure: string;
  support_levels: string[];
  resistance_levels: string[];
  entry_zone: string;
  stop_loss: string;
  target: string;
  confidence_pct: string | number;
  rationale: string;
  tradingview_notes: string | null;
  pure_trade_reasoning: string;
  key_differences: string | null;
  reference_price: string | null;
  reference_vwap: string | null;
  data_disclaimer: string;
  outcome_status: string;
  outcome_notes: string | null;
  outcome_price: string | null;
  outcome_at: string | null;
}

const API_BASE = import.meta.env.VITE_API_BASE ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    const error = await response.text();
    const msg = error || response.statusText;
    if (response.status === 500 && (!msg || msg === "Internal Server Error")) {
      throw new Error(
        "Gateway unreachable or proxy error (is uvicorn running on :8000?).",
      );
    }
    throw new Error(msg);
  }
  return response.json() as Promise<T>;
}

export function fetchSymbols(opts?: {
  exchange?: string;
  instrument_type?: string;
}): Promise<Symbol[]> {
  const params = new URLSearchParams();
  if (opts?.exchange) params.set("exchange", opts.exchange);
  if (opts?.instrument_type) params.set("instrument_type", opts.instrument_type);
  const q = params.toString();
  return request<Symbol[]>(`/api/v1/symbols${q ? `?${q}` : ""}`);
}

export function fetchMarketOverview(): Promise<MarketOverview> {
  return request<MarketOverview>("/api/v1/market/overview");
}

export function fetchMarketBreadth(): Promise<BreadthResponse> {
  return request<BreadthResponse>("/api/v1/market/breadth");
}

export function fetchQuotes(symbols: string[]): Promise<Quote[]> {
  const query = encodeURIComponent(symbols.join(","));
  return request<Quote[]>(`/api/v1/quotes?symbols=${query}`);
}

export function submitResearch(query: string, sessionId?: string): Promise<ResearchResponse> {
  return request<ResearchResponse>("/api/v1/research/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, session_id: sessionId }),
  });
}

export function createQuoteStream(symbols: string[]): WebSocket {
  const query = encodeURIComponent(symbols.join(","));
  const protocol = window.location.protocol === "https:" ? "wss" : "ws";
  const host = import.meta.env.VITE_WS_HOST ?? `${protocol}://${window.location.host}`;
  return new WebSocket(`${host}/ws/stream?symbols=${query}`);
}

export interface NewsTimelineItem {
  category: string;
  headline: string;
  summary: string;
  source: string;
  published_at: string;
  url: string;
  impact: string;
}

export interface GeminiResearchReport {
  status: string;
  model: string;
  mode: string;
  research_stance: string;
  company_summary: string;
  sector_summary: string;
  market_summary: string;
  macro_summary: string;
  global_summary: string;
  announcements: string[];
  earnings_notes: string;
  corporate_actions: string[];
  regulators: string[];
  catalysts: string[];
  research_risks: string[];
  news_timeline: NewsTimelineItem[];
  sources: string[];
  raw_summary: string;
  disclaimer: string;
  error?: string | null;
}

export interface AgentAgreementBlock {
  agreement: string[];
  disagreement: string[];
  missing: string[];
  final_note: string;
  agreement_pct?: number;
  pure_trade_view?: string;
  gemini_view?: string;
  final_view?: string;
}

export interface TradeManagementPanel {
  entry: string;
  current_price: string;
  stop_loss: string;
  target_1: string;
  target_2: string;
  progress_to_target_pct: number | null;
  progress_to_stop_pct: number | null;
  suggested_review_level: string;
  thesis_validity: string;
  risk_changes: string;
  plan_active: boolean;
  notes: string;
  risk_reward?: number | null;
  trade_progress?: string;
  exit_strategy?: string;
  suggested_action?: string;
  suggested_action_reason?: string;
}

export interface IndexIntelligencePanel {
  trend: string;
  momentum: string;
  strength: string;
  breadth: string;
  sector_leadership: string;
  volatility: string;
  risk: string;
  market_regime: string;
  market_bias: string;
}

export interface BreadthResponse {
  advances: number;
  declines: number;
  unchanged: number;
  advance_decline_ratio: number;
  strongest_sector: string;
  weakest_sector: string;
  sector_breadth: { sector: string; advances: number; declines: number; avg_change_pct: number; count: number }[];
  top_gainers: { symbol: string; change_pct: number }[];
  top_losers: { symbol: string; change_pct: number }[];
  heatmap: { symbol: string; sector: string; change_pct: number }[];
  global_sentiment: string;
  sample_size: number;
}

export interface MarketOverview {
  quotes: {
    symbol: string;
    display_name: string;
    exchange: string;
    last: string;
    change_pct: number | null;
    instrument_type: string;
  }[];
  market_status: string;
  as_of: string;
  data_source: string;
  live_badge: string;
  advances: number;
  declines: number;
  advance_decline_ratio: number;
  global_sentiment: string;
  breadth: BreadthResponse;
}

export interface AIStatusBlock {
  pure_trade_engine: string;
  gemini_research: string;
  data_source: string;
  last_update: string;
}

export interface CompanionIntelligence {
  symbol: string;
  exchange: string;
  pure_trade: CompanionAnalysis;
  gemini_research: GeminiResearchReport;
  agreement: AgentAgreementBlock;
  trade_management: TradeManagementPanel;
  news_timeline: NewsTimelineItem[];
  ai_status: AIStatusBlock;
  index_panel?: IndexIntelligencePanel | null;
  breadth?: BreadthResponse | null;
  market_overview?: MarketOverview | null;
}

export function analyzeCompanion(
  symbol: string,
  exchange = "NSE",
  tradingviewNotes?: string,
  signal?: AbortSignal,
): Promise<CompanionAnalysis> {
  return request<CompanionAnalysis>("/api/v1/companion/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      symbol,
      exchange,
      tradingview_notes: tradingviewNotes,
      bar_limit: 500,
    }),
    signal,
  });
}

export function fetchCompanionIntelligence(
  symbol: string,
  exchange = "NSE",
  tradingviewNotes?: string,
  signal?: AbortSignal,
): Promise<CompanionIntelligence> {
  return request<CompanionIntelligence>("/api/v1/companion/intelligence", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      symbol,
      exchange,
      tradingview_notes: tradingviewNotes,
      bar_limit: 500,
    }),
    signal,
  });
}

export function fetchCompanionPredictions(symbol?: string): Promise<CompanionPrediction[]> {
  const q = symbol ? `?symbol=${encodeURIComponent(symbol)}` : "";
  return request<CompanionPrediction[]>(`/api/v1/companion/predictions${q}`);
}

export function createCompanionPrediction(
  body: Record<string, unknown>,
): Promise<CompanionPrediction> {
  return request<CompanionPrediction>("/api/v1/companion/predictions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}

export function updateCompanionOutcome(
  id: string,
  body: { outcome_status: string; outcome_notes?: string; outcome_price?: string },
): Promise<CompanionPrediction> {
  return request<CompanionPrediction>(`/api/v1/companion/predictions/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}
