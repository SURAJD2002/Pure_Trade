import { FormEvent, useEffect, useMemo, useState } from "react";
import {
  Quote,
  ResearchResponse,
  createQuoteStream,
  fetchQuotes,
  fetchSymbols,
  submitResearch,
} from "./api";

const DEFAULT_SYMBOLS = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK"];

export default function App() {
  const [symbols, setSymbols] = useState<string[]>(DEFAULT_SYMBOLS);
  const [quotes, setQuotes] = useState<Record<string, Quote>>({});
  const [researchQuery, setResearchQuery] = useState(
    "Compare session VWAP for RELIANCE and TCS",
  );
  const [researchResult, setResearchResult] = useState<ResearchResponse | null>(null);
  const [loadingResearch, setLoadingResearch] = useState(false);
  const [streamStatus, setStreamStatus] = useState<"connecting" | "live" | "offline">("connecting");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchSymbols()
      .then((rows) => {
        if (rows.length > 0) {
          setSymbols(rows.slice(0, 8).map((row) => row.symbol));
        }
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  useEffect(() => {
    fetchQuotes(symbols)
      .then((rows) => {
        const next: Record<string, Quote> = {};
        rows.forEach((quote) => {
          next[quote.symbol] = quote;
        });
        setQuotes(next);
      })
      .catch((err: Error) => setError(err.message));
  }, [symbols]);

  useEffect(() => {
    if (symbols.length === 0) {
      return;
    }

    const socket = createQuoteStream(symbols);
    socket.onopen = () => setStreamStatus("live");
    socket.onclose = () => setStreamStatus("offline");
    socket.onerror = () => setStreamStatus("offline");
    socket.onmessage = (event) => {
      const message = JSON.parse(event.data) as { type: string; payload: Quote };
      if (message.type === "QUOTE_UPDATE") {
        setQuotes((current) => ({ ...current, [message.payload.symbol]: message.payload }));
      }
    };

    return () => socket.close();
  }, [symbols]);

  const orderedQuotes = useMemo(
    () => symbols.map((symbol) => quotes[symbol]).filter(Boolean) as Quote[],
    [quotes, symbols],
  );

  async function onSubmitResearch(event: FormEvent) {
    event.preventDefault();
    setLoadingResearch(true);
    setError(null);
    try {
      const result = await submitResearch(researchQuery, researchResult?.session_id);
      setResearchResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Research request failed");
    } finally {
      setLoadingResearch(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="header">
        <div>
          <h1>Pure Trade</h1>
          <p>AI-Powered Financial Intelligence — NSE/BSE watchlist, quotes, research</p>
        </div>
        <div className="status-pill">
          Stream: {streamStatus === "live" ? "Live" : streamStatus === "connecting" ? "Connecting" : "Offline"}
        </div>
      </header>

      {error && (
        <div className="panel" style={{ marginBottom: 16, borderColor: "#5c2b2b", color: "#ffb4b4" }}>
          {error}
        </div>
      )}

      <div className="grid">
        <section className="panel">
          <h2>Watchlist</h2>
          <div className="watchlist">
            {orderedQuotes.map((quote) => (
              <article key={quote.symbol} className="quote-card">
                <div>
                  <strong>{quote.symbol}</strong>
                  <span>{quote.exchange}</span>
                </div>
                <div className="price">₹{Number(quote.last_trade_price).toFixed(2)}</div>
                <div>
                  <span>Bid ₹{Number(quote.bid_price).toFixed(2)}</span>
                  <br />
                  <span>Ask ₹{Number(quote.ask_price).toFixed(2)}</span>
                </div>
                <div className="price" style={{ fontSize: "0.95rem" }}>
                  VWAP {quote.vwap ? `₹${Number(quote.vwap).toFixed(2)}` : "—"}
                </div>
              </article>
            ))}
            {orderedQuotes.length === 0 && <p>No quotes loaded yet. Seed ClickHouse data to begin.</p>}
          </div>
        </section>

        <section className="panel">
          <h2>AI Research</h2>
          <form className="research-form" onSubmit={onSubmitResearch}>
            <textarea
              value={researchQuery}
              onChange={(event) => setResearchQuery(event.target.value)}
              placeholder="Ask about symbols, VWAP, or price action..."
            />
            <button type="submit" disabled={loadingResearch || researchQuery.trim().length < 3}>
              {loadingResearch ? "Analyzing..." : "Run Research"}
            </button>
          </form>
          {researchResult && (
            <div className="research-answer">
              <div style={{ marginBottom: 8, color: "#8ea0b8", fontSize: "0.85rem" }}>
                Mode: {researchResult.mode} · Model: {researchResult.model}
              </div>
              {researchResult.answer}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
