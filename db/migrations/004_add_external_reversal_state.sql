ALTER TABLE external_sync_records
    ADD COLUMN reversal_status TEXT NOT NULL DEFAULT 'NOT_REQUESTED',
    ADD COLUMN reversal_requested_at TIMESTAMPTZ,
    ADD COLUMN reversed_at TIMESTAMPTZ,
    ADD COLUMN reversal_error TEXT;

ALTER TABLE external_sync_records
    ADD CONSTRAINT external_sync_reversal_status_check
    CHECK (
        reversal_status IN (
            'NOT_REQUESTED',
            'REQUESTED',
            'REVERSED',
            'FAILED',
            'BLOCKED'
        )
    );
