ALTER TABLE portfolios
    ADD CONSTRAINT portfolios_base_currency_format_check
        CHECK (base_currency ~ '^[A-Z]{3}$');

ALTER TABLE instruments
    ADD CONSTRAINT instruments_quote_currency_format_check
        CHECK (quote_currency IS NULL OR quote_currency ~ '^[A-Z]{3}$');

ALTER TABLE financial_events
    ADD CONSTRAINT financial_events_currency_format_check
        CHECK (currency IS NULL OR currency ~ '^[A-Z]{3}$'),
    ADD CONSTRAINT financial_events_original_currency_format_check
        CHECK (
            original_currency IS NULL
            OR original_currency ~ '^[A-Z]{3}$'
        );
