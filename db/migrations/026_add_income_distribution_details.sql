-- Preserve dividend entitlement quantities and per-unit distributions separately
-- from the financial position quantity used by the cost-basis engine.

CREATE TABLE income_distribution_details (
    financial_event_id UUID PRIMARY KEY REFERENCES financial_events(id),
    income_kind TEXT NOT NULL DEFAULT 'DIVIDEND',
    entitlement_quantity NUMERIC NOT NULL,
    distribution_per_unit_amount NUMERIC NOT NULL,
    distribution_unit_currency CHAR(3) NOT NULL,
    gross_original_amount NUMERIC,
    gross_original_currency CHAR(3),
    ex_date DATE,
    record_date DATE,
    calculation_status TEXT NOT NULL DEFAULT 'UNKNOWN',
    evidence_source_document_id UUID REFERENCES source_documents(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (income_kind IN ('DIVIDEND', 'INTEREST', 'OTHER_DISTRIBUTION')),
    CHECK (entitlement_quantity > 0),
    CHECK (distribution_per_unit_amount >= 0),
    CHECK (gross_original_amount IS NULL OR gross_original_amount >= 0),
    CHECK (calculation_status IN ('DOCUMENTARY_CONFIRMED', 'MANUAL_CALCULATION', 'UNKNOWN'))
);

CREATE INDEX income_distribution_details_kind_idx
    ON income_distribution_details (income_kind, ex_date, financial_event_id);
