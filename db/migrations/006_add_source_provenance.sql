-- Record provenance without coupling the canonical ledger to a provider.
ALTER TABLE source_documents
    ADD COLUMN source_kind TEXT NOT NULL DEFAULT 'UNKNOWN',
    ADD COLUMN source_system TEXT,
    ADD COLUMN entered_by TEXT,
    ADD COLUMN entry_reason TEXT,
    ADD COLUMN source_reference TEXT;
