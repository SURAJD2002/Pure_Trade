# Phase 1 — Test Report

**Date:** 2026-08-05  
**Environment:** macOS, Python 3.14.4 (local), Node 23.7.0

## Commands

```bash
cd services/gateway && pip install -e ".[dev]" && ruff check app tests && pytest -v
cd dashboard && npm ci && npm run build
node --check extension/chrome-hud/background.js
```

## Gateway pytest

| Result | Count |
|--------|------:|
| Passed | 14 |
| Skipped | 6 (integration — no Docker DBs) |
| Failed | 0 |

```
14 passed, 6 skipped, 1 warning in ~71s
ruff check app tests → All checks passed
```

## Dashboard

| Check | Result |
|-------|--------|
| `npm run build` | PASS (prior + re-run after Phase 1) |

## Extension

| Check | Result |
|-------|--------|
| Manifest JSON | PASS |
| JS syntax (`node --check`) | PASS |

## Docker / integration

| Check | Result |
|-------|--------|
| `docker compose up` | BLOCKED — Docker not installed on host |
| Live readiness `/health/ready` | BLOCKED |

## Notes

- Integration fixtures continue to skip cleanly when dependencies are down.
- Redis unit tests assert unreachable ping → `False` and closed-client guards.
