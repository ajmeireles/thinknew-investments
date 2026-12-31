ALTER TABLE external_sync_records
    ADD COLUMN reversal_initiator TEXT,
    ADD COLUMN reversal_requested_by TEXT,
    ADD COLUMN reversal_request_reason TEXT,
    ADD COLUMN reversal_remote_id TEXT;

ALTER TABLE external_sync_records
    ADD CONSTRAINT external_sync_reversal_initiator_check
    CHECK (
        reversal_initiator IS NULL
        OR reversal_initiator IN ('USER', 'SYSTEM', 'PROVIDER')
    );
