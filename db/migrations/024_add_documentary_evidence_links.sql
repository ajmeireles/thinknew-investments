-- Link normalized events and tax facts to documentary evidence.
ALTER TABLE financial_events
    ADD COLUMN evidence_source_document_id UUID
    REFERENCES source_documents(id);

ALTER TABLE tax_records
    ADD COLUMN evidence_source_document_id UUID
    REFERENCES source_documents(id);

CREATE INDEX financial_events_evidence_document_idx
    ON financial_events (evidence_source_document_id);

CREATE INDEX tax_records_evidence_document_idx
    ON tax_records (evidence_source_document_id);
