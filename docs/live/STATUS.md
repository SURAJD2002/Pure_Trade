# Live Development Status — App Running

**Mode:** LIVE DEVELOPMENT  
**Time:** 2026-08-05 ~03:20 IST  
**Phase 2:** Not started (waiting until you see the app)

## Working URLs (open now)

| Service | URL | Status |
|---------|-----|--------|
| React Dashboard | http://127.0.0.1:5173/ | **RUNNING** (HTTP 200) |
| FastAPI Gateway | http://127.0.0.1:8000/ | **RUNNING** |
| API Docs (Swagger) | http://127.0.0.1:8000/docs | **RUNNING** (HTTP 200) |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json | **RUNNING** |
| Health | http://127.0.0.1:8000/health | **RUNNING** — deps down |

## Screenshots

- `docs/live/dashboard.png` — Pure Trade UI (watchlist empty, stream offline, Internal Server Error from missing ClickHouse)
- `docs/live/api-docs.png` — Swagger UI for Pure Trade Gateway 0.1.0

## Live health payload

```json
{
  "status": "ok",
  "version": "0.1.0",
  "dependencies": {
    "postgres": "down",
    "clickhouse": "down",
    "redis": "down",
    "anthropic": "local-mode"
  }
}
```

`/health/ready` → `degraded` (all three data stores down).

## Component checklist

| Component | Result | Notes |
|-----------|--------|-------|
| FastAPI Gateway | ✅ Running | uvicorn on :8000 |
| React Dashboard | ✅ Running | Vite on :5173 |
| API Docs | ✅ Running | Swagger loaded |
| Chrome Extension | ⚠️ Manual | Load unpacked from `extension/chrome-hud/` in `chrome://extensions` |
| PostgreSQL | ❌ Not running | No Docker / no local Postgres |
| ClickHouse | ❌ Not running | Quotes API returns **500** without it |
| Redis | ❌ Not running | Reported `down` in health |

## Blockers — install this

**Required for full stack:** [Docker Desktop for Mac](https://www.docker.com/products/docker-desktop/)

Why: Postgres (TimescaleDB), ClickHouse, and Redis are defined in `infra/docker-compose.yml`. None are installed as native services on this machine (`docker`, `psql`, `redis-server`, ClickHouse binaries all missing).

### Exact next command (after Docker Desktop is installed & running)

```bash
cd /Users/surajkumar/Desktop/Pure_Trade
cp -n .env.example .env
docker compose -f infra/docker-compose.yml up -d postgres clickhouse redis
# wait until healthy, then:
source .venv/bin/activate
pip install -e "services/gateway[dev]"
python scripts/seed_dev_data.py --ticks 120
# gateway + dashboard are already running; refresh http://127.0.0.1:5173/
```

If gateway was stopped, restart with:

```bash
cd /Users/surajkumar/Desktop/Pure_Trade
source .venv/bin/activate
cd services/gateway && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

```bash
cd /Users/surajkumar/Desktop/Pure_Trade/dashboard && npm run dev -- --host 127.0.0.1 --port 5173
```

### Chrome extension (manual)

1. Open `chrome://extensions`
2. Enable Developer mode
3. Load unpacked → `/Users/surajkumar/Desktop/Pure_Trade/extension/chrome-hud`

## What you should see right now

1. Dashboard shell with Pure Trade branding (quotes empty until ClickHouse is up)
2. Swagger docs with health / symbols / market / research endpoints
3. Errors on quotes until Docker data plane is up — expected

## Git checkpoint

Commit pending for live screenshots + this status file (see repo log after agent commits).
