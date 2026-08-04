# Phase 1 — Architecture Diagram

```
                         ┌──────────────────────┐
                         │   React Dashboard    │
                         └──────────┬───────────┘
                                    │ REST / WS
┌────────────────────┐              │              ┌─────────────────────┐
│ Pure Trade Chrome  │──ports/tabs──┼─────────────►│ FastAPI Gateway     │
│ HUD (MV3)          │              │              │  /health (+ redis)  │
└────────────────────┘              │              │  /api/v1/*          │
                                    │              │  /ws/stream         │
         seed_dev_data.py ──────────┼──────────────┤                     │
                                    │              └──────────┬──────────┘
                                    │           ┌─────────────┼─────────────┐
                                    │           ▼             ▼             ▼
                                    │    PostgreSQL      ClickHouse       Redis
                                    │    +TimescaleDB    ticks/OHLCV      cache
```

CI (GitHub Actions): gateway ruff+pytest · dashboard build · extension validate
