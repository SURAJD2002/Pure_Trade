"""Pure Trade Companion v1 — deterministic intelligence engine (local test mode)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from app.db.clickhouse import clickhouse_client
from app.models.schemas import (
    CompanionAnalysisResponse,
    CompanionCompareBlock,
    CompanionConfirmation,
    CompanionDataQuality,
    CompanionEvidenceItem,
    OHLCVBar,
)
from app.services.instruments import INDEX_BY_SYMBOL, tv_symbol_for
from app.services.market_regime import RegimeInput, detect_regime

IST = ZoneInfo("Asia/Kolkata")

DATA_DISCLAIMER = (
    "LOCAL COMPANION TEST MODE. Pure Trade explains markets with evidence — it does not "
    "place orders or guarantee outcomes. Data is often DEMO/synthetic seed locally. "
    "Verify on TradingView; any trade is your decision in your broker."
)

TF_ORDER = ("1D", "4H", "1H", "15m", "5m", "1m")
TF_MINUTES = {"1m": 1, "5m": 5, "15m": 15, "1H": 60, "4H": 240, "1D": 24 * 60}


@dataclass(frozen=True)
class Candle:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class TfBias:
    timeframe: str
    bias: str
    reason: str
    bar_count: int
    usable: bool


def _to_candles(bars: list[OHLCVBar]) -> list[Candle]:
    return [
        Candle(
            timestamp=b.timestamp,
            open=float(b.open),
            high=float(b.high),
            low=float(b.low),
            close=float(b.close),
            volume=float(b.volume),
        )
        for b in sorted(bars, key=lambda x: x.timestamp)
    ]


def _floor_bucket(ts: datetime, minutes: int) -> datetime:
    if minutes >= 24 * 60:
        return ts.replace(hour=0, minute=0, second=0, microsecond=0)
    total = ts.hour * 60 + ts.minute
    floored = total - (total % minutes)
    return ts.replace(hour=floored // 60, minute=floored % 60, second=0, microsecond=0)


def resample(candles: list[Candle], timeframe: str) -> list[Candle]:
    if timeframe == "1m":
        return list(candles)
    minutes = TF_MINUTES[timeframe]
    buckets: dict[datetime, list[Candle]] = {}
    order: list[datetime] = []
    for c in candles:
        key = _floor_bucket(c.timestamp, minutes)
        if key not in buckets:
            buckets[key] = []
            order.append(key)
        buckets[key].append(c)
    out: list[Candle] = []
    for key in order:
        g = buckets[key]
        out.append(
            Candle(key, g[0].open, max(x.high for x in g), min(x.low for x in g), g[-1].close, sum(x.volume for x in g))
        )
    return out


def ema(values: list[float], period: int) -> list[float | None]:
    out: list[float | None] = [None] * len(values)
    if len(values) < period:
        return out
    k = 2 / (period + 1)
    seed = sum(values[:period]) / period
    out[period - 1] = seed
    prev = seed
    for i in range(period, len(values)):
        prev = values[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def last_ema(values: list[float], period: int) -> float | None:
    for v in reversed(ema(values, period)):
        if v is not None:
            return v
    return None


def rsi(closes: list[float], period: int = 14) -> float | None:
    if len(closes) < period + 1:
        return None
    gains = losses = 0.0
    for i in range(1, period + 1):
        d = closes[i] - closes[i - 1]
        gains += max(d, 0.0)
        losses += max(-d, 0.0)
    avg_gain, avg_loss = gains / period, losses / period
    for i in range(period + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        avg_gain = (avg_gain * (period - 1) + max(d, 0.0)) / period
        avg_loss = (avg_loss * (period - 1) + max(-d, 0.0)) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def swing_points(candles: list[Candle]) -> tuple[list[tuple[int, float]], list[tuple[int, float]]]:
    highs: list[tuple[int, float]] = []
    lows: list[tuple[int, float]] = []
    for i in range(1, len(candles) - 1):
        if candles[i].high >= candles[i - 1].high and candles[i].high >= candles[i + 1].high:
            highs.append((i, candles[i].high))
        if candles[i].low <= candles[i - 1].low and candles[i].low <= candles[i + 1].low:
            lows.append((i, candles[i].low))
    return highs, lows


def structure_code(sh: list[tuple[int, float]], sl: list[tuple[int, float]]) -> str:
    if len(sh) >= 2 and len(sl) >= 2:
        hh, hl = sh[-1][1] > sh[-2][1], sl[-1][1] > sl[-2][1]
        lh, ll = sh[-1][1] < sh[-2][1], sl[-1][1] < sl[-2][1]
        if hh and hl:
            return "bullish_hh_hl"
        if lh and ll:
            return "bearish_lh_ll"
    return "mixed"


def align_structure(bias: str, raw: str) -> str:
    if bias == "Bullish":
        return (
            "Higher Highs / Higher Lows"
            if raw == "bullish_hh_hl"
            else "Bullish structure (trend-aligned)"
        )
    if bias == "Bearish":
        return (
            "Lower Highs / Lower Lows"
            if raw == "bearish_lh_ll"
            else "Bearish structure (trend-aligned)"
        )
    return "Ranging / mixed"


def tf_bias(candles: list[Candle], timeframe: str) -> TfBias:
    min_bars = 3 if timeframe in {"1D", "4H", "1H"} else 5
    if len(candles) < min_bars:
        return TfBias(timeframe, "Neutral", f"Insufficient {timeframe} bars", len(candles), False)
    closes = [c.close for c in candles]
    change = ((closes[-1] - closes[0]) / closes[0]) * 100 if closes[0] else 0.0
    e20 = last_ema(closes, min(20, max(3, len(closes) // 2)))
    e50 = last_ema(closes, min(50, max(5, len(closes) - 1)))
    score = 0
    bits: list[str] = []
    if change > 0.15:
        score += 1
        bits.append(f"+{change:.2f}%")
    elif change < -0.15:
        score -= 1
        bits.append(f"{change:.2f}%")
    if e20 is not None and e50 is not None:
        if e20 > e50:
            score += 1
            bits.append("EMA20>EMA50")
        elif e20 < e50:
            score -= 1
            bits.append("EMA20<EMA50")
    raw = structure_code(*swing_points(candles))
    if raw == "bullish_hh_hl":
        score += 1
        bits.append("HH/HL")
    elif raw == "bearish_lh_ll":
        score -= 1
        bits.append("LH/LL")
    bias = "Bullish" if score >= 2 else "Bearish" if score <= -2 else "Neutral"
    return TfBias(timeframe, bias, ", ".join(bits) or "flat", len(candles), True)


def _pick(biases: dict[str, TfBias], names: tuple[str, ...]) -> TfBias:
    for name in names:
        b = biases.get(name)
        if b and b.usable:
            return b
    for name in names:
        if name in biases:
            return biases[name]
    return TfBias("n/a", "Neutral", "unavailable", 0, False)


def _stars(score_0_to_1: float) -> int:
    return max(0, min(5, int(round(score_0_to_1 * 5))))


def atr(candles: list[Candle], period: int = 14) -> float | None:
    if len(candles) < period + 1:
        return None
    trs: list[float] = []
    for i in range(1, len(candles)):
        c, p = candles[i], candles[i - 1]
        tr = max(c.high - c.low, abs(c.high - p.close), abs(c.low - p.close))
        trs.append(tr)
    if len(trs) < period:
        return None
    return sum(trs[-period:]) / period


def analyze_symbol(
    symbol: str,
    exchange: str = "NSE",
    tradingview_notes: str | None = None,
    bar_limit: int = 500,
) -> CompanionAnalysisResponse:
    meta = INDEX_BY_SYMBOL.get(symbol.upper())
    exchange = meta.exchange if meta else exchange
    bars = clickhouse_client.get_ohlcv(symbol, exchange=exchange, interval="1m", limit=bar_limit)
    if len(bars) < 5:
        raise ValueError(
            f"Need at least 5 OHLCV bars; found {len(bars)} for {symbol}."
        )
    quote = clickhouse_client.get_latest_quote(symbol, exchange=exchange)
    last_price = quote.last_trade_price if quote else bars[-1].close
    vwap = quote.vwap if quote else None
    return _deterministic_analysis(symbol, exchange, bars, last_price, vwap, tradingview_notes)


def _deterministic_analysis(
    symbol: str,
    exchange: str,
    bars: list[OHLCVBar],
    last_price: Decimal | None,
    vwap: Decimal | None,
    tradingview_notes: str | None,
) -> CompanionAnalysisResponse:
    base = _to_candles(bars)
    frames = {tf: resample(base, tf) for tf in TF_ORDER}
    biases = {tf: tf_bias(frames[tf], tf) for tf in TF_ORDER}

    long_tf = _pick(biases, ("1D", "4H"))
    medium_tf = _pick(biases, ("4H", "1H", "15m"))
    short_tf = _pick(biases, ("15m", "5m"))
    mom_tf = _pick(biases, ("5m", "1m"))

    # Final bias hierarchy — one controlling bias
    if long_tf.usable and long_tf.bias != "Neutral":
        primary, src = long_tf.bias, f"long-term {long_tf.timeframe}"
    elif medium_tf.usable and medium_tf.bias != "Neutral":
        primary, src = medium_tf.bias, f"medium-term {medium_tf.timeframe}"
    elif short_tf.usable and short_tf.bias != "Neutral":
        primary, src = short_tf.bias, f"short-term {short_tf.timeframe}"
    else:
        primary, src = "Neutral", "no clear multi-TF bias"

    working = (
        frames["15m"]
        if len(frames["15m"]) >= 5
        else frames["5m"]
        if len(frames["5m"]) >= 5
        else base
    )
    sh, sl = swing_points(working)
    structure = align_structure(primary, structure_code(sh, sl))

    price = float(last_price) if last_price is not None else base[-1].close
    vwap_f = float(vwap) if vwap is not None else None
    closes = [c.close for c in base]
    vols = [c.volume for c in base]
    e20, e50, e200 = last_ema(closes, 20), last_ema(closes, 50), last_ema(closes, 200)
    rsi_v = rsi(closes, 14)
    vol_up = len(vols) >= 6 and sum(vols[-3:]) > sum(vols[-6:-3])
    hh = len(sh) >= 2 and sh[-1][1] > sh[-2][1]
    hl = len(sl) >= 2 and sl[-1][1] > sl[-2][1]
    lh = len(sh) >= 2 and sh[-1][1] < sh[-2][1]
    ll = len(sl) >= 2 and sl[-1][1] < sl[-2][1]

    # Confirmations for why checklist
    confs: list[CompanionConfirmation] = []
    checks_for_score: list[bool] = []

    def add(name: str, passed: bool, detail: str, score: bool = True) -> None:
        confs.append(CompanionConfirmation(name=name, passed=passed, detail=detail))
        if score:
            checks_for_score.append(passed)

    if primary == "Bullish":
        add("Price above VWAP", vwap_f is not None and price > vwap_f, f"Price {price:.2f} vs VWAP {vwap_f if vwap_f else 'n/a'}")
        add("EMA20 > EMA50", e20 is not None and e50 is not None and e20 > e50, f"EMA20={e20} EMA50={e50}")
        add("Price > EMA20", e20 is not None and price > e20, f"Price vs EMA20 {e20}")
        add("Higher High", hh, "Higher swing high" if hh else "No HH")
        add("Higher Low", hl, "Higher swing low" if hl else "No HL")
        add("Volume expanding", vol_up, "Volume expanding" if vol_up else "Volume weak")
        if e200 is not None and e50 is not None:
            add("EMA50 > EMA200", e50 > e200, f"EMA50 vs EMA200")
        else:
            add("EMA50 > EMA200", False, "EMA200 unavailable — long-term confirmation unavailable", score=True)
        add("RSI supportive", rsi_v is not None and rsi_v > 55, f"RSI={rsi_v}")
    elif primary == "Bearish":
        add("Price below VWAP", vwap_f is not None and price < vwap_f, f"Price {price:.2f} vs VWAP {vwap_f if vwap_f else 'n/a'}")
        add("EMA20 < EMA50", e20 is not None and e50 is not None and e20 < e50, f"EMA20={e20} EMA50={e50}")
        add("Price < EMA20", e20 is not None and price < e20, f"Price vs EMA20 {e20}")
        add("Lower High", lh, "Lower swing high" if lh else "No LH")
        add("Lower Low", ll, "Lower swing low" if ll else "No LL")
        add("Volume expanding", vol_up, "Volume expanding" if vol_up else "Volume weak")
        if e200 is not None and e50 is not None:
            add("EMA50 < EMA200", e50 < e200, "EMA50 vs EMA200")
        else:
            add("EMA50 < EMA200", False, "EMA200 unavailable — long-term confirmation unavailable", score=True)
        add("RSI supportive", rsi_v is not None and rsi_v < 45, f"RSI={rsi_v}")
    else:
        add("Clear directional stack", False, "Multi-TF bias is neutral / incomplete")
        add("Price vs VWAP decisive", False, "No strong VWAP side claimed in range")
        add("EMA stack decisive", e20 is not None and e50 is not None and abs(e20 - e50) / max(e50, 1) > 0.002, "EMA separation")
        add("Structure decisive", False, "Range / mixed structure")
        add("Volume expanding", vol_up, "Volume expanding" if vol_up else "Volume weak")
        add("RSI extreme", rsi_v is not None and (rsi_v > 70 or rsi_v < 30), f"RSI={rsi_v}")

    confidence = round(100.0 * sum(1 for x in checks_for_score if x) / len(checks_for_score), 2) if checks_for_score else 0.0

    # Data quality
    market_q = 100.0 if len(base) >= 20 else 70.0 if len(base) >= 5 else 40.0
    ind_bits = [e20 is not None, e50 is not None, rsi_v is not None, vwap_f is not None]
    indicators_q = 100.0 * sum(1 for x in ind_bits if x) / len(ind_bits)
    htf_usable = sum(1 for tf in ("1D", "4H", "1H") if biases[tf].usable)
    higher_tf_q = 100.0 * htf_usable / 3
    dq = CompanionDataQuality(
        market_data=round(market_q, 1),
        indicators=round(indicators_q, 1),
        higher_timeframes=round(higher_tf_q, 1),
        news=0.0,
        options=0.0,
        portfolio_context=0.0,
        overall=round(
            market_q * 0.30 + indicators_q * 0.30 + higher_tf_q * 0.25 + 0 + 0 + 0,
            1,
        ),
    )

    # Decision rules (non-negotiable)
    if dq.overall < 60:
        decision = "INSUFFICIENT DATA"
        decision_reason = (
            f"Overall data reliability {dq.overall:.0f}% is below 60%. "
            f"Higher TFs {dq.higher_timeframes:.0f}%, news/options/portfolio unavailable. "
            "Intelligence incomplete — do not act on a directional stance."
        )
    elif confidence < 50:
        decision = "WAIT"
        decision_reason = (
            f"Confirmation score {confidence:.0f}% is below 50%. "
            f"Market bias reads {primary} from {src}, but evidence is incomplete. Wait."
        )
    elif primary == "Bullish":
        decision = "BUY"
        decision_reason = (
            f"Evidence supports a bullish intelligence stance ({confidence:.0f}% confirmations). "
            "This is research guidance — not an order."
        )
    elif primary == "Bearish":
        decision = "SELL"
        decision_reason = (
            f"Evidence supports a bearish intelligence stance ({confidence:.0f}% confirmations). "
            "This is research guidance — not an order."
        )
    else:
        decision = "WAIT"
        decision_reason = "Market is ranging / confirmations incomplete. Prefer patience."

    # Consistency: if decision is WAIT/INSUFFICIENT, do not present active trade plan
    trade_plan_active = decision in {"BUY", "SELL"}

    resistance = sorted({round(v, 2) for _, v in sh}, reverse=True)[:3] or [round(max(c.high for c in working), 2)]
    support = sorted({round(v, 2) for _, v in sl})[:3] or [round(min(c.low for c in working), 2)]
    while len(support) < 3:
        support.append(round(support[-1] * 0.995, 2))
    while len(resistance) < 3:
        resistance.append(round(resistance[-1] * 1.005, 2))
    nearest_support = max([s for s in support if s <= price], default=support[0])
    nearest_resistance = min([r for r in resistance if r >= price], default=resistance[0])

    if primary == "Bullish":
        entry = f"{round((nearest_support + price) / 2, 2)}"
        stop = f"{round(nearest_support * 0.994, 2)}"
        t1 = f"{round(nearest_resistance, 2)}"
        t2 = f"{round(resistance[0], 2)}"
        sl_v, t1_v = float(stop), float(t1)
        rr = abs(t1_v - price) / abs(price - sl_v) if abs(price - sl_v) > 1e-9 else None
        invalidation = "Price closes below session VWAP" if vwap_f else "Price closes below nearest support"
        momentum = "Strong" if confidence >= 70 and vol_up else "Moderate" if confidence >= 50 else "Weak"
    elif primary == "Bearish":
        entry = f"{round((nearest_resistance + price) / 2, 2)}"
        stop = f"{round(nearest_resistance * 1.006, 2)}"
        t1 = f"{round(nearest_support, 2)}"
        t2 = f"{round(support[0], 2)}"
        sl_v, t1_v = float(stop), float(t1)
        rr = abs(price - t1_v) / abs(sl_v - price) if abs(sl_v - price) > 1e-9 else None
        invalidation = "Price closes above session VWAP" if vwap_f else "Price closes above nearest resistance"
        momentum = "Strong" if confidence >= 70 and vol_up else "Moderate" if confidence >= 50 else "Weak"
    else:
        entry = stop = t1 = t2 = "—"
        rr = None
        invalidation = "Wait for break of range with volume"
        momentum = "Weak"

    if not trade_plan_active:
        # Still show levels as context, but mark plan inactive
        if decision == "INSUFFICIENT DATA":
            entry = stop = t1 = t2 = "—"
            rr = None
            invalidation = "Not actionable until data quality improves"
        else:
            invalidation = invalidation + " · Stance is WAIT — plan is watch-only"

    # Volatility heuristic
    if len(closes) >= 10:
        rets = [abs(closes[i] - closes[i - 1]) / closes[i - 1] for i in range(1, len(closes)) if closes[i - 1]]
        avg = sum(rets) / len(rets) if rets else 0
        volatility = "High" if avg > 0.004 else "Low" if avg < 0.0015 else "Medium"
    else:
        volatility = "Medium"

    risk_level = "High" if dq.overall < 60 or confidence < 50 or (rsi_v and rsi_v > 70) else "Low" if confidence >= 75 and vol_up else "Medium"

    pos = (
        f"Above VWAP ({vwap_f:.2f})"
        if vwap_f and price > vwap_f
        else f"Below VWAP ({vwap_f:.2f})"
        if vwap_f
        else "VWAP unavailable"
    )

    why_for = [f"✅ {c.name}: {c.detail}" for c in confs if c.passed]
    why_against = [f"❌ {c.name}: {c.detail}" for c in confs if not c.passed]
    if not why_for:
        why_for = ["✅ No strong confirmations — prefer WAIT"]

    risks = []
    if not vol_up:
        risks.append("Volume weak")
    if rsi_v is not None and rsi_v > 70:
        risks.append("RSI near/overbought")
    if rsi_v is not None and rsi_v < 30:
        risks.append("RSI oversold — short squeeze risk")
    if abs(nearest_resistance - price) / price < 0.005:
        risks.append(f"Major resistance nearby (~{nearest_resistance})")
    if e200 is None:
        risks.append("Long-term confirmation unavailable (EMA200)")
    if higher_tf_q < 50:
        risks.append("Low higher-timeframe confirmation")
    if not risks:
        risks.append("No major red flags in available local evidence — still verify live tape")

    evidence = [
        CompanionEvidenceItem(name="VWAP", value=f"{vwap_f:.2f}" if vwap_f else "n/a", note="Session", stars=_stars(1 if vwap_f and ((primary == "Bullish" and price > vwap_f) or (primary == "Bearish" and price < vwap_f)) else 0.4 if vwap_f else 0)),
        CompanionEvidenceItem(name="EMA", value=f"20/50/200", note="Stack on 1m", stars=_stars(1 if e20 and e50 and ((primary == "Bullish" and e20 > e50) or (primary == "Bearish" and e20 < e50)) else 0.5 if e20 and e50 else 0.2)),
        CompanionEvidenceItem(name="Volume", value="expanding" if vol_up else "weak", note="Last vs prior", stars=_stars(1 if vol_up else 0.3)),
        CompanionEvidenceItem(name="RSI", value=f"{rsi_v:.1f}" if rsi_v else "n/a", note="RSI(14)", stars=_stars(0.8 if rsi_v and 45 < rsi_v < 65 else 0.5 if rsi_v else 0)),
        CompanionEvidenceItem(name="Market Structure", value=structure, note="Aligned to bias", stars=_stars(1 if "Higher" in structure or "Lower" in structure else 0.4)),
        CompanionEvidenceItem(name="Higher TF", value=f"{htf_usable}/3 usable", note="1D/4H/1H", stars=_stars(htf_usable / 3)),
    ]

    notes = (tradingview_notes or "").strip()
    tv_side = notes or "No TradingView notes entered yet."
    agreement = disagreement = ""
    if notes:
        low = notes.lower()
        if primary == "Bullish" and any(k in low for k in ("bull", "long", "breakout", "ema20")):
            agreement = "✔ Directional lean matches bullish evidence (EMA / breakout language)."
        if primary == "Bearish" and any(k in low for k in ("bear", "short", "breakdown")):
            agreement = "✔ Directional lean matches bearish evidence."
        if "rsi" in low and ("70" in low or "overbought" in low) and primary == "Bullish":
            disagreement = "✘ TradingView RSI/overbought caution vs bullish Pure Trade stance."
        if not agreement:
            agreement = "✔ Notes captured — map each point to the evidence cards below."
        if not disagreement:
            disagreement = "✘ No hard keyword conflict detected — still compare RSI/levels manually."
    else:
        agreement = "Add TradingView notes to compute agreement."
        disagreement = "Cannot score disagreement without notes."

    missing = "Options OI · News · Portfolio context · Live exchange feed (DEMO mode)"
    final_verdict = (
        f"TradingView notes: {'optimistic' if 'breakout' in (notes or '').lower() else 'provided' if notes else 'missing'}. "
        f"Pure Trade stance: {decision}. "
        + ("Recommend caution — data quality limited." if decision != "BUY" and decision != "SELL" else "Evidence supports directional stance; user decides.")
    )

    now = datetime.now(IST)
    # DEMO badge — local companion always demo until live ingest exists
    data_source = "DEMO"
    # Market hours rough IST 9:15-15:30 Mon-Fri
    weekday = now.weekday() < 5
    minutes = now.hour * 60 + now.minute
    market_open = weekday and 9 * 60 + 15 <= minutes <= 15 * 60 + 30
    market_status = "Market Open" if market_open else "Market Closed"

    risk_panel = {
        "Major Resistance": str(nearest_resistance),
        "Major Support": str(nearest_support),
        "High News Risk": "Unknown (news feed unavailable)",
        "Gap Risk": volatility,
        "Volume Weak": "Yes" if not vol_up else "No",
        "Trend Strength": momentum,
        "Long-term EMA200": "Unavailable" if e200 is None else f"{e200:.2f}",
    }

    long_ok = e200 is not None and biases["1D"].usable
    long_note = (
        "Long-term confirmation available."
        if long_ok
        else "Long-term confirmation unavailable (EMA200 and/or Daily bars insufficient)."
    )

    rationale = f"Decision {decision}. {decision_reason}"

    compare = CompanionCompareBlock(
        tradingview_indicators=tv_side,
        pure_trade_reasoning=f"Stance={decision}; Bias={primary}; Structure={structure}; Confidence={confidence}%; DataQuality={dq.overall}%",
        key_differences=disagreement,
        agreement=agreement,
        disagreement=disagreement,
        missing_information=missing,
        final_verdict=final_verdict,
    )

    session_open = base[0].open
    session_high = max(c.high for c in base)
    session_low = min(c.low for c in base)
    # Previous close ≈ last close of prior bucket if we only have one session seed
    previous_close = base[0].open
    atr_v = atr(base, 14)
    strength = (
        "Strong"
        if confidence >= 70 and primary != "Neutral"
        else "Weak"
        if confidence < 45 or primary == "Neutral"
        else "Moderate"
    )
    hh_hl = (
        ("HH" if hh else "")
        + (" HL" if hl else "")
        + (" LH" if lh else "")
        + (" LL" if ll else "")
    ).strip() or "—"

    regime = detect_regime(
        RegimeInput(
            bias=primary,
            structure=structure,
            volatility=volatility,
            momentum=momentum,
            price=price,
            session_open=session_open,
            prev_close=previous_close,
            vwap=vwap_f,
            atr=atr_v,
            confidence=confidence,
        )
    )

    meta = INDEX_BY_SYMBOL.get(symbol.upper())
    instrument_type = meta.instrument_type if meta else "EQUITY"
    asset_class = meta.asset_class if meta else "EQUITY"
    display_name = meta.display_name if meta else symbol.upper()
    tv_sym = tv_symbol_for(symbol, exchange)

    market_context = (
        f"{display_name} · Regime={regime} · Bias={primary} · Structure={structure}. "
        f"MTF stack {', '.join(TF_ORDER)}. "
        + (
            "Index intelligence — Pure Trade Core owns technicals; Gemini owns research narrative."
            if instrument_type in {"INDEX", "VOLATILITY", "SECTOR_INDEX"}
            else "Equity intelligence — Pure Trade Core owns technicals; Gemini owns research narrative."
        )
    )

    evidence.append(
        CompanionEvidenceItem(
            name="ATR",
            value=f"{atr_v:.2f}" if atr_v else "n/a",
            note="ATR(14)",
            stars=_stars(0.7 if atr_v else 0),
        )
    )

    return CompanionAnalysisResponse(
        symbol=symbol.upper(),
        exchange=exchange.upper(),
        mode="local",
        model="companion-terminal-v1",
        data_source=data_source,
        market_status=market_status,
        as_of=now.strftime("%H:%M IST"),
        decision=decision,
        decision_reason=decision_reason,
        bias=primary,
        trend=primary,
        momentum=momentum,
        volatility=volatility,
        risk_level=risk_level,
        current_position=pos,
        long_term_trend=f"{long_tf.bias} ({long_tf.timeframe})",
        medium_term_trend=f"{medium_tf.bias} ({medium_tf.timeframe})",
        short_term_trend=f"{short_tf.bias} ({short_tf.timeframe})",
        current_momentum=f"{mom_tf.bias} ({mom_tf.timeframe})",
        market_structure=structure,
        long_term_confirmation_available=long_ok,
        long_term_note=long_note,
        support_levels=[str(Decimal(str(s))) for s in support[:3]],
        resistance_levels=[str(Decimal(str(r))) for r in resistance[:3]],
        entry_zone=entry if trade_plan_active or decision == "WAIT" else "—",
        stop_loss=stop if trade_plan_active or decision == "WAIT" else "—",
        target=t1 if trade_plan_active or decision == "WAIT" else "—",
        target_2=t2 if trade_plan_active or decision == "WAIT" else "—",
        risk_reward=round(rr, 2) if rr is not None and trade_plan_active else None,
        expected_hold="Intraday",
        invalidation=invalidation,
        position_size_hint="Risk a small fixed % of capital to stop distance — compute manually.",
        trade_plan_active=trade_plan_active,
        confidence_pct=confidence,
        data_quality=dq,
        confirmations=confs,
        why_for=why_for,
        why_against=why_against,
        risks=risks,
        evidence=evidence,
        risk_panel=risk_panel,
        rationale=rationale,
        comparison=compare,
        reference_price=Decimal(str(round(price, 4))),
        reference_vwap=Decimal(str(round(vwap_f, 4))) if vwap_f is not None else None,
        bar_count=len(bars),
        timeframe_label="1D · 4H · 1H · 15m · 5m · 1m",
        data_disclaimer=DATA_DISCLAIMER,
        instrument_type=instrument_type,
        asset_class=asset_class,
        display_name=display_name,
        tv_symbol=tv_sym,
        session_open=f"{session_open:.2f}",
        session_high=f"{session_high:.2f}",
        session_low=f"{session_low:.2f}",
        previous_close=f"{previous_close:.2f}",
        atr=f"{atr_v:.2f}" if atr_v else "—",
        strength=strength,
        market_regime=regime,
        hh_hl_state=hh_hl,
        market_context=market_context,
    )
