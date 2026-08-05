<!-- PART: 09 -->

# Section 16 — Future Vision

## 16.1 Three-year vision

By year three, Pure Trade should be a credible **Financial Intelligence OS** for Indian markets with:

1. **Licensed market data plane** feeding ClickHouse continuously.  
2. **Identity + portfolio intelligence** used daily by Pro/Team customers.  
3. **MCP-separated tool servers** and **RAG-cited** company research.  
4. **Risk module** that explains concentration and scenarios without pretending to be a broker.  
5. **Flutter client** for on-the-go watchlist + alerts + research.  
6. **HUD** that feels native on charting sites.  
7. **API business** for builders who want intelligence primitives.

Organizationally: a small product-engineering team operating with phase discipline, strong evidence standards, and clear non-goals (no trading bot pivot).

## 16.2 Five-year vision

By year five, Pure Trade aims to be the default **intelligence layer above brokers and charting tools** for a meaningful share of serious Indian market participants:

- Multi-asset intelligence beyond cash equities (still intelligence-first).  
- Enterprise deployments with SSO, audit exports, VPC.  
- Partner ecosystem distributing HUD/research panels under license.  
- Macro + company + portfolio + options positioning in one evidence graph.  
- Internationalization option (other markets) only after India depth is excellent.

## 16.3 Expansion possibilities

| Expansion | Condition |
|-----------|-----------|
| Options intelligence | After solid cash equity ingest + data license |
| Commodities / FX intel | Separate market adapters; same OS pattern |
| Broker read-only holdings import | Strictly non-execution; user consent |
| Education SKUs | Curriculum around intelligence workflows |
| White-label research | Contracts that preserve evidence standards |

## 16.4 Enterprise roadmap

1. AuthN/Z + tenancy  
2. Audit log of research tool traces  
3. SLOs on quote freshness and API availability  
4. Private networking / on-prem Compose or K8s charts  
5. Procurement-friendly security docs  
6. Custom connectors for house research repositories (RAG)

## 16.5 What must remain true

Even at year five:

- Pure Trade is not the broker of record.  
- AI answers remain tool- and citation-backed.  
- Humans decide trades.  
- Marketing language stays subordinate to engineering truth.

---

# Section 17 — Appendix

## A. Repository & folder structure

```
Pure_Trade/
├── PURE_TRADE_MASTER_BOOK_v1.0.md          ← this book (assembled)
├── PURE_TRADE_MASTER_BOOK_v1.0.pdf
├── PROJECT_AUDIT.md
├── FULL_STACK_VERIFICATION.md
├── README.md
├── .env.example
├── .github/workflows/ci.yml
├── dashboard/                              React + Vite
│   └── src/   App.tsx, api.ts, styles.css
├── docs/
│   ├── architecture.md
│   ├── api/README.md
│   ├── schema/README.md
│   ├── phases/                             Phase 1 exit reports
│   ├── live/                               Screenshots + verify logs
│   └── master_book/                        Source parts for this book
├── extension/chrome-hud/                   MV3 HUD
├── infra/docker-compose.yml
├── schemas/
│   ├── postgres/migrations/                001–004
│   └── clickhouse/init/                    001_platform_data.sql
├── scripts/
│   ├── seed_dev_data.py
│   ├── requirements.txt
│   └── build_master_book.py
└── services/gateway/
    ├── app/   main, config, routers, db, services, models
    └── tests/
```

No `mobile/` Flutter tree yet.

## B. Glossary

| Term | Meaning |
|------|---------|
| FIOS | Financial Intelligence Operating System |
| LTP | Last trade price |
| VWAP | Volume-weighted average price |
| OHLCV | Open, High, Low, Close, Volume |
| OI | Open interest (options/futures) |
| HUD | Heads-up display overlay (Chrome extension) |
| MCP | Model Context Protocol |
| RAG | Retrieval-Augmented Generation |
| Seed data | Synthetic ticks/symbols for local demos |
| Ready | `/health/ready` — deps required for serving |
| Local mode | Research without Anthropic API key |
| Phase gate | Approval barrier between roadmap phases |

## C. Architecture decision records (selected)

### ADR-001 — Split Postgres and ClickHouse

**Decision:** Metadata/research in Postgres; ticks/OHLCV in ClickHouse.  
**Why:** Different access patterns and volume.  
**Status:** Accepted / implemented.

### ADR-002 — Evidence-first research agent

**Decision:** Agent must call tools for market facts; local fallback required.  
**Why:** Trust and testability.  
**Status:** Accepted / implemented.

### ADR-003 — No execution in product core

**Decision:** Pure Trade will not place orders.  
**Why:** Mission clarity; regulatory and brand risk.  
**Status:** Accepted / standing rule.

### ADR-004 — WebSocket poll MVP

**Decision:** Poll latest quotes on an interval for WS fan-out.  
**Why:** Simple correctness for seeded demo.  
**Status:** Accepted for MVP; revisit in Phase 2 (TD-05).

### ADR-005 — Redis early, cache later

**Decision:** Ship Redis client + health in Phase 1 before quote cache.  
**Why:** Unblock foundation and ready probes.  
**Status:** Accepted; product cache pending Phase 2+.

### ADR-006 — Phase approval gates

**Decision:** Do not start next phase without explicit approval.  
**Why:** Prevent scope collapse and identity drift.  
**Status:** Process rule in force.

## D. Screenshots & verification evidence

| File | Description |
|------|-------------|
| `docs/live/green-dashboard.png` | Dashboard with seeded quotes (GREEN) |
| `docs/live/green-docs.png` | Swagger UI (GREEN) |
| `docs/live/dashboard.png` | Earlier live dashboard capture |
| `docs/live/api-docs.png` | Earlier API docs capture |
| `docs/live/verify_run.log` | Verification command log |
| `docs/live/api_verify.json` | API probe results |
| `FULL_STACK_VERIFICATION.md` | GREEN report |

![Earlier dashboard capture](../live/dashboard.png)

![API docs capture](../live/api-docs.png)

## E. Environment & ports

| Service | Port | Notes |
|---------|------|-------|
| Dashboard | 5173 | Vite |
| Gateway | 8000 | FastAPI |
| Postgres | 5432 | |
| Redis | 6379 | |
| ClickHouse HTTP | 8123 | |
| ClickHouse TCP | 9000 | |

Key env vars (see `.env.example` + `app/config.py`):

`POSTGRES_*`, `CLICKHOUSE_*`, `REDIS_*`, `ANTHROPIC_API_KEY`, `CORS_ORIGINS`, `WS` poll interval via settings.

Native ClickHouse config path used in verification:

`Pure_Trade/.local/clickhouse/config.xml`

## F. Seeded universe (dev)

Typical seed symbols (NSE):

`RELIANCE`, `TCS`, `INFY`, `HDFCBANK`, `ICICIBANK`, `SBIN`, `BHARTIARTL`, `ITC`, `LT`, `AXISBANK`

Script: `scripts/seed_dev_data.py`

GREEN run example counts: **10 symbols**, **1200 ticks**, OHLCV bars on the order of **~62** (environment-specific).

## G. References

| Document | Path |
|----------|------|
| README | `README.md` |
| Project audit | `PROJECT_AUDIT.md` |
| Full-stack verification | `FULL_STACK_VERIFICATION.md` |
| Architecture | `docs/architecture.md` |
| API reference | `docs/api/README.md` |
| Schema reference | `docs/schema/README.md` |
| Phase 1 technical report | `docs/phases/phase-1-technical-report.md` |
| Phase 1 architecture diagram | `docs/phases/phase-1-architecture-diagram.md` |
| Phase 1 test report | `docs/phases/phase-1-test-report.md` |
| Live status notes | `docs/live/STATUS.md` |
| Compose | `infra/docker-compose.yml` |
| CI | `.github/workflows/ci.yml` |
| Remote repository | `https://github.com/SURAJD2002/Pure_Trade` |

---

## Document end matter

**Pure Trade Master Project Book v1.0**  
Compiled 2026-08-05 for internal engineering and product use.

This handbook should be updated whenever a phase completes, a public API breaks compatibility, or product identity rules change.

**Next expected update triggers**

1. Phase 2 approval + market data plane design freeze  
2. Auth / portfolio API introduction  
3. MCP/RAG architecture adoption  

— End of Pure Trade Master Project Book v1.0 —
