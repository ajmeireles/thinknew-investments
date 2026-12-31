-- Audit manual corrections without replacing the original imported evidence.
CREATE TABLE financial_event_corrections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    financial_event_id UUID NOT NULL REFERENCES financial_events(id),
    correction_kind TEXT NOT NULL,
    requested_by TEXT NOT NULL,
    requested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    reason TEXT NOT NULL,
    evidence_source_document_id UUID REFERENCES source_documents(id),
    original_snapshot JSONB NOT NULL,
    corrected_snapshot JSONB NOT NULL,
    status TEXT NOT NULL DEFAULT 'APPLIED',
    applied_at TIMESTAMPTZ,
    applied_by TEXT,
    CHECK (correction_kind IN ('SUPPLEMENT_EVIDENCE', 'MANUAL_CORRECTION', 'SUPERSESSION')),
    CHECK (status IN ('REQUESTED', 'APPLIED', 'REJECTED', 'SUPERSEDED')),
    CHECK (jsonb_typeof(original_snapshot) = 'object'),
    CHECK (jsonb_typeof(corrected_snapshot) = 'object')
);

CREATE INDEX financial_event_corrections_event_idx
    ON financial_event_corrections (financial_event_id, requested_at);

CREATE INDEX financial_event_corrections_evidence_idx
    ON financial_event_corrections (evidence_source_document_id);
