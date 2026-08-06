"""Gemini Research Agent — news / macro / announcements only.

Never computes or overwrites Pure Trade technical fields (VWAP, EMA, RSI, levels).
"""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from app.config import settings
from app.models.schemas import CompanionAnalysisResponse, GeminiResearchReport, NewsTimelineItem
from app.services.instruments import INDEX_BY_SYMBOL, is_index_like

logger = logging.getLogger(__name__)
IST = ZoneInfo("Asia/Kolkata")

CATEGORIES = {"Company", "Sector", "Market", "Macro", "Global"}

RESEARCH_JSON_SCHEMA_HINT = """
Return ONLY valid JSON (no markdown fences) with this shape:
{
  "research_stance": "Bullish|Bearish|Neutral|Cautious",
  "company_summary": "string",
  "sector_summary": "string",
  "market_summary": "string",
  "macro_summary": "string",
  "global_summary": "string",
  "announcements": ["string"],
  "earnings_notes": "string",
  "corporate_actions": ["string"],
  "regulators": ["RBI/SEBI related string"],
  "catalysts": ["string"],
  "research_risks": ["string"],
  "news_timeline": [
    {
      "category": "Company|Sector|Market|Macro|Global",
      "headline": "string",
      "summary": "string",
      "source": "string",
      "published_at": "string",
      "url": "string",
      "impact": "Positive|Negative|Neutral|Mixed"
    }
  ],
  "sources": ["string"]
}
Do NOT invent Pure Trade entry/stop/target/VWAP/EMA/RSI numbers.
Do NOT give buy/sell order instructions. Research and summarize only.
"""


def _now_ist() -> str:
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")


def _normalize_category(raw: str) -> str:
    c = (raw or "Market").strip().title()
    if c not in CATEGORIES:
        low = c.lower()
        if "compan" in low:
            return "Company"
        if "sector" in low or "industr" in low:
            return "Sector"
        if "macro" in low or "rbi" in low or "sebi" in low or "inflat" in low:
            return "Macro"
        if "global" in low or "us " in low or "fed" in low or "crude" in low:
            return "Global"
        return "Market"
    return c


def _parse_timeline(items: Any) -> list[NewsTimelineItem]:
    out: list[NewsTimelineItem] = []
    if not isinstance(items, list):
        return out
    for row in items[:20]:
        if not isinstance(row, dict):
            continue
        headline = str(row.get("headline") or "").strip()
        if not headline:
            continue
        out.append(
            NewsTimelineItem(
                category=_normalize_category(str(row.get("category") or "Market")),
                headline=headline[:280],
                summary=str(row.get("summary") or "")[:600],
                source=str(row.get("source") or "")[:120],
                published_at=str(row.get("published_at") or "")[:64],
                url=str(row.get("url") or "")[:500],
                impact=str(row.get("impact") or "Neutral")[:32],
            )
        )
    return out


def _extract_json(text: str) -> dict[str, Any]:
    text = (text or "").strip()
    if not text:
        return {}
    try:
        data = json.loads(text)
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        return {}
    try:
        data = json.loads(match.group(0))
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}


def _report_from_payload(
    payload: dict[str, Any],
    *,
    status: str,
    mode: str,
    model: str,
    raw_summary: str = "",
    error: str | None = None,
) -> GeminiResearchReport:
    stance = str(payload.get("research_stance") or "Neutral")
    if stance not in {"Bullish", "Bearish", "Neutral", "Cautious"}:
        stance = "Neutral"
    timeline = _parse_timeline(payload.get("news_timeline"))
    return GeminiResearchReport(
        status=status,
        model=model,
        mode=mode,
        research_stance=stance,
        company_summary=str(payload.get("company_summary") or "")[:2000],
        sector_summary=str(payload.get("sector_summary") or "")[:2000],
        market_summary=str(payload.get("market_summary") or "")[:2000],
        macro_summary=str(payload.get("macro_summary") or "")[:2000],
        global_summary=str(payload.get("global_summary") or "")[:2000],
        announcements=[str(x)[:300] for x in (payload.get("announcements") or []) if x][:12],
        earnings_notes=str(payload.get("earnings_notes") or "")[:1200],
        corporate_actions=[str(x)[:300] for x in (payload.get("corporate_actions") or []) if x][:12],
        regulators=[str(x)[:300] for x in (payload.get("regulators") or []) if x][:12],
        catalysts=[str(x)[:300] for x in (payload.get("catalysts") or []) if x][:12],
        research_risks=[str(x)[:300] for x in (payload.get("research_risks") or []) if x][:12],
        news_timeline=timeline,
        sources=[str(x)[:240] for x in (payload.get("sources") or []) if x][:20],
        raw_summary=raw_summary[:4000],
        error=error,
    )


def demo_gemini_research(symbol: str, exchange: str = "NSE") -> GeminiResearchReport:
    """Deterministic demo research when GEMINI_API_KEY is absent."""
    now = _now_ist()
    index = is_index_like(symbol)
    meta = INDEX_BY_SYMBOL.get(symbol.upper())
    label = meta.display_name if meta else symbol
    if index:
        payload = {
            "research_stance": "Cautious",
            "company_summary": (
                f"{label} index research (demo). No live Google Search key. "
                "Not company equity research — index/macro narrative only."
            ),
            "sector_summary": "Sector leadership demo: Banks / IT / Energy rotation not live.",
            "market_summary": f"{label}: demo Indian market wrap. Pure Trade Core owns index technicals.",
            "macro_summary": (
                "Macro (demo): RBI, inflation, liquidity, GIFT Nifty cues. Enable GEMINI_API_KEY for live."
            ),
            "global_summary": (
                "Global (demo): US markets, NASDAQ/Dow spillover, USDINR, crude, gold, bond yields, FII/DII."
            ),
            "announcements": [f"No live index event feed for {symbol} (demo mode)."],
            "earnings_notes": "Index earnings seasonality — configure Gemini for calendar grounding.",
            "corporate_actions": ["Index reconstitution / corporate actions — demo placeholder."],
            "regulators": ["SEBI / RBI demo placeholders for index context."],
            "catalysts": ["US open, GIFT Nifty, FII/DII prints, India VIX spikes — verify live."],
            "research_risks": [
                "Research agent running without live Gemini key.",
                "Do not treat demo headlines as trading signals.",
            ],
            "news_timeline": [
                {
                    "category": "Market",
                    "headline": f"{label}: live index news unavailable (Gemini demo)",
                    "summary": "Configure GEMINI_API_KEY for Google Search grounded index research.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Neutral",
                },
                {
                    "category": "Macro",
                    "headline": "RBI / SEBI / liquidity — demo watchlist",
                    "summary": "Macro catalysts not live until Gemini research is configured.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Neutral",
                },
                {
                    "category": "Global",
                    "headline": "US markets · GIFT Nifty · USDINR · Crude — demo",
                    "summary": "Global risk assets can drive index opening gaps.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Mixed",
                },
                {
                    "category": "Sector",
                    "headline": "Sector breadth / leadership — demo",
                    "summary": "Use Market Breadth panel for A/D; Gemini for narrative only.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Neutral",
                },
                {
                    "category": "Company",
                    "headline": "Heavyweight constituent headlines — demo",
                    "summary": "Index movers often track large-cap constituents; research not live.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Neutral",
                },
            ],
            "sources": ["demo://pure-trade/gemini-index-research"],
        }
    else:
        payload = {
            "research_stance": "Cautious",
            "company_summary": (
                f"{exchange}:{symbol} — Gemini demo mode. No live Google Search key configured. "
                "Company-specific headlines unavailable; treat as placeholder research context."
            ),
            "sector_summary": "Sector tape: demo summary only. Verify sector rotation on live news desks.",
            "market_summary": "Indian equities: demo market wrap. Pure Trade Core remains the technical source.",
            "macro_summary": (
                "Macro (demo): Watch RBI policy stance, inflation prints, and liquidity. "
                "No live feed in demo mode."
            ),
            "global_summary": "Global (demo): US yields, crude, and risk sentiment can spill into NSE beta names.",
            "announcements": [
                f"No live exchange filings fetched for {symbol} (demo mode).",
            ],
            "earnings_notes": "Earnings calendar not queried — set GEMINI_API_KEY for grounded research.",
            "corporate_actions": ["Corporate actions feed unavailable in demo mode."],
            "regulators": [
                "SEBI / RBI: demo placeholder — enable Gemini + Google Search for live regulator mentions.",
            ],
            "catalysts": ["Upcoming results / policy events — verify on exchange + news wires."],
            "research_risks": [
                "Research agent running without live Gemini key.",
                "Do not treat demo headlines as actionable news.",
            ],
            "news_timeline": [
                {
                    "category": "Company",
                    "headline": f"{symbol}: live company news unavailable (Gemini demo)",
                    "summary": "Configure GEMINI_API_KEY to ground research with Google Search.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Neutral",
                },
                {
                    "category": "Macro",
                    "headline": "RBI / inflation / liquidity — demo watchlist",
                    "summary": "Macro catalysts are not live until Gemini research is configured.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Neutral",
                },
                {
                    "category": "Global",
                    "headline": "Global risk sentiment — demo placeholder",
                    "summary": "Crude, USDINR, and US rates can affect domestic equity risk appetite.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Mixed",
                },
                {
                    "category": "Market",
                    "headline": "NSE market breadth — demo placeholder",
                    "summary": "Use Pure Trade Core for technical structure; Gemini for narrative only.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Neutral",
                },
                {
                    "category": "Sector",
                    "headline": f"{symbol} sector peers — demo placeholder",
                    "summary": "Sector relative strength not researched live in demo mode.",
                    "source": "Pure Trade Demo",
                    "published_at": now,
                    "url": "",
                    "impact": "Neutral",
                },
            ],
            "sources": ["demo://pure-trade/gemini-research"],
        }
    return _report_from_payload(
        payload,
        status="demo",
        mode="demo",
        model="gemini-demo",
        raw_summary="Demo research — Gemini API key not configured.",
    )


def _call_gemini_api(prompt: str) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key.strip())
    grounding_tool = types.Tool(google_search=types.GoogleSearch())
    config = types.GenerateContentConfig(
        tools=[grounding_tool],
        temperature=0.2,
    )
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
        config=config,
    )
    text = getattr(response, "text", None) or ""
    if not text and getattr(response, "candidates", None):
        parts = []
        for cand in response.candidates:
            content = getattr(cand, "content", None)
            for part in getattr(content, "parts", None) or []:
                if getattr(part, "text", None):
                    parts.append(part.text)
        text = "\n".join(parts)
    return text


def run_gemini_research(
    symbol: str,
    exchange: str,
    pure_trade: CompanionAnalysisResponse | None = None,
) -> GeminiResearchReport:
    """Run Agent 2. Never mutates `pure_trade` technical calculations."""
    if not settings.gemini_research_enabled:
        report = demo_gemini_research(symbol, exchange)
        report.status = "unavailable"
        report.mode = "disabled"
        report.error = "GEMINI_RESEARCH_ENABLED=false"
        return report

    if not settings.gemini_enabled:
        return demo_gemini_research(symbol, exchange)

    # Context for research only — technical numbers are read-only context, not to be recomputed.
    core_ctx = ""
    if pure_trade is not None:
        core_ctx = (
            f"Pure Trade Core stance (do not overwrite): decision={pure_trade.decision}, "
            f"bias={pure_trade.bias}, structure={pure_trade.market_structure}, "
            f"regime={pure_trade.market_regime}, confidence={pure_trade.confidence_pct}%, "
            f"data_quality={pure_trade.data_quality.overall}%."
        )

    index = is_index_like(symbol)
    if index:
        prompt = f"""You are the Gemini Research Agent inside Pure Trade, an AI Financial Intelligence Platform.
Your job is RESEARCH ONLY for the Indian index / volatility instrument ({exchange}:{symbol.upper()}).

Use Google Search to gather the latest:
- NIFTY / BANKNIFTY / FINNIFTY / index-related news
- Macro events, RBI, SEBI
- FII/DII activity
- Global markets: US markets, NASDAQ, Dow Jones, GIFT Nifty
- USDINR, Crude Oil, Gold, Bond Yields
- India VIX context
- Economic calendar and earnings seasonality affecting indices
- Corporate actions / heavyweight constituent headlines that move the index

Do NOT invent technical signals. Do NOT compute EMA/RSI/VWAP/ATR/entry/stop/target.
Do NOT replace Pure Trade Core calculations.

{core_ctx}

{RESEARCH_JSON_SCHEMA_HINT}
"""
    else:
        prompt = f"""You are the Gemini Research Agent inside Pure Trade, an AI Financial Intelligence Platform.
Your job is RESEARCH ONLY for Indian equities ({exchange}:{symbol.upper()}).

Use Google Search to gather the latest:
- Company news and announcements
- Sector developments
- Market / NSE context
- Macro: RBI, inflation, rates, liquidity
- SEBI / regulatory items
- Global events that may affect Indian equities
- Earnings and corporate actions

Do NOT invent technical signals. Do NOT replace Pure Trade Core calculations.

{core_ctx}

{RESEARCH_JSON_SCHEMA_HINT}
"""
    try:
        text = _call_gemini_api(prompt)
        payload = _extract_json(text)
        if not payload:
            # Still return a structured shell with raw text
            payload = {
                "research_stance": "Cautious",
                "company_summary": text[:1500] or "Gemini returned empty structured payload.",
                "macro_summary": "",
                "news_timeline": [],
                "research_risks": ["Could not parse structured JSON from Gemini."],
                "sources": [],
            }
        return _report_from_payload(
            payload,
            status="ready",
            mode="gemini",
            model=settings.gemini_model,
            raw_summary=text[:2000],
        )
    except Exception as exc:  # noqa: BLE001 — surface research failure without breaking Core
        logger.exception("Gemini research failed for %s:%s", exchange, symbol)
        fallback = demo_gemini_research(symbol, exchange)
        fallback.status = "error"
        fallback.mode = "error"
        fallback.error = str(exc)[:500]
        fallback.research_risks = [
            f"Gemini error: {exc}",
            *fallback.research_risks,
        ]
        return fallback
