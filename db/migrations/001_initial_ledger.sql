-- Initial canonical ledger schema.
-- Financial values deliberately use unconstrained NUMERIC: application validation
-- must reject unsupported precision rather than silently round source values.

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    tax_residence_country CHAR(2),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE brokers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_code TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (provider_code)
);

CREATE TABLE portfolios (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    broker_id UUID NOT NULL REFERENCES brokers(id),
    external_account_id TEXT,
    display_name TEXT NOT NULL,
    base_currency CHAR(3) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tenant_id, broker_id, external_account_id)
);

CREATE TABLE source_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    source_format TEXT NOT NULL,
    source_filename TEXT,
    content_sha256 TEXT NOT NULL,
    imported_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    UNIQUE (portfolio_id, content_sha256)
);

CREATE TABLE source_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_document_id UUID NOT NULL REFERENCES source_documents(id),
    row_number INTEGER NOT NULL,
    source_transaction_id TEXT,
    raw_row JSONB NOT NULL,
    raw_numeric_fields JSONB NOT NULL DEFAULT '{}'::jsonb,
    normalization_status TEXT NOT NULL DEFAULT 'NORMALIZED',
    normalization_warnings JSONB NOT NULL DEFAULT '[]'::jsonb,
    UNIQUE (source_document_id, row_number)
);

CREATE TABLE instruments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    isin TEXT UNIQUE,
    canonical_name TEXT NOT NULL,
    asset_class TEXT,
    quote_currency CHAR(3),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE financial_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    source_record_id UUID UNIQUE REFERENCES source_records(id),
    instrument_id UUID REFERENCES instruments(id),
    source_transaction_id TEXT,
    event_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'POSTED',
    trade_date DATE,
    value_date DATE,
    settlement_date DATE,
    quantity NUMERIC,
    unit_price NUMERIC,
    gross_amount NUMERIC,
    fee_amount NUMERIC,
    source_withholding_amount NUMERIC,
    domestic_tax_amount NUMERIC,
    net_amount NUMERIC,
    currency CHAR(3),
    original_amount NUMERIC,
    original_currency CHAR(3),
    fx_rate NUMERIC,
    raw_numeric_fields JSONB NOT NULL DEFAULT '{}'::jsonb,
    normalization_warnings JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    -- Quantity sign is event-dependent: buys/deposits may be positive,
    -- sells/migrations may be negative.
    CHECK (unit_price IS NULL OR unit_price >= 0),
    CHECK (fx_rate IS NULL OR fx_rate > 0)
);

CREATE INDEX financial_events_portfolio_date_idx
    ON financial_events (portfolio_id, value_date, id);
CREATE INDEX financial_events_instrument_date_idx
    ON financial_events (instrument_id, value_date, id);
CREATE INDEX source_records_transaction_idx
    ON source_records (source_transaction_id);

CREATE TABLE tax_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    financial_event_id UUID NOT NULL REFERENCES financial_events(id),
    tax_kind TEXT NOT NULL,
    jurisdiction CHAR(2),
    amount NUMERIC,
    rate NUMERIC,
    status TEXT NOT NULL DEFAULT 'UNKNOWN',
    evidence TEXT,
    rule_version TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (amount IS NULL OR amount >= 0),
    CHECK (rate IS NULL OR (rate >= 0 AND rate <= 1))
);

CREATE TABLE external_sync_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    financial_event_id UUID NOT NULL REFERENCES financial_events(id),
    provider TEXT NOT NULL,
    external_record_id TEXT,
    sync_status TEXT NOT NULL DEFAULT 'PENDING',
    last_error TEXT,
    synced_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (provider, external_record_id)
);
