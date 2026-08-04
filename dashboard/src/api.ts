export interface Symbol {
  id: string;
  symbol: string;
  exchange_code: string;
  company_name: string;
  sector: string | null;
  is_active: boolean;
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

const API_BASE = import.meta.env.VITE_API_BASE ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    const error = await response.text();
    throw new Error(error || response.statusText);
  }
  return response.json() as Promise<T>;
}

export function fetchSymbols(): Promise<Symbol[]> {
  return request<Symbol[]>("/api/v1/symbols?exchange=NSE");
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
