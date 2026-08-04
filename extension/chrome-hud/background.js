const DEFAULT_API = "http://localhost:8000";
const DEFAULT_SYMBOLS = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK"];
const CONTENT_TAB_URLS = [
  "https://*.tradingview.com/*",
  "https://www.nseindia.com/*",
  "https://www.bseindia.com/*",
];

let pollTimer = null;
let activeSymbols = [...DEFAULT_SYMBOLS];
let apiBase = DEFAULT_API;
const bridgePorts = new Set();

chrome.runtime.onInstalled.addListener(async () => {
  const stored = await chrome.storage.sync.get(["apiBase", "symbols"]);
  apiBase = stored.apiBase || DEFAULT_API;
  activeSymbols = stored.symbols || DEFAULT_SYMBOLS;
  startPolling();
});

chrome.runtime.onStartup.addListener(() => {
  startPolling();
});

chrome.storage.onChanged.addListener((changes) => {
  if (changes.apiBase) {
    apiBase = changes.apiBase.newValue || DEFAULT_API;
  }
  if (changes.symbols) {
    activeSymbols = changes.symbols.newValue || DEFAULT_SYMBOLS;
  }
  startPolling();
});

chrome.runtime.onConnect.addListener((port) => {
  if (port.name !== "UI_CONTEXT_BRIDGE") {
    return;
  }

  bridgePorts.add(port);
  port.onDisconnect.addListener(() => {
    bridgePorts.delete(port);
  });

  port.onMessage.addListener((message) => {
    if (message.type === "SET_SYMBOLS" && Array.isArray(message.payload)) {
      activeSymbols = message.payload;
      chrome.storage.sync.set({ symbols: activeSymbols });
      startPolling();
    }
  });
});

function startPolling() {
  if (pollTimer) {
    clearInterval(pollTimer);
  }
  pollQuotes();
  pollTimer = setInterval(pollQuotes, 1500);
}

async function broadcastQuote(quote) {
  const message = {
    type: "QUANT_METRICS_UPDATE",
    payload: quote,
  };

  for (const port of bridgePorts) {
    try {
      port.postMessage(message);
    } catch (_error) {
      bridgePorts.delete(port);
    }
  }

  const tabs = await chrome.tabs.query({ url: CONTENT_TAB_URLS });
  await Promise.all(
    tabs.map(async (tab) => {
      if (!tab.id) {
        return;
      }
      try {
        await chrome.tabs.sendMessage(tab.id, message);
      } catch (_error) {
        // Tab has no content script yet.
      }
    }),
  );
}

async function pollQuotes() {
  if (activeSymbols.length === 0) {
    return;
  }

  try {
    const query = encodeURIComponent(activeSymbols.join(","));
    const response = await fetch(`${apiBase}/api/v1/quotes?symbols=${query}`);
    if (!response.ok) {
      return;
    }
    const quotes = await response.json();
    for (const quote of quotes) {
      await broadcastQuote(quote);
    }
  } catch (_error) {
    // Gateway offline — content script stays on last known values.
  }
}

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message.type === "GET_CONFIG") {
    sendResponse({ apiBase, symbols: activeSymbols });
    return true;
  }
  return false;
});
