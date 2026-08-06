#!/usr/bin/env python3
"""Seed NSE/BSE symbol master and synthetic tick data for local development."""

from __future__ import annotations

import argparse
import os
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import clickhouse_connect
import psycopg

IST = ZoneInfo("Asia/Kolkata")

# Equities: (symbol, exchange, name, sector, instrument_type, asset_class, base_price, tv_symbol)
EQUITY_SYMBOLS = [
    ("RELIANCE", "NSE", "Reliance Industries Ltd", "Energy", "EQUITY", "EQUITY", 2450.0, "NSE:RELIANCE"),
    ("TCS", "NSE", "Tata Consultancy Services Ltd", "IT", "EQUITY", "EQUITY", 3850.0, "NSE:TCS"),
    ("INFY", "NSE", "Infosys Ltd", "IT", "EQUITY", "EQUITY", 1620.0, "NSE:INFY"),
    ("HDFCBANK", "NSE", "HDFC Bank Ltd", "Financial Services", "EQUITY", "EQUITY", 1680.0, "NSE:HDFCBANK"),
    ("ICICIBANK", "NSE", "ICICI Bank Ltd", "Financial Services", "EQUITY", "EQUITY", 1120.0, "NSE:ICICIBANK"),
    ("SBIN", "NSE", "State Bank of India", "Financial Services", "EQUITY", "EQUITY", 820.0, "NSE:SBIN"),
    ("BHARTIARTL", "NSE", "Bharti Airtel Ltd", "Telecom", "EQUITY", "EQUITY", 1580.0, "NSE:BHARTIARTL"),
    ("ITC", "NSE", "ITC Ltd", "FMCG", "EQUITY", "EQUITY", 460.0, "NSE:ITC"),
    ("LT", "NSE", "Larsen & Toubro Ltd", "Industrials", "EQUITY", "EQUITY", 3450.0, "NSE:LT"),
    ("AXISBANK", "NSE", "Axis Bank Ltd", "Financial Services", "EQUITY", "EQUITY", 1180.0, "NSE:AXISBANK"),
]

INDEX_SYMBOLS = [
    ("NIFTY", "NSE", "Nifty 50", "Index", "INDEX", "INDEX", 24500.0, "NSE:NIFTY"),
    ("BANKNIFTY", "NSE", "Nifty Bank", "Index", "INDEX", "INDEX", 52000.0, "NSE:BANKNIFTY"),
    ("FINNIFTY", "NSE", "Nifty Financial Services", "Index", "INDEX", "INDEX", 23500.0, "NSE:CNXFINANCE"),
    ("MIDCPNIFTY", "NSE", "Nifty Midcap Select", "Index", "INDEX", "INDEX", 12800.0, "NSE:NIFTY_MID_SELECT"),
    ("SENSEX", "BSE", "S&P BSE Sensex", "Index", "INDEX", "INDEX", 80500.0, "BSE:SENSEX"),
    ("BANKEX", "BSE", "BSE Bankex", "Index", "INDEX", "INDEX", 58000.0, "BSE:BANKEX"),
    ("INDIAVIX", "NSE", "India VIX", "Volatility", "VOLATILITY", "VOLATILITY", 13.5, "NSE:INDIAVIX"),
]

ALL_SYMBOLS = EQUITY_SYMBOLS + INDEX_SYMBOLS

# Back-compat alias used by older docs
NSE_SYMBOLS = [(s[0], s[2], s[3], s[6]) for s in EQUITY_SYMBOLS]


def postgres_dsn() -> str:
    user = os.getenv("POSTGRES_USER", "puretrade")
    password = os.getenv("POSTGRES_PASSWORD", "puretrade_secret")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "pure_trade")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


def _has_instrument_columns(cur: psycopg.Cursor) -> bool:
    cur.execute(
        """
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'symbols' AND column_name = 'instrument_type'
        """
    )
    return cur.fetchone() is not None


def seed_symbols(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO exchanges (code, name) VALUES
                ('NSE', 'National Stock Exchange of India'),
                ('BSE', 'BSE Limited')
            ON CONFLICT (code) DO NOTHING
            """
        )
        rich = _has_instrument_columns(cur)
        for symbol, exchange, name, sector, itype, aclass, _base, tv in ALL_SYMBOLS:
            if rich:
                cur.execute(
                    """
                    INSERT INTO symbols (
                        symbol, exchange_code, company_name, sector, is_active,
                        instrument_type, asset_class, display_name, quote_currency, tv_symbol
                    )
                    VALUES (%s, %s, %s, %s, TRUE, %s, %s, %s, 'INR', %s)
                    ON CONFLICT (symbol, exchange_code) DO UPDATE
                    SET company_name = EXCLUDED.company_name,
                        sector = EXCLUDED.sector,
                        instrument_type = EXCLUDED.instrument_type,
                        asset_class = EXCLUDED.asset_class,
                        display_name = EXCLUDED.display_name,
                        tv_symbol = EXCLUDED.tv_symbol,
                        updated_at = NOW()
                    """,
                    (symbol, exchange, name, sector, itype, aclass, name, tv),
                )
            else:
                cur.execute(
                    """
                    INSERT INTO symbols (symbol, exchange_code, company_name, sector, is_active)
                    VALUES (%s, %s, %s, %s, TRUE)
                    ON CONFLICT (symbol, exchange_code) DO UPDATE
                    SET company_name = EXCLUDED.company_name,
                        sector = EXCLUDED.sector,
                        updated_at = NOW()
                    """,
                    (symbol, exchange, name, sector),
                )
    conn.commit()
    print(f"Seeded {len(ALL_SYMBOLS)} symbols ({len(EQUITY_SYMBOLS)} equities + {len(INDEX_SYMBOLS)} indices)")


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
    for symbol, exchange, _name, _sector, itype, _aclass, base_price, _tv in ALL_SYMBOLS:
        price = base_price
        tick_time = session_open
        # Slightly different drift profiles for indices vs equities / VIX
        for i in range(ticks_per_symbol):
            if itype == "VOLATILITY":
                drift = random.uniform(-0.004, 0.004)
            elif itype == "INDEX":
                drift = random.uniform(-0.0012, 0.0012)
            else:
                drift = random.uniform(-0.002, 0.002)
            # Mild trend component so structure isn't pure noise
            drift += 0.00005 if i % 17 == 0 else 0.0
            price = max(0.5, price * (1 + drift))
            spread = price * (0.00005 if itype in {"INDEX", "VOLATILITY"} else 0.0002)
            volume = random.randint(50, 2000) if itype != "VOLATILITY" else random.randint(1, 20)
            rows.append(
                [
                    symbol,
                    exchange,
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
    parser.add_argument("--ticks", type=int, default=180, help="Ticks per symbol")
    parser.add_argument("--skip-ticks", action="store_true")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    env_path = root / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if not line.strip() or line.strip().startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

    with psycopg.connect(postgres_dsn()) as conn:
        seed_symbols(conn)
    if not args.skip_ticks:
        seed_ticks(args.ticks)
    return 0


if __name__ == "__main__":
    sys.exit(main())
