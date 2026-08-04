#!/usr/bin/env python3
"""Seed NSE symbol master and synthetic tick data for local development."""

from __future__ import annotations

import argparse
import os
import random
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

import clickhouse_connect
import psycopg

IST = ZoneInfo("Asia/Kolkata")

NSE_SYMBOLS = [
    ("RELIANCE", "Reliance Industries Ltd", "Energy", 2450.0),
    ("TCS", "Tata Consultancy Services Ltd", "IT", 3850.0),
    ("INFY", "Infosys Ltd", "IT", 1620.0),
    ("HDFCBANK", "HDFC Bank Ltd", "Financial Services", 1680.0),
    ("ICICIBANK", "ICICI Bank Ltd", "Financial Services", 1120.0),
    ("SBIN", "State Bank of India", "Financial Services", 820.0),
    ("BHARTIARTL", "Bharti Airtel Ltd", "Telecom", 1580.0),
    ("ITC", "ITC Ltd", "FMCG", 460.0),
    ("LT", "Larsen & Toubro Ltd", "Industrials", 3450.0),
    ("AXISBANK", "Axis Bank Ltd", "Financial Services", 1180.0),
]


def postgres_dsn() -> str:
    user = os.getenv("POSTGRES_USER", "puretrade")
    password = os.getenv("POSTGRES_PASSWORD", "puretrade_secret")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "pure_trade")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


def seed_symbols(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        for symbol, name, sector, _ in NSE_SYMBOLS:
            cur.execute(
                """
                INSERT INTO symbols (symbol, exchange_code, company_name, sector, is_active)
                VALUES (%s, 'NSE', %s, %s, TRUE)
                ON CONFLICT (symbol, exchange_code) DO UPDATE
                SET company_name = EXCLUDED.company_name,
                    sector = EXCLUDED.sector,
                    updated_at = NOW()
                """,
                (symbol, name, sector),
            )
    conn.commit()
    print(f"Seeded {len(NSE_SYMBOLS)} NSE symbols in PostgreSQL")


def seed_ticks(ticks_per_symbol: int) -> None:
    client = clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
        database=os.getenv("CLICKHOUSE_DATABASE", "platform_data"),
    )

    now = datetime.now(IST)
    session_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
    if now < session_open:
        session_open -= timedelta(days=1)

    rows: list[list] = []
    seq = 1
    for symbol, _, _, base_price in NSE_SYMBOLS:
        price = base_price
        tick_time = session_open
        for _ in range(ticks_per_symbol):
            drift = random.uniform(-0.002, 0.002)
            price = max(1.0, price * (1 + drift))
            spread = price * 0.0002
            volume = random.randint(10, 500)
            rows.append(
                [
                    symbol,
                    "NSE",
                    tick_time,
                    round(price - spread, 4),
                    round(price + spread, 4),
                    round(price, 4),
                    volume,
                    seq,
                ]
            )
            seq += 1
            tick_time += timedelta(seconds=random.randint(1, 5))

    client.insert(
        "nse_bse_ticks",
        rows,
        column_names=[
            "symbol",
            "exchange",
            "timestamp",
            "bid_price",
            "ask_price",
            "last_trade_price",
            "last_trade_volume",
            "sequence_number",
        ],
    )
    print(f"Inserted {len(rows)} ticks into ClickHouse")


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed Pure Trade development data")
    parser.add_argument("--ticks", type=int, default=120, help="Ticks per symbol")
    parser.add_argument("--skip-ticks", action="store_true")
    args = parser.parse_args()

    with psycopg.connect(postgres_dsn()) as conn:
        seed_symbols(conn)

    if not args.skip_ticks:
        seed_ticks(args.ticks)

    return 0


if __name__ == "__main__":
    sys.exit(main())
