-- Assign provider service context at event level for mixed-period source documents.
ALTER TABLE financial_events
    ADD COLUMN portfolio_service_period_id UUID
    REFERENCES portfolio_service_periods(id);

CREATE INDEX financial_events_service_period_idx
    ON financial_events (portfolio_service_period_id, value_date, id);
