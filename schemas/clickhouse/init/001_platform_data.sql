-- ClickHouse platform_data schema for NSE/BSE tick storage and OHLCV aggregates.

CREATE DATABASE IF NOT EXISTS platform_data;

CREATE TABLE IF NOT EXISTS platform_data.nse_bse_ticks (
    symbol LowCardinality(String),
    exchange LowCardinality(String),
    timestamp DateTime64(9, 'Asia/Kolkata') CODEC(DoubleDelta, LZ4),
    bid_price Decimal(18, 4) CODEC(T64, ZSTD),
    ask_price Decimal(18, 4) CODEC(T64, ZSTD),
    last_trade_price Decimal(18, 4) CODEC(T64, ZSTD),
    last_trade_volume UInt32 CODEC(T64, ZSTD),
    sequence_number UInt64 CODEC(DoubleDelta, LZ4)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(timestamp)
ORDER BY (exchange, symbol, timestamp)
SETTINGS index_granularity = 8192;

CREATE TABLE IF NOT EXISTS platform_data.ohlcv_1m_bars (
    symbol LowCardinality(String),
    exchange LowCardinality(String),
    timestamp DateTime('Asia/Kolkata'),
    open Decimal(18, 4),
    high Decimal(18, 4),
    low Decimal(18, 4),
    close Decimal(18, 4),
    volume UInt64,
    vwap Decimal(18, 4)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(timestamp)
ORDER BY (exchange, symbol, timestamp)
SETTINGS index_granularity = 8192;

CREATE MATERIALIZED VIEW IF NOT EXISTS platform_data.mv_ohlcv_1m
TO platform_data.ohlcv_1m_bars AS
SELECT
    symbol,
    exchange,
    toStartOfMinute(timestamp) AS timestamp,
    argMin(last_trade_price, timestamp) AS open,
    max(last_trade_price) AS high,
    min(last_trade_price) AS low,
    argMax(last_trade_price, timestamp) AS close,
    sum(last_trade_volume) AS volume,
    sum(last_trade_price * last_trade_volume) / sum(last_trade_volume) AS vwap
FROM platform_data.nse_bse_ticks
WHERE last_trade_price > 0 AND last_trade_volume > 0
GROUP BY symbol, exchange, timestamp;
