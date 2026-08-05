<!-- PART: 07 -->

# Section 10 — Chrome Extension

## 10.1 Purpose

The **Pure Trade HUD** puts gateway-backed LTP, VWAP, bid, and ask on pages where analysts already work — TradingView, NSE, and BSE — without replacing those sites.

**Path:** `extension/chrome-hud/`  
**Manifest version:** MV3  
**Extension version:** `0.1.0`

## 10.2 Files

| File | Role |
|------|------|
| `manifest.json` | Permissions, content scripts, service worker |
| `background.js` | Poll API, broadcast metrics, config |
| `content.js` | Detect symbol, render overlay, port bridge |
| `popup.html` / `popup.js` | Configure `apiBase` + symbols |

## 10.3 Permissions

| Permission / host | Why |
|-------------------|-----|
| `storage` | Persist apiBase + symbols (`chrome.storage.sync`) |
| `tabs` | `tabs.sendMessage` delivery to content scripts |
| `http://localhost:8000/*` | Local gateway |
| TradingView / NSE / BSE host patterns | Content script injection targets |

## 10.4 Message flow

```
+----------------+  save config   +---------------------+
|  Popup UI      |--------------->| chrome.storage.sync |
+-------+--------+                +----------+----------+
        | GET_CONFIG                          | onChanged
        v                                     v
+------------------------------------------------------+
| background.js service worker                         |
|  poll GET {apiBase}/api/v1/quotes every 1.5s         |
+---------------+----------------------+---------------+
                |                      |
                | port postMessage     | tabs.sendMessage
                v                      v
        UI_CONTEXT_BRIDGE        content script tabs
                |
                v
        content.js overlay #platform-hud-overlay
        (LTP, VWAP, bid, ask)
```

Message type for metrics: `QUANT_METRICS_UPDATE`.

Phase 1 fixed an earlier defect where background used the wrong messaging direction for content scripts (TD-01 mitigated).

## 10.5 Symbol detection

Content script matches page title/body/URL against a hard-coded universe of ~10 liquid NSE names (same family as seed list). Detection can send `SET_SYMBOLS` back to background.

**Limitation (TD-09):** Hard-coded detector does not cover the full symbol master dynamically.

## 10.6 Security model

| Control | Detail |
|---------|--------|
| Host allowlist | Only declared hosts get content scripts |
| API base configurable | Default `http://localhost:8000` |
| No order capability | Overlay is display-only |
| No broad `<all_urls>` | Avoids unnecessary page access |
| CORS on gateway | Must allow `chrome-extension://*` origins when calling from extension contexts that need it |

## 10.7 Operator instructions

1. Start gateway on `:8000` with healthy deps.  
2. Chrome → Extensions → Load unpacked → select `extension/chrome-hud/`.  
3. Open popup → confirm API base + symbols.  
4. Open TradingView chart for a known symbol.  
5. Confirm overlay updates ~1.5s.

Package validation (manifest JSON + JS syntax) is **GREEN**; live overlay remains a manual check.

## 10.8 Future extension work (**Roadmap**)

- Subscribe to WebSocket instead of REST poll  
- Dynamic symbol list from `/api/v1/symbols`  
- Auth headers when API keys exist  
- Optional research mini-panel  

---

# Section 11 — Business Model

> This section is a **strategy proposal**, not a claim of live revenue or launched billing.

## 11.1 Target customers

| Segment | Need | Fit |
|---------|------|-----|
| Advanced retail / serious self-directed | HUD + research + later portfolio intel | Product-led subscription |
| Prop / small research desks | Shared gateway, APIs, evidence trails | Team / enterprise seats |
| Indie quant builders | Market + research APIs | API plan |
| Educators / communities | Teaching intelligence workflows (not tips) | Seat bundles |
| Fintech partners | Embedded intelligence widgets/API | Licensing |

**Non-customers by design:** users seeking auto-trading bots or tip channels.

## 11.2 Value metric

Bill against **intelligence utility**, not trades executed:

- Seats  
- Research queries / tool calls  
- API rate tiers  
- Optional premium data packs (when licensed)

## 11.3 Pricing strategy (proposed)

| Tier | Who | Includes (target) |
|------|-----|-------------------|
| **Free / Local** | Builders | Self-host OSS core; local research mode |
| **Pro** | Individuals | Hosted dashboard, HUD, higher research limits, Claude mode |
| **Team** | Desks | Shared workspaces, audit exports, SSO later |
| **Enterprise** | Institutions | VPC/on-prem, SLA, custom data connectors, procurement |
| **API** | Developers | Metered market/research API keys |

Exact INR/USD numbers are intentionally unset until packaging and data licensing costs are known.

## 11.4 Subscription model

- Monthly / annual seats for Pro/Team  
- Fair-use research quotas with soft then hard limits  
- Clear labeling when answers use local vs frontier models (cost transparency)

## 11.5 Enterprise model

- Contracted seats + platform fee  
- Optional dedicated ClickHouse/Postgres  
- Data processing agreements  
- Feature flags for MCP/RAG modules  
- Priority support and onboarding

## 11.6 API model

- Key-authenticated `/api/v1/*`  
- Separate quotas for quotes vs research  
- WebSocket connection limits  
- Sandbox with synthetic seed data for prospects

## 11.7 Future licensing

- Licensed delayed NSE/BSE feeds as add-on  
- Partner redistribution of Pure Trade HUD for broker education wings (intelligence-only)  
- White-label research panel for non-competing platforms

## 11.8 Revenue strategy principles

1. Never monetize by selling opaque “signals” as the core SKU.  
2. Keep self-host path credible (trust + adoption).  
3. Align gross margin with LLM spend (pass-through or included buckets).  
4. Data licensing costs must be modeled before promising live ticks in Pro.  
5. Enterprise closes only after Phase 2–3 credibility (live data + identity/portfolio).

---

# Section 12 — Technology Stack

## 12.1 Stack table

| Layer | Choice | Status |
|-------|--------|--------|
| Gateway language | Python ≥3.12 (local verified on 3.14) | Implemented |
| API framework | FastAPI + Uvicorn | Implemented |
| Dashboard | React 18 + TypeScript + Vite 5 | Implemented |
| Extension | Chrome MV3 (vanilla JS) | Implemented |
| OLTP / metadata | PostgreSQL 16 | Implemented |
| Analytics OLAP | ClickHouse | Implemented |
| Cache | Redis 7 | Foundation implemented |
| AI | Anthropic Claude tool use + local fallback | Implemented |
| Containers | Docker Compose | Present; Docker Desktop missing on verify host |
| Mobile | Flutter | Roadmap |
| Agent protocol | MCP | Roadmap |
| Retrieval | RAG / vector DB | Roadmap |
| CI | GitHub Actions | Implemented |

## 12.2 Why each technology

### FastAPI

- Native OpenAPI / Swagger for handbook-grade API docs  
- Async-friendly WebSocket support  
- Strong Pydantic validation culture  

**Alternatives:** Django/DRF (heavier), Flask (more glue), Go Fiber (faster but slower AI ecosystem iteration).  
**Trade-off:** Python GIL vs productivity for AI tooling — acceptable for gateway MVP.

### PostgreSQL

- Relational integrity for symbols/portfolios/research  
- Ubiquitous ops knowledge  

**Alternatives:** MySQL, Cockroach.  
**Trade-off:** Timescale declared early but unused — simplify later if still unused.

### ClickHouse

- Designed for append-heavy ticks and fast aggregates  
- Materialized views for OHLCV  

**Alternatives:** Timescale only, Druid, BigQuery.  
**Trade-off:** Operational complexity vs Postgres-only — justified by tick volume ambitions.

### Redis

- Low-latency cache and future pub/sub fan-out  

**Alternatives:** In-process cache (not multi-instance safe), NATS.  
**Trade-off:** Extra moving part early — Phase 1 added it as foundation before heavy use.

### React + Vite

- Fast DX, typed UI, huge hiring pool  

**Alternatives:** Next.js (SSR not required yet), SvelteKit.  
**Trade-off:** SPA simplicity vs SEO — fine for authenticated app later.

### Chrome MV3

- Meets users on TradingView  

**Alternatives:** Bookmarklet, Electron overlay.  
**Trade-off:** Extension review + permission constraints.

### Anthropic Claude

- Reliable tool-use patterns for research agents  

**Alternatives:** OpenAI, local LLMs.  
**Trade-off:** Cost/vendor — mitigated by local deterministic mode.

### Flutter (**Roadmap**)

- One codebase for iOS/Android for intelligence client  

**Alternatives:** React Native, native Kotlin/Swift.  

## 12.3 Cross-cutting trade-offs

| Decision | Benefit | Cost |
|----------|---------|------|
| Split Postgres/ClickHouse | Right store for each workload | Dual ops |
| WS poll of latest | Simple MVP streaming | Not true push (TD-05) |
| Synthetic seed | Full demos without licenses | Must not be mistaken for live market |
| Schema ahead of portfolio APIs | Faster Phase 3 start | Drift risk (TD-04) |
| Native Homebrew verify path | Unblocked without Docker Desktop | Docs must mention two run paths |

## 12.4 Version pins (indicative)

| Component | Pin / image notes |
|-----------|-------------------|
| Gateway Dockerfile | `python:3.12-slim` |
| Compose Postgres | `timescale/timescaledb:latest-pg16` |
| Compose ClickHouse | `clickhouse/clickhouse-server:24.3` |
| Compose Redis | `redis:7.4-alpine` |
| Dashboard Node CI | Node 20 |
| ClickHouse native verify | Homebrew cask build `26.7.x` family |
