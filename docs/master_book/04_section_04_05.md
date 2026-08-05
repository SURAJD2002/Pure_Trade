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
