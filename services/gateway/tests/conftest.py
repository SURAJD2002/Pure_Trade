
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.models.schemas import QuoteResponse, SymbolResponse, VWAPResponse


@pytest.fixture(scope="session")
def client() -> TestClient:
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def integration_ready(client: TestClient) -> None:
    response = client.get("/health/ready")
    body = response.json()
    if body["status"] != "ok":
        pytest.skip("Integration dependencies are not available")


@pytest.fixture
def mock_symbol() -> SymbolResponse:
    return SymbolResponse(
        id=uuid4(),
        symbol="RELIANCE",
        exchange_code="NSE",
        company_name="Reliance Industries Ltd",
        sector="Energy",
        isin=None,
        is_active=True,
    )


@pytest.fixture
def mock_quote() -> QuoteResponse:
    return QuoteResponse(
        symbol="RELIANCE",
        exchange="NSE",
        timestamp=datetime.now(UTC),
        bid_price=Decimal("2849.50"),
        ask_price=Decimal("2850.50"),
        last_trade_price=Decimal("2850.00"),
        last_trade_volume=100,
        vwap=Decimal("2848.75"),
    )


@pytest.fixture
def mock_vwap() -> VWAPResponse:
    return VWAPResponse(
        symbol="RELIANCE",
        exchange="NSE",
        window="session",
        vwap=Decimal("2848.75"),
        total_volume=15000,
        tick_count=120,
    )
