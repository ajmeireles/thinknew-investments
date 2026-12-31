ALTER TABLE financial_events
    ADD COLUMN fx_rate_source TEXT,
    ADD COLUMN fx_rate_timestamp TIMESTAMPTZ;
