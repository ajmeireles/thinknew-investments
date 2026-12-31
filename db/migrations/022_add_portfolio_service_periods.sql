-- Record provider-branch periods without changing canonical financial facts.
-- A period belongs to a portfolio and is selected by source-document provenance.
-- Tax policies may use this context later; the ledger itself remains provider-neutral.

CREATE TABLE portfolio_service_periods (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    provider_branch_code TEXT NOT NULL,
    branch_country CHAR(2) NOT NULL,
    effective_from DATE NOT NULL,
    effective_to DATE,
    evidence_source_document_id UUID REFERENCES source_documents(id),
    confirmation_status TEXT NOT NULL DEFAULT 'CONFIRMED',
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (effective_to IS NULL OR effective_to >= effective_from),
    CHECK (char_length(branch_country) = 2),
    CHECK (confirmation_status IN ('CONFIRMED', 'UNCONFIRMED', 'SUPERSEDED')),
    UNIQUE (portfolio_id, effective_from)
);

ALTER TABLE source_documents
    ADD COLUMN portfolio_service_period_id UUID
    REFERENCES portfolio_service_periods(id);

CREATE INDEX portfolio_service_periods_lookup_idx
    ON portfolio_service_periods (portfolio_id, effective_from, effective_to);

CREATE INDEX source_documents_service_period_idx
    ON source_documents (portfolio_service_period_id);
