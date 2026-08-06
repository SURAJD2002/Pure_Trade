from fastapi import APIRouter

from app.config import settings
from app.db.clickhouse import clickhouse_client
from app.db.postgres import postgres_pool
from app.db.redis import redis_client
from app.models.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        dependencies={
            "postgres": "up" if postgres_pool.ping() else "down",
            "clickhouse": "up" if clickhouse_client.ping() else "down",
            "redis": "up" if redis_client.ping() else "down",
            "anthropic": "configured" if settings.anthropic_enabled else "local-mode",
            "gemini": "configured" if settings.gemini_enabled else "demo-mode",
        },
    )


@router.get("/health/ready", response_model=HealthResponse)
def readiness() -> HealthResponse:
    postgres_ok = postgres_pool.ping()
    clickhouse_ok = clickhouse_client.ping()
    redis_ok = redis_client.ping()
    status = "ok" if postgres_ok and clickhouse_ok and redis_ok else "degraded"
    return HealthResponse(
        status=status,
        version=settings.app_version,
        dependencies={
            "postgres": "up" if postgres_ok else "down",
            "clickhouse": "up" if clickhouse_ok else "down",
            "redis": "up" if redis_ok else "down",
        },
    )
