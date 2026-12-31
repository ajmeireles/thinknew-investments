-- Harden multi-tenant identity and prevent new incomplete portfolios.
--
-- Existing legacy portfolios may still be incomplete. NOT VALID preserves those
-- rows while enforcing the rule for all new inserts and updates. A later
-- backfill can validate the constraint and then apply NOT NULL if appropriate.

ALTER TABLE financial_accounts
    DROP CONSTRAINT IF EXISTS financial_accounts_broker_id_external_account_id_key;

ALTER TABLE financial_accounts
    ADD CONSTRAINT financial_accounts_tenant_broker_external_unique
        UNIQUE (tenant_id, broker_id, external_account_id);

ALTER TABLE portfolios
    ADD CONSTRAINT portfolios_subject_account_required
        CHECK (subject_id IS NOT NULL AND financial_account_id IS NOT NULL)
        NOT VALID;

COMMENT ON CONSTRAINT portfolios_subject_account_required ON portfolios IS
    'New portfolios require both a tax subject and financial account; legacy rows must be backfilled before validation.';
