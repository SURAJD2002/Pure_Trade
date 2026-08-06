"""Market breadth from available equity quotes / session opens (deterministic)."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from app.db.clickhouse import clickhouse_client
from app.db.postgres import postgres_pool
from app.models.schemas import BreadthResponse, HeatmapCell, SectorBreadthRow


@dataclass
class _SymMove:
    symbol: str
    sector: str
    change_pct: float
    last: float


def _equity_universe() -> list[tuple[str, str]]:
    """Return (symbol, sector) for EQUITY instruments."""
    try:
        with postgres_pool.connection() as conn:
            rows = conn.execute(
                """
                SELECT symbol, COALESCE(sector, 'Unknown') AS sector
                FROM symbols
                WHERE is_active = TRUE
                  AND exchange_code = 'NSE'
                  AND COALESCE(instrument_type, 'EQUITY') = 'EQUITY'
                ORDER BY symbol
                """
            ).fetchall()
        return [(r["symbol"], r["sector"]) for r in rows]
    except Exception:
        # Pre-migration fallback
        with postgres_pool.connection() as conn:
            rows = conn.execute(
                """
                SELECT symbol, COALESCE(sector, 'Unknown') AS sector
                FROM symbols
                WHERE is_active = TRUE AND exchange_code = 'NSE'
                ORDER BY symbol
                """
            ).fetchall()
        return [
            (r["symbol"], r["sector"])
            for r in rows
            if r["symbol"] not in {
                "NIFTY",
                "BANKNIFTY",
                "FINNIFTY",
                "MIDCPNIFTY",
                "SENSEX",
                "BANKEX",
                "INDIAVIX",
            }
        ]


def _session_change(symbol: str) -> tuple[float, float] | None:
    """Return (last, change_pct) using first/last tick of session day if possible."""
    bars = clickhouse_client.get_ohlcv(symbol, exchange="NSE", interval="1m", limit=400)
    if not bars:
        q = clickhouse_client.get_latest_quote(symbol, "NSE")
        if not q:
            return None
        last = float(q.last_trade_price)
        return last, 0.0
    first = float(bars[0].open)
    last = float(bars[-1].close)
    if first <= 0:
        return last, 0.0
    return last, (last - first) / first * 100


def compute_breadth() -> BreadthResponse:
    moves: list[_SymMove] = []
    for symbol, sector in _equity_universe():
        ch = _session_change(symbol)
        if ch is None:
            continue
        last, pct = ch
        moves.append(_SymMove(symbol, sector, pct, last))

    advances = sum(1 for m in moves if m.change_pct > 0.05)
    declines = sum(1 for m in moves if m.change_pct < -0.05)
    unchanged = len(moves) - advances - declines
    ratio = round(advances / declines, 2) if declines else float(advances)

    by_sector: dict[str, list[float]] = defaultdict(list)
    for m in moves:
        by_sector[m.sector].append(m.change_pct)

    sector_rows: list[SectorBreadthRow] = []
    for sector, pcts in sorted(by_sector.items()):
        adv = sum(1 for p in pcts if p > 0.05)
        dec = sum(1 for p in pcts if p < -0.05)
        avg = sum(pcts) / len(pcts) if pcts else 0.0
        sector_rows.append(
            SectorBreadthRow(
                sector=sector,
                advances=adv,
                declines=dec,
                avg_change_pct=round(avg, 3),
                count=len(pcts),
            )
        )

    strongest = max(sector_rows, key=lambda r: r.avg_change_pct).sector if sector_rows else "—"
    weakest = min(sector_rows, key=lambda r: r.avg_change_pct).sector if sector_rows else "—"

    gainers = sorted(moves, key=lambda m: m.change_pct, reverse=True)[:5]
    losers = sorted(moves, key=lambda m: m.change_pct)[:5]

    heatmap = [
        HeatmapCell(symbol=m.symbol, sector=m.sector, change_pct=round(m.change_pct, 3))
        for m in sorted(moves, key=lambda m: m.change_pct, reverse=True)
    ]

    sentiment = (
        "Risk-On"
        if advances > declines * 1.4
        else "Risk-Off"
        if declines > advances * 1.4
        else "Mixed"
    )

    return BreadthResponse(
        advances=advances,
        declines=declines,
        unchanged=unchanged,
        advance_decline_ratio=ratio,
        strongest_sector=strongest,
        weakest_sector=weakest,
        sector_breadth=sector_rows,
        top_gainers=[{"symbol": g.symbol, "change_pct": round(g.change_pct, 3)} for g in gainers],
        top_losers=[{"symbol": g.symbol, "change_pct": round(g.change_pct, 3)} for g in losers],
        heatmap=heatmap,
        global_sentiment=sentiment,
        sample_size=len(moves),
    )
