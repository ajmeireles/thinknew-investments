ALTER TABLE financial_events
    ADD CONSTRAINT financial_events_original_amount_currency_check
        CHECK (
            (original_amount IS NULL AND original_currency IS NULL)
            OR (original_amount IS NOT NULL AND original_currency IS NOT NULL)
        ),
    ADD CONSTRAINT financial_events_fx_amount_check
        CHECK (fx_rate IS NULL OR original_amount IS NOT NULL);
