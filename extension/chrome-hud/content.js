const KNOWN_SYMBOLS = [
  "RELIANCE",
  "TCS",
  "INFY",
  "HDFCBANK",
  "ICICIBANK",
  "SBIN",
  "BHARTIARTL",
  "ITC",
  "LT",
  "AXISBANK",
];

const symbolPattern = new RegExp(`\\b(${KNOWN_SYMBOLS.join("|")})\\b`, "g");
const bridgePort = chrome.runtime.connect({ name: "UI_CONTEXT_BRIDGE" });

const metricsBySymbol = new Map();

function detectSymbolFromPage() {
  const title = document.title || "";
  const bodyText = document.body?.innerText?.slice(0, 5000) || "";
  const url = window.location.href;

  for (const source of [title, bodyText, url]) {
    const match = source.toUpperCase().match(symbolPattern);
    if (match) {
      return match[0];
    }
  }
  return null;
}

function renderHUDOverlay(metrics) {
  let overlayPanel = document.getElementById("platform-hud-overlay");
  if (!overlayPanel) {
    overlayPanel = document.createElement("div");
    overlayPanel.id = "platform-hud-overlay";
    overlayPanel.style.cssText = [
      "position:fixed",
      "top:80px",
      "right:25px",
      "width:320px",
      "background:#121212",
      "border:1px solid #00e676",
      "color:#fff",
      "padding:14px",
      "z-index:999999",
      "font-family:IBM Plex Sans, Segoe UI, sans-serif",
      "border-radius:12px",
      "box-shadow:0 12px 40px rgba(0,0,0,0.45)",
    ].join(";");
    document.body.appendChild(overlayPanel);
  }

  const price = Number(metrics.last_trade_price).toFixed(2);
  const vwap = metrics.vwap ? Number(metrics.vwap).toFixed(2) : "—";
  overlayPanel.innerHTML = `
    <div style="font-size:12px;color:#00e676;margin-bottom:8px;">PURE TRADE HUD</div>
    <div style="font-size:18px;font-weight:700;margin-bottom:6px;">${metrics.symbol}</div>
    <div>Price: ₹${price}</div>
    <div>VWAP: ₹${vwap}</div>
    <div style="margin-top:8px;font-size:12px;color:#9db0c7;">Bid ₹${Number(metrics.bid_price).toFixed(2)} · Ask ₹${Number(metrics.ask_price).toFixed(2)}</div>
  `;
}

function showBestAvailableOverlay() {
  const detected = detectSymbolFromPage();
  if (detected && metricsBySymbol.has(detected)) {
    renderHUDOverlay(metricsBySymbol.get(detected));
    bridgePort.postMessage({ type: "SET_SYMBOLS", payload: [detected] });
    return;
  }

  const first = metricsBySymbol.values().next().value;
  if (first) {
    renderHUDOverlay(first);
  }
}

bridgePort.onMessage.addListener((message) => {
  if (message.type === "QUANT_METRICS_UPDATE") {
    metricsBySymbol.set(message.payload.symbol, message.payload);
    showBestAvailableOverlay();
  }
});

chrome.runtime.onMessage.addListener((message) => {
  if (message.type === "QUANT_METRICS_UPDATE") {
    metricsBySymbol.set(message.payload.symbol, message.payload);
    showBestAvailableOverlay();
  }
});

showBestAvailableOverlay();
