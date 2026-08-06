from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

from app.models.schemas import OHLCVBar
from app.services.companion_analyzer import _deterministic_analysis


def _bars(n: int = 80, *, rising: bool = True) -> list[OHLCVBar]:
    base = 100.0
    out: list[OHLCVBar] = []
    start = datetime(2026, 8, 6, 9, 15, tzinfo=UTC)
    for i in range(n):
        step = 0.35 if rising else -0.35
        price = base + i * step
        out.append(
            OHLCVBar(
                symbol="RELIANCE",
                exchange="NSE",
                timestamp=start + timedelta(minutes=i),
                open=Decimal(str(round(price, 4))),
                high=Decimal(str(round(price + 0.6, 4))),
                low=Decimal(str(round(price - 0.4, 4))),
                close=Decimal(str(round(price + 0.2, 4))),
                volume=100 + i * 3,
                vwap=Decimal(str(round(price, 4))),
            )
        )
    return out


def test_terminal_decision_and_consistency() -> None:
    result = _deterministic_analysis(
        "RELIANCE",
        "NSE",
        _bars(80, rising=True),
        last_price=Decimal(130),
        vwap=Decimal(110),
        tradingview_notes="EMA20 Cross RSI 70 Volume Breakout",
    )
    assert result.model == "companion-terminal-v1"
    assert result.decision in {"BUY", "SELL", "WAIT", "INSUFFICIENT DATA"}
    assert result.data_source == "DEMO"
    assert result.data_quality.overall >= 0
    assert result.evidence
    assert all(0 <= e.stars <= 5 for e in result.evidence)
    assert result.comparison.final_verdict
    if result.data_quality.overall < 60:
        assert result.decision == "INSUFFICIENT DATA"
        assert result.trade_plan_active is False
    elif result.confidence_pct < 50:
        assert result.decision == "WAIT"
        assert result.trade_plan_active is False
    if result.trend == "Bullish":
        assert "Lower highs and lower lows" not in result.market_structure
    if result.trend == "Bearish":
        assert "Higher highs and higher lows" not in result.market_structure
    if result.decision in {"WAIT", "INSUFFICIENT DATA"}:
        assert result.trade_plan_active is False
    if result.confidence_pct == 0:
        assert result.trade_plan_active is False


def test_bearish_aligned() -> None:
    result = _deterministic_analysis(
        "RELIANCE",
        "NSE",
        _bars(80, rising=False),
        last_price=Decimal(70),
        vwap=Decimal(95),
        tradingview_notes=None,
    )
    if result.trend == "Bearish":
        assert "Higher highs and higher lows" not in result.market_structure
    assert result.decision in {"BUY", "SELL", "WAIT", "INSUFFICIENT DATA"}
    assert result.risk_panel


@patch("app.services.companion_analyzer.clickhouse_client")
def test_analyze_symbol_requires_bars(mock_ch) -> None:
    from app.services.companion_analyzer import analyze_symbol

    mock_ch.get_ohlcv.return_value = _bars(3)
    try:
        analyze_symbol("RELIANCE")
        raised = False
    except ValueError:
        raised = True
    assert raised
