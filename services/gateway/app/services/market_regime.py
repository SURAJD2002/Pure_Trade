"""Market Regime Engine — one final regime label (deterministic)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RegimeInput:
    bias: str
    structure: str
    volatility: str
    momentum: str
    price: float
    session_open: float | None
    prev_close: float | None
    vwap: float | None
    atr: float | None
    confidence: float


def detect_regime(inp: RegimeInput) -> str:
    """Return exactly ONE final regime string."""
    price = inp.price
    open_ = inp.session_open
    prev = inp.prev_close
    atr = inp.atr or 0.0
    vol = (inp.volatility or "Medium").lower()
    bias = (inp.bias or "Neutral").lower()
    structure = (inp.structure or "").lower()
    mom = (inp.momentum or "").lower()

    gap_pct = None
    if open_ is not None and prev is not None and prev > 0:
        gap_pct = (open_ - prev) / prev * 100

    # Priority order — single label
    if gap_pct is not None and gap_pct >= 0.6:
        return "Gap Up"
    if gap_pct is not None and gap_pct <= -0.6:
        return "Gap Down"

    if vol == "high" or (atr and prev and atr / prev > 0.012):
        if "bull" in bias:
            return "High Volatility"
        if "bear" in bias:
            return "High Volatility"
        return "High Volatility"

    if vol == "low" and "neutral" in bias:
        return "Low Volatility"

    if "break" in structure and "up" in structure:
        return "Breakout"
    if "break" in structure and "down" in structure:
        return "Breakdown"

    # Opening strength / closing weakness heuristics
    if open_ is not None and price > open_ * 1.004 and "bull" in bias and "strong" in mom:
        return "Opening Strength"
    if open_ is not None and price < open_ * 0.996 and "bear" in bias:
        return "Closing Weakness"

    if "higher high" in structure or ("higher" in structure and "bull" in bias):
        if "bull" in bias:
            return "Bullish"
    if "lower low" in structure or ("lower" in structure and "bear" in bias):
        if "bear" in bias:
            return "Bearish"

    if "bull" in bias and inp.confidence >= 55:
        return "Trending"
    if "bear" in bias and inp.confidence >= 55:
        return "Trending"
    if "range" in structure or "neutral" in bias:
        return "Sideways"

    if "bull" in bias:
        return "Bullish"
    if "bear" in bias:
        return "Bearish"
    return "Sideways"
