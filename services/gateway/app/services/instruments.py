"""Instrument registry — equities, indices, and future asset classes.

Architecture allows new indices / asset classes without redesigning the terminal.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class InstrumentDef:
    symbol: str
    exchange: str
    display_name: str
    instrument_type: str  # EQUITY | INDEX | VOLATILITY | ...
    asset_class: str
    sector: str
    base_price: float
    tv_symbol: str
    quote_currency: str = "INR"
    market_bar: bool = False  # show on global market overview bar


# First-class Indian index / volatility universe (extensible).
INDEX_UNIVERSE: tuple[InstrumentDef, ...] = (
    InstrumentDef("NIFTY", "NSE", "Nifty 50", "INDEX", "INDEX", "Index", 24500.0, "NSE:NIFTY", market_bar=True),
    InstrumentDef("BANKNIFTY", "NSE", "Nifty Bank", "INDEX", "INDEX", "Index", 52000.0, "NSE:BANKNIFTY", market_bar=True),
    InstrumentDef("FINNIFTY", "NSE", "Nifty Financial Services", "INDEX", "INDEX", "Index", 23500.0, "NSE:CNXFINANCE", market_bar=True),
    InstrumentDef("MIDCPNIFTY", "NSE", "Nifty Midcap Select", "INDEX", "INDEX", "Index", 12800.0, "NSE:NIFTY_MID_SELECT", market_bar=True),
    InstrumentDef("SENSEX", "BSE", "S&P BSE Sensex", "INDEX", "INDEX", "Index", 80500.0, "BSE:SENSEX", market_bar=True),
    InstrumentDef("BANKEX", "BSE", "BSE Bankex", "INDEX", "INDEX", "Index", 58000.0, "BSE:BANKEX", market_bar=False),
    InstrumentDef("INDIAVIX", "NSE", "India VIX", "VOLATILITY", "VOLATILITY", "Volatility", 13.5, "NSE:INDIAVIX", market_bar=True),
)

INDEX_BY_SYMBOL = {i.symbol: i for i in INDEX_UNIVERSE}

# Reserved for future modules (schema/API ready — not implemented as trading products).
FUTURE_ASSET_CLASSES = (
    "OPTION",
    "FUTURE",
    "SECTOR_INDEX",
    "FOREX",
    "COMMODITY",
    "CRYPTO",
    "GLOBAL_INDEX",
)


def is_index_like(symbol: str) -> bool:
    meta = INDEX_BY_SYMBOL.get(symbol.upper())
    if meta:
        return meta.instrument_type in {"INDEX", "VOLATILITY", "SECTOR_INDEX"}
    return False


def tv_symbol_for(symbol: str, exchange: str = "NSE") -> str:
    meta = INDEX_BY_SYMBOL.get(symbol.upper())
    if meta:
        return meta.tv_symbol
    return f"{exchange.upper()}:{symbol.upper()}"


def market_bar_symbols() -> list[str]:
    return [i.symbol for i in INDEX_UNIVERSE if i.market_bar]
