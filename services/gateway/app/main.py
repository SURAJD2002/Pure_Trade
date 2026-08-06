from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.clickhouse import clickhouse_client
from app.db.postgres import postgres_pool
from app.db.redis import redis_client
from app.routers import companion, health, market, market_intel, research, symbols, websocket


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    postgres_pool.open()
    clickhouse_client.open()
    redis_client.open()
    yield
    redis_client.close()
    clickhouse_client.close()
    postgres_pool.close()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Pure Trade API — market data, research agent, and live streaming",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(symbols.router)
    app.include_router(market.router)
    app.include_router(market_intel.router)
    app.include_router(research.router)
    app.include_router(companion.router)
    app.include_router(websocket.router)

    return app


app = create_app()
