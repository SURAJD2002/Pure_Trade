# Pure Trade — Database Schema

## PostgreSQL + TimescaleDB

Applied from `schemas/postgres/migrations/` on first container init.

| Migration | Purpose |
|-----------|---------|
| `001_extensions.sql` | `timescaledb`, `uuid-ossp` |
| `002_exchanges_and_symbols.sql` | Exchange + symbol master |
| `003_users_portfolios.sql` | Users, portfolios, positions (API pending Phase 3) |
| `004_research_sessions.sql` | Research sessions and messages |
| `005_companion_predictions.sql` | TradingView Companion Test Mode prediction log (local) |

### Core tables

- `exchanges` — NSE/BSE registry
- `symbols` — tradable instruments
- `users` — identity (unused by API in Phase 1)
- `portfolios` / `positions` — portfolio ledger (unused by API in Phase 1)
- `research_sessions` / `research_messages` — AI research persistence
- `companion_predictions` — Companion Test Mode prediction log + outcomes

## ClickHouse

Applied from `schemas/clickhouse/init/001_platform_data.sql`.

| Object | Purpose |
|--------|---------|
| `platform_data.nse_bse_ticks` | Tick store |
| `platform_data.ohlcv_1m_bars` | 1-minute OHLCV |
| Materialized view | Aggregates ticks → `ohlcv_1m_bars` |

## Redis

No durable schema. Used as cache / coordination store (Phase 1 foundation).

Default DB index: `0`  
Keys: reserved for Phase 2+ (quote cache, pub/sub channels).

## ER overview (Postgres)

```
exchanges 1──* symbols
users 1──* portfolios 1──* positions *──1 symbols
research_sessions 1──* research_messages
```
