ALTER TABLE financial_events
    ADD CONSTRAINT financial_events_fx_context_check
        CHECK (
            fx_rate IS NULL
            OR (currency IS NOT NULL AND original_currency IS NOT NULL)
        ),
    ADD CONSTRAINT financial_events_fx_source_check
        CHECK (fx_rate_source IS NULL OR fx_rate IS NOT NULL),
    ADD CONSTRAINT financial_events_fx_timestamp_check
        CHECK (fx_rate_timestamp IS NULL OR fx_rate IS NOT NULL);
