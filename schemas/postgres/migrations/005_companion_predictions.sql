-- Local TradingView Companion Test Mode — prediction log (no execution).
CREATE TABLE IF NOT EXISTS companion_predictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol VARCHAR(32) NOT NULL,
    exchange_code VARCHAR(8) NOT NULL DEFAULT 'NSE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    mode TEXT NOT NULL,
    model TEXT NOT NULL,
    trend TEXT NOT NULL,
    market_structure TEXT NOT NULL,
    support_levels JSONB NOT NULL DEFAULT '[]'::jsonb,
    resistance_levels JSONB NOT NULL DEFAULT '[]'::jsonb,
    entry_zone TEXT NOT NULL,
    stop_loss TEXT NOT NULL,
    target TEXT NOT NULL,
    confidence_pct NUMERIC(5, 2) NOT NULL,
    rationale TEXT NOT NULL,
    tradingview_notes TEXT,
    pure_trade_reasoning TEXT NOT NULL,
    key_differences TEXT,
    reference_price NUMERIC(18, 4),
    reference_vwap NUMERIC(18, 4),
    data_disclaimer TEXT NOT NULL,
    outcome_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (outcome_status IN ('pending', 'hit_target', 'hit_stop', 'expired', 'skipped', 'other')),
    outcome_notes TEXT,
    outcome_price NUMERIC(18, 4),
    outcome_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_companion_predictions_symbol_created
    ON companion_predictions (symbol, created_at DESC);
