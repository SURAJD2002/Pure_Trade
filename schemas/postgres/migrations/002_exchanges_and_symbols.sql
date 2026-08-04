-- 002_exchanges_and_symbols.sql
-- Reference data for NSE/BSE listed instruments.

CREATE TABLE IF NOT EXISTS exchanges (
    code        VARCHAR(8) PRIMARY KEY,
    name        TEXT NOT NULL,
    country     VARCHAR(2) NOT NULL DEFAULT 'IN',
    timezone    TEXT NOT NULL DEFAULT 'Asia/Kolkata',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS symbols (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol          VARCHAR(32) NOT NULL,
    exchange_code   VARCHAR(8) NOT NULL REFERENCES exchanges(code),
    company_name    TEXT NOT NULL,
    sector          TEXT,
    isin            VARCHAR(12),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    listed_at       DATE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (symbol, exchange_code)
);

CREATE INDEX IF NOT EXISTS idx_symbols_exchange ON symbols(exchange_code);
CREATE INDEX IF NOT EXISTS idx_symbols_active ON symbols(is_active) WHERE is_active = TRUE;

INSERT INTO exchanges (code, name) VALUES
    ('NSE', 'National Stock Exchange of India'),
    ('BSE', 'BSE Limited')
ON CONFLICT (code) DO NOTHING;
