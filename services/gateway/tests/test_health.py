from unittest.mock import patch

from app.db.clickhouse import ClickHouseClient


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"] == "0.1.0"
    assert "dependencies" in body
    assert "postgres" in body["dependencies"]
    assert "clickhouse" in body["dependencies"]
    assert "redis" in body["dependencies"]
    assert "anthropic" in body["dependencies"]


def test_health_ready_reports_degraded_without_dependencies(client):
    with (
        patch("app.routers.health.postgres_pool.ping", return_value=False),
        patch("app.routers.health.clickhouse_client.ping", return_value=False),
        patch("app.routers.health.redis_client.ping", return_value=False),
    ):
        response = client.get("/health/ready")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "degraded"
    assert body["dependencies"]["postgres"] == "down"
    assert body["dependencies"]["clickhouse"] == "down"
    assert body["dependencies"]["redis"] == "down"


def test_ohlcv_rejects_unsupported_interval_before_query():
    client = ClickHouseClient()
    try:
        client.get_ohlcv("RELIANCE", interval="5m")
        assert False, "expected ValueError"
    except ValueError as exc:
        assert "1m" in str(exc)
