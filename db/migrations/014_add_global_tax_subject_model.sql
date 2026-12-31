CREATE TABLE tax_subjects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    subject_type TEXT NOT NULL,
    legal_name TEXT NOT NULL,
    birth_or_incorporation_date DATE,
    country_of_incorporation CHAR(2),
    status TEXT NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE tax_residencies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id UUID NOT NULL REFERENCES tax_subjects(id),
    jurisdiction_country CHAR(2) NOT NULL,
    effective_from DATE NOT NULL,
    effective_to DATE,
    status TEXT NOT NULL DEFAULT 'CONFIRMED',
    evidence_reference TEXT,
    CHECK (effective_to IS NULL OR effective_to >= effective_from)
);

CREATE TABLE tax_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id UUID NOT NULL REFERENCES tax_subjects(id),
    jurisdiction_country CHAR(2) NOT NULL,
    regime TEXT NOT NULL,
    tax_year INTEGER NOT NULL,
    policy_code TEXT NOT NULL,
    reporting_currency CHAR(3) NOT NULL,
    effective_from DATE NOT NULL,
    effective_to DATE,
    confirmation_status TEXT NOT NULL DEFAULT 'REVIEW_REQUIRED',
    CHECK (tax_year BETWEEN 1900 AND 2200),
    CHECK (effective_to IS NULL OR effective_to >= effective_from),
    CHECK (jurisdiction_country ~ '^[A-Z]{2}$'),
    CHECK (reporting_currency ~ '^[A-Z]{3}$')
);

CREATE TABLE financial_accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id UUID NOT NULL REFERENCES tax_subjects(id),
    broker_id UUID REFERENCES brokers(id),
    account_type TEXT NOT NULL,
    account_jurisdiction CHAR(2),
    external_account_id TEXT,
    opened_on DATE,
    closed_on DATE,
    CHECK (closed_on IS NULL OR opened_on IS NULL OR closed_on >= opened_on),
    CHECK (
        account_jurisdiction IS NULL
        OR account_jurisdiction ~ '^[A-Z]{2}$'
    ),
    UNIQUE (broker_id, external_account_id)
);

CREATE TABLE tax_calculation_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id UUID NOT NULL REFERENCES tax_subjects(id),
    tax_profile_id UUID NOT NULL REFERENCES tax_profiles(id),
    policy_code TEXT NOT NULL,
    policy_version TEXT NOT NULL,
    method_code TEXT NOT NULL,
    period_from DATE NOT NULL,
    period_to DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'CREATED',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (period_to >= period_from)
);

ALTER TABLE portfolios
    ADD COLUMN subject_id UUID REFERENCES tax_subjects(id),
    ADD COLUMN financial_account_id UUID REFERENCES financial_accounts(id);
