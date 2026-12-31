CREATE TABLE tenant_preferences (
    tenant_id UUID PRIMARY KEY REFERENCES tenants(id),
    display_locale TEXT NOT NULL DEFAULT 'en-001',
    display_timezone TEXT NOT NULL DEFAULT 'UTC',
    display_currency CHAR(3),
    display_calendar TEXT NOT NULL DEFAULT 'gregorian',
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
