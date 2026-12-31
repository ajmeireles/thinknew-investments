-- Row-level security is the database-side second barrier for tenant isolation.
--
-- Application code must set app.tenant_id inside every transaction before
-- reading or writing tenant-owned data. The setting is transaction-local when
-- configured with set_config(..., true). A privileged provisioning path is
-- required to create the first tenant and grant application access.

CREATE SCHEMA IF NOT EXISTS app;

CREATE OR REPLACE FUNCTION app.current_tenant_id()
RETURNS UUID
LANGUAGE SQL
STABLE
AS $$
    SELECT NULLIF(current_setting('app.tenant_id', true), '')::UUID;
$$;

ALTER TABLE tenants ENABLE ROW LEVEL SECURITY;
ALTER TABLE tenants FORCE ROW LEVEL SECURITY;
CREATE POLICY tenants_tenant_isolation ON tenants
    USING (id = app.current_tenant_id())
    WITH CHECK (id = app.current_tenant_id());

ALTER TABLE portfolios ENABLE ROW LEVEL SECURITY;
ALTER TABLE portfolios FORCE ROW LEVEL SECURITY;
CREATE POLICY portfolios_tenant_isolation ON portfolios
    USING (tenant_id = app.current_tenant_id())
    WITH CHECK (tenant_id = app.current_tenant_id());

ALTER TABLE source_documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_documents FORCE ROW LEVEL SECURITY;
CREATE POLICY source_documents_tenant_isolation ON source_documents
    USING (
        EXISTS (
            SELECT 1
            FROM portfolios
            WHERE portfolios.id = source_documents.portfolio_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM portfolios
            WHERE portfolios.id = source_documents.portfolio_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    );

ALTER TABLE source_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE source_records FORCE ROW LEVEL SECURITY;
CREATE POLICY source_records_tenant_isolation ON source_records
    USING (
        EXISTS (
            SELECT 1
            FROM source_documents
            JOIN portfolios ON portfolios.id = source_documents.portfolio_id
            WHERE source_documents.id = source_records.source_document_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM source_documents
            JOIN portfolios ON portfolios.id = source_documents.portfolio_id
            WHERE source_documents.id = source_records.source_document_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    );

ALTER TABLE financial_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE financial_events FORCE ROW LEVEL SECURITY;
CREATE POLICY financial_events_tenant_isolation ON financial_events
    USING (
        EXISTS (
            SELECT 1
            FROM portfolios
            WHERE portfolios.id = financial_events.portfolio_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM portfolios
            WHERE portfolios.id = financial_events.portfolio_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    );

ALTER TABLE tax_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE tax_records FORCE ROW LEVEL SECURITY;
CREATE POLICY tax_records_tenant_isolation ON tax_records
    USING (
        EXISTS (
            SELECT 1
            FROM financial_events
            JOIN portfolios ON portfolios.id = financial_events.portfolio_id
            WHERE financial_events.id = tax_records.financial_event_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM financial_events
            JOIN portfolios ON portfolios.id = financial_events.portfolio_id
            WHERE financial_events.id = tax_records.financial_event_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    );

ALTER TABLE external_sync_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE external_sync_records FORCE ROW LEVEL SECURITY;
CREATE POLICY external_sync_records_tenant_isolation ON external_sync_records
    USING (
        EXISTS (
            SELECT 1
            FROM financial_events
            JOIN portfolios ON portfolios.id = financial_events.portfolio_id
            WHERE financial_events.id = external_sync_records.financial_event_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    )
    WITH CHECK (
        EXISTS (
            SELECT 1
            FROM financial_events
            JOIN portfolios ON portfolios.id = financial_events.portfolio_id
            WHERE financial_events.id = external_sync_records.financial_event_id
              AND portfolios.tenant_id = app.current_tenant_id()
        )
    );

ALTER TABLE tenant_preferences ENABLE ROW LEVEL SECURITY;
ALTER TABLE tenant_preferences FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_preferences_tenant_isolation ON tenant_preferences
    USING (tenant_id = app.current_tenant_id())
    WITH CHECK (tenant_id = app.current_tenant_id());

ALTER TABLE tax_subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE tax_subjects FORCE ROW LEVEL SECURITY;
CREATE POLICY tax_subjects_tenant_isolation ON tax_subjects
    USING (tenant_id = app.current_tenant_id())
    WITH CHECK (tenant_id = app.current_tenant_id());

ALTER TABLE tax_residencies ENABLE ROW LEVEL SECURITY;
ALTER TABLE tax_residencies FORCE ROW LEVEL SECURITY;
CREATE POLICY tax_residencies_tenant_isolation ON tax_residencies
    USING (tenant_id = app.current_tenant_id())
    WITH CHECK (tenant_id = app.current_tenant_id());

ALTER TABLE tax_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE tax_profiles FORCE ROW LEVEL SECURITY;
CREATE POLICY tax_profiles_tenant_isolation ON tax_profiles
    USING (tenant_id = app.current_tenant_id())
    WITH CHECK (tenant_id = app.current_tenant_id());

ALTER TABLE financial_accounts ENABLE ROW LEVEL SECURITY;
ALTER TABLE financial_accounts FORCE ROW LEVEL SECURITY;
CREATE POLICY financial_accounts_tenant_isolation ON financial_accounts
    USING (tenant_id = app.current_tenant_id())
    WITH CHECK (tenant_id = app.current_tenant_id());

ALTER TABLE tax_calculation_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE tax_calculation_runs FORCE ROW LEVEL SECURITY;
CREATE POLICY tax_calculation_runs_tenant_isolation ON tax_calculation_runs
    USING (tenant_id = app.current_tenant_id())
    WITH CHECK (tenant_id = app.current_tenant_id());
