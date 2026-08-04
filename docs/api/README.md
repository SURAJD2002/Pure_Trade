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
| GET | `/api/v1/symbols` | List symbols (optional `?exchange=NSE`) |
| GET | `/api/v1/symbols/{symbol}` | Symbol detail |

## Market Data

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/quotes/{symbol}` | Latest quote for symbol |
| GET | `/api/v1/quotes` | Latest quotes for multiple symbols (`?symbols=RELIANCE,TCS`) |
| GET | `/api/v1/ohlcv/{symbol}` | OHLCV bars (`?interval=1m&limit=100`) |
| GET | `/api/v1/analytics/{symbol}/vwap` | Session VWAP (`?window=session`) |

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

## Error Format

```json
{
  "detail": "Human-readable error message"
}
```

HTTP status codes: `400` validation, `404` not found, `503` dependency unavailable.
