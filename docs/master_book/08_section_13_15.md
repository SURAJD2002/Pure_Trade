<!-- PART: 08 -->

# Section 13 — Development Roadmap

## 13.1 Phase model

Pure Trade ships in **gated phases**. A phase is complete only when:

1. Scope features are implemented.  
2. Tests pass for the new surface.  
3. Docs/diagrams updated.  
4. Exit report exists under `docs/phases/` (for formal phases).  
5. Founder **approves** before the next phase starts.

## 13.2 Completed phases

| Phase | Name | Status | Highlights |
|-------|------|--------|------------|
| **0** | Initialization + Audit | **Complete** | Import MVP → Pure Trade identity; `PROJECT_AUDIT.md` |
| **1** | Platform Foundation | **Complete** | Redis foundation, HUD messaging fix, GitHub Actions CI, expanded offline tests, architecture/API/schema docs |

Phase 1 intentionally excluded: Flutter, MCP, RAG, live feeds, portfolio APIs, risk engines.

## 13.3 Current phase

**Between Phase 1 and Phase 2.**

- Full-stack verification: **GREEN** (2026-08-05) on native Homebrew stack.  
- Phase 2 **not started** — waiting for explicit approval.  
- Git commit of verification fixes may also be awaiting approval (see verification doc).

## 13.4 Future phases

| Phase | Name | Scope (summary) |
|-------|------|-----------------|
| **2** | Market Data Plane | Ingest adapters (licensed/delayed), tick pipeline hardening, Redis quote cache, stream improvements |
| **3** | Identity & Portfolio Intelligence | Auth, portfolio CRUD, positions, MTM/PnL APIs + UI |
| **4** | MCP + RAG Research | MCP tool servers, vector retrieval over filings/notes, stronger evidence |
| **5** | Risk & Company Intelligence | Risk metrics, fundamentals, corporate actions |
| **6** | Macro + Flutter + Hardening | Macro datasets, mobile client, observability, security hardening |

## 13.5 Estimated roadmap

| Horizon | Outcome | Confidence |
|---------|---------|------------|
| Near term | Phase 2 ingest interfaces + safer streaming/cache | Medium — blocked on licensing + approval |
| ~4–6 months | Credible v1 FIOS (through Phase 6 slice) | Medium — depends on feed licensing, team capacity, Docker/CI maturity |
| After v1 | Enterprise packaging, API monetization, options intelligence | Low–medium |

## 13.6 Dependency graph

```
Phase 1 foundation ──► Phase 2 market plane ──► Phase 3 identity/portfolio
                              │                         │
                              └──────────► Phase 4 MCP/RAG
                                                │
                              Phase 3 ──────────► Phase 5 risk/company
                                                │
                              Phase 5 ──────────► Phase 6 macro/Flutter/hardening
```

Live market data (Phase 2) unlocks trustworthy Pro positioning. Portfolio (Phase 3) unlocks Risk (Phase 5). RAG (Phase 4) can partially proceed in parallel once market tools are stable.

---

# Section 14 — Current Project Status

## 14.1 Verification snapshot (authoritative for runtime)

From `FULL_STACK_VERIFICATION.md` (2026-08-05):

| Component | Status |
|-----------|--------|
| React Dashboard | GREEN |
| FastAPI Gateway | GREEN |
| Swagger | GREEN |
| PostgreSQL | GREEN |
| ClickHouse | GREEN (native) |
| Redis | GREEN |
| Seed data | GREEN |
| Quotes / OHLCV / VWAP / Research / WS | GREEN |
| Extension package | GREEN (manual live HUD) |
| Tests | **20 passed**, ruff clean |
| Docker Desktop | Not installed (native path used) |

![Dashboard GREEN](../live/green-dashboard.png)

![API docs GREEN](../live/green-docs.png)

## 14.2 What's complete

- Product rebrand to Pure Trade  
- Gateway market + symbols + research + health + WS  
- Dashboard watchlist + research UI  
- Chrome HUD with Phase 1 messaging fix  
- Redis client + health/ready integration  
- CI workflows for gateway, dashboard, extension  
- Seed script for synthetic demo universe  
- Compose file for containerized path  
- Phase docs + architecture/API/schema docs  
- This Master Book v1.0  

## 14.3 What's pending

| Item | Notes |
|------|-------|
| Phase 2 approval | Required before ingest work |
| Live NSE/BSE feed | Not present |
| Auth | Schema only |
| Portfolio APIs/UI | Schema only |
| OHLCV charts in UI | API exists |
| Flutter / MCP / RAG | Not started |
| Risk / Company / Macro modules | Not started |
| Observability stack | Missing |
| Docker Desktop on verify host | Optional if native stack maintained |
| Extension live HUD check | Manual |
| Commit of CH client fixes | Awaiting approval per verification note |

## 14.4 Known limitations

1. Market data is **synthetic** until Phase 2.  
2. WebSocket is **poll-based**, not exchange push.  
3. Redis not yet used for quote caching.  
4. No authentication on gateway.  
5. Timescale unused.  
6. Dashboard is a single page without portfolios/charts.  
7. Extension symbol detector is hard-coded.  
8. Local Python may be 3.14 vs Docker 3.12.  

## 14.5 Technical debt register

| ID | Severity | Item | State |
|----|----------|------|-------|
| TD-01 | High | Extension messaging wrong direction | **Mitigated in Phase 1** |
| TD-02 | High | No live market feed | Open |
| TD-03 | High/ops | Docker missing on host | Open (workaround: native) |
| TD-04 | Medium | Portfolio schema ahead of APIs | Open |
| TD-05 | Medium | WS poll not push | Open |
| TD-06 | Medium | CI lacks service containers | Open |
| TD-07 | Medium | Dashboard missing charts/auth/portfolios | Open |
| TD-08 | Medium | ClickHouse init/upgrade path | Open |
| TD-09 | Low | Hard-coded extension symbols | Open |
| TD-10 | Low | npm audit transitive issues | Open |
| TD-11 | Low | Python 3.14 vs 3.12 mismatch | Open |
| TD-12 | Process | Engineering rules not fully CI-enforced | Open |

## 14.6 Honest product readiness statement

Pure Trade **v0.1.0** is a **working Financial Intelligence MVP loop** (symbols → ticks → quotes/VWAP/OHLCV → research → web + HUD) on seeded data.

It is **not** yet a production market data platform, not a portfolio product, and not an enterprise AI research terminal.

---

# Section 15 — Engineering Rules

## 15.1 Coding standards

1. Match existing module style; no drive-by refactors.  
2. Routers thin; business logic in services/db layers.  
3. Type hints in new Python; TypeScript strictness as configured.  
4. Ruff must pass for gateway changes.  
5. No secrets in git; use `.env` (never commit real keys).  
6. Parameterized SQL only.  
7. Product identity: reject trading-bot / signal / prediction framing in UI copy and agent prompts.

## 15.2 Git workflow

| Rule | Detail |
|------|--------|
| Branch used | `production-release` (current working branch historically) |
| Commit | Only with explicit founder/user approval |
| Push | Only with separate explicit approval |
| Phase gate | No Phase N+1 without approval after Phase N exit |
| Messages | Prefer why over what; concise |

## 15.3 Testing strategy

| Layer | Tool | Expectation |
|-------|------|-------------|
| Unit / offline | pytest | Validation and mocked paths always run in CI |
| Integration | pytest + live deps | Skip cleanly when `/health/ready` degraded |
| Lint | ruff | CI gate |
| Dashboard | `npm run build` | CI gate |
| Extension | manifest parse + `node --check` | CI gate |

**Current count:** 20 tests passing under GREEN stack.

Every new module must add tests for its happy path and key validation errors.

## 15.4 Approval process

```
Propose phase scope
    → Implement
    → Tests + docs + migrations
    → Phase exit artifacts
    → Founder review
    → Explicit approval
    → Next phase may start
```

Also requires approval for: git commit, git push, large disk deletions outside agreed safe lists, starting Phase 2+.

## 15.5 Documentation process

| Change type | Required docs |
|-------------|----------------|
| New API | `docs/api/README.md` + this Master Book §7 |
| Schema change | migration file + `docs/schema/README.md` + §6 |
| Architecture change | `docs/architecture.md` + §5 |
| Phase completion | `docs/phases/phase-N-*.md` |
| Verification | `FULL_STACK_VERIFICATION.md` or successor |
| Product identity change | §1–§2 of this book |

## 15.6 Definition of Done (feature)

1. Code complete behind clear status (Implemented).  
2. Migration if needed.  
3. Tests added/updated.  
4. Docs updated.  
5. Manual or automated verification note when touching runtime paths.  
6. No undeclared scope creep into later phases.
