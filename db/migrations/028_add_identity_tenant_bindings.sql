-- Trusted provisioning only. A single explicit tenant per issuer/client/subject.
-- This lookup precedes tenant RLS context; keep it separate from financial tables.
CREATE SCHEMA identity;
REVOKE ALL ON SCHEMA identity FROM PUBLIC;

CREATE TABLE identity.tenant_bindings (
    issuer TEXT NOT NULL CHECK (btrim(issuer) <> ''),
    client_id TEXT NOT NULL CHECK (btrim(client_id) <> ''),
    subject TEXT NOT NULL CHECK (btrim(subject) <> ''),
    tenant_id UUID NOT NULL REFERENCES public.tenants(id),
    PRIMARY KEY (issuer, client_id, subject)
);
REVOKE ALL ON identity.tenant_bindings FROM PUBLIC;
-- No role grants or automatic provisioning here. Operational grants require review.
