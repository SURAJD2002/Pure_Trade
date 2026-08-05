<!-- PART: 02 -->

# Section 1 — Founder Vision

## 1.1 Why Pure Trade exists

Indian equity markets produce an enormous stream of information every session: trades, quotes, option chains, filings, news, macro prints, broker research, and social commentary. Professional investors and serious retail analysts do not lack *data*. They lack a coherent **intelligence layer** that:

1. Stores market facts in systems designed for volume and query speed.  
2. Keeps symbol and portfolio *truth* in a relational ledger.  
3. Lets humans ask research questions in natural language.  
4. Forces answers to be grounded in tools and evidence, not vibes.  
5. Surfaces key metrics where the user already works (browser, desktop dashboard, later mobile).

Pure Trade exists to build that intelligence layer — a **Financial Intelligence Operating System (FIOS)** for NSE/BSE.

## 1.2 The problem

### Fragmentation

A typical research day for an Indian market participant looks like this:

| Activity | Common tool |
|----------|-------------|
| Charts | TradingView or broker terminal |
| Quotes / depth | Broker app or exchange site |
| Filings | Exchange / MCA portals |
| News | Multiple apps |
| Spreadsheet models | Excel / Google Sheets |
| Notes | Notion / local files |
| “Ask a question” | ChatGPT with pasted screenshots |

Nothing owns the **closed loop** from market fact → analytical feature → research answer → portfolio context → persistent evidence.

### Trust failure of generic AI

Generic chat models can discuss stocks, but they:

- Invent prices when disconnected from live tools.  
- Mix US and Indian tickers.  
- Cannot prove which tick or filing they used.  
- Are not wired to the user’s portfolio ledger.

For financial work, an answer without **traceable market evidence** is a liability.

### Wrong product category

Many “AI trading” products optimize for:

- Auto order placement  
- Buy/sell signals  
- Price prediction scorecards  

Those products compete on execution and tips. Pure Trade competes on **understanding** — market structure, relative value, risk, and company context — so humans make better decisions *with their own broker*.

## 1.3 Why existing platforms are insufficient

| Platform type | What it does well | Why it is not enough |
|---------------|-------------------|----------------------|
| Broker apps | Orders, holdings, basic charts | Research is shallow; AI (if any) is marketing; no institutional data plane |
| Charting platforms | Technical visualization | Weak portfolio/risk OS; limited grounded research agent |
| Data terminals (Bloomberg-class) | Depth of data | Cost and complexity; not AI-native; not built for Indian indie teams first |
| Generic LLM chat | Language | No market database, no evidence contract, no portfolio truth |
| Signal Telegram channels | Speed of tips | No audit trail; conflicts with FIOS mission |

Pure Trade’s thesis: **own the intelligence plane**, integrate with where users already look at markets, and keep execution out of scope.

## 1.4 Mission

Build an institutional-grade **Financial Intelligence Operating System** for NSE/BSE that turns market data, portfolio state, and research artifacts into **explainable, tool-backed intelligence**.

## 1.5 Vision

Every serious Indian market participant — desk analyst, prop researcher, advanced retail — should be able to open Pure Trade and:

- See trustworthy quotes and derived analytics (VWAP, OHLCV, later OI/Greeks).  
- Ask research questions that call real market tools.  
- Keep sessions and evidence.  
- Overlay intelligence on TradingView / exchange pages.  
- Later: manage portfolio intelligence, risk, company filings RAG, and macro context — on web and mobile.

## 1.6 Long-term goal

Become the default **intelligence OS** sitting above brokers and charting tools for Indian markets — comparable in seriousness to a terminal workflow, but AI-native, evidence-first, and accessible to modern product teams.

Success is **not** measured by trade PnL of the platform. Success is measured by:

- Correctness and freshness of market intelligence  
- Citation quality of research answers  
- Time saved in research workflows  
- Depth of portfolio and risk understanding  
- Trust of professional users

---

# Section 2 — Product Definition

## 2.1 Exact definition

**Pure Trade** is an AI-powered **Financial Intelligence Platform** for Indian cash equities (NSE/BSE first). It combines:

1. A **market data analytics plane** (ticks → OHLCV → VWAP and later derivatives analytics).  
2. A **metadata & ledger plane** (symbols, users, portfolios, research history).  
3. An **AI research agent** that must call platform tools for facts.  
4. A **React dashboard** for watchlist + research.  
5. A **Chrome MV3 HUD** for in-page metrics on TradingView / NSE / BSE.  
6. (**Roadmap**) Flutter mobile, MCP tool servers, RAG knowledge layer, risk/company/macro modules.

Gateway version at documentation time: **0.1.0**.

## 2.2 What Pure Trade is NOT

| Not this | Why excluded |
|----------|--------------|
| **Trading bot** | No automated order placement; no strategy runner that shoots orders |
| **Broker** | No custody, KYC brokerage, or exchange membership product |
| **Signal provider** | No “BUY RELIANCE at 10:15” product surface as the core value |
| **Prediction app** | No “price will be X tomorrow” as a primary feature |

If a feature proposal requires Pure Trade to become the execution venue or tip sheet, it fails the product identity test.

## 2.3 What Pure Trade IS

| Category | Meaning today / soon |
|----------|----------------------|
| **Financial Intelligence Platform** | Structured market facts + derived analytics + human UI |
| **AI Research Platform** | Natural-language research with tool use and session memory |
| **Market Intelligence System** | Quotes, OHLCV, VWAP (options/OI/Greeks on roadmap) |
| **Portfolio Intelligence** | Schema ready; APIs/UI in Phase 3 roadmap |
| **Risk Intelligence** | Phase 5 roadmap |
| **Company / Macro Intelligence** | Phase 5–6 roadmap |

## 2.4 Primary user outcomes

1. “What is trading *now*, with session VWAP context?”  
2. “Compare these names on session VWAP / recent bars.”  
3. “Keep a research thread with sources.”  
4. “See LTP/VWAP while I am on TradingView.”  
5. Later: “Explain my portfolio risk and company filings with citations.”

## 2.5 Product surfaces

| Surface | Status | Role |
|---------|--------|------|
| React dashboard (`dashboard/`) | **Implemented** | Watchlist, live stream pill, research panel |
| FastAPI gateway (`services/gateway/`) | **Implemented** | REST, WebSocket, research |
| Chrome HUD (`extension/chrome-hud/`) | **Implemented** | Overlay metrics on allowed sites |
| Flutter app | **Roadmap** | Mobile intelligence client |
| Public developer API (paid) | **Roadmap** | Monetized market/research API |

## 2.6 Non-goals (current phases)

- Order routing / OMS  
- Copy trading  
- Social feed of tips  
- Guaranteeing investment returns  
- Replacing a full Bloomberg terminal on day one  

## 2.7 Example: correct vs incorrect feature framing

| Proposal | Verdict | Rewrite |
|----------|---------|---------|
| “Auto-buy when VWAP crosses LTP” | Reject (trading bot) | “Alert when LTP crosses session VWAP; user decides” (**Roadmap** alerts) |
| “Daily 5 stock tips from AI” | Reject (signal product) | “Daily research brief with tool-cited facts” |
| “Predict next day’s close” | Reject (prediction app) | “Scenario analysis using historical OHLCV distributions” (**Roadmap**) |
| “Connect Zerodha to place orders” | Reject as core | Optional *read-only* holdings import later for portfolio intel (**Roadmap**) |
