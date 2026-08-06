# Pure Trade — Live Test Report

**Mode:** LIVE TEST MODE only  
**Date:** 2026-08-06  
**Result:** **READY FOR MANUAL TESTING**  
**Commit / push:** none (per instructions)  
**Phase 2:** not started  

---

## System Status

| Check | Status |
|-------|--------|
| PostgreSQL | **UP** |
| Redis | **UP** |
| ClickHouse | **UP** |
| FastAPI Gateway | **UP** |
| React Dashboard | **UP** |
| `/health` | **GREEN** — all deps up |
| `/health/ready` | **GREEN** (`status=ok`) |
| Symbols | **OK** (10 NSE) |
| Quotes + VWAP | **OK** (today’s seeded session) |
| OHLCV | **OK** |
| Research | **OK** (local mode) |
| WebSocket `QUOTE_UPDATE` | **OK** |
| Chrome Extension package | **OK** (load unpacked manually) |

---

## Services

| Service | How running | Port |
|---------|-------------|------|
| PostgreSQL 16 | Homebrew (already up) | `5432` |
| Redis | Homebrew (already up) | `6379` |
| ClickHouse | Native cask binary + `.local/clickhouse/config.xml` | `8123` / `9000` |
| FastAPI | `uvicorn` with reload in `.venv` | `8000` |
| React (Vite) | `npm run dev` | `5173` |

---

## URLs

| Surface | URL |
|---------|-----|
| Dashboard | http://127.0.0.1:5173/ |
| API docs (Swagger) | http://127.0.0.1:8000/docs |
| Health | http://127.0.0.1:8000/health |
| Ready | http://127.0.0.1:8000/health/ready |

---

## Health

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

`/health/ready` → `"status": "ok"` (postgres + clickhouse + redis).

---

## Database

| Store | Data for today’s test |
|-------|------------------------|
| Postgres `symbols` | 10 NSE symbols |
| ClickHouse ticks | Re-seeded **1200 ticks for 2026-08-06 session** (plus prior day rows) |
| OHLCV 1m | Available via API |

**Important:** Market data is **synthetic development seed**, not a live NSE/BSE or broker feed. Use Pure Trade for research/observation UX; compare prices with your broker manually. Pure Trade will **not** place trades.

Seed command used:

```bash
cd /Users/surajkumar/Desktop/Pure_Trade
source .venv/bin/activate
python scripts/seed_dev_data.py --ticks 120
```

---

## API verification (today)

| Endpoint | Result | Notes |
|----------|--------|-------|
| `GET /api/v1/symbols?exchange=NSE` | PASS | 10 symbols |
| `GET /api/v1/quotes?symbols=RELIANCE,TCS` | PASS | LTP + session VWAP |
| `GET /api/v1/ohlcv/RELIANCE?interval=1m&limit=3` | PASS | Bars returned |
| `GET /api/v1/analytics/RELIANCE/vwap?window=session` | PASS | e.g. VWAP `2443.8210`, 120 ticks |
| `POST /api/v1/research/query` | PASS | Local VWAP comparison for RELIANCE vs TCS |

Sample quote (seeded):

| Symbol | LTP (seed) | Session VWAP (seed) |
|--------|------------|---------------------|
| RELIANCE | 2432.1854 | 2443.8210 |
| TCS | 3770.1970 | 3824.7861 |

---

## WebSocket

| Check | Result |
|-------|--------|
| Connect `ws://127.0.0.1:8000/ws/stream?symbols=RELIANCE,TCS` | PASS |
| `QUOTE_UPDATE` events | PASS — 2 updates received |
| Reconnect loop / errors | None observed in probe |

Note: stream emits only when quote payload **changes**. Seeded data is mostly static after connect, so you may see initial updates then quiet periods while status stays connected/Live.

---

## Dashboard

| Check | Result |
|-------|--------|
| Loads http://127.0.0.1:5173 | PASS (HTTP 200) |
| Vite proxy to gateway | PASS (`/api/v1/quotes` via :5173 → 200) |
| Watchlist / quotes / VWAP | PASS via API + proxy |
| Research | PASS via API |
| Screenshot | `docs/live/live-test-dashboard.png` |

Open the dashboard in your browser and confirm the stream pill shows **Live** after it connects.

---

## Chrome Extension

**Package path:** `/Users/surajkumar/Desktop/Pure_Trade/extension/chrome-hud`  
**Validation:** `manifest.json` OK; `node --check` passed for `background.js`, `content.js`, `popup.js`.

### Load / reload steps (exact)

1. Ensure gateway is up: http://127.0.0.1:8000/health  
2. Open Chrome → `chrome://extensions`  
3. Enable **Developer mode** (top right)  
4. Click **Load unpacked**  
5. Select folder:  
   `/Users/surajkumar/Desktop/Pure_Trade/extension/chrome-hud`  
6. Pin **Pure Trade HUD**  
7. Open the extension popup → set API base to `http://localhost:8000` (default) → save symbols if needed  
8. Open TradingView (or NSE/BSE) for a seeded name such as **RELIANCE** or **TCS**  
9. Confirm overlay shows **LTP / VWAP / bid / ask**

If already loaded from an earlier session: click **Reload** on the extension card, then hard-refresh the TradingView tab.

---

## Bug fixed for today’s session (minimal)

| Issue | Impact | Fix |
|-------|--------|-----|
| Session VWAP SQL `sum(price*vol)/sum(vol)` → division by zero when **no ticks for today** | Quotes, VWAP, research, WS all 500’d (seed was from 2026-08-05) | Use `nullIf(sum(volume),0)` and treat null VWAP as empty; **re-seeded** ticks for 2026-08-06 |

No architecture changes. No Phase 2. No commit.

---

## Known Issues

1. **Not live market data** — synthetic seed only; broker comparison must be manual.  
2. **Anthropic local-mode** — research works without API key; Claude mode needs `ANTHROPIC_API_KEY`.  
3. **WebSocket is poll-of-latest** — not exchange push; quiet when values unchanged.  
4. **Docker Desktop** — not required; native Homebrew stack in use.  
5. **Extension HUD** — requires manual Chrome load/reload.  
6. Untracked runtime dir `.local/` remains local ClickHouse data (not part of this test report workflow).

---

## Today’s testing checklist (for you)

Use Pure Trade for **research / observation / analytics only**. Place any trade **only in your broker**.

- [ ] Open http://127.0.0.1:5173 — dashboard loads  
- [ ] Watchlist shows NSE names with LTP + VWAP  
- [ ] Stream status shows **Live**  
- [ ] Run a research query in the UI (e.g. compare RELIANCE vs TCS VWAP)  
- [ ] Open http://127.0.0.1:8000/docs — poke quotes/OHLCV if useful  
- [ ] Load Chrome HUD and confirm overlay on TradingView  
- [ ] Manually compare a name’s LTP/VWAP narrative with your broker screen  
- [ ] If you place **one** broker trade: do it in the broker only; do not expect Pure Trade to execute  

---

## End condition

All required end conditions are **TRUE**:

- Dashboard running  
- Backend running  
- ClickHouse running  
- Redis running  
- PostgreSQL running  
- Quotes visible  
- Research working  
- WebSocket working  
- Extension ready (package validated; load steps above)

**Stopped. Waiting for your testing feedback.**
