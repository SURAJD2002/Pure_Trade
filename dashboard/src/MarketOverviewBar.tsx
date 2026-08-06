import { useCallback, useEffect, useState } from "react";
import { MarketOverview, fetchMarketOverview } from "./api";

type Props = {
  onSelectSymbol?: (symbol: string) => void;
  activeSymbol?: string;
};

export function MarketOverviewBar({ onSelectSymbol, activeSymbol }: Props) {
  const [overview, setOverview] = useState<MarketOverview | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    fetchMarketOverview()
      .then((row) => {
        setOverview(row);
        setError(null);
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  useEffect(() => {
    refresh();
    const id = window.setInterval(refresh, 20000);
    return () => window.clearInterval(id);
  }, [refresh]);

  if (error && !overview) {
    return (
      <div className="mbar">
        <span className="chip demo">Market bar unavailable</span>
        <span className="chip">{error}</span>
      </div>
    );
  }

  if (!overview) {
    return (
      <div className="mbar">
        <div className="skeleton" style={{ width: "100%", height: 28 }} />
      </div>
    );
  }

  const badge =
    overview.live_badge === "LIVE" ? (
      <span className="chip live">🟢 LIVE</span>
    ) : (
      <span className="chip demo">🔴 DEMO</span>
    );

  return (
    <div className="mbar">
      <div className="mbar-scroll">
        {overview.quotes.map((q) => {
          const up = (q.change_pct ?? 0) >= 0;
          return (
            <button
              key={q.symbol}
              type="button"
              className={`mbar-chip ${activeSymbol === q.symbol ? "active" : ""}`}
              onClick={() => onSelectSymbol?.(q.symbol)}
            >
              <strong>{q.symbol}</strong>
              <span>{q.last === "—" ? "—" : q.last}</span>
              <em className={up ? "up" : "down"}>
                {q.change_pct == null ? "—" : `${up ? "+" : ""}${q.change_pct.toFixed(2)}%`}
              </em>
            </button>
          );
        })}
      </div>
      <div className="mbar-meta">
        <span className={`chip ${overview.market_status.includes("Open") ? "open" : ""}`}>
          {overview.market_status}
        </span>
        <span className="chip">{overview.as_of}</span>
        {badge}
        <span className="chip">Src {overview.data_source}</span>
        <span className="chip">
          A {overview.advances} / D {overview.declines}
        </span>
        <span className="chip">AD {overview.advance_decline_ratio}</span>
        <span className="chip">{overview.global_sentiment}</span>
      </div>
    </div>
  );
}
