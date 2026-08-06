-- 006_instrument_taxonomy.sql
-- Future-ready instrument taxonomy for equities, indices, and later asset classes.
-- Does not implement options/broker execution — schema only for extensibility.

ALTER TABLE symbols
    ADD COLUMN IF NOT EXISTS instrument_type VARCHAR(32) NOT NULL DEFAULT 'EQUITY',
    ADD COLUMN IF NOT EXISTS asset_class VARCHAR(32) NOT NULL DEFAULT 'EQUITY',
    ADD COLUMN IF NOT EXISTS display_name TEXT,
    ADD COLUMN IF NOT EXISTS quote_currency VARCHAR(8) NOT NULL DEFAULT 'INR',
    ADD COLUMN IF NOT EXISTS tv_symbol VARCHAR(64);

COMMENT ON COLUMN symbols.instrument_type IS
    'EQUITY | INDEX | SECTOR_INDEX | VOLATILITY | FUTURE | OPTION | FOREX | COMMODITY | CRYPTO | OTHER';
COMMENT ON COLUMN symbols.asset_class IS
    'EQUITY | INDEX | VOLATILITY | DERIVATIVE | FX | COMMODITY | CRYPTO | OTHER';

CREATE INDEX IF NOT EXISTS idx_symbols_instrument_type ON symbols(instrument_type);
CREATE INDEX IF NOT EXISTS idx_symbols_asset_class ON symbols(asset_class);

UPDATE symbols
SET instrument_type = 'EQUITY',
    asset_class = 'EQUITY',
    display_name = COALESCE(display_name, company_name)
WHERE instrument_type = 'EQUITY' OR instrument_type IS NULL;
