<!-- PART: 00 -->

# Pure Trade — Master Project Book

| Field | Value |
|-------|-------|
| Document title | Pure Trade Master Project Book |
| Version | **1.0** |
| Status | Official internal handbook |
| Date | 2026-08-05 |
| Product | Pure Trade — AI-Powered Financial Intelligence Platform |
| Repository | `https://github.com/SURAJD2002/Pure_Trade` |
| Gateway version | `0.1.0` |
| Audience | Engineers, product managers, designers, investors, future team members |
| Classification | Internal — engineering & product source of truth |

## Document control

This book is the **single source of truth** for Pure Trade. It explains what the product is, how the system works, what is implemented today, and what is planned.

If this book and the source code disagree about *current* behavior, treat **running code + verification reports** as runtime truth, then update this book. If they disagree about *intent*, treat this book as product intent and open a design discussion.

| Artifact | Role |
|----------|------|
| This Master Book | Product + engineering handbook |
| `PROJECT_AUDIT.md` | Phase-0 audit snapshot (may be partially stale) |
| `FULL_STACK_VERIFICATION.md` | Latest full-stack GREEN verification |
| `docs/architecture.md` | Concise architecture summary |
| `docs/api/README.md` | API quick reference |
| `docs/schema/README.md` | Schema quick reference |
| `docs/phases/*` | Phase exit packages |

## How to read this book

| Reader | Start here | Then read |
|--------|------------|-----------|
| New engineer | §2 Product Definition, §5 Architecture, §6 Database, §7 API, §15 Engineering Rules | §14 Status |
| Product manager | §1 Vision, §2 Definition, §3 Business Logic, §11 Business Model, §13 Roadmap | §14 Status |
| Designer | §2 Definition, §3 Workflows, §10 Extension, dashboard screenshots in §17 | §9 Intelligence Engine |
| Investor / partner | §1 Vision, §2 Definition, §11 Business Model, §13–16 Roadmap & Future | §14 Status (honest limitations) |
| Future AI/infra engineer | §5 Architecture, §8 AI, §9 Intelligence Engine, §12 Stack | §13 Roadmap |

## Status legend used throughout

| Label | Meaning |
|-------|---------|
| **Implemented** | Present in code and verified (or unit-tested offline) |
| **Schema-only** | Database tables exist; product APIs/UI not built |
| **Roadmap** | Designed intent; not implemented |
| **Blocked / limitation** | Known constraint on the current host or product |

## Product identity (one sentence)

Pure Trade is an **AI-powered Financial Intelligence Operating System** for Indian markets (NSE/BSE). It is **not** a trading bot, broker, signal service, or price-prediction app.

## Companion screenshots

![Pure Trade dashboard — GREEN verification](../live/green-dashboard.png)

![Pure Trade Gateway Swagger — GREEN verification](../live/green-docs.png)
