-- Extend tenant isolation to tables introduced after the initial RLS migration.

ALTER TABLE portfolio_service_periods ENABLE ROW LEVEL SECURITY;
ALTER TABLE portfolio_service_periods FORCE ROW LEVEL SECURITY;

CREATE POLICY portfolio_service_periods_tenant_isolation
    ON portfolio_service_periods
    USING (
        EXISTS (
            SELECT 1
            FROM portfolios
            WHERE portfolios.id = portfolio_service_periods.portfolio_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM portfolios
            WHERE portfolios.id = portfolio_service_periods.portfolio_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    );

ALTER TABLE financial_event_corrections ENABLE ROW LEVEL SECURITY;
ALTER TABLE financial_event_corrections FORCE ROW LEVEL SECURITY;

CREATE POLICY financial_event_corrections_tenant_isolation
    ON financial_event_corrections
    USING (
        EXISTS (
            SELECT 1
            FROM financial_events
            JOIN portfolios ON portfolios.id = financial_events.portfolio_id
            WHERE financial_events.id = financial_event_corrections.financial_event_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM financial_events
            JOIN portfolios ON portfolios.id = financial_events.portfolio_id
            WHERE financial_events.id = financial_event_corrections.financial_event_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    );

ALTER TABLE income_distribution_details ENABLE ROW LEVEL SECURITY;
ALTER TABLE income_distribution_details FORCE ROW LEVEL SECURITY;

CREATE POLICY income_distribution_details_tenant_isolation
    ON income_distribution_details
    USING (
        EXISTS (
            SELECT 1
            FROM financial_events
            JOIN portfolios ON portfolios.id = financial_events.portfolio_id
            WHERE financial_events.id = income_distribution_details.financial_event_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM financial_events
            JOIN portfolios ON portfolios.id = financial_events.portfolio_id
            WHERE financial_events.id = income_distribution_details.financial_event_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    );
