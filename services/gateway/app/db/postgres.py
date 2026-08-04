from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import settings


class PostgresPool:
    def __init__(self) -> None:
        self._pool: ConnectionPool | None = None

    def open(self) -> None:
        if self._pool is None:
            self._pool = ConnectionPool(
                conninfo=settings.postgres_dsn,
                min_size=0,
                max_size=10,
                open=False,
                kwargs={"row_factory": dict_row},
            )
            self._pool.open()

    def close(self) -> None:
        if self._pool is not None:
            self._pool.close()
            self._pool = None

    @contextmanager
    def connection(self) -> Generator[psycopg.Connection, None, None]:
        if self._pool is None:
            raise RuntimeError("PostgreSQL pool is not initialized")
        with self._pool.connection() as conn:
            yield conn

    def ping(self) -> bool:
        try:
            with self.connection() as conn:
                conn.execute("SELECT 1")
            return True
        except Exception:  # noqa: BLE001 — health probe must never raise
            return False


postgres_pool = PostgresPool()
