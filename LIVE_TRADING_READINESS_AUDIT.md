# Pure Trade — Live Trading Readiness Audit

**Date:** 2026-08-06 (IST)  
**Mode:** Audit only — no code changes, no Phase 2, no features built  
**Runtime probed:** Gateway `:8000`, ClickHouse `:8123`, Postgres `:5432`, Dashboard `:5173`  
**Verdict (trade decision support on Pure Trade alone):** **NO**

---

## Executive answer (Part 1.3)

**Can I safely take a REAL trade today based on Pure Trade?**

# NO

**Evidence summary**

1. All quotes in ClickHouse come from `scripts/seed_dev_data.py` using `random.uniform` price drift — not NSE/broker feeds.  
2. No ingest service / adapter exists in the repo (`*ingest*` → 0 files).  
3. Symbol master has **10 cash equities only** — no `NIFTY`, `BANKNIFTY`, `INDIA VIX`.  
4. Quote timestamps are frozen at seed time (~`2026-08-06T09:20–09:21 IST`); they do **not** advance with the live market.  
5. Product rules explicitly exclude order execution; no order APIs exist.

---

# PART 1 — Live Data Audit

## 1.1 Live market data or synthetic seed?

**Answer: SYNTHETIC SEED DATA** (not live, not delayed exchange data).

### Exact source

| Layer | What provides data | Evidence |
|-------|--------------------|----------|
| Generator | `scripts/seed_dev_data.py` | Docstring: “Seed NSE symbol master and **synthetic** tick data” |
| Price model | `random.uniform(-0.002, 0.002)` drift from hard-coded base prices | Lines 75–82 in seed script |
| Sink | ClickHouse table `platform_data.nse_bse_ticks` | `client.insert("nse_bse_ticks", …)` |
| Derived bars | ClickHouse MV → `ohlcv_1m_bars` | Schema `schemas/clickhouse/init/001_platform_data.sql` |
| Symbol master | Postgres `symbols` via same seed script | `seed_symbols()` INSERT … ON CONFLICT |
| Serving | FastAPI `services/gateway/app/db/clickhouse.py` + routers | Reads CH/Postgres only — does not call external market APIs |

### Runtime proof (2026-08-06 probe)

**ClickHouse tick calendar**

| Date | Tick count | Min timestamp | Max timestamp |
|------|------------|---------------|---------------|
| 2026-08-05 | 1200 | 09:15:00 | 09:21:19 |
| 2026-08-06 | 1200 | 09:15:00 | 09:21:39 |

**Symbols present in ticks (only these 10):**  
AXISBANK, BHARTIARTL, HDFCBANK, ICICIBANK, INFY, ITC, LT, RELIANCE, SBIN, TCS  

**No NIFTY / BANKNIFTY / VIX rows.**

**Live API sample** (`GET /api/v1/quotes?symbols=RELIANCE,TCS,NIFTY,NIFTY50`):

- Returned RELIANCE + TCS only (NIFTY absent).  
- RELIANCE `timestamp`: `2026-08-06T09:20:54+05:30`  
- TCS `timestamp`: `2026-08-06T09:21:20+05:30`  

These timestamps match seed insertion windows, not continuous market prints through the session.

**Seed generation (exact mechanism)**

```text
scripts/seed_dev_data.py
  NSE_SYMBOLS = [(RELIANCE, …, 2450.0), (TCS, …, 3850.0), …]  # 10 names, hard-coded base prices
  seed_ticks():
    session_open = today 09:15 IST
    for each symbol:
      price = base_price
      for _ in range(ticks_per_symbol):   # default 120
        price *= (1 + random.uniform(-0.002, 0.002))
        volume = random.randint(10, 500)
        insert tick into ClickHouse
```

**Serving path (not a market vendor)**

```text
seed_dev_data.py → ClickHouse nse_bse_ticks
                 → MV ohlcv_1m_bars
Gateway clickhouse.py get_latest_quote / get_ohlcv / get_session_vwap
  → REST /api/v1/quotes|ohlcv|analytics/.../vwap
  → WS /ws/stream (polls latest CH rows every ~1s; emits on change)
```

---

## 1.2 If not live — what prevents live data?

| Barrier | Status | Evidence |
|---------|--------|----------|
| **Missing integration** | **Primary blocker** | Zero ingest modules; Phase 2 “Market Data Plane” not started (`PROJECT_AUDIT.md` §5–6, Master Book §13) |
| **Missing API to vendors** | Yes | No Kite/Zerodha/NSE/official vendor client code under `services/` |
| **Licensing** | **Real future blocker** for production NSE redistribution; not the only reason it is empty today | Audit risk table: “Regulatory / data licensing for NSE/BSE feeds”; roadmap says licensed/delayed adapters |
| **Authentication to market vendors** | Not configured — because no vendor integration exists | No broker API keys in `.env.example` beyond Postgres/CH/Redis/Anthropic |
| **Technical limitation of stack** | Stack can *store/serve* ticks (CH + FastAPI work) | GREEN health; quotes/OHLCV APIs work on seed | Limitation is **input**, not storage |
| **Redis cache** | Not a live-data source | Redis used for health/ready only; no quote cache keys in product path |

**Bottom line:** Live data is blocked first by **missing Phase 2 ingest integration**. Licensing/auth become critical as soon as a real feed is chosen.

---

## 1.3 Safe to take a REAL trade based on Pure Trade?

### **NO**

| Reason | Evidence |
|--------|----------|
| Prices are random-walk synthetic | `seed_dev_data.py` |
| Not updating with the market after seed | Max tick time stuck ~09:21 IST while session continues |
| Incomplete universe for NIFTY 50 observation | 10 names; no index |
| No options / VIX / breadth | No code matches for NIFTY/VIX/option chain in `services/gateway` |
| Explicit non-execution product | Master Book / ADR-003; no order routers |

Using Pure Trade numbers as the sole basis for a live order would be unsafe.

---

# PART 2 — Data Source Audit

Legend: **Working today** = implemented and returning data on this host (seed-backed unless noted).

| Dataset | Source today | Live? | Delayed? | Synthetic? | Cached? | Update frequency |
|---------|--------------|-------|----------|------------|---------|------------------|
| **Symbol master** | Postgres `symbols` via `seed_dev_data.py` / `GET /api/v1/symbols` | No | No | **Yes** (static master of 10) | No (DB read) | On seed / manual DB change |
| **Quotes (LTP/bid/ask)** | ClickHouse latest tick via `clickhouse.py` → `/api/v1/quotes` | No | No | **Yes** | No (Redis not used for quotes) | Static after seed; WS re-reads same latest |
| **Session VWAP** | Computed from today’s CH ticks (`get_session_vwap`) | No | No | **Yes** | No | Recalc on request from seeded ticks |
| **OHLCV 1m** | `ohlcv_1m_bars` (+ MV from ticks) → `/api/v1/ohlcv/{symbol}` | No | No | **Yes** | No | Bars from seed window only |
| **Research answers** | `research_agent.py` tools → same CH/Postgres facts; optional Claude if key set | No market live | N/A | Facts = synthetic; narrative = local/LLM | Session rows in Postgres | On demand |
| **WebSocket stream** | `WS /ws/stream` polls CH latest every `ws_poll_interval_seconds` (default 1.0) | No | No | **Yes** (same ticks) | No | ~1s poll; emit only if payload changes |
| **Chrome HUD** | Polls REST quotes every 1.5s | No | No | **Yes** | Browser memory | 1.5s poll of synthetic quotes |
| **Dashboard watchlist** | REST + WS to gateway | No | No | **Yes** | Client state | Initial fetch + WS |
| **News** | — | — | — | — | — | **Not implemented** |
| **Option chain** | — | — | — | — | — | **Not implemented** |
| **OI / PCR / Greeks** | — | — | — | — | — | **Not implemented** |
| **NIFTY index** | — | — | — | — | — | **Not implemented** (not in DB) |
| **BankNifty / FinNifty** | — | — | — | — | — | **Not implemented** |
| **India VIX** | — | — | — | — | — | **Not implemented** |
| **Sensex** | — | — | — | — | — | **Not implemented** |
| **Market breadth / A-D** | — | — | — | — | — | **Not implemented** |
| **FII/DII** | — | — | — | — | — | **Not implemented** |
| **Portfolio MTM** | Schema only (`portfolios`/`positions`) | — | — | — | — | **Schema-only / no API** |
| **Orders** | — | — | — | — | — | **Not implemented** (by design) |
| **Economic calendar** | — | — | — | — | — | **Not implemented** |
| **Global / DXY / Gold / Crude / Bonds** | — | — | — | — | — | **Not implemented** |
| **Fear & Greed** | — | — | — | — | — | **Not implemented** |
| **Trade journal** | — | — | — | — | — | **Not implemented** |
| **Alerts** | — | — | — | — | — | **Not implemented** |
| **Sector heatmap / top G/L** | — | — | — | — | — | **Not implemented** |
| **Redis** | Health dependency only | N/A | N/A | N/A | **Not product-caching yet** | Ping only |

---

# PART 3 — Missing Data (for real intraday use)

Required for “real NIFTY 50 observation and trade decision support” vs current MVP:

### Critical (must-have before trusting decisions)

| Missing dataset | Why it matters |
|-----------------|----------------|
| Live (or licensed delayed) NSE cash quotes | Without this, LTP/VWAP are fiction |
| Full NIFTY 50 universe (or user-selected subset from live feed) | Only 10 names today |
| NIFTY 50 index live | Index context for almost all intraday decisions |
| BANKNIFTY (+ ideally FINNIFTY) | Index/options trading context |
| India VIX | Volatility regime |
| Continuous tick/quote updates during session | Seed freezes after insert |

### High priority for options / intraday structure

| Missing | Why |
|---------|-----|
| Option chain (NIFTY/BN) | Strike selection, hedging context |
| Open Interest + OI change | Positioning |
| PCR | Sentiment proxy |
| Greeks (at least delta/IV) | Risk of option legs |
| Volume / liquidity quality beyond synthetic | Real size at bid/ask |

### Market context

| Missing | Why |
|---------|-----|
| Market breadth / Advance–Decline | Risk-on vs risk-off tape |
| Sector heatmap | Rotation |
| Top gainers / losers | Opportunity scan |
| Sensex | BSE macro tape |
| FII/DII flows | Session narrative (usually EOD/delayed) |
| Corporate announcements | Event risk |
| News headlines | Catalyst awareness |
| Economic calendar | Event avoidance |

### Portfolio / process

| Missing | Why |
|---------|-----|
| Portfolio positions + MTM from live quotes | Decision support vs book |
| Alerts on live crosses | Monitoring without staring |
| Trade journal | Post-trade review (manual today elsewhere) |
| Orders (read-only broker sync optional) | Awareness — execution stays at broker |

### Macro / global (nice-to-have same screen)

Dollar Index, Gold, Crude, US bond yields, global index futures, Fear & Greed — **all missing**.

---

# PART 4 — Single Dashboard Design (wireframe only)

**Status:** Design proposal — **not implemented**. Current UI is a single-page watchlist + research panel (`dashboard/src/App.tsx`).

### Design principles

1. One primary screen for **session awareness → decision → journal**; never leave for market context.  
2. Pure Trade remains **intelligence-only**; Orders panel is status/read-only / future — execution CTA opens broker.  
3. AI Chat / Research uses tool-cited facts only (same contract as today).  
4. Dense Bloomberg-like regions; TradingView-like chart focus in center.

### Wireframe (desktop 1440+)

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ PURE TRADE                    session clock IST     feed: LIVE|DELAYED|SEED  │
│ [Search symbol]                                    Alerts(3)  Profile        │
├──────────────────────────────────────────────────────────────────────────────┤
│ MARKET OVERVIEW (sticky strip)                                               │
│ NIFTY  │ BANKNIFTY │ FINNIFTY │ SENSEX │ INDIA VIX │ A/D │ Breadth sparkline │
├────────────┬─────────────────────────────────────────────┬───────────────────┤
│ WATCHLIST  │ CHART (+ VWAP overlay + Volume Profile)     │ OPTION CHAIN      │
│            │                                             │ Expiry selector   │
│ RELIANCE   │  candlesticks / 1m–1D                       │ Strike | OI | IV  │
│ TCS        │  VWAP line                                  │ Call/Put matrix   │
│ …NIFTY50   │  Volume profile right axis                  │                   │
│            │                                             ├───────────────────┤
│ +/- filter │                                             │ OI ANALYSIS       │
│            │                                             │ PCR | MaxPain     │
├────────────┼─────────────────────────────────────────────┼───────────────────┤
│ SECTOR HEATMAP │ TOP GAINERS │ TOP LOSERS │ FII/DII (as-of)                  │
├────────────────┴──────────────┴────────────┴─────────────────────────────────┤
│ NEWS | CORPORATE ANNOUNCEMENTS          │ ECONOMIC CALENDAR                  │
├─────────────────────────────────────────┴────────────────────────────────────┤
│ GLOBAL: US futures | DXY | Gold | Crude | US10Y | Fear&Greed                 │
├──────────────────────────────┬───────────────────────────────────────────────┤
│ RESEARCH AI / AI CHAT        │ PORTFOLIO (MTM)     │ ORDERS (future R/O)     │
│ tool-cited answers           │ weights / PnL       │ broker deep-link only   │
│                              │                     │                         │
│                              │ TRADE JOURNAL       │ ALERTS RULES            │
└──────────────────────────────┴─────────────────────┴─────────────────────────┘
```

### Suggested visual workflow (left → right → bottom)

1. **Glance** Market Overview + VIX + breadth.  
2. **Select** Watchlist / heatmap / gainers.  
3. **Analyze** Chart + VWAP + volume profile + option chain + OI.  
4. **Context** News / announcements / calendar / global strip.  
5. **Decide support** Research AI + portfolio risk.  
6. **Act elsewhere** Broker for orders; journal the thesis in Pure Trade.

### Mobile / HUD

- Flutter later: overview + watchlist + AI.  
- Chrome HUD: keep as overlay companion on TradingView (already the right pattern).

---

# PART 5 — Gap Analysis

| Feature | Current | Missing | Priority | Estimated effort |
|---------|---------|---------|----------|------------------|
| Live/delayed NSE quotes ingest | Not implemented (seed only) | Vendor adapter + licensing + pipeline | **P0** | 2–6 weeks (depends on vendor) |
| Quote freshness / continuous updates | Frozen after seed | Streaming ingest; WS true push optional | **P0** | Included in P0 |
| NIFTY 50 universe | 10 synthetic names | Full index constituents + maintenance | **P0** | 3–7 days after feed |
| NIFTY / BANKNIFTY / FINNIFTY indices | Absent | Index feed + symbols + UI strip | **P0** | 1–2 weeks with feed |
| India VIX | Absent | VIX series ingest + strip | **P0** | 3–7 days with feed |
| Sensex | Absent | BSE index feed | **P1** | 3–7 days |
| Session VWAP (real) | Synthetic VWAP works on seed | Real ticks required | **P0** | Follows live ticks |
| OHLCV charts in UI | API only; no chart UI | Chart component wired to `/ohlcv` | **P1** | 3–7 days |
| Option chain | Not implemented | Schema + ingest + API + UI | **P0** for options traders | 2–4 weeks |
| OI / PCR / Max pain | Not implemented | Derivatives analytics | **P0/P1** | 1–2 weeks after chain |
| Greeks / IV | Not implemented | Pricing + store | **P1** | 1–3 weeks |
| Market breadth / A-D | Not implemented | Aggregate feed or compute | **P1** | 1 week |
| Top G/L + sector heatmap | Not implemented | Universe scan jobs + UI | **P1** | 1–2 weeks |
| News + corp announcements | Not implemented | Ingest + panel | **P1** | 2–3 weeks |
| Economic calendar | Not implemented | Calendar source + UI | **P2** | 1 week |
| FII/DII | Not implemented | Usually delayed official stats | **P2** | 3–7 days |
| Global / DXY / Gold / Crude / yields | Not implemented | Macro feed + strip | **P2** | 1–2 weeks |
| Fear & Greed | Not implemented | Third-party or derived | **P3** | 2–5 days |
| Research AI (tool-cited) | **Working** on synthetic tools | Live tool backends | **P0** (value after live data) | Already built; needs live facts |
| Portfolio MTM | Schema only | Auth + APIs + UI | **P1** | 2–3 weeks (Phase 3) |
| Alerts | Not implemented | Rules engine + delivery | **P1** | 1–2 weeks |
| Trade journal | Not implemented | CRUD + tags linked to symbols | **P2** | 1 week |
| Orders / execution | Intentionally absent | Keep out of core; optional broker deep-link | **P3 / never as OMS** | N/A |
| Single multi-panel dashboard | Watchlist + research only | Full wireframe layout | **P1** after data | 3–6 weeks UI |
| Chrome HUD | Works vs gateway | Live quotes behind it | **P0** dependency | Done for synthetic |
| Redis quote cache | Client/health only | Cache keys + invalidation | **P2** | 3–5 days |
| Auth | Not implemented | Session/API keys | **P1** for multi-user | 1–2 weeks |

Effort ranges assume one focused engineer after feed access exists; licensing lead time is **outside** engineering estimates.

---

# PART 6 — Can I Trade Today? Final Verdict

## 1. Can I use Pure Trade today to observe markets?

**PARTIALLY — only as a synthetic demo of the UX/stack, not as market observation.**

- You can observe **the platform** (watchlist, VWAP fields, research, HUD pattern).  
- You **cannot** observe **the real market** through Pure Trade today.

## 2. Can I use Pure Trade today to make real trading decisions?

**NO** (not as a primary or sole decision system).

Synthetic LTPs/VWAPs must not drive live risk. At most, practice the research *workflow* while validating every number in a live broker/TradingView terminal.

## 3. Can I execute trades using Pure Trade?

**NO**

No order APIs, no broker OMS integration, and product identity forbids execution as a core feature.

## 4. What should I still use alongside Pure Trade today?

| Need | Use today |
|------|-----------|
| Live charts / NIFTY / BN / VIX | **TradingView** and/or broker charts |
| Live quotes, option chain, orders | **Zerodha / Groww / your broker** |
| Place the real trade | **Broker only** |
| Pure Trade role today | Local MVP sandbox: research UI rehearsal, HUD wiring check, API familiarity |

**Recommended today workflow**

```
TradingView / Broker  →  real observation & execution
        ↑
   (manual compare)
        ↑
Pure Trade (optional) →  practice AI research UX on synthetic data only
```

---

## Classification legend (applied)

| Label | Meaning in this audit |
|-------|----------------------|
| **Working today** | Implemented and verified on running stack (seed-backed market facts) |
| **Partially working** | UX/API works but data is not live / incomplete universe |
| **Not implemented** | No production code path |
| **Roadmap** | Documented for later phases (esp. Phase 2+) |
| **Schema-only** | Tables exist; no product API/UI |

---

## Evidence index

| Claim | Proof location |
|-------|----------------|
| Synthetic seed | `scripts/seed_dev_data.py` |
| No ingest | Glob `*ingest*` → 0; Phase 2 not started |
| 10 symbols only | Postgres query 2026-08-06 |
| Tick freeze ~09:21 | ClickHouse `max(timestamp)` |
| Quotes from CH | `services/gateway/app/db/clickhouse.py` |
| Routers only health/symbols/market/research/ws | `services/gateway/app/routers/*` |
| Dashboard = watchlist + research | `dashboard/src/App.tsx` |
| TD-02 no live feed | `PROJECT_AUDIT.md` |
| Health GREEN but seed-backed | `/health` + quote timestamps |

---

**Audit complete. No code modified. No Phase 2 started. Waiting for your direction.**
