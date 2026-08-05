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
