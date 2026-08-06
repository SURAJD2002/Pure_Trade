import { FormEvent, useEffect, useMemo, useState } from "react";
import {
  Quote,
  ResearchResponse,
  Symbol,
  createQuoteStream,
  fetchQuotes,
  fetchSymbols,
  submitResearch,
} from "./api";
import { CompanionView } from "./CompanionView";
import { MarketOverviewBar } from "./MarketOverviewBar";
import "./companion.css";

const DEFAULT_SYMBOLS = [
  "NIFTY",
  "BANKNIFTY",
  "RELIANCE",
  "TCS",
  "INFY",
  "HDFCBANK",
];

type View = "watchlist" | "companion";
type WatchFilter = "both" | "stocks" | "indices";

function isIndexType(t?: string): boolean {
  const v = (t || "EQUITY").toUpperCase();
  return v === "INDEX" || v === "VOLATILITY" || v === "SECTOR_INDEX";
}

export default function App() {
  const [view, setView] = useState<View>("companion");
  const [allSymbols, setAllSymbols] = useState<Symbol[]>([]);
  const [watchFilter, setWatchFilter] = useState<WatchFilter>("both");
  const [quotes, setQuotes] = useState<Record<string, Quote>>({});
  const [researchQuery, setResearchQuery] = useState(
    "Compare session VWAP for NIFTY and BANKNIFTY context vs RELIANCE",
  );
  const [researchResult, setResearchResult] = useState<ResearchResponse | null>(null);
  const [loadingResearch, setLoadingResearch] = useState(false);
  const [streamStatus, setStreamStatus] = useState<"connecting" | "live" | "offline">("connecting");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchSymbols()
      .then((rows) => {
        if (rows.length > 0) setAllSymbols(rows);
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  const filteredMeta = useMemo(() => {
    if (allSymbols.length === 0) {
      return DEFAULT_SYMBOLS.map(
        (s) =>
          ({
            id: s,
            symbol: s,
            exchange_code: "NSE",
            company_name: s,
            sector: null,
            is_active: true,
            instrument_type: ["NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "SENSEX", "BANKEX", "INDIAVIX"].includes(s)
              ? "INDEX"
              : "EQUITY",
          }) as Symbol,
      );
    }
    return allSymbols.filter((r) => {
      const idx = isIndexType(r.instrument_type);
      if (watchFilter === "stocks") return !idx;
      if (watchFilter === "indices") return idx;
      return true;
    });
  }, [allSymbols, watchFilter]);

  const symbols = useMemo(() => filteredMeta.map((r) => r.symbol), [filteredMeta]);

  useEffect(() => {
    if (view !== "watchlist") {
      return;
    }
    fetchQuotes(symbols)
      .then((rows) => {
        const next: Record<string, Quote> = {};
        rows.forEach((quote) => {
          next[quote.symbol] = quote;
        });
        setQuotes(next);
      })
      .catch((err: Error) => setError(err.message));
  }, [symbols, view]);

  useEffect(() => {
    if (view !== "watchlist" || symbols.length === 0) {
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
  }, [symbols, view]);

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
    <div className={`app-shell ${view === "companion" ? "app-shell-wide companion-shell" : ""}`}>
      {view === "companion" ? (
        <div className="companion-nav">
          <button type="button" className="tab active">
            Terminal
          </button>
          <button type="button" className="tab" onClick={() => setView("watchlist")}>
            Watchlist
          </button>
        </div>
      ) : (
        <header className="header">
          <div>
            <h1>Pure Trade</h1>
            <p>AI-Powered Financial Intelligence — stocks & indices</p>
          </div>
          <div className="header-right">
            <nav className="view-tabs">
              <button type="button" className="tab" onClick={() => setView("companion")}>
                Terminal
              </button>
              <button type="button" className="tab active">
                Watchlist
              </button>
            </nav>
            <div className="status-pill">
              Stream:{" "}
              {streamStatus === "live"
                ? "Live"
                : streamStatus === "connecting"
                  ? "Connecting"
                  : "Offline"}
            </div>
          </div>
        </header>
      )}

      {view === "watchlist" && <MarketOverviewBar />}

      {error && view === "watchlist" && (
        <div className="panel" style={{ marginBottom: 16, borderColor: "#5c2b2b", color: "#ffb4b4" }}>
          {error}
        </div>
      )}

      {view === "companion" ? (
        <CompanionView />
      ) : (
        <div className="grid">
          <section className="panel">
            <div style={{ display: "flex", justifyContent: "space-between", gap: 12, flexWrap: "wrap" }}>
              <h2 style={{ margin: 0 }}>Watchlist</h2>
              <select
                value={watchFilter}
                onChange={(e) => setWatchFilter(e.target.value as WatchFilter)}
              >
                <option value="both">Both</option>
                <option value="stocks">Stocks</option>
                <option value="indices">Indices</option>
              </select>
            </div>
            <div className="watchlist" style={{ marginTop: 12 }}>
              {orderedQuotes.map((quote) => {
                const meta = filteredMeta.find((m) => m.symbol === quote.symbol);
                return (
                  <article key={quote.symbol} className="quote-card">
                    <div>
                      <strong>{quote.symbol}</strong>
                      <span>
                        {quote.exchange} · {meta?.instrument_type || "EQUITY"}
                      </span>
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
                );
              })}
              {orderedQuotes.length === 0 && (
                <p>No quotes loaded yet. Seed ClickHouse data to begin.</p>
              )}
            </div>
          </section>

          <section className="panel">
            <h2>AI Research</h2>
            <form className="research-form" onSubmit={onSubmitResearch}>
              <textarea
                value={researchQuery}
                onChange={(event) => setResearchQuery(event.target.value)}
                placeholder="Ask about indices, symbols, VWAP, or market context..."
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
      )}
    </div>
  );
}
