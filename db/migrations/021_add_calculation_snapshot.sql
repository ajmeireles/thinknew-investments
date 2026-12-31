ALTER TABLE tax_calculation_runs
    ADD COLUMN input_event_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
    ADD COLUMN result_snapshot JSONB,
    ADD COLUMN completed_at TIMESTAMPTZ;

ALTER TABLE tax_calculation_runs
    ADD CONSTRAINT tax_calculation_runs_input_events_array
    CHECK (jsonb_typeof(input_event_ids) = 'array');

ALTER TABLE tax_calculation_runs
    ADD CONSTRAINT tax_calculation_runs_snapshot_object
    CHECK (
        result_snapshot IS NULL
        OR jsonb_typeof(result_snapshot) = 'object'
    );
