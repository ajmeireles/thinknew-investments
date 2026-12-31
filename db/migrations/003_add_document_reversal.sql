ALTER TABLE source_documents
    ADD COLUMN status TEXT NOT NULL DEFAULT 'ACTIVE',
    ADD COLUMN reversed_at TIMESTAMPTZ,
    ADD COLUMN reversal_reason TEXT;

ALTER TABLE source_documents
    ADD CONSTRAINT source_documents_status_check
    CHECK (status IN ('ACTIVE', 'REVERSED'));

ALTER TABLE financial_events
    ADD COLUMN voided_at TIMESTAMPTZ,
    ADD COLUMN void_reason TEXT;
