ALTER TABLE financial_events
    ADD COLUMN transfer_lineage_id TEXT,
    ADD COLUMN transfer_role TEXT;

ALTER TABLE financial_events
    ADD CONSTRAINT financial_events_transfer_role_check
    CHECK (
        transfer_role IS NULL
        OR transfer_role IN ('TRANSFER_OUT', 'TRANSFER_IN')
    );

ALTER TABLE financial_events
    ADD CONSTRAINT financial_events_transfer_lineage_required
    CHECK (
        (transfer_role IS NULL AND transfer_lineage_id IS NULL)
        OR (
            transfer_role IS NOT NULL
            AND transfer_lineage_id IS NOT NULL
            AND btrim(transfer_lineage_id) <> ''
        )
    );

CREATE INDEX financial_events_transfer_lineage_idx
    ON financial_events (portfolio_id, transfer_lineage_id)
    WHERE transfer_lineage_id IS NOT NULL;
