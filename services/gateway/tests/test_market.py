from decimal import Decimal
from unittest.mock import patch

from app.models.schemas import QuoteResponse


def test_get_quotes_missing_query_param(client):
    response = client.get("/api/v1/quotes")
    assert response.status_code == 422


def test_get_quotes_empty_symbols(client):
    response = client.get("/api/v1/quotes?symbols=%20,%20")
    assert response.status_code == 400
    assert "symbol" in response.json()["detail"].lower()


def test_get_ohlcv_invalid_interval(client):
    response = client.get("/api/v1/ohlcv/RELIANCE?interval=5m")
    assert response.status_code == 400
    assert "1m" in response.json()["detail"]


def test_get_vwap_rejects_non_session_window(client):
    response = client.get("/api/v1/analytics/RELIANCE/vwap?window=day")
    assert response.status_code == 400
    assert "session" in response.json()["detail"].lower()


def test_get_quote_not_found_when_clickhouse_empty(client):
    with patch("app.routers.market.clickhouse_client.get_latest_quote", return_value=None):
        response = client.get("/api/v1/quotes/NOTREAL")
    assert response.status_code == 404


def test_get_quote_success(client, mock_quote: QuoteResponse):
    with patch("app.routers.market.clickhouse_client.get_latest_quote", return_value=mock_quote):
        response = client.get("/api/v1/quotes/RELIANCE")
    assert response.status_code == 200
    body = response.json()
    assert body["symbol"] == "RELIANCE"
    assert Decimal(body["last_trade_price"]) == mock_quote.last_trade_price


def test_get_quotes_requires_symbols_integration(client, integration_ready):
    response = client.get("/api/v1/quotes")
    assert response.status_code == 422


def test_get_quote_not_found_integration(client, integration_ready):
    response = client.get("/api/v1/quotes/NOTREAL")
    assert response.status_code == 404


def test_get_ohlcv_invalid_interval_integration(client, integration_ready):
    response = client.get("/api/v1/ohlcv/RELIANCE?interval=5m")
    assert response.status_code == 400
