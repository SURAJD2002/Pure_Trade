# Pure Trade API Reference

Base URL: `http://localhost:8000`

Interactive docs: `http://localhost:8000/docs`


## Health

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Service and dependency health (`postgres`, `clickhouse`, `redis`, `anthropic`) |
| GET | `/health/ready` | Readiness — `ok` only when postgres, clickhouse, and redis are up |

## Symbols

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/symbols` | List symbols (`?exchange=NSE`, `?instrument_type=EQUITY\|INDEX`) |
| GET | `/api/v1/symbols/{symbol}` | Symbol detail (includes `instrument_type`, `tv_symbol`) |

## Market Data

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/quotes/{symbol}` | Latest quote for symbol |
| GET | `/api/v1/quotes` | Latest quotes for multiple symbols (`?symbols=RELIANCE,TCS`) |
| GET | `/api/v1/ohlcv/{symbol}` | OHLCV bars (`?interval=1m&limit=100`) |
| GET | `/api/v1/analytics/{symbol}/vwap` | Session VWAP (`?window=session`) |
| GET | `/api/v1/market/overview` | Global market bar (indices, A/D, sentiment, DEMO/LIVE) |
| GET | `/api/v1/market/breadth` | Advances/declines, sector breadth, gainers/losers |

## WebSocket

| Path | Description |
|------|-------------|
| `WS /ws/stream?symbols=RELIANCE,TCS` | Live quote updates (polls latest ticks) |

Message format (server → client):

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

## Research Agent

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/research/query` | Natural-language research query |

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
  "sources": [{"tool": "get_latest_quote", "symbol": "RELIANCE"}],
  "model": "claude-sonnet-4-20250514"
}
```

When `ANTHROPIC_API_KEY` is unset, the agent runs in **local mode** using deterministic tool execution (no external LLM call).

## TradingView Companion Test Mode (local only)

Enabled when `COMPANION_TEST_MODE=true` (default). No broker integration. No order execution.
Uses Pure Trade OHLCV/quotes (often synthetic seed locally) plus an official TradingView widget in the dashboard.

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/companion/status` | Whether companion mode is enabled + agent roles |
| POST | `/api/v1/companion/analyze` | Pure Trade Core only (technicals; stocks & indices) |
| POST | `/api/v1/companion/intelligence` | Dual-agent: Core + Gemini research + agreement + trade mgmt + breadth |
| GET | `/api/v1/companion/predictions` | Prediction log |
| POST | `/api/v1/companion/predictions` | Save a prediction for later outcome review |
| PATCH | `/api/v1/companion/predictions/{id}` | Update outcome (`hit_target`, `hit_stop`, …) |

Index universe (first-class): `NIFTY`, `BANKNIFTY`, `FINNIFTY`, `MIDCPNIFTY`, `SENSEX`, `BANKEX`, `INDIAVIX`.  
Gemini never overwrites Pure Trade technical calculations. No broker / order execution.

Dashboard: **Intelligence Terminal** at `http://127.0.0.1:5173/`.

## Error Format

```json
{
  "detail": "Human-readable error message"
}
```

HTTP status codes: `400` validation, `404` not found, `503` dependency unavailable.
