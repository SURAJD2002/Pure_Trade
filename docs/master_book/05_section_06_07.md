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
