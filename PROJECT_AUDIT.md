# Pure Trade — Project Audit

**Date:** 2026-08-05  
**Repository:** `SURAJD2002/Pure_Trade`  
**Baseline:** Initialized from Trading Genius MVP  
**Auditor:** Cursor agent (execution mode)

---

## 1. Verification Results

| Check | Result | Notes |
|-------|--------|-------|
| Source import from Trading Genius | **PASS** | Synced into this repo; rebranded to Pure Trade |
| Python gateway install | **PASS** | Editable install `pure-trade-gateway` on Python 3.14.4 |
| Unit / offline tests | **PASS** | `4 passed, 6 skipped` (skips require live DBs) |
| Dashboard `npm run build` | **PASS** | TypeScript + Vite production build succeeded |
| Extension package validity | **PASS** | Manifest JSON valid; background/content/popup JS parse OK |
| Docker Compose | **BLOCKED** | Docker runtime not installed on this machine |
| Database (Postgres / ClickHouse) | **BLOCKED** | Depends on Docker |
| Live API against DBs | **BLOCKED** | Depends on Docker |
| Integration tests | **SKIPPED** | Health readiness gate; no DB containers |

### Test command output (gateway)

```
4 passed, 6 skipped, 1 warning in ~60s
```

Skipped: market, symbols, research API integration tests (require healthy Postgres + ClickHouse).

### Host environment blockers

1. **Docker Desktop / engine missing** — `/usr/local/bin/docker` absent; Compose cannot run.
2. **Python 3.14** — works for current deps; production Dockerfile pins **3.12**. Prefer aligning local toolchain to 3.12 for parity.
3. **npm audit** — 3 vulnerabilities reported in dashboard transitive deps (moderate/high); address in hardening phase.

---

## 2. Current Architecture

### Product identity

| Field | Value |
|-------|-------|
| Name | Pure Trade |
| Tagline | AI-Powered Financial Intelligence Platform |
| Mission | Institutional-grade Financial Intelligence Operating System |

### Runtime topology (as implemented)

```
                    ┌─────────────────────┐
                    │  React Dashboard    │
                    │  (Vite / TS)        │
                    └──────────┬──────────┘
                               │ REST + WS
┌──────────────────┐           │           ┌─────────────────────┐
│ Chrome MV3 HUD   │───────────┼──────────►│ FastAPI Gateway     │
└──────────────────┘           │           │  /health            │
                               │           │  /api/v1/symbols    │
┌──────────────────┐           │           │  /api/v1/quotes     │
│ seed_dev_data.py │──ticks───►│           │  /api/v1/ohlcv      │
│ (local only)     │──symbols─►│           │  /api/v1/analytics  │
└──────────────────┘           │           │  /api/v1/research   │
                               │           │  /ws/stream         │
                               │           └──────────┬──────────┘
                               │                      │
                    ┌──────────▼──────────┐  ┌────────▼─────────┐
                    │ PostgreSQL 16       │  │ ClickHouse 24.3  │
                    │ + TimescaleDB       │  │ ticks + ohlcv_1m │
                    └─────────────────────┘  └──────────────────┘
```

### Repository layout

```
Pure_Trade/
├── dashboard/                 React SPA
├── docs/                      Architecture + API reference
├── extension/chrome-hud/      Chrome MV3
├── infra/docker-compose.yml   Postgres, ClickHouse, gateway
├── schemas/
│   ├── postgres/migrations/   001–004
│   └── clickhouse/init/       ticks + OHLCV MV
├── scripts/                   Local seed (synthetic ticks)
├── services/gateway/          FastAPI app + pytest
├── PROJECT_AUDIT.md           This document
└── README.md
```

### Implemented capabilities

| Capability | Status |
|------------|--------|
| Symbol master (Postgres) | Implemented (read APIs) |
| Latest quotes / multi-quote | Implemented (ClickHouse) |
| Session VWAP | Implemented |
| 1m OHLCV | Implemented (API; unused by UI) |
| WebSocket quote stream | Implemented (1s poll of latest ticks) |
| Research agent (local mode) | Implemented |
| Research agent (Claude) | Implemented when `ANTHROPIC_API_KEY` set |
| Research session persistence | Implemented |
| Dashboard watchlist + research | Implemented |
| Extension HUD overlay | Partial (messaging defect — see debt) |
| Dockerized gateway | Present in Compose |
| Auth / API keys | Schema only |
| Portfolios / positions | Schema only |
| Live NSE/BSE market ingest | Not present (seed only) |

---

## 3. Missing Modules (vs target architecture)

| Target module | Status | Gap |
|---------------|--------|-----|
| **Redis** cache / pub-sub | Missing | Not in Compose, config, or code |
| **Flutter** client | Missing | No `mobile/` or Flutter project |
| **MCP** orchestration | Missing | No MCP server/client integration |
| **RAG** knowledge layer | Missing | No vector store, embeddings, or retrieval pipeline |
| Portfolio Intelligence APIs | Missing | Tables exist; no service/router/UI |
| Risk Intelligence | Missing | No models, metrics, or APIs |
| Company Intelligence | Missing | No fundamentals / filings / news store |
| Macro Intelligence | Missing | No macro series, calendars, or APIs |
| AuthN / AuthZ | Missing | `users.api_key_hash` unused |
| Market data ingest service | Missing | Only `scripts/seed_dev_data.py` |
| CI/CD | Missing | No GitHub Actions / equivalent |
| Migration runner | Partial | Init-on-first-boot volume mount only; no versioned migrate CLI for upgrades |
| Observability | Missing | No metrics, tracing, structured logging standard |

---

## 4. Technical Debt

| ID | Severity | Item |
|----|----------|------|
| TD-01 | **High** | Extension background uses `chrome.runtime.sendMessage` for quotes; content scripts need `chrome.tabs.sendMessage` (or port broadcast). HUD updates unreliable. |
| TD-02 | **High** | No live market feed — platform cannot operate without synthetic seed in local/dev. |
| TD-03 | **High** | Docker unavailable on current host — blocks full stack verification. |
| TD-04 | **Medium** | Portfolio/user schema ahead of product surface — dead tables invite drift. |
| TD-05 | **Medium** | WebSocket is poll-based, not push — fine for MVP, not institutional streaming. |
| TD-06 | **Medium** | Integration tests dominate API coverage; many routes untested without DBs. |
| TD-07 | **Medium** | Dashboard has no OHLCV charts, auth, or portfolio views despite APIs/schema. |
| TD-08 | **Medium** | ClickHouse init via `/docker-entrypoint-initdb.d` — verify reliability on image upgrades. |
| TD-09 | **Low** | Hard-coded 10-symbol regex in extension. |
| TD-10 | **Low** | npm transitive vulnerabilities in dashboard lockfile. |
| TD-11 | **Low** | Local Python 3.14 vs Dockerfile 3.12 mismatch. |
| TD-12 | **Process** | Engineering rules (tests/docs/migrations per module) not yet enforced by CI. |

---

## 5. Priority List

1. **Unblock runtime** — Install Docker; verify Compose, migrations, seed, gateway, dashboard end-to-end.
2. **Phase 1 — Platform Foundation** — Redis, extension fix, CI, resilient health, stronger offline tests, docs/schema baselines.
3. **Phase 2 — Market Data Plane** — Real ingest adapters (delayed/official sources as licensed), tick pipeline, stream hardening.
4. **Phase 3 — Identity & Portfolio Intelligence** — Auth, portfolio CRUD, positions, P&amp;L analytics APIs + UI.
5. **Phase 4 — AI Research Platform** — MCP tool servers, RAG over filings/research notes, evidence citations.
6. **Phase 5 — Risk & Company Intelligence** — Risk metrics, fundamentals, corporate actions.
7. **Phase 6 — Macro Intelligence + Flutter** — Macro datasets, mobile client, production hardening.

---

## 6. Recommended Implementation Order

### Phase 0 — Initialization (this deliverable) ✅

- Import MVP → Pure Trade identity
- Verify builds/tests possible without Docker
- Produce this audit

### Phase 1 — Platform Foundation (next)

Scope (complete before Phase 2):

1. Fix Chrome HUD quote delivery (`tabs.sendMessage` + tests/docs)
2. Add **Redis** to Compose, settings, health dependencies, thin client wrapper
3. Add GitHub Actions CI (lint + unit tests + dashboard build)
4. Expand offline unit tests for validation/error paths (quotes query params, OHLCV interval)
5. Document architecture diagram + schema snapshot updates
6. Phase exit package: Technical Report, Architecture Diagram, API Docs, Database Schema, Test Report, Git Commit

**Out of scope for Phase 1:** Flutter, MCP, RAG, live exchange feeds, portfolio APIs, risk engines.

### Later phases

Follow priority list §5. One phase fully complete (artifacts + commit + approval) before the next.

---

## 7. Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| No Docker on build host | Certain (now) | Cannot validate DB/API integration | Install Docker Desktop; add CI with service containers |
| Regulatory / data licensing for NSE/BSE feeds | High | Blocks production market plane | Design ingest behind interfaces; start with licensed delayed data |
| Scope creep into trading/execution | Medium | Dilutes FIOS mission | Enforce product identity rules in review |
| Schema without APIs (portfolios) | Medium | Migration debt | Either wire Phase 3 early or freeze unused tables |
| AI cost / hallucination | Medium | Trust erosion | Evidence-first research; RAG citations; local mode for CI |
| Single gateway monolith growth | Medium | Harder modularity | Keep routers thin; extract services before Phase 4 |
| Extension MV3 messaging fragility | High | Broken HUD | Fix in Phase 1 |

---

## 8. Estimated Completion

Assumes one focused engineer + CI + Docker available. Calendar estimates are order-of-magnitude.

| Phase | Scope | Estimate |
|-------|-------|----------|
| Phase 0 | Init + audit | **Done** |
| Phase 1 | Foundation (Redis, CI, extension fix, tests/docs) | **3–5 days** |
| Phase 2 | Market data plane | **2–4 weeks** |
| Phase 3 | Auth + portfolio intelligence | **2–3 weeks** |
| Phase 4 | MCP + RAG research platform | **3–5 weeks** |
| Phase 5 | Risk + company intelligence | **3–4 weeks** |
| Phase 6 | Macro + Flutter + production hardening | **4–6 weeks** |
| **Total to v1 FIOS** | Modular open-source platform | **~4–6 months** |

Confidence: **medium** — heavily dependent on market-data licensing and Docker/CI availability.

---

## 9. Phase Gate

| Gate | Status |
|------|--------|
| Canonical repo = Pure Trade | ✅ |
| MVP code present & rebranded | ✅ |
| Build/dashboard/extension verified | ✅ |
| Tests run (offline) | ✅ |
| Docker/DB/API live verified | ❌ Blocked (install Docker) |
| PROJECT_AUDIT.md | ✅ |
| Phase 1 — Platform Foundation | ✅ Complete — awaiting approval for Phase 2 |
| Ready for Phase 2 | ⏳ Waiting for approval |

**Phase 1 delivered:** Redis, extension HUD messaging fix, CI, expanded offline tests, docs/schema/API updates.

**Do not start Phase 2** until explicit approval.
