from __future__ import annotations

from typing import Any

import redis

from app.config import settings


class RedisClient:
    """Thin Redis wrapper for cache and future pub/sub fan-out."""

    def __init__(self) -> None:
        self._client: redis.Redis | None = None

    def open(self) -> None:
        if self._client is None:
            self._client = redis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                password=settings.redis_password or None,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
            )

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None

    def ping(self) -> bool:
        try:
            if self._client is None:
                self.open()
            assert self._client is not None
            return bool(self._client.ping())
        except Exception:  # noqa: BLE001 — health probe must never raise
            return False

    def get(self, key: str) -> str | None:
        if self._client is None:
            raise RuntimeError("Redis client is not initialized")
        value = self._client.get(key)
        return value if isinstance(value, str) else None

    def set(self, key: str, value: str, ex: int | None = None) -> bool:
        if self._client is None:
            raise RuntimeError("Redis client is not initialized")
        result: Any = self._client.set(key, value, ex=ex)
        return bool(result)

    def delete(self, key: str) -> int:
        if self._client is None:
            raise RuntimeError("Redis client is not initialized")
        return int(self._client.delete(key))


redis_client = RedisClient()
