ALTER TABLE tax_subjects
    ADD CONSTRAINT tax_subjects_id_tenant_unique
        UNIQUE (id, tenant_id);

ALTER TABLE tax_residencies
    ADD COLUMN tenant_id UUID;

UPDATE tax_residencies residency
SET tenant_id = subject.tenant_id
FROM tax_subjects subject
WHERE subject.id = residency.subject_id;

ALTER TABLE tax_residencies
    ALTER COLUMN tenant_id SET NOT NULL,
    ADD CONSTRAINT tax_residencies_tenant_fk
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    ADD CONSTRAINT tax_residencies_subject_tenant_fk
        FOREIGN KEY (subject_id, tenant_id)
        REFERENCES tax_subjects(id, tenant_id);

ALTER TABLE tax_profiles
    ADD COLUMN tenant_id UUID;

UPDATE tax_profiles profile
SET tenant_id = subject.tenant_id
FROM tax_subjects subject
WHERE subject.id = profile.subject_id;

ALTER TABLE tax_profiles
    ALTER COLUMN tenant_id SET NOT NULL,
    ADD CONSTRAINT tax_profiles_id_tenant_unique
        UNIQUE (id, tenant_id),
    ADD CONSTRAINT tax_profiles_tenant_fk
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    ADD CONSTRAINT tax_profiles_subject_tenant_fk
        FOREIGN KEY (subject_id, tenant_id)
        REFERENCES tax_subjects(id, tenant_id);

ALTER TABLE financial_accounts
    ADD COLUMN tenant_id UUID;

UPDATE financial_accounts account
SET tenant_id = subject.tenant_id
FROM tax_subjects subject
WHERE subject.id = account.subject_id;

ALTER TABLE financial_accounts
    ALTER COLUMN tenant_id SET NOT NULL,
    ADD CONSTRAINT financial_accounts_id_tenant_unique
        UNIQUE (id, tenant_id),
    ADD CONSTRAINT financial_accounts_tenant_fk
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    ADD CONSTRAINT financial_accounts_subject_tenant_fk
        FOREIGN KEY (subject_id, tenant_id)
        REFERENCES tax_subjects(id, tenant_id);

ALTER TABLE tax_calculation_runs
    ADD COLUMN tenant_id UUID;

UPDATE tax_calculation_runs run
SET tenant_id = subject.tenant_id
FROM tax_subjects subject
WHERE subject.id = run.subject_id;

ALTER TABLE tax_calculation_runs
    ALTER COLUMN tenant_id SET NOT NULL,
    ADD CONSTRAINT tax_calculation_runs_tenant_fk
        FOREIGN KEY (tenant_id) REFERENCES tenants(id),
    ADD CONSTRAINT tax_calculation_runs_subject_tenant_fk
        FOREIGN KEY (subject_id, tenant_id)
        REFERENCES tax_subjects(id, tenant_id),
    ADD CONSTRAINT tax_calculation_runs_profile_tenant_fk
        FOREIGN KEY (tax_profile_id, tenant_id)
        REFERENCES tax_profiles(id, tenant_id);

ALTER TABLE portfolios
    ADD CONSTRAINT portfolios_subject_tenant_fk
        FOREIGN KEY (subject_id, tenant_id)
        REFERENCES tax_subjects(id, tenant_id),
    ADD CONSTRAINT portfolios_account_tenant_fk
        FOREIGN KEY (financial_account_id, tenant_id)
        REFERENCES financial_accounts(id, tenant_id);
