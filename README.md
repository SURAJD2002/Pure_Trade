# Pure Trade

**AI-Powered Financial Intelligence Platform**

Institutional-grade Financial Intelligence Operating System for NSE/BSE markets.

## What this is

- Financial Intelligence
- AI Research
- Market Analytics
- Portfolio Intelligence
- Risk Intelligence
- Company Intelligence
- Macro Intelligence

## What this is not

- A trading bot
- A signal-selling platform
- A prediction engine
- A simple option chain viewer

## Architecture (current)

| Layer | Technology |
|-------|------------|
| Frontend | React (Vite), Chrome Extension MV3 |
| Backend | FastAPI |
| Databases | PostgreSQL + TimescaleDB, ClickHouse |
| Cache | Redis |
| AI | Claude (optional) with local deterministic fallback |

Target stack (see `PROJECT_AUDIT.md`): Flutter, Redis, MCP, RAG.

## Quick start

### 1. Environment

```bash
cp .env.example .env
```

### 2. Databases

Requires Docker Desktop (or compatible runtime):

```bash
docker compose -f infra/docker-compose.yml up -d postgres clickhouse redis
```

### 3. Seed development data

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r scripts/requirements.txt
pip install -e "services/gateway[dev]"
python scripts/seed_dev_data.py --ticks 120
```

### 4. API gateway

```bash
cd services/gateway
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: http://localhost:8000/docs

### 5. React dashboard

```bash
cd dashboard
npm install
npm run build
npm run dev
```

Dashboard: http://localhost:5173

### 6. Chrome extension

1. Open `chrome://extensions`
2. Enable **Developer mode**
3. **Load unpacked** → `extension/chrome-hud/`

## Tests

```bash
cd services/gateway
pytest -v
```

## Documentation

- [Architecture](docs/architecture.md)
- [API reference](docs/api/README.md)
- [Project audit](PROJECT_AUDIT.md)

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_*` | see `.env.example` | PostgreSQL connection |
| `CLICKHOUSE_*` | see `.env.example` | ClickHouse connection |
| `REDIS_*` | see `.env.example` | Redis connection |
| `ANTHROPIC_API_KEY` | empty | Enables Claude-powered research agent |
| `CORS_ORIGINS` | `http://localhost:5173` | Allowed browser origins |

When `ANTHROPIC_API_KEY` is unset, the research agent runs in deterministic local mode using live market tools.
