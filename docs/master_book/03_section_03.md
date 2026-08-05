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
