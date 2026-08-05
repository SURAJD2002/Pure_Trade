<!-- PURE TRADE MASTER BOOK v1.0 — assembled by scripts/build_master_book.py -->

<!-- PART: 00 -->

# Pure Trade — Master Project Book

| Field | Value |
|-------|-------|
| Document title | Pure Trade Master Project Book |
| Version | **1.0** |
| Status | Official internal handbook |
| Date | 2026-08-05 |
| Product | Pure Trade — AI-Powered Financial Intelligence Platform |
| Repository | `https://github.com/SURAJD2002/Pure_Trade` |
| Gateway version | `0.1.0` |
| Audience | Engineers, product managers, designers, investors, future team members |
| Classification | Internal — engineering & product source of truth |

## Document control

This book is the **single source of truth** for Pure Trade. It explains what the product is, how the system works, what is implemented today, and what is planned.

If this book and the source code disagree about *current* behavior, treat **running code + verification reports** as runtime truth, then update this book. If they disagree about *intent*, treat this book as product intent and open a design discussion.

| Artifact | Role |
|----------|------|
| This Master Book | Product + engineering handbook |
| `PROJECT_AUDIT.md` | Phase-0 audit snapshot (may be partially stale) |
| `FULL_STACK_VERIFICATION.md` | Latest full-stack GREEN verification |
| `docs/architecture.md` | Concise architecture summary |
| `docs/api/README.md` | API quick reference |
| `docs/schema/README.md` | Schema quick reference |
| `docs/phases/*` | Phase exit packages |

## How to read this book

| Reader | Start here | Then read |
|--------|------------|-----------|
| New engineer | §2 Product Definition, §5 Architecture, §6 Database, §7 API, §15 Engineering Rules | §14 Status |
| Product manager | §1 Vision, §2 Definition, §3 Business Logic, §11 Business Model, §13 Roadmap | §14 Status |
| Designer | §2 Definition, §3 Workflows, §10 Extension, dashboard screenshots in §17 | §9 Intelligence Engine |
| Investor / partner | §1 Vision, §2 Definition, §11 Business Model, §13–16 Roadmap & Future | §14 Status (honest limitations) |
| Future AI/infra engineer | §5 Architecture, §8 AI, §9 Intelligence Engine, §12 Stack | §13 Roadmap |

## Status legend used throughout

| Label | Meaning |
|-------|---------|
| **Implemented** | Present in code and verified (or unit-tested offline) |
| **Schema-only** | Database tables exist; product APIs/UI not built |
| **Roadmap** | Designed intent; not implemented |
| **Blocked / limitation** | Known constraint on the current host or product |

## Product identity (one sentence)

Pure Trade is an **AI-powered Financial Intelligence Operating System** for Indian markets (NSE/BSE). It is **not** a trading bot, broker, signal service, or price-prediction app.

## Companion screenshots

![Pure Trade dashboard — GREEN verification](../live/green-dashboard.png)

![Pure Trade Gateway Swagger — GREEN verification](../live/green-docs.png)

---

<!-- PART: 01 -->

# Table of Contents

1. [Founder Vision](#section-1--founder-vision)
2. [Product Definition](#section-2--product-definition)
3. [Business Logic](#section-3--business-logic)
4. [How the System Works](#section-4--how-the-system-works)
5. [System Architecture](#section-5--system-architecture)
6. [Database Design](#section-6--database-design)
7. [API Architecture](#section-7--api-architecture)
8. [AI Architecture](#section-8--ai-architecture)
9. [Financial Intelligence Engine](#section-9--financial-intelligence-engine)
10. [Chrome Extension](#section-10--chrome-extension)
11. [Business Model](#section-11--business-model)
12. [Technology Stack](#section-12--technology-stack)
13. [Development Roadmap](#section-13--development-roadmap)
14. [Current Project Status](#section-14--current-project-status)
15. [Engineering Rules](#section-15--engineering-rules)
16. [Future Vision](#section-16--future-vision)
17. [Appendix](#section-17--appendix)

### Appendix contents

- A. Repository & folder structure  
- B. Glossary  
- C. Architecture decision records (ADRs)  
- D. Screenshots & verification evidence  
- E. Environment & ports  
- F. Seeded universe  
- G. References  

---

# Section map (quick orientation)

| Section | Question it answers |
|---------|---------------------|
| 1 | Why does Pure Trade exist? |
| 2 | What is it — and what is it not? |
| 3 | How do users get value day to day? |
| 4 | What is the end-to-end data path? |
| 5 | How are components wired? |
| 6 | Where does data live? |
| 7 | How do clients talk to the platform? |
| 8 | How does AI research work? |
| 9 | What market intelligence capabilities exist / are planned? |
| 10 | How does the browser HUD work? |
| 11 | Who pays, and how might revenue work? |
| 12 | Why these technologies? |
| 13 | What is the phase plan? |
| 14 | What is true *today*? |
| 15 | How must the team build? |
| 16 | Where could this go in 3–5 years? |
| 17 | Reference material |

---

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

---

<!-- PART: 03 -->

# Section 3 — Business Logic

## 3.1 First principles

Pure Trade’s business logic follows five principles:

1. **Facts before language.** Market numbers come from databases/tools, not from model memory.  
2. **Separation of planes.** Metadata (Postgres) ≠ high-volume ticks (ClickHouse) ≠ cache (Redis).  
3. **Human remains the decision-maker.** The product informs; it does not execute.  
4. **Evidence is a first-class object.** Research answers should list tools/sources used.  
5. **Ship intelligence modules behind phase gates.** Finish one phase (code + tests + docs + approval) before the next.

## 3.2 Customer journey (current MVP → near-term)

```
Discover Pure Trade
        │
        ▼
Local / team deploy (Compose or native Homebrew stack)
        │
        ▼
Open Dashboard (http://127.0.0.1:5173)
        │
        ├─► See NSE watchlist quotes + VWAP
        ├─► Watch WebSocket stream status
        └─► Ask research question → get tool-backed answer
        │
        ▼
(Optional) Load Chrome HUD unpacked
        │
        ▼
Browse TradingView / NSE / BSE with LTP/VWAP overlay
        │
        ▼
(Roadmap) Sign in → portfolios → risk → filings RAG → mobile
```

Today there is **no public signup funnel**. The journey is a **developer / early team** journey with a working intelligence loop.

## 3.3 User personas

| Persona | Goal | Primary surfaces | Status of support |
|---------|------|------------------|-------------------|
| **P1 Desk analyst** | Fast quote/VWAP context + research notes | Dashboard, research API | Partial — market + research |
| **P2 Chart-first trader (self-directed)** | Metrics without leaving TradingView | Chrome HUD | Implemented overlay |
| **P3 Portfolio manager** | Holdings, PnL, risk | Portfolio APIs/UI | **Schema-only** |
| **P4 Quant / engineer** | APIs, WebSocket, reproducible seed | Gateway, schemas, seed script | Implemented |
| **P5 Compliance-minded lead** | Auditability of AI answers | Research sessions/messages | Session persistence implemented; full audit UI roadmap |

## 3.4 Use cases (with reality tags)

| ID | Use case | Status |
|----|----------|--------|
| UC-01 | List active NSE symbols | **Implemented** |
| UC-02 | Fetch latest quote + session VWAP | **Implemented** |
| UC-03 | Fetch multi-symbol quotes | **Implemented** |
| UC-04 | Fetch 1-minute OHLCV bars | **Implemented** (API; no chart UI yet) |
| UC-05 | Stream quote updates to dashboard | **Implemented** (1s poll WS) |
| UC-06 | Ask NL research question (local tools) | **Implemented** |
| UC-07 | Ask NL research with Claude tool loop | **Implemented** if `ANTHROPIC_API_KEY` set |
| UC-08 | Persist research thread | **Implemented** |
| UC-09 | HUD overlay on TradingView | **Implemented** (manual load) |
| UC-10 | Live exchange ingest | **Not implemented** — synthetic seed only |
| UC-11 | Portfolio CRUD / PnL | **Schema-only** / Phase 3 |
| UC-12 | Option chain / OI / Greeks | **Roadmap** |
| UC-13 | Alerts | **Roadmap** |
| UC-14 | Filings RAG | **Roadmap** Phase 4 |

## 3.5 Daily workflow (analyst — target experience)

**Morning (pre-open / early session)**

1. Open Pure Trade dashboard.  
2. Confirm `/health/ready` dependencies are up (ops) or stream pill shows Live.  
3. Scan watchlist LTP vs VWAP for focus names.  
4. Ask research: “Compare session VWAP for RELIANCE, TCS, INFY.”  
5. Open TradingView with HUD for the name under study.

**During session**

1. Keep WS stream connected for quote refresh.  
2. Use research agent for ad-hoc comparisons.  
3. (**Roadmap**) Alert when LTP crosses VWAP or volume spike.  

**End of day**

1. Pull OHLCV via API for notebook/model.  
2. Review research session history in Postgres (**API list UI roadmap**).  
3. (**Roadmap**) Mark portfolio notes / risk flags.

### Concrete example (works today with seed data)

1. `GET /api/v1/quotes?symbols=RELIANCE,TCS,INFY` → LTP + VWAP.  
2. Dashboard cards show the same.  
3. `POST /api/v1/research/query` with body  
   `{"query":"Compare session VWAP for RELIANCE and TCS"}`  
   → local or Claude mode answer with `sources` listing tools.  
4. Chrome HUD on a TradingView RELIANCE chart shows LTP/VWAP/bid/ask.

## 3.6 Research workflow

```
User question
    │
    ▼
POST /api/v1/research/query
    │
    ├─ ensure research_sessions row
    │
    ├─ if ANTHROPIC_API_KEY set
    │     └─ Claude tool-use loop (max 6 rounds)
    │           tools: get_symbol_info | get_latest_quote |
    │                  get_ohlcv_bars | compare_session_vwap
    │
    └─ else local-deterministic mode
          extract tickers ∩ Postgres symbols
          if query has vwap/compare → compare_session_vwap
          else → get_latest_quote + get_symbol_info
    │
    ▼
Persist user + assistant messages (+ metadata.sources)
    │
    ▼
Return { session_id, answer, sources, model, mode }
```

**Example request**

```json
{
  "query": "What is the session VWAP for RELIANCE and how does it compare to TCS?",
  "session_id": null
}
```

**Example response shape**

```json
{
  "session_id": "uuid",
  "answer": "…tool-backed narrative…",
  "sources": [
    {"tool": "compare_session_vwap", "symbol": "RELIANCE"},
    {"tool": "compare_session_vwap", "symbol": "TCS"}
  ],
  "model": "local-deterministic",
  "mode": "local"
}
```

## 3.7 Portfolio workflow

**Status:** Schema exists (`users`, `portfolios`, `positions`). **No REST APIs or UI yet** (Phase 3).

### Target workflow (Roadmap)

1. Authenticate user.  
2. Create portfolio `Core Equity INR`.  
3. Add position: `RELIANCE`, qty `10`, avg_cost `2400`.  
4. System joins positions → symbols → latest quotes (ClickHouse) → market value & unrealized PnL.  
5. Research agent gains portfolio tools: `get_portfolio_snapshot`, `explain_concentration`.  
6. Dashboard portfolio page shows weights, contributors to risk (**Phase 5** for risk).

### Example ledger rows (illustrative)

| portfolio | symbol | qty | avg_cost |
|-----------|--------|-----|----------|
| Core Equity | RELIANCE | 10 | 2400.00 |
| Core Equity | TCS | 5 | 3900.00 |

## 3.8 Option chain workflow

**Status:** **Roadmap** — not in schemas or APIs today.

### Target workflow

1. Ingest option chain snapshots (strike, expiry, OI, IV, greeks).  
2. Store in analytics DB (likely ClickHouse time series).  
3. API: `GET /api/v1/options/{symbol}/chain?expiry=…`  
4. UI: chain table + OI change.  
5. Research tools: `get_option_chain`, `explain_oi_shift`.  
6. Risk: scenario shock on greeks for portfolio options (**later**).

Pure Trade will treat options as **intelligence about positioning and risk**, not as a tips engine for “buy this CE”.

## 3.9 Company analysis workflow

**Status:** **Roadmap** (Phase 5) + RAG (Phase 4).

### Target workflow

1. User asks: “What changed in RELIANCE’s last earnings commentary?”  
2. RAG retrieves filing chunks with citations.  
3. Agent combines filings + latest quote/VWAP tools.  
4. Answer returns evidence list: filing ID, page/chunk, market stats used.  
5. Company page shows fundamentals snapshot + research history.

## 3.10 Alert workflow

**Status:** **Roadmap**.

### Target workflow

1. User creates rule: `LTP crosses above session VWAP` for `INFY`.  
2. Stream/worker evaluates rules on quote updates.  
3. Delivery: in-app, webhook, later push (Flutter).  
4. Alert payload always includes the **triggering fact snapshot** (price, VWAP, timestamp).

Alerts are informational. They must not place orders.

## 3.11 Chrome Extension workflow

**Status:** **Implemented** (manual Chrome load unpacked).

```
Popup: set apiBase + symbols → chrome.storage.sync
        │
        ▼
Background service worker
  poll GET {apiBase}/api/v1/quotes?symbols=… every 1.5s
        │
        ▼
Broadcast QUANT_METRICS_UPDATE
  ├─ port UI_CONTEXT_BRIDGE → content scripts
  └─ chrome.tabs.sendMessage → matching tabs
        │
        ▼
Content script
  detect symbol from page title/URL/body
  render overlay: LTP, VWAP, bid, ask
  optional SET_SYMBOLS back to background
```

**Example:** User opens TradingView chart for TCS → HUD shows Pure Trade LTP/VWAP from gateway, not from TradingView’s internal feed.

## 3.12 AI workflow (product view)

| Mode | When | Behavior |
|------|------|----------|
| `local` | No Anthropic key | Deterministic tool selection via heuristics |
| `anthropic` | Key configured | Claude tool-use loop with same tools |

System prompt contract (implemented intent): act as factual NSE/BSE analyst; cite prices/VWAP; admit missing data.

**Future agents (Roadmap):** Market Agent, Company Agent, Portfolio Agent, Risk Agent — see §8.

## 3.13 Module catalog with examples

| Module | Example user intent | Today |
|--------|---------------------|-------|
| Symbols | “List NSE names” | API + seed |
| Quotes | “RELIANCE LTP?” | API + WS + UI |
| VWAP | “Session VWAP vs LTP” | API + research tool |
| OHLCV | “Last 100 one-minute bars” | API only |
| Research | “Compare VWAP RELIANCE vs TCS” | API + UI |
| HUD | “Show VWAP on TradingView” | Extension |
| Portfolio | “My weight in banks” | Schema-only |
| Risk | “What if NIFTY −2%?” | Roadmap |
| Options | “Where did OI build?” | Roadmap |
| Macro | “How did CPI print affect…” | Roadmap |

## 3.14 Business logic invariants (must never break)

1. Research answers that state a price must have called a market tool (or clearly say data missing).  
2. Synthetic seed data must never be labeled as live exchange data in UI copy.  
3. Extension may only talk to configured API base and allowed hosts.  
4. No feature ships without tests + docs for that feature’s surface (§15).  
5. Phase 2+ does not start without explicit founder approval.

---

<!-- PART: 04 -->

# Section 4 — How the System Works

## 4.1 End-to-end pipeline (target vs today)

```
NSE / BSE / Broker feeds          ←── Roadmap (live ingest)
        │
        ▼
 Market Data Ingest Service       ←── Not built (seed_dev_data.py today)
        │
        ▼
 ClickHouse ticks                 ←── Implemented (seeded)
        │
        ├─► Materialized view → ohlcv_1m_bars (+ VWAP fields)
        │
        ▼
 Analytics features (VWAP, …)     ←── Partial (session VWAP, OHLCV)
        │
        ▼
 FastAPI Gateway                  ←── Implemented
        │
        ├─► AI Research Agent     ←── Implemented (local / Claude)
        ├─► Redis                 ←── Health foundation (cache Roadmap)
        └─► PostgreSQL metadata   ←── Implemented
        │
        ├─► React Web Dashboard   ←── Implemented
        ├─► Chrome Extension      ←── Implemented
        └─► Flutter Mobile        ←── Roadmap
```

## 4.2 Step-by-step: from tick to screen

### Step A — Market facts enter the system

**Today:** `scripts/seed_dev_data.py` writes:

- Symbol master rows into Postgres (`exchanges`, `symbols`).  
- Synthetic ticks into ClickHouse `platform_data.nse_bse_ticks`.  
- Materialized view / aggregates produce `ohlcv_1m_bars`.

**GREEN verification sample:** 10 NSE symbols, 1200 ticks, on the order of ~62 OHLCV bars (run-dependent).

**Future:** Licensed/delayed official or broker market data adapters behind a stable ingest interface (Phase 2). The rest of the stack should not care which adapter wrote the tick.

### Step B — Analytical storage

ClickHouse stores high-cardinality, append-heavy tick data partitioned by month, ordered by `(exchange, symbol, timestamp)`.

Derived 1-minute bars include open/high/low/close/volume/vwap.

### Step C — Metadata & research ledger

Postgres stores:

- What a symbol *is* (name, sector, ISIN, exchange).  
- Who the user is / portfolios (**schema-only** for auth & portfolio APIs).  
- Research sessions and messages.

### Step D — Gateway orchestration

FastAPI process opens pools/clients on lifespan:

- Postgres pool  
- ClickHouse client  
- Redis client  

Routers expose health, symbols, market, research, WebSocket.

### Step E — AI layer

Research endpoint invokes the agent service. The agent **must** use tools that hit Postgres/ClickHouse rather than inventing quotes.

### Step F — Web client

Dashboard:

1. Loads symbols.  
2. Loads initial quotes.  
3. Opens `WS /ws/stream`.  
4. Posts research queries.

Vite proxies `/api`, `/health`, `/ws` to `localhost:8000` in local dev.

### Step G — Extension client

Background worker polls REST quotes and pushes metrics into page overlays.

### Step H — Mobile (**Roadmap**)

Flutter app will consume the same REST/WS contracts; no separate business logic fork.

## 4.3 Sequence: dashboard quote card update

```
Browser                  Vite                      Gateway                 ClickHouse
  │                        │                          │                        │
  │  GET /api/v1/symbols   │                          │                        │
  │───────────────────────►│ proxy ──────────────────►│── SQL ────────────────►│ Postgres actually
  │                        │                          │                        │
  │  GET /api/v1/quotes    │                          │                        │
  │───────────────────────►│─────────────────────────►│── latest ticks ───────►│
  │◄───────────────────────│◄─────────────────────────│◄───────────────────────│
  │                        │                          │                        │
  │  WS /ws/stream         │                          │                        │
  │═══════════════════════►│═════════════════════════►│  poll every ~1s        │
  │  QUOTE_UPDATE           │◄─────────────────────────│◄───────────────────────│
```

Note: WebSocket is **poll-of-latest**, not an exchange push multicast. Good enough for MVP; not institutional bus-grade streaming (TD-05).

## 4.4 Sequence: research query

```
User → Dashboard → POST /api/v1/research/query
                      → ResearchAgent
                           → tool get_latest_quote → ClickHouse
                           → tool get_symbol_info → Postgres
                      → persist messages → Postgres
                      → JSON answer + sources → UI
```

## 4.5 Failure modes (operational)

| Failure | User-visible effect | Mitigation |
|---------|---------------------|------------|
| ClickHouse down | Quotes/research fail; ready degraded | `/health/ready`; restart CH |
| Postgres down | Symbols/research sessions fail | ready degraded |
| Redis down | ready degraded (Phase 1 treats Redis as required for ready) | restart Redis |
| No Anthropic key | Research still works in local mode | expected |
| Seed not run | Empty watchlist / empty quotes | run `seed_dev_data.py` |
| Extension wrong apiBase | HUD empty | fix popup config |

---

# Section 5 — System Architecture

## 5.1 Logical architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        CLIENT PLANE                              │
│  ┌─────────────┐   ┌──────────────┐   ┌────────────────────┐   │
│  │ React Web   │   │ Chrome HUD   │   │ Flutter (Roadmap)  │   │
│  │ Vite + TS   │   │ MV3          │   │                    │   │
│  └──────┬──────┘   └──────┬───────┘   └─────────┬──────────┘   │
└─────────┼─────────────────┼─────────────────────┼──────────────┘
          │ REST/WS         │ REST                │ REST/WS
┌─────────▼─────────────────▼─────────────────────▼──────────────┐
│                     FastAPI GATEWAY                              │
│  health │ symbols │ market │ analytics │ research │ websocket    │
│  ┌──────────────── research_agent (tools) ─────────────────┐   │
└──┼───────────────┬──────────────────┬───────────────────────┼───┘
   │               │                  │                       │
   ▼               ▼                  ▼                       ▼
Postgres        ClickHouse          Redis              Anthropic API
metadata        ticks+OHLCV         cache foundation   (optional)
+ research      analytics           (health today)
ledger
```

## 5.2 Backend architecture

**Package:** `services/gateway` (`pure-trade-gateway`)

| Path | Responsibility |
|------|----------------|
| `app/main.py` | FastAPI app, CORS, lifespan |
| `app/config.py` | Pydantic settings from `.env` |
| `app/routers/*` | HTTP/WS endpoints |
| `app/db/postgres.py` | Pool + health |
| `app/db/clickhouse.py` | Client + market queries |
| `app/db/redis.py` | Thin Redis wrapper |
| `app/services/research_agent.py` | AI + local tools |
| `app/models/schemas.py` | Pydantic response models |
| `tests/*` | Unit + integration |

Design rule: **routers stay thin**; DB access and agent logic live in db/services modules.

## 5.3 Frontend architecture

**Package:** `dashboard/`

| File | Role |
|------|------|
| `src/App.tsx` | Single-page UI composition |
| `src/api.ts` | REST + WS client helpers |
| `src/styles.css` | Styling |
| `vite.config.ts` | Dev server :5173 + proxies |

No client-side router yet. No auth UI. No OHLCV charts yet (API exists).

## 5.4 AI architecture (current)

Single **Research Agent** with four tools (see §8). Optional Anthropic Claude model default: `claude-sonnet-4-20250514`.

## 5.5 Data stores

| Store | Role | Durability |
|-------|------|------------|
| PostgreSQL 16 | Symbols, users/portfolios schema, research | Durable relational |
| ClickHouse | Ticks, OHLCV | Durable columnar analytics |
| Redis | Cache/coordination foundation | Ephemeral / AOF in Compose |

TimescaleDB: declared in Compose/migrations; **unused** (no hypertables). Homebrew Postgres verification ran without Timescale.

## 5.6 WebSocket architecture

- Endpoint: `WS /ws/stream?symbols=RELIANCE,TCS`  
- Server loop sleeps `ws_poll_interval_seconds` (default `1.0`).  
- Emits `QUOTE_UPDATE` only when payload changes.  
- Clients: dashboard (primary). Extension currently uses REST poll, not WS.

## 5.7 Chrome Extension architecture

MV3 service worker + content script + popup. See §10 for messaging and security.

## 5.8 Flutter architecture (**Roadmap**)

Planned as a thin client:

- Auth against future identity APIs  
- Watchlist + research screens  
- Push notifications for alerts  

Same gateway contracts; no duplicate business rules in Dart beyond presentation.

## 5.9 Infrastructure topology

### Path A — Docker Compose (`infra/docker-compose.yml`)

Services: Postgres (Timescale image), ClickHouse, Redis, gateway.

**Current host note:** Docker Desktop was **not installed** during GREEN verification.

### Path B — Native Homebrew (verified GREEN)

| Service | How | Ports |
|---------|-----|-------|
| Postgres@16 | Homebrew | 5432 |
| Redis | Homebrew | 6379 |
| ClickHouse | Homebrew cask binary + `Pure_Trade/.local/clickhouse/config.xml` | 8123, 9000 |
| Gateway | uvicorn in `.venv` | 8000 |
| Dashboard | `npm run dev` | 5173 |

## 5.10 Security architecture (current)

| Control | Status |
|---------|--------|
| Secrets in env | Implemented |
| CORS allowlist | Implemented (`CORS_ORIGINS`) |
| Parameterized SQL | Implemented |
| AuthN/AuthZ | **Not implemented** (schema has `api_key_hash`) |
| TLS termination | Local HTTP only today |
| Extension host permissions | Restricted to localhost API + TV/NSE/BSE |

## 5.11 Observability (**missing**)

No metrics, tracing, or standardized structured logging pipeline yet (audit gap). Health endpoints are the primary runtime signal.

---

<!-- PART: 05 -->

# Section 6 — Database Design

## 6.1 Design principles

1. **Postgres** holds slowly changing metadata, identity, portfolios, and research transcripts.  
2. **ClickHouse** holds high-volume market ticks and rollups.  
3. **Redis** is not a system of record; reserved for cache/pub-sub.  
4. Migrations live in git under `schemas/` and must ship with features that need them.  
5. Prefer explicit status labels when schema leads APIs (portfolios today).

## 6.2 PostgreSQL migrations

| File | Purpose |
|------|---------|
| `schemas/postgres/migrations/001_extensions.sql` | `timescaledb`, `uuid-ossp` |
| `002_exchanges_and_symbols.sql` | Exchange + symbol master |
| `003_users_portfolios.sql` | Users, portfolios, positions |
| `004_research_sessions.sql` | Research sessions + messages |

### Note on TimescaleDB

Migration enables `timescaledb`, but **no hypertables** are defined. On Homebrew Postgres used for GREEN verification, Timescale may be absent; platform still functions because nothing depends on Timescale features yet.

## 6.3 Table: `exchanges`

| Column | Type | Notes |
|--------|------|-------|
| `code` | `VARCHAR(8)` | **PK** — e.g. `NSE`, `BSE` |
| `name` | `TEXT` | Not null |
| `country` | `VARCHAR(2)` | Default `IN` |
| `timezone` | `TEXT` | Default `Asia/Kolkata` |
| `created_at` | `TIMESTAMPTZ` | Default `NOW()` |

Seeded codes: **NSE**, **BSE**.

## 6.4 Table: `symbols`

| Column | Type | Notes |
|--------|------|-------|
| `id` | `UUID` | PK, `uuid_generate_v4()` |
| `symbol` | `VARCHAR(32)` | Not null |
| `exchange_code` | `VARCHAR(8)` | FK → `exchanges(code)` |
| `company_name` | `TEXT` | Not null |
| `sector` | `TEXT` | Nullable |
| `isin` | `VARCHAR(12)` | Nullable |
| `is_active` | `BOOLEAN` | Default true |
| `listed_at` | `DATE` | Nullable |
| `created_at` | `TIMESTAMPTZ` | |
| `updated_at` | `TIMESTAMPTZ` | |

Constraints/indexes:

- `UNIQUE (symbol, exchange_code)`  
- `idx_symbols_exchange`  
- Partial index `idx_symbols_active` for active rows  

**API status:** Read APIs implemented.

## 6.5 Table: `users` (**Schema-only** for product auth)

| Column | Type | Notes |
|--------|------|-------|
| `id` | `UUID` | PK |
| `email` | | UNIQUE |
| `display_name` | | |
| `api_key_hash` | | Unused by gateway today |
| `created_at` | `TIMESTAMPTZ` | |

## 6.6 Table: `portfolios` (**Schema-only**)

| Column | Type | Notes |
|--------|------|-------|
| `id` | `UUID` | PK |
| `user_id` | `UUID` | FK → users CASCADE |
| `name` | | |
| `base_currency` | | Default `INR` |
| `created_at` | `TIMESTAMPTZ` | |
| UNIQUE | `(user_id, name)` | |

## 6.7 Table: `positions` (**Schema-only**)

| Column | Type | Notes |
|--------|------|-------|
| `id` | `UUID` | PK |
| `portfolio_id` | `UUID` | FK → portfolios CASCADE |
| `symbol_id` | `UUID` | FK → symbols |
| `quantity` | `NUMERIC(18,4)` | |
| `avg_cost` | `NUMERIC(18,4)` | |
| `updated_at` | `TIMESTAMPTZ` | |
| UNIQUE | `(portfolio_id, symbol_id)` | |

## 6.8 Table: `research_sessions`

| Column | Type | Notes |
|--------|------|-------|
| `id` | `UUID` | PK |
| `user_id` | `UUID` | FK SET NULL, nullable |
| `title` | | |
| `created_at` / `updated_at` | `TIMESTAMPTZ` | |

**API status:** Created implicitly by research query; no list/detail REST UI yet.

## 6.9 Table: `research_messages`

| Column | Type | Notes |
|--------|------|-------|
| `id` | `UUID` | PK |
| `session_id` | `UUID` | FK CASCADE |
| `role` | | CHECK `user` \| `assistant` \| `system` |
| `content` | | |
| `metadata` | `JSONB` | Default `{}` — stores mode/sources |
| `created_at` | `TIMESTAMPTZ` | |

Index: `idx_research_messages_session (session_id, created_at)`.

## 6.10 ER diagram (Postgres)

```
                    ┌────────────┐
                    │ exchanges  │
                    └─────┬──────┘
                          │ 1
                          │
                          │ *
                    ┌─────▼──────┐
          ┌────────►│  symbols   │◄────────┐
          │         └────────────┘         │
          │                                │
          │ *                              │ 1
   ┌──────┴───────┐                 ┌──────┴──────┐
   │  positions   │                 │  (quotes in │
   └──────┬───────┘                 │  ClickHouse)│
          │ *                       └─────────────┘
          │
          │ 1
   ┌──────▼───────┐       ┌────────────┐
   │  portfolios  │ *────1│   users    │
   └──────────────┘       └─────┬──────┘
                                │ 1
                                │
                                │ *
                      ┌─────────▼──────────┐
                      │ research_sessions  │
                      └─────────┬──────────┘
                                │ 1
                                │ *
                      ┌─────────▼──────────┐
                      │ research_messages  │
                      └────────────────────┘
```

## 6.11 ClickHouse database `platform_data`

### Table `nse_bse_ticks`

| Column | Type | Notes |
|--------|------|-------|
| `symbol` | `LowCardinality(String)` | |
| `exchange` | `LowCardinality(String)` | |
| `timestamp` | `DateTime64(9, 'Asia/Kolkata')` | DoubleDelta + LZ4 |
| `bid_price` | `Decimal(18,4)` | T64 + ZSTD |
| `ask_price` | `Decimal(18,4)` | |
| `last_trade_price` | `Decimal(18,4)` | |
| `last_trade_volume` | `UInt32` | |
| `sequence_number` | `UInt64` | |

Engine: `MergeTree`  
Partition: `toYYYYMM(timestamp)`  
Order: `(exchange, symbol, timestamp)`

### Table `ohlcv_1m_bars`

| Column | Type |
|--------|------|
| `symbol`, `exchange` | LowCardinality(String) |
| `timestamp` | `DateTime('Asia/Kolkata')` |
| `open`, `high`, `low`, `close` | Decimal(18,4) |
| `volume` | UInt64 |
| `vwap` | Decimal(18,4) |

### Materialized view `mv_ohlcv_1m`

- Source: `nse_bse_ticks`  
- Target: `ohlcv_1m_bars`  
- Aggregates per minute: open/close via argMin/argMax, high/low, sum volume, volume-weighted VWAP  
- Filter: `last_trade_price > 0 AND last_trade_volume > 0`

## 6.12 Redis

No durable schema. Client supports `ping`, `get`, `set(ex=)`, `delete`.

**Product key plan (Roadmap / Phase 2+):**

| Key pattern (proposed) | Purpose |
|------------------------|---------|
| `quote:{exchange}:{symbol}` | Hot last quote cache |
| `symbols:active:{exchange}` | Cached symbol list |
| pub/sub channel `quotes` | Fan-out (**Roadmap**) |

Today Redis is required for `/health/ready` success but is not yet used to serve quotes.

## 6.13 Data lifecycle

```
1. Symbol master created/updated (Postgres)
2. Ticks appended (ClickHouse) — seed today; ingest tomorrow
3. MV updates 1m bars continuously as ticks arrive
4. Gateway reads latest tick + computes/reads session VWAP
5. Research messages append-only per session
6. (Roadmap) TTL cache in Redis for hot quotes
7. (Roadmap) Retention jobs for raw ticks (e.g. keep hot months)
```

## 6.14 Data quality rules

| Rule | Enforcement |
|------|-------------|
| Symbol uniqueness per exchange | Unique constraint |
| Research roles limited | CHECK constraint |
| Position uniqueness per portfolio/symbol | Unique constraint |
| Tick time zone | Asia/Kolkata in CH types |
| No user SQL from clients | Gateway parameterized queries only |

---

# Section 7 — API Architecture

## 7.1 Overview

| Base URL (local) | `http://localhost:8000` |
|------------------|-------------------------|
| Interactive docs | `http://localhost:8000/docs` |
| OpenAPI | `http://localhost:8000/openapi.json` |
| Style | REST JSON + one WebSocket |
| Auth | **None implemented** yet |
| Error body | `{"detail": "..."}` |

Common status codes: `400` validation, `404` not found, `503` dependency unavailable.

## 7.2 Health APIs

### `GET /health`

Liveness + dependency map.

Example (GREEN):

```json
{
  "status": "ok",
  "version": "0.1.0",
  "dependencies": {
    "postgres": "up",
    "clickhouse": "up",
    "redis": "up",
    "anthropic": "local-mode"
  }
}
```

`anthropic` is `configured` when API key present, else `local-mode`.

### `GET /health/ready`

Readiness: `ok` only if postgres + clickhouse + redis are up; otherwise `degraded`.

## 7.3 Symbols APIs

### `GET /api/v1/symbols`

Query params:

- `exchange` optional (e.g. `NSE`)  
- `active_only` default true  

Returns symbol master rows for watchlists.

### `GET /api/v1/symbols/{symbol}`

Query: `exchange=NSE` (default).

404 if unknown.

## 7.4 Market data APIs

### `GET /api/v1/quotes/{symbol}`

Latest quote for one symbol + session VWAP fields as modeled in `QuoteResponse`.

### `GET /api/v1/quotes`

Query: `symbols=RELIANCE,TCS,INFY`, optional `exchange=NSE`.

Used by dashboard and Chrome extension.

### `GET /api/v1/ohlcv/{symbol}`

Query:

- `interval=1m` (only supported interval today)  
- `limit` 1–500  

Returns 1-minute bars from ClickHouse.

### `GET /api/v1/analytics/{symbol}/vwap`

Query: `window=session` (session window today).

Example verification note: RELIANCE VWAP around `2430.0368` with ~120 ticks (seed-dependent).

## 7.5 Research API

### `POST /api/v1/research/query`

Request:

```json
{
  "query": "What is the session VWAP for RELIANCE and how does it compare to TCS?",
  "session_id": "optional-uuid"
}
```

Response:

```json
{
  "session_id": "uuid",
  "answer": "...",
  "sources": [{"tool": "compare_session_vwap", "symbol": "RELIANCE"}],
  "model": "local-deterministic",
  "mode": "local"
}
```

When Anthropic is configured, `mode` becomes anthropic and `model` is the Claude model id.

## 7.6 WebSocket API

### `WS /ws/stream?symbols=RELIANCE,TCS`

Server → client message:

```json
{
  "type": "QUOTE_UPDATE",
  "payload": {
    "symbol": "RELIANCE",
    "exchange": "NSE",
    "last_trade_price": 2850.50,
    "bid_price": 2850.00,
    "ask_price": 2851.00,
    "last_trade_volume": 100,
    "timestamp": "2026-07-21T10:30:00.123456789+05:30",
    "vwap": 2848.75
  }
}
```

Connection requires non-empty symbol list.

## 7.7 Authentication (**Roadmap**)

Planned directions (not implemented):

| Approach | Use |
|----------|-----|
| Session cookie / JWT for dashboard | Human users |
| API key (`users.api_key_hash`) | Automation / extension / partners |
| Scoped tokens | Enterprise tenants |

Until auth ships, treat local gateway as **trusted network only**.

## 7.8 Analytics & future API surface (**Roadmap**)

| Method | Path (proposed) | Purpose |
|--------|-----------------|---------|
| GET | `/api/v1/options/{symbol}/chain` | Option chain |
| GET | `/api/v1/portfolio` | List portfolios |
| POST | `/api/v1/portfolio` | Create portfolio |
| GET | `/api/v1/portfolio/{id}/positions` | Positions + MTM |
| GET | `/api/v1/risk/{portfolio_id}/summary` | Risk metrics |
| POST | `/api/v1/alerts` | Create alert rules |
| GET | `/api/v1/research/sessions` | List sessions |

## 7.9 Client consumption map

| Client | Endpoints used today |
|--------|----------------------|
| Dashboard | symbols, quotes, WS stream, research |
| Chrome HUD | quotes (poll) |
| Swagger humans | all |
| Flutter | none yet |

## 7.10 Versioning policy

Current prefix: `/api/v1`.

Breaking changes require:

1. New version path or negotiated compatibility window  
2. Docs update in this book + `docs/api/README.md`  
3. Dashboard/extension compatibility notes

---

<!-- PART: 06 -->

# Section 8 — AI Architecture

## 8.1 Design contract

Pure Trade AI is an **evidence-first research system**, not a free-form stock tip generator.

Contract:

1. Prefer tool results over model priors.  
2. Admit when data is missing.  
3. Persist Q&A with metadata about tools/mode.  
4. Keep a **local deterministic mode** so CI and offline demos work without LLM spend.  
5. Never place trades.

## 8.2 Research Agent (**Implemented**)

**Code:** `services/gateway/app/services/research_agent.py`  
**Entry:** `POST /api/v1/research/query`

### Tools

| Tool | Backing store | Purpose |
|------|---------------|---------|
| `get_symbol_info` | Postgres | Company/symbol metadata |
| `get_latest_quote` | ClickHouse | Latest tick + VWAP context |
| `get_ohlcv_bars` | ClickHouse | Recent 1m bars (limit 1–100 in tool) |
| `compare_session_vwap` | ClickHouse | Compare VWAP across 2–5 symbols |

### Anthropic path

- Enabled when `ANTHROPIC_API_KEY` non-empty.  
- Default model: `claude-sonnet-4-20250514` (configurable).  
- Tool-use loop capped at **6 rounds**.  
- On loop failure → fall back to local mode.

### Local path

1. Extract tickers via regex ∩ known Postgres symbols.  
2. Default to `RELIANCE,TCS` if none found.  
3. If query contains `vwap` or `compare` → `compare_session_vwap`.  
4. Else → `get_latest_quote` + `get_symbol_info` for up to two symbols.

### Persistence

- `_ensure_session` creates/reuses `research_sessions`.  
- Writes `research_messages` for user and assistant.  
- Metadata includes mode and sources.

## 8.3 Market Agent (**Roadmap**)

Dedicated agent focused on microstructure and session analytics:

| Proposed tool | Purpose |
|---------------|---------|
| `get_session_stats` | Open, range, VWAP, volume |
| `detect_vwap_cross` | LTP vs VWAP state |
| `get_ohlcv_window` | Multi-interval bars (when supported) |
| `compare_peers` | Sector peer quote/VWAP set |

## 8.4 Company Agent (**Roadmap**)

| Proposed tool | Purpose |
|---------------|---------|
| `search_filings` | RAG over exchange filings |
| `get_fundamentals_snapshot` | Key ratios (when store exists) |
| `get_corporate_actions` | Dividends, splits |
| `summarize_earnings` | Cited summary |

## 8.5 Portfolio Agent (**Roadmap**)

Depends on Phase 3 APIs.

| Proposed tool | Purpose |
|---------------|---------|
| `get_portfolio_snapshot` | Weights, MTM, cash |
| `explain_top_holdings` | Contribution to value |
| `suggest_research_focus` | Names needing attention (non-advisory wording) |

## 8.6 Risk Agent (**Roadmap**)

| Proposed tool | Purpose |
|---------------|---------|
| `portfolio_beta_proxy` | Simple factor exposures |
| `scenario_shock` | Apply index/shock scenarios |
| `concentration_report` | HHI / top-N weights |
| `options_risk` | Greeks aggregation when options exist |

## 8.7 Future MCP architecture (**Roadmap — Phase 4**)

Model Context Protocol (MCP) will split tools into servers:

```
Research Orchestrator (gateway)
        │
        ├─ MCP Market Server     → ClickHouse/Postgres market tools
        ├─ MCP Portfolio Server  → portfolio ledger tools
        ├─ MCP Filings Server    → RAG/vector retrieval
        └─ MCP Risk Server       → risk calculators
```

Benefits:

- Clear tool ownership  
- Independent deploy/scaling  
- Easier third-party tool addition without bloating one Python module  

## 8.8 Memory

| Memory type | Today | Future |
|-------------|-------|--------|
| Session transcript | Postgres messages | + UI history browser |
| User long-term prefs | None | Profile store |
| Portfolio memory | Schema only | Agent tools |
| Vector memory | None | RAG store |

## 8.9 RAG (**Roadmap**)

Planned pipeline:

1. Ingest filings/news/notes → chunk → embed → vector DB.  
2. Retrieve top-k chunks with metadata (source, date).  
3. Agent must cite chunk IDs in answers.  
4. Refuse when retrieval confidence is low.

## 8.10 Evidence model

Minimum evidence object (current `sources` is a start):

```json
{
  "tool": "get_latest_quote",
  "symbol": "RELIANCE",
  "as_of": "2026-08-05T09:40:00+05:30",
  "fields": ["last_trade_price", "vwap"]
}
```

Future evidence should also cover filing chunk IDs and portfolio snapshot hashes.

## 8.11 Safety / product policy for AI

| Rule | Rationale |
|------|-----------|
| No order instructions as primary output | Avoid bot/signal positioning |
| Prefer “data shows…” over “you should buy…” | Intelligence ≠ advice product |
| Local mode always available | Testability and cost control |
| Log tool traces | Auditability |

---

# Section 9 — Financial Intelligence Engine

## 9.1 What “engine” means

The Financial Intelligence Engine is the set of market facts and derived metrics Pure Trade can compute and serve. Some parts are live; some are roadmap designs that must plug into the same gateway patterns.

## 9.2 Quotes (**Implemented**)

**Definition:** Latest tradable snapshot for a symbol: LTP, bid, ask, last volume, timestamp, plus session VWAP when available.

**Source:** ClickHouse latest tick (+ VWAP calculation/query path in gateway).

**Consumers:** REST quotes, WebSocket stream, dashboard cards, Chrome HUD, research tools.

## 9.3 OHLCV (**Implemented** API)

**Definition:** Open/High/Low/Close/Volume bars.

**Current interval:** `1m` only, from `ohlcv_1m_bars`.

**Gap:** Dashboard does not chart OHLCV yet (TD-07).

## 9.4 VWAP (**Implemented**)

**Definition:** Volume-weighted average price for the session window.

**Surfaces:**

- Included with quotes  
- Dedicated analytics endpoint  
- Research tool `compare_session_vwap`  
- HUD overlay  

**Interpretation example:** If LTP is above session VWAP, short-term trade prints are occurring higher than the session’s volume-weighted mean — a descriptive fact, not a trade signal.

## 9.5 Option chain (**Roadmap**)

Planned metrics per strike/expiry: OI, change in OI, IV, bid/ask, volume.

Interaction: chain analytics inform Risk Agent and Company/Market research prompts (“positioning”), still without auto-trading.

## 9.6 OI — Open Interest (**Roadmap**)

Track OI time series; detect builds/unwinds; expose via API and research tools.

## 9.7 Greeks (**Roadmap**)

Delta/gamma/vega/theta for option legs and portfolio aggregates. Requires options data model + pricing assumptions documentation.

## 9.8 Risk (**Roadmap**)

Portfolio-level metrics: concentration, scenario shocks, simple factor proxies. Depends on positions APIs + market snapshots.

## 9.9 Portfolio (**Schema-only → Phase 3**)

Ledger of quantities and average cost. Mark-to-market uses quotes engine.

## 9.10 News (**Roadmap**)

Ingest headlines; optional NLP tags; never silently override market tool facts when answering price questions.

## 9.11 Macro (**Roadmap — Phase 6**)

Series: CPI, rates, FX, global futures context. Used by Macro Intelligence module and research tools.

## 9.12 How modules interact

```
                 quotes (LTP, bid, ask)
                        │
          ┌─────────────┼─────────────┐
          ▼             ▼             ▼
     VWAP / OHLCV   Portfolio MTM   HUD / Dashboard
          │             │
          └──────┬──────┘
                 ▼
          Research tools
                 │
                 ├──► Risk scenarios (Roadmap)
                 ├──► Option / OI / Greeks (Roadmap)
                 └──► News / Macro citations (Roadmap)
```

## 9.13 Worked example (current stack)

**Question:** “Is RELIANCE trading above its session VWAP versus TCS?”

1. Quotes engine loads LTP + VWAP for both.  
2. Research tool `compare_session_vwap` returns numbers.  
3. Agent narrates comparison with sources.  
4. Dashboard can show the same numbers on cards.  
5. HUD shows RELIANCE metrics on TradingView.

No prediction is required for this workflow to be valuable.

---

<!-- PART: 07 -->

# Section 10 — Chrome Extension

## 10.1 Purpose

The **Pure Trade HUD** puts gateway-backed LTP, VWAP, bid, and ask on pages where analysts already work — TradingView, NSE, and BSE — without replacing those sites.

**Path:** `extension/chrome-hud/`  
**Manifest version:** MV3  
**Extension version:** `0.1.0`

## 10.2 Files

| File | Role |
|------|------|
| `manifest.json` | Permissions, content scripts, service worker |
| `background.js` | Poll API, broadcast metrics, config |
| `content.js` | Detect symbol, render overlay, port bridge |
| `popup.html` / `popup.js` | Configure `apiBase` + symbols |

## 10.3 Permissions

| Permission / host | Why |
|-------------------|-----|
| `storage` | Persist apiBase + symbols (`chrome.storage.sync`) |
| `tabs` | `tabs.sendMessage` delivery to content scripts |
| `http://localhost:8000/*` | Local gateway |
| TradingView / NSE / BSE host patterns | Content script injection targets |

## 10.4 Message flow

```
+----------------+  save config   +---------------------+
|  Popup UI      |--------------->| chrome.storage.sync |
+-------+--------+                +----------+----------+
        | GET_CONFIG                          | onChanged
        v                                     v
+------------------------------------------------------+
| background.js service worker                         |
|  poll GET {apiBase}/api/v1/quotes every 1.5s         |
+---------------+----------------------+---------------+
                |                      |
                | port postMessage     | tabs.sendMessage
                v                      v
        UI_CONTEXT_BRIDGE        content script tabs
                |
                v
        content.js overlay #platform-hud-overlay
        (LTP, VWAP, bid, ask)
```

Message type for metrics: `QUANT_METRICS_UPDATE`.

Phase 1 fixed an earlier defect where background used the wrong messaging direction for content scripts (TD-01 mitigated).

## 10.5 Symbol detection

Content script matches page title/body/URL against a hard-coded universe of ~10 liquid NSE names (same family as seed list). Detection can send `SET_SYMBOLS` back to background.

**Limitation (TD-09):** Hard-coded detector does not cover the full symbol master dynamically.

## 10.6 Security model

| Control | Detail |
|---------|--------|
| Host allowlist | Only declared hosts get content scripts |
| API base configurable | Default `http://localhost:8000` |
| No order capability | Overlay is display-only |
| No broad `<all_urls>` | Avoids unnecessary page access |
| CORS on gateway | Must allow `chrome-extension://*` origins when calling from extension contexts that need it |

## 10.7 Operator instructions

1. Start gateway on `:8000` with healthy deps.  
2. Chrome → Extensions → Load unpacked → select `extension/chrome-hud/`.  
3. Open popup → confirm API base + symbols.  
4. Open TradingView chart for a known symbol.  
5. Confirm overlay updates ~1.5s.

Package validation (manifest JSON + JS syntax) is **GREEN**; live overlay remains a manual check.

## 10.8 Future extension work (**Roadmap**)

- Subscribe to WebSocket instead of REST poll  
- Dynamic symbol list from `/api/v1/symbols`  
- Auth headers when API keys exist  
- Optional research mini-panel  

---

# Section 11 — Business Model

> This section is a **strategy proposal**, not a claim of live revenue or launched billing.

## 11.1 Target customers

| Segment | Need | Fit |
|---------|------|-----|
| Advanced retail / serious self-directed | HUD + research + later portfolio intel | Product-led subscription |
| Prop / small research desks | Shared gateway, APIs, evidence trails | Team / enterprise seats |
| Indie quant builders | Market + research APIs | API plan |
| Educators / communities | Teaching intelligence workflows (not tips) | Seat bundles |
| Fintech partners | Embedded intelligence widgets/API | Licensing |

**Non-customers by design:** users seeking auto-trading bots or tip channels.

## 11.2 Value metric

Bill against **intelligence utility**, not trades executed:

- Seats  
- Research queries / tool calls  
- API rate tiers  
- Optional premium data packs (when licensed)

## 11.3 Pricing strategy (proposed)

| Tier | Who | Includes (target) |
|------|-----|-------------------|
| **Free / Local** | Builders | Self-host OSS core; local research mode |
| **Pro** | Individuals | Hosted dashboard, HUD, higher research limits, Claude mode |
| **Team** | Desks | Shared workspaces, audit exports, SSO later |
| **Enterprise** | Institutions | VPC/on-prem, SLA, custom data connectors, procurement |
| **API** | Developers | Metered market/research API keys |

Exact INR/USD numbers are intentionally unset until packaging and data licensing costs are known.

## 11.4 Subscription model

- Monthly / annual seats for Pro/Team  
- Fair-use research quotas with soft then hard limits  
- Clear labeling when answers use local vs frontier models (cost transparency)

## 11.5 Enterprise model

- Contracted seats + platform fee  
- Optional dedicated ClickHouse/Postgres  
- Data processing agreements  
- Feature flags for MCP/RAG modules  
- Priority support and onboarding

## 11.6 API model

- Key-authenticated `/api/v1/*`  
- Separate quotas for quotes vs research  
- WebSocket connection limits  
- Sandbox with synthetic seed data for prospects

## 11.7 Future licensing

- Licensed delayed NSE/BSE feeds as add-on  
- Partner redistribution of Pure Trade HUD for broker education wings (intelligence-only)  
- White-label research panel for non-competing platforms

## 11.8 Revenue strategy principles

1. Never monetize by selling opaque “signals” as the core SKU.  
2. Keep self-host path credible (trust + adoption).  
3. Align gross margin with LLM spend (pass-through or included buckets).  
4. Data licensing costs must be modeled before promising live ticks in Pro.  
5. Enterprise closes only after Phase 2–3 credibility (live data + identity/portfolio).

---

# Section 12 — Technology Stack

## 12.1 Stack table

| Layer | Choice | Status |
|-------|--------|--------|
| Gateway language | Python ≥3.12 (local verified on 3.14) | Implemented |
| API framework | FastAPI + Uvicorn | Implemented |
| Dashboard | React 18 + TypeScript + Vite 5 | Implemented |
| Extension | Chrome MV3 (vanilla JS) | Implemented |
| OLTP / metadata | PostgreSQL 16 | Implemented |
| Analytics OLAP | ClickHouse | Implemented |
| Cache | Redis 7 | Foundation implemented |
| AI | Anthropic Claude tool use + local fallback | Implemented |
| Containers | Docker Compose | Present; Docker Desktop missing on verify host |
| Mobile | Flutter | Roadmap |
| Agent protocol | MCP | Roadmap |
| Retrieval | RAG / vector DB | Roadmap |
| CI | GitHub Actions | Implemented |

## 12.2 Why each technology

### FastAPI

- Native OpenAPI / Swagger for handbook-grade API docs  
- Async-friendly WebSocket support  
- Strong Pydantic validation culture  

**Alternatives:** Django/DRF (heavier), Flask (more glue), Go Fiber (faster but slower AI ecosystem iteration).  
**Trade-off:** Python GIL vs productivity for AI tooling — acceptable for gateway MVP.

### PostgreSQL

- Relational integrity for symbols/portfolios/research  
- Ubiquitous ops knowledge  

**Alternatives:** MySQL, Cockroach.  
**Trade-off:** Timescale declared early but unused — simplify later if still unused.

### ClickHouse

- Designed for append-heavy ticks and fast aggregates  
- Materialized views for OHLCV  

**Alternatives:** Timescale only, Druid, BigQuery.  
**Trade-off:** Operational complexity vs Postgres-only — justified by tick volume ambitions.

### Redis

- Low-latency cache and future pub/sub fan-out  

**Alternatives:** In-process cache (not multi-instance safe), NATS.  
**Trade-off:** Extra moving part early — Phase 1 added it as foundation before heavy use.

### React + Vite

- Fast DX, typed UI, huge hiring pool  

**Alternatives:** Next.js (SSR not required yet), SvelteKit.  
**Trade-off:** SPA simplicity vs SEO — fine for authenticated app later.

### Chrome MV3

- Meets users on TradingView  

**Alternatives:** Bookmarklet, Electron overlay.  
**Trade-off:** Extension review + permission constraints.

### Anthropic Claude

- Reliable tool-use patterns for research agents  

**Alternatives:** OpenAI, local LLMs.  
**Trade-off:** Cost/vendor — mitigated by local deterministic mode.

### Flutter (**Roadmap**)

- One codebase for iOS/Android for intelligence client  

**Alternatives:** React Native, native Kotlin/Swift.  

## 12.3 Cross-cutting trade-offs

| Decision | Benefit | Cost |
|----------|---------|------|
| Split Postgres/ClickHouse | Right store for each workload | Dual ops |
| WS poll of latest | Simple MVP streaming | Not true push (TD-05) |
| Synthetic seed | Full demos without licenses | Must not be mistaken for live market |
| Schema ahead of portfolio APIs | Faster Phase 3 start | Drift risk (TD-04) |
| Native Homebrew verify path | Unblocked without Docker Desktop | Docs must mention two run paths |

## 12.4 Version pins (indicative)

| Component | Pin / image notes |
|-----------|-------------------|
| Gateway Dockerfile | `python:3.12-slim` |
| Compose Postgres | `timescale/timescaledb:latest-pg16` |
| Compose ClickHouse | `clickhouse/clickhouse-server:24.3` |
| Compose Redis | `redis:7.4-alpine` |
| Dashboard Node CI | Node 20 |
| ClickHouse native verify | Homebrew cask build `26.7.x` family |

---

<!-- PART: 08 -->

# Section 13 — Development Roadmap

## 13.1 Phase model

Pure Trade ships in **gated phases**. A phase is complete only when:

1. Scope features are implemented.  
2. Tests pass for the new surface.  
3. Docs/diagrams updated.  
4. Exit report exists under `docs/phases/` (for formal phases).  
5. Founder **approves** before the next phase starts.

## 13.2 Completed phases

| Phase | Name | Status | Highlights |
|-------|------|--------|------------|
| **0** | Initialization + Audit | **Complete** | Import MVP → Pure Trade identity; `PROJECT_AUDIT.md` |
| **1** | Platform Foundation | **Complete** | Redis foundation, HUD messaging fix, GitHub Actions CI, expanded offline tests, architecture/API/schema docs |

Phase 1 intentionally excluded: Flutter, MCP, RAG, live feeds, portfolio APIs, risk engines.

## 13.3 Current phase

**Between Phase 1 and Phase 2.**

- Full-stack verification: **GREEN** (2026-08-05) on native Homebrew stack.  
- Phase 2 **not started** — waiting for explicit approval.  
- Git commit of verification fixes may also be awaiting approval (see verification doc).

## 13.4 Future phases

| Phase | Name | Scope (summary) |
|-------|------|-----------------|
| **2** | Market Data Plane | Ingest adapters (licensed/delayed), tick pipeline hardening, Redis quote cache, stream improvements |
| **3** | Identity & Portfolio Intelligence | Auth, portfolio CRUD, positions, MTM/PnL APIs + UI |
| **4** | MCP + RAG Research | MCP tool servers, vector retrieval over filings/notes, stronger evidence |
| **5** | Risk & Company Intelligence | Risk metrics, fundamentals, corporate actions |
| **6** | Macro + Flutter + Hardening | Macro datasets, mobile client, observability, security hardening |

## 13.5 Estimated roadmap

| Horizon | Outcome | Confidence |
|---------|---------|------------|
| Near term | Phase 2 ingest interfaces + safer streaming/cache | Medium — blocked on licensing + approval |
| ~4–6 months | Credible v1 FIOS (through Phase 6 slice) | Medium — depends on feed licensing, team capacity, Docker/CI maturity |
| After v1 | Enterprise packaging, API monetization, options intelligence | Low–medium |

## 13.6 Dependency graph

```
Phase 1 foundation ──► Phase 2 market plane ──► Phase 3 identity/portfolio
                              │                         │
                              └──────────► Phase 4 MCP/RAG
                                                │
                              Phase 3 ──────────► Phase 5 risk/company
                                                │
                              Phase 5 ──────────► Phase 6 macro/Flutter/hardening
```

Live market data (Phase 2) unlocks trustworthy Pro positioning. Portfolio (Phase 3) unlocks Risk (Phase 5). RAG (Phase 4) can partially proceed in parallel once market tools are stable.

---

# Section 14 — Current Project Status

## 14.1 Verification snapshot (authoritative for runtime)

From `FULL_STACK_VERIFICATION.md` (2026-08-05):

| Component | Status |
|-----------|--------|
| React Dashboard | GREEN |
| FastAPI Gateway | GREEN |
| Swagger | GREEN |
| PostgreSQL | GREEN |
| ClickHouse | GREEN (native) |
| Redis | GREEN |
| Seed data | GREEN |
| Quotes / OHLCV / VWAP / Research / WS | GREEN |
| Extension package | GREEN (manual live HUD) |
| Tests | **20 passed**, ruff clean |
| Docker Desktop | Not installed (native path used) |

![Dashboard GREEN](../live/green-dashboard.png)

![API docs GREEN](../live/green-docs.png)

## 14.2 What's complete

- Product rebrand to Pure Trade  
- Gateway market + symbols + research + health + WS  
- Dashboard watchlist + research UI  
- Chrome HUD with Phase 1 messaging fix  
- Redis client + health/ready integration  
- CI workflows for gateway, dashboard, extension  
- Seed script for synthetic demo universe  
- Compose file for containerized path  
- Phase docs + architecture/API/schema docs  
- This Master Book v1.0  

## 14.3 What's pending

| Item | Notes |
|------|-------|
| Phase 2 approval | Required before ingest work |
| Live NSE/BSE feed | Not present |
| Auth | Schema only |
| Portfolio APIs/UI | Schema only |
| OHLCV charts in UI | API exists |
| Flutter / MCP / RAG | Not started |
| Risk / Company / Macro modules | Not started |
| Observability stack | Missing |
| Docker Desktop on verify host | Optional if native stack maintained |
| Extension live HUD check | Manual |
| Commit of CH client fixes | Awaiting approval per verification note |

## 14.4 Known limitations

1. Market data is **synthetic** until Phase 2.  
2. WebSocket is **poll-based**, not exchange push.  
3. Redis not yet used for quote caching.  
4. No authentication on gateway.  
5. Timescale unused.  
6. Dashboard is a single page without portfolios/charts.  
7. Extension symbol detector is hard-coded.  
8. Local Python may be 3.14 vs Docker 3.12.  

## 14.5 Technical debt register

| ID | Severity | Item | State |
|----|----------|------|-------|
| TD-01 | High | Extension messaging wrong direction | **Mitigated in Phase 1** |
| TD-02 | High | No live market feed | Open |
| TD-03 | High/ops | Docker missing on host | Open (workaround: native) |
| TD-04 | Medium | Portfolio schema ahead of APIs | Open |
| TD-05 | Medium | WS poll not push | Open |
| TD-06 | Medium | CI lacks service containers | Open |
| TD-07 | Medium | Dashboard missing charts/auth/portfolios | Open |
| TD-08 | Medium | ClickHouse init/upgrade path | Open |
| TD-09 | Low | Hard-coded extension symbols | Open |
| TD-10 | Low | npm audit transitive issues | Open |
| TD-11 | Low | Python 3.14 vs 3.12 mismatch | Open |
| TD-12 | Process | Engineering rules not fully CI-enforced | Open |

## 14.6 Honest product readiness statement

Pure Trade **v0.1.0** is a **working Financial Intelligence MVP loop** (symbols → ticks → quotes/VWAP/OHLCV → research → web + HUD) on seeded data.

It is **not** yet a production market data platform, not a portfolio product, and not an enterprise AI research terminal.

---

# Section 15 — Engineering Rules

## 15.1 Coding standards

1. Match existing module style; no drive-by refactors.  
2. Routers thin; business logic in services/db layers.  
3. Type hints in new Python; TypeScript strictness as configured.  
4. Ruff must pass for gateway changes.  
5. No secrets in git; use `.env` (never commit real keys).  
6. Parameterized SQL only.  
7. Product identity: reject trading-bot / signal / prediction framing in UI copy and agent prompts.

## 15.2 Git workflow

| Rule | Detail |
|------|--------|
| Branch used | `production-release` (current working branch historically) |
| Commit | Only with explicit founder/user approval |
| Push | Only with separate explicit approval |
| Phase gate | No Phase N+1 without approval after Phase N exit |
| Messages | Prefer why over what; concise |

## 15.3 Testing strategy

| Layer | Tool | Expectation |
|-------|------|-------------|
| Unit / offline | pytest | Validation and mocked paths always run in CI |
| Integration | pytest + live deps | Skip cleanly when `/health/ready` degraded |
| Lint | ruff | CI gate |
| Dashboard | `npm run build` | CI gate |
| Extension | manifest parse + `node --check` | CI gate |

**Current count:** 20 tests passing under GREEN stack.

Every new module must add tests for its happy path and key validation errors.

## 15.4 Approval process

```
Propose phase scope
    → Implement
    → Tests + docs + migrations
    → Phase exit artifacts
    → Founder review
    → Explicit approval
    → Next phase may start
```

Also requires approval for: git commit, git push, large disk deletions outside agreed safe lists, starting Phase 2+.

## 15.5 Documentation process

| Change type | Required docs |
|-------------|----------------|
| New API | `docs/api/README.md` + this Master Book §7 |
| Schema change | migration file + `docs/schema/README.md` + §6 |
| Architecture change | `docs/architecture.md` + §5 |
| Phase completion | `docs/phases/phase-N-*.md` |
| Verification | `FULL_STACK_VERIFICATION.md` or successor |
| Product identity change | §1–§2 of this book |

## 15.6 Definition of Done (feature)

1. Code complete behind clear status (Implemented).  
2. Migration if needed.  
3. Tests added/updated.  
4. Docs updated.  
5. Manual or automated verification note when touching runtime paths.  
6. No undeclared scope creep into later phases.

---

<!-- PART: 09 -->

# Section 16 — Future Vision

## 16.1 Three-year vision

By year three, Pure Trade should be a credible **Financial Intelligence OS** for Indian markets with:

1. **Licensed market data plane** feeding ClickHouse continuously.  
2. **Identity + portfolio intelligence** used daily by Pro/Team customers.  
3. **MCP-separated tool servers** and **RAG-cited** company research.  
4. **Risk module** that explains concentration and scenarios without pretending to be a broker.  
5. **Flutter client** for on-the-go watchlist + alerts + research.  
6. **HUD** that feels native on charting sites.  
7. **API business** for builders who want intelligence primitives.

Organizationally: a small product-engineering team operating with phase discipline, strong evidence standards, and clear non-goals (no trading bot pivot).

## 16.2 Five-year vision

By year five, Pure Trade aims to be the default **intelligence layer above brokers and charting tools** for a meaningful share of serious Indian market participants:

- Multi-asset intelligence beyond cash equities (still intelligence-first).  
- Enterprise deployments with SSO, audit exports, VPC.  
- Partner ecosystem distributing HUD/research panels under license.  
- Macro + company + portfolio + options positioning in one evidence graph.  
- Internationalization option (other markets) only after India depth is excellent.

## 16.3 Expansion possibilities

| Expansion | Condition |
|-----------|-----------|
| Options intelligence | After solid cash equity ingest + data license |
| Commodities / FX intel | Separate market adapters; same OS pattern |
| Broker read-only holdings import | Strictly non-execution; user consent |
| Education SKUs | Curriculum around intelligence workflows |
| White-label research | Contracts that preserve evidence standards |

## 16.4 Enterprise roadmap

1. AuthN/Z + tenancy  
2. Audit log of research tool traces  
3. SLOs on quote freshness and API availability  
4. Private networking / on-prem Compose or K8s charts  
5. Procurement-friendly security docs  
6. Custom connectors for house research repositories (RAG)

## 16.5 What must remain true

Even at year five:

- Pure Trade is not the broker of record.  
- AI answers remain tool- and citation-backed.  
- Humans decide trades.  
- Marketing language stays subordinate to engineering truth.

---

# Section 17 — Appendix

## A. Repository & folder structure

```
Pure_Trade/
├── PURE_TRADE_MASTER_BOOK_v1.0.md          ← this book (assembled)
├── PURE_TRADE_MASTER_BOOK_v1.0.pdf
├── PROJECT_AUDIT.md
├── FULL_STACK_VERIFICATION.md
├── README.md
├── .env.example
├── .github/workflows/ci.yml
├── dashboard/                              React + Vite
│   └── src/   App.tsx, api.ts, styles.css
├── docs/
│   ├── architecture.md
│   ├── api/README.md
│   ├── schema/README.md
│   ├── phases/                             Phase 1 exit reports
│   ├── live/                               Screenshots + verify logs
│   └── master_book/                        Source parts for this book
├── extension/chrome-hud/                   MV3 HUD
├── infra/docker-compose.yml
├── schemas/
│   ├── postgres/migrations/                001–004
│   └── clickhouse/init/                    001_platform_data.sql
├── scripts/
│   ├── seed_dev_data.py
│   ├── requirements.txt
│   └── build_master_book.py
└── services/gateway/
    ├── app/   main, config, routers, db, services, models
    └── tests/
```

No `mobile/` Flutter tree yet.

## B. Glossary

| Term | Meaning |
|------|---------|
| FIOS | Financial Intelligence Operating System |
| LTP | Last trade price |
| VWAP | Volume-weighted average price |
| OHLCV | Open, High, Low, Close, Volume |
| OI | Open interest (options/futures) |
| HUD | Heads-up display overlay (Chrome extension) |
| MCP | Model Context Protocol |
| RAG | Retrieval-Augmented Generation |
| Seed data | Synthetic ticks/symbols for local demos |
| Ready | `/health/ready` — deps required for serving |
| Local mode | Research without Anthropic API key |
| Phase gate | Approval barrier between roadmap phases |

## C. Architecture decision records (selected)

### ADR-001 — Split Postgres and ClickHouse

**Decision:** Metadata/research in Postgres; ticks/OHLCV in ClickHouse.  
**Why:** Different access patterns and volume.  
**Status:** Accepted / implemented.

### ADR-002 — Evidence-first research agent

**Decision:** Agent must call tools for market facts; local fallback required.  
**Why:** Trust and testability.  
**Status:** Accepted / implemented.

### ADR-003 — No execution in product core

**Decision:** Pure Trade will not place orders.  
**Why:** Mission clarity; regulatory and brand risk.  
**Status:** Accepted / standing rule.

### ADR-004 — WebSocket poll MVP

**Decision:** Poll latest quotes on an interval for WS fan-out.  
**Why:** Simple correctness for seeded demo.  
**Status:** Accepted for MVP; revisit in Phase 2 (TD-05).

### ADR-005 — Redis early, cache later

**Decision:** Ship Redis client + health in Phase 1 before quote cache.  
**Why:** Unblock foundation and ready probes.  
**Status:** Accepted; product cache pending Phase 2+.

### ADR-006 — Phase approval gates

**Decision:** Do not start next phase without explicit approval.  
**Why:** Prevent scope collapse and identity drift.  
**Status:** Process rule in force.

## D. Screenshots & verification evidence

| File | Description |
|------|-------------|
| `docs/live/green-dashboard.png` | Dashboard with seeded quotes (GREEN) |
| `docs/live/green-docs.png` | Swagger UI (GREEN) |
| `docs/live/dashboard.png` | Earlier live dashboard capture |
| `docs/live/api-docs.png` | Earlier API docs capture |
| `docs/live/verify_run.log` | Verification command log |
| `docs/live/api_verify.json` | API probe results |
| `FULL_STACK_VERIFICATION.md` | GREEN report |

![Earlier dashboard capture](../live/dashboard.png)

![API docs capture](../live/api-docs.png)

## E. Environment & ports

| Service | Port | Notes |
|---------|------|-------|
| Dashboard | 5173 | Vite |
| Gateway | 8000 | FastAPI |
| Postgres | 5432 | |
| Redis | 6379 | |
| ClickHouse HTTP | 8123 | |
| ClickHouse TCP | 9000 | |

Key env vars (see `.env.example` + `app/config.py`):

`POSTGRES_*`, `CLICKHOUSE_*`, `REDIS_*`, `ANTHROPIC_API_KEY`, `CORS_ORIGINS`, `WS` poll interval via settings.

Native ClickHouse config path used in verification:

`Pure_Trade/.local/clickhouse/config.xml`

## F. Seeded universe (dev)

Typical seed symbols (NSE):

`RELIANCE`, `TCS`, `INFY`, `HDFCBANK`, `ICICIBANK`, `SBIN`, `BHARTIARTL`, `ITC`, `LT`, `AXISBANK`

Script: `scripts/seed_dev_data.py`

GREEN run example counts: **10 symbols**, **1200 ticks**, OHLCV bars on the order of **~62** (environment-specific).

## G. References

| Document | Path |
|----------|------|
| README | `README.md` |
| Project audit | `PROJECT_AUDIT.md` |
| Full-stack verification | `FULL_STACK_VERIFICATION.md` |
| Architecture | `docs/architecture.md` |
| API reference | `docs/api/README.md` |
| Schema reference | `docs/schema/README.md` |
| Phase 1 technical report | `docs/phases/phase-1-technical-report.md` |
| Phase 1 architecture diagram | `docs/phases/phase-1-architecture-diagram.md` |
| Phase 1 test report | `docs/phases/phase-1-test-report.md` |
| Live status notes | `docs/live/STATUS.md` |
| Compose | `infra/docker-compose.yml` |
| CI | `.github/workflows/ci.yml` |
| Remote repository | `https://github.com/SURAJD2002/Pure_Trade` |

---

## Document end matter

**Pure Trade Master Project Book v1.0**  
Compiled 2026-08-05 for internal engineering and product use.

This handbook should be updated whenever a phase completes, a public API breaks compatibility, or product identity rules change.

**Next expected update triggers**

1. Phase 2 approval + market data plane design freeze  
2. Auth / portfolio API introduction  
3. MCP/RAG architecture adoption  

— End of Pure Trade Master Project Book v1.0 —
