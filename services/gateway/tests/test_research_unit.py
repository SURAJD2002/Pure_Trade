from decimal import Decimal
from unittest.mock import patch
from uuid import uuid4

import pytest

from app.models.schemas import VWAPResponse
from app.services.research_agent import ResearchAgentService


@pytest.mark.asyncio
async def test_execute_compare_session_vwap(mock_vwap):
    service = ResearchAgentService()
    with patch("app.services.research_agent.clickhouse_client") as clickhouse:
        clickhouse.get_session_vwap.return_value = mock_vwap
        payload, source = service.execute_tool(
            "compare_session_vwap",
            {"symbols": ["RELIANCE", "TCS"]},
        )

    assert source.tool == "compare_session_vwap"
    assert len(payload["comparisons"]) == 2


@pytest.mark.asyncio
async def test_execute_get_latest_quote(mock_quote):
    service = ResearchAgentService()
    with patch("app.services.research_agent.clickhouse_client") as clickhouse:
        clickhouse.get_latest_quote.return_value = mock_quote
        payload, source = service.execute_tool("get_latest_quote", {"symbol": "RELIANCE"})

    assert source.tool == "get_latest_quote"
    assert payload["symbol"] == "RELIANCE"


@pytest.mark.asyncio
async def test_local_research_without_database():
    service = ResearchAgentService()
    with (
        patch.object(service, "_ensure_session", return_value=uuid4()),
        patch.object(service, "_persist_message"),
        patch("app.services.research_agent.symbol_service") as symbols,
        patch("app.services.research_agent.clickhouse_client") as clickhouse,
    ):
        symbols.list_symbols.return_value = []
        clickhouse.get_session_vwap.return_value = VWAPResponse(
            symbol="RELIANCE",
            exchange="NSE",
            window="session",
            vwap=Decimal("100.00"),
            total_volume=1000,
            tick_count=50,
        )
        result = await service.research("Compare session VWAP for RELIANCE and TCS")

    assert result.mode == "local"
    assert "VWAP" in result.answer
