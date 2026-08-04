# Pure Trade — Architecture

## Overview

Pure Trade is an AI-powered Financial Intelligence Operating System for NSE/BSE markets.
It unifies relational metadata, analytical tick storage, a FastAPI gateway, Redis cache,
an AI research agent, a React dashboard, and a Chrome extension HUD.

## Current Stack

| Layer | Technology | Role |
|-------|------------|------|
| Metadata & ledgers | PostgreSQL + TimescaleDB | Symbols, users, portfolios, positions |
| Tick analytics | ClickHouse | High-volume ticks, 1m OHLCV materialized views |
| Cache | Redis | Cache / coordination (Phase 1 foundation) |
| API gateway | FastAPI (Python ≥3.12) | REST, WebSocket streaming, research agent |
| AI | Anthropic Claude + tool use | Research analyst with market tools |
| Dashboard | React + TypeScript (Vite) | Watchlist, quotes, research chat |
| Browser overlay | Chrome Manifest V3 | HUD on TradingView / NSE / BSE |

## Target Stack (roadmap)

| Layer | Technology | Status |
|-------|------------|--------|
| Mobile | Flutter | Not started |
| AI orchestration | MCP | Not started |
| Knowledge retrieval | RAG | Not started |

## Architecture Diagram

```
                         ┌──────────────────────┐
                         │   React Dashboard    │
                         └──────────┬───────────┘
                                    │ REST / WS
┌────────────────────┐              │              ┌─────────────────────┐
│ Pure Trade Chrome  │──────────────┼─────────────►│ FastAPI Gateway     │
│ HUD (MV3)          │              │              │  health / market    │
└────────────────────┘              │              │  symbols / research │
                                    │              │  websocket          │
         seed_dev_data.py ──────────┼──────────────┤                     │
                                    │              └──────────┬──────────┘
                                    │                         │
                    ┌───────────────▼──────────┐  ┌───────────▼──────────┐
                    │ PostgreSQL + TimescaleDB │  │ ClickHouse           │
                    └──────────────────────────┘  └──────────────────────┘
                                                  ┌──────────────────────┐
                                                  │ Redis                │
                                                  └──────────────────────┘
```

## Data Flow

```
Market feed / seed script (local only)
        │
        ▼
  ClickHouse (ticks) ──► MV ohlcv_1m_bars
        │
        ▼
  FastAPI gateway ◄──► PostgreSQL (symbols, metadata)
        │         ◄──► Redis (cache foundation)
        ├── REST / WebSocket ──► React dashboard
        ├── REST / tabs messaging ──► Chrome extension
        └── /api/v1/research ──► AI Research Agent
```

## Repository Layout

```
Pure_Trade/
├── docs/                  Architecture, API, schema, phase reports
├── infra/                 Docker Compose (Postgres, ClickHouse, Redis, gateway)
├── schemas/
│   ├── postgres/migrations/
│   └── clickhouse/
├── services/gateway/      FastAPI application
├── dashboard/             React frontend
├── extension/chrome-hud/  Chrome MV3 extension
├── scripts/               Seed & utility scripts
└── PROJECT_AUDIT.md
```

## Security (current)

- Secrets via environment variables
- CORS restricted to dashboard and extension origins
- Parameterized SQL only; no raw user SQL to databases

## Local Development

```bash
cp .env.example .env
docker compose -f infra/docker-compose.yml up -d postgres clickhouse redis
cd services/gateway && pip install -e ".[dev]" && uvicorn app.main:app --reload
cd dashboard && npm install && npm run dev
```

See [API documentation](./api/README.md), [schema](./schema/README.md), and [PROJECT_AUDIT.md](../PROJECT_AUDIT.md).
