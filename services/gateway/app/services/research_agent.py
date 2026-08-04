from __future__ import annotations

import re
from uuid import UUID, uuid4

from app.config import settings
from app.db.clickhouse import clickhouse_client
from app.db.postgres import postgres_pool
from app.models.schemas import ResearchQueryResponse, ResearchSource
from app.services.symbols import symbol_service

SYMBOL_PATTERN = re.compile(r"\b([A-Z]{2,12})\b")

RESEARCH_TOOL_DEFINITIONS = [
    {
        "name": "get_symbol_info",
        "description": "Fetch company metadata for a listed symbol from PostgreSQL.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string", "description": "Ticker symbol e.g. RELIANCE"},
                "exchange": {"type": "string", "default": "NSE"},
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "get_latest_quote",
        "description": "Fetch the latest market quote and session VWAP for a symbol.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "exchange": {"type": "string", "default": "NSE"},
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "get_ohlcv_bars",
        "description": "Fetch recent 1-minute OHLCV bars for a symbol from ClickHouse.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string"},
                "exchange": {"type": "string", "default": "NSE"},
                "limit": {"type": "integer", "default": 10, "minimum": 1, "maximum": 100},
            },
            "required": ["symbol"],
        },
    },
    {
        "name": "compare_session_vwap",
        "description": "Compare session VWAP across two or more symbols.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbols": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 2,
                    "maxItems": 5,
                },
                "exchange": {"type": "string", "default": "NSE"},
            },
            "required": ["symbols"],
        },
    },
]


class ResearchAgentService:
    SYSTEM_PROMPT = (
        "You are a financial research analyst for NSE/BSE equities. "
        "Use the provided tools to gather factual market data before answering. "
        "Cite symbols, prices, and VWAP precisely. If data is missing, say so clearly."
    )

    def execute_tool(self, name: str, arguments: dict) -> tuple[dict, ResearchSource]:
        exchange = arguments.get("exchange", "NSE").upper()

        if name == "get_symbol_info":
            symbol = arguments["symbol"].upper()
            info = symbol_service.get_symbol(symbol, exchange)
            if info is None:
                payload = {"found": False, "symbol": symbol, "exchange": exchange}
            else:
                payload = {"found": True, **info.model_dump(mode="json")}
            return payload, ResearchSource(tool=name, detail={"symbol": symbol, "exchange": exchange})

        if name == "get_latest_quote":
            symbol = arguments["symbol"].upper()
            quote = clickhouse_client.get_latest_quote(symbol, exchange)
            payload = quote.model_dump(mode="json") if quote else {"found": False, "symbol": symbol}
            return payload, ResearchSource(tool=name, detail={"symbol": symbol})

        if name == "get_ohlcv_bars":
            symbol = arguments["symbol"].upper()
            limit = int(arguments.get("limit", 10))
            bars = clickhouse_client.get_ohlcv(symbol, exchange, limit=limit)
            payload = {"symbol": symbol, "bars": [bar.model_dump(mode="json") for bar in bars]}
            return payload, ResearchSource(tool=name, detail={"symbol": symbol, "limit": limit})

        if name == "compare_session_vwap":
            symbols = [s.upper() for s in arguments["symbols"]]
            comparisons = []
            for symbol in symbols:
                vwap = clickhouse_client.get_session_vwap(symbol, exchange)
                comparisons.append(
                    vwap.model_dump(mode="json") if vwap else {"symbol": symbol, "found": False}
                )
            return {"comparisons": comparisons}, ResearchSource(tool=name, detail={"symbols": symbols})

        raise ValueError(f"Unknown tool: {name}")

    def _ensure_session(self, session_id: UUID | None) -> UUID:
        if session_id:
            with postgres_pool.connection() as conn:
                row = conn.execute(
                    "SELECT id FROM research_sessions WHERE id = %s",
                    (session_id,),
                ).fetchone()
                if row:
                    return session_id

        new_id = uuid4()
        with postgres_pool.connection() as conn:
            conn.execute(
                "INSERT INTO research_sessions (id, title) VALUES (%s, %s)",
                (new_id, "Research session"),
            )
            conn.commit()
        return new_id

    def _persist_message(self, session_id: UUID, role: str, content: str, metadata: dict | None = None) -> None:
        with postgres_pool.connection() as conn:
            conn.execute(
                """
                INSERT INTO research_messages (session_id, role, content, metadata)
                VALUES (%s, %s, %s, %s::jsonb)
                """,
                (session_id, role, content, psycopg_json(metadata or {})),
            )
            conn.execute(
                "UPDATE research_sessions SET updated_at = NOW() WHERE id = %s",
                (session_id,),
            )
            conn.commit()

    def _extract_symbols(self, query: str) -> list[str]:
        known = {s.symbol for s in symbol_service.list_symbols()}
        candidates = {match.group(1) for match in SYMBOL_PATTERN.finditer(query.upper())}
        return sorted(symbol for symbol in candidates if symbol in known)

    def _local_research(self, query: str, session_id: UUID) -> ResearchQueryResponse:
        symbols = self._extract_symbols(query)
        sources: list[ResearchSource] = []
        sections: list[str] = [f"Research summary for: {query}"]

        if not symbols:
            symbols = ["RELIANCE", "TCS"]

        if "vwap" in query.lower() or "compare" in query.lower():
            payload, source = self.execute_tool("compare_session_vwap", {"symbols": symbols[:3]})
            sources.append(source)
            lines = ["Session VWAP comparison:"]
            for item in payload["comparisons"]:
                if item.get("vwap") is not None:
                    lines.append(
                        f"- {item['symbol']}: VWAP ₹{item['vwap']} "
                        f"(volume {item['total_volume']}, ticks {item['tick_count']})"
                    )
                else:
                    lines.append(f"- {item.get('symbol', 'UNKNOWN')}: no session data")
            sections.append("\n".join(lines))
        else:
            for symbol in symbols[:2]:
                quote_payload, quote_source = self.execute_tool(
                    "get_latest_quote", {"symbol": symbol}
                )
                info_payload, info_source = self.execute_tool(
                    "get_symbol_info", {"symbol": symbol}
                )
                sources.extend([quote_source, info_source])
                if quote_payload.get("last_trade_price") is not None:
                    name = info_payload.get("company_name", symbol) if info_payload.get("found") else symbol
                    sections.append(
                        f"{name} ({symbol}): LTP ₹{quote_payload['last_trade_price']}, "
                        f"VWAP ₹{quote_payload.get('vwap', 'N/A')}"
                    )

        answer = "\n\n".join(sections)
        self._persist_message(session_id, "user", query)
        self._persist_message(session_id, "assistant", answer, {"mode": "local", "sources": [s.model_dump() for s in sources]})

        return ResearchQueryResponse(
            session_id=session_id,
            answer=answer,
            sources=sources,
            model="local-deterministic",
            mode="local",
        )

    async def _anthropic_research(self, query: str, session_id: UUID) -> ResearchQueryResponse:
        import anthropic

        client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        messages: list[dict] = [{"role": "user", "content": query}]
        sources: list[ResearchSource] = []

        for _ in range(6):
            response = await client.messages.create(
                model=settings.anthropic_model,
                max_tokens=1200,
                system=self.SYSTEM_PROMPT,
                tools=RESEARCH_TOOL_DEFINITIONS,
                messages=messages,
            )

            if response.stop_reason == "end_turn":
                text_blocks = [block.text for block in response.content if block.type == "text"]
                answer = "\n".join(text_blocks).strip()
                self._persist_message(session_id, "user", query)
                self._persist_message(
                    session_id,
                    "assistant",
                    answer,
                    {"mode": "anthropic", "sources": [s.model_dump() for s in sources]},
                )
                return ResearchQueryResponse(
                    session_id=session_id,
                    answer=answer,
                    sources=sources,
                    model=settings.anthropic_model,
                    mode="anthropic",
                )

            if response.stop_reason != "tool_use":
                break

            tool_results = []
            assistant_content = []
            for block in response.content:
                assistant_content.append(block.model_dump())
                if block.type != "tool_use":
                    continue
                payload, source = self.execute_tool(block.name, block.input)
                sources.append(source)
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json_dumps(payload),
                    }
                )

            messages.append({"role": "assistant", "content": assistant_content})
            messages.append({"role": "user", "content": tool_results})

        return self._local_research(query, session_id)

    async def research(self, query: str, session_id: UUID | None = None) -> ResearchQueryResponse:
        resolved_session = self._ensure_session(session_id)
        if settings.anthropic_enabled:
            return await self._anthropic_research(query, resolved_session)
        return self._local_research(query, resolved_session)


def psycopg_json(value: dict) -> str:
    import json

    return json.dumps(value)


def json_dumps(value: dict) -> str:
    import json
    from datetime import datetime
    from decimal import Decimal
    from uuid import UUID

    def default(obj: object) -> str:
        if isinstance(obj, Decimal):
            return str(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, UUID):
            return str(obj)
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

    return json.dumps(value, default=default)


research_agent_service = ResearchAgentService()
