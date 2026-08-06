from app.services.instruments import INDEX_BY_SYMBOL, market_bar_symbols, tv_symbol_for
from app.services.market_regime import RegimeInput, detect_regime


def test_index_universe_covers_required() -> None:
    required = {"NIFTY", "BANKNIFTY", "FINNIFTY", "MIDCPNIFTY", "SENSEX", "BANKEX", "INDIAVIX"}
    assert required.issubset(set(INDEX_BY_SYMBOL))
    bar = set(market_bar_symbols())
    assert "NIFTY" in bar and "INDIAVIX" in bar and "BANKNIFTY" in bar


def test_tv_symbol_map() -> None:
    assert tv_symbol_for("NIFTY") == "NSE:NIFTY"
    assert tv_symbol_for("SENSEX") == "BSE:SENSEX"
    assert tv_symbol_for("RELIANCE") == "NSE:RELIANCE"


def test_regime_single_label() -> None:
    label = detect_regime(
        RegimeInput(
            bias="Bullish",
            structure="Higher highs and higher lows",
            volatility="Medium",
            momentum="Strong",
            price=24550,
            session_open=24400,
            prev_close=24380,
            vwap=24480,
            atr=120,
            confidence=72,
        )
    )
    assert isinstance(label, str) and label
    assert "\n" not in label


def test_gap_up_priority() -> None:
    label = detect_regime(
        RegimeInput(
            bias="Bullish",
            structure="Higher highs",
            volatility="Low",
            momentum="Strong",
            price=25000,
            session_open=24800,
            prev_close=24500,
            vwap=24700,
            atr=80,
            confidence=80,
        )
    )
    assert label == "Gap Up"
