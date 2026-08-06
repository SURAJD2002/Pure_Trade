import { useEffect, useRef } from "react";

declare global {
  interface Window {
    TradingView?: {
      widget: new (options: Record<string, unknown>) => unknown;
    };
  }
}

const TV_MAP: Record<string, string> = {
  NIFTY: "NSE:NIFTY",
  BANKNIFTY: "NSE:BANKNIFTY",
  FINNIFTY: "NSE:CNXFINANCE",
  MIDCPNIFTY: "NSE:NIFTY_MID_SELECT",
  SENSEX: "BSE:SENSEX",
  BANKEX: "BSE:BANKEX",
  INDIAVIX: "NSE:INDIAVIX",
};

/** TradingView interval codes */
const INTERVAL_MAP: Record<string, string> = {
  "1m": "1",
  "5m": "5",
  "15m": "15",
  "1H": "60",
  "4H": "240",
  "1D": "1D",
};

type Props = {
  symbol: string;
  exchange?: string;
  tvSymbol?: string | null;
  interval?: string;
};

/**
 * Official TradingView Advanced Chart widget embed.
 * Does not scrape TradingView pages or redistribute exchange data.
 */
export function TradingViewEmbed({
  symbol,
  exchange = "NSE",
  tvSymbol,
  interval = "5m",
}: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const resolved =
    tvSymbol || TV_MAP[symbol.toUpperCase()] || `${exchange}:${symbol.toUpperCase()}`;
  const tvInterval = INTERVAL_MAP[interval] || interval || "5";

  useEffect(() => {
    const host = containerRef.current;
    if (!host) {
      return;
    }

    host.innerHTML = "";
    const widgetRoot = document.createElement("div");
    const containerId = `tv_widget_${symbol.toUpperCase()}_${Date.now()}`;
    widgetRoot.id = containerId;
    widgetRoot.className = "tradingview-widget-container__widget";
    widgetRoot.style.height = "100%";
    widgetRoot.style.width = "100%";
    host.appendChild(widgetRoot);

    const mount = () => {
      if (!window.TradingView) {
        return;
      }
      // eslint-disable-next-line no-new
      new window.TradingView.widget({
        autosize: true,
        symbol: resolved,
        interval: tvInterval,
        timezone: "Asia/Kolkata",
        theme: "dark",
        style: "1",
        locale: "en",
        toolbar_bg: "#0d131c",
        enable_publishing: false,
        hide_top_toolbar: false,
        hide_legend: false,
        allow_symbol_change: true,
        container_id: containerId,
      });
    };

    if (window.TradingView) {
      mount();
      return () => {
        host.innerHTML = "";
      };
    }

    const script = document.createElement("script");
    script.src = "https://s3.tradingview.com/tv.js";
    script.async = true;
    script.onload = mount;
    document.body.appendChild(script);

    return () => {
      host.innerHTML = "";
    };
  }, [resolved, symbol, tvInterval]);

  return (
    <div className="tv-embed-shell">
      <div className="tv-embed-caption">
        Official TradingView widget · {resolved}
      </div>
      <div ref={containerRef} className="tv-embed-frame" />
    </div>
  );
}
