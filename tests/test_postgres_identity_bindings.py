import os
from pathlib import Path
from uuid import UUID

import jwt
import psycopg
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from datetime import UTC, datetime
from fastapi.testclient import TestClient

from investment_ledger.http_api import app, get_tenant_binding
from investment_ledger.identity_bindings import postgres_tenant_binding
from investment_ledger.migrations import apply_migrations
from postgres_test_helpers import reset_public_schema

ISSUER = "https://api.workos.com/user_management/client_fixture"
CLIENT = "client_fixture"
ROLE = "identity_test_reader"


def test_persistent_session_binding(monkeypatch):
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not configured")
    a, b = UUID(int=1), UUID(int=2)
    with psycopg.connect(url, autocommit=True) as owner:
        reset_public_schema(owner, url)
        apply_migrations(owner, Path(__file__).parents[1] / "db/migrations")
        owner.execute("DROP ROLE IF EXISTS identity_test_reader")
        owner.execute("CREATE ROLE identity_test_reader LOGIN PASSWORD 'synthetic-only'")
        try:
            owner.execute("GRANT USAGE ON SCHEMA identity TO identity_test_reader")
            owner.execute("GRANT SELECT ON identity.tenant_bindings TO identity_test_reader")
            for tenant in (a, b):
                owner.execute("INSERT INTO tenants (id, name) VALUES (%s, 'Synthetic')", (tenant,))
            for subject, tenant in (("user_a", a), ("user_b", b)):
                owner.execute(
                    "INSERT INTO identity.tenant_bindings VALUES (%s, %s, %s, %s)",
                    (ISSUER, CLIENT, subject, tenant),
                )
            owner.execute(
                "INSERT INTO identity.tenant_bindings VALUES (%s, %s, 'user_a', %s)",
                (ISSUER, "client_other", b),
            )
            with pytest.raises(psycopg.errors.UniqueViolation):
                owner.execute(
                    "INSERT INTO identity.tenant_bindings VALUES (%s, %s, 'user_a', %s)",
                    (ISSUER, CLIENT, b),
                )
            with pytest.raises(psycopg.errors.ForeignKeyViolation):
                owner.execute(
                    "INSERT INTO identity.tenant_bindings VALUES (%s, %s, 'user_missing', %s)",
                    (ISSUER, CLIENT, UUID(int=3)),
                )

            def connect():
                return psycopg.connect(url, user=ROLE, password="synthetic-only", connect_timeout=3)

            with connect() as reader:
                with pytest.raises(psycopg.errors.InsufficientPrivilege), reader.transaction():
                    reader.execute("DELETE FROM identity.tenant_bindings")
                with pytest.raises(psycopg.errors.InsufficientPrivilege), reader.transaction():
                    reader.execute("SELECT * FROM public.financial_events")
            bind = postgres_tenant_binding(connect, issuer=ISSUER, client_id=CLIENT)
            assert bind("user_a") == a
            assert bind("user_b") == b
            assert bind("user_a' OR '1'='1") is None
            assert postgres_tenant_binding(connect, issuer=ISSUER, client_id="client_other")("user_a") == b
            assert postgres_tenant_binding(connect, issuer="other", client_id=CLIENT)("user_a") is None

            key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
            monkeypatch.setenv("WORKOS_TOKEN_ISSUER", ISSUER)
            monkeypatch.setenv("WORKOS_CLIENT_ID", CLIENT)
            monkeypatch.setenv("WORKOS_TOKEN_PUBLIC_KEY", key.public_key().public_bytes(
                serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
            ).decode())
            now = int(datetime.now(UTC).timestamp())

            def request(subject):
                token = jwt.encode({
                    "iss": ISSUER, "client_id": CLIENT, "sub": subject,
                    "sid": "session_fixture", "iat": now, "exp": now + 300,
                }, key, algorithm="RS256")
                return TestClient(app).get("/v1/session", headers={
                    "Authorization": f"Bearer {token}", "X-Tenant-Id": str(b),
                })

            app.dependency_overrides[get_tenant_binding] = lambda: bind
            assert request("user_a").json() == {"subject": "user_a", "tenant_id": str(a)}
            assert request("user_b").json() == {"subject": "user_b", "tenant_id": str(b)}
            assert request("user_unbound").status_code == 403
            owner.execute("DELETE FROM identity.tenant_bindings WHERE subject = 'user_a'")
            assert request("user_a").status_code == 403

            def unavailable():
                raise psycopg.OperationalError("synthetic outage")

            app.dependency_overrides[get_tenant_binding] = lambda: postgres_tenant_binding(
                unavailable, issuer=ISSUER, client_id=CLIENT,
            )
            response = request("user_b")
            assert response.status_code == 503
            assert response.headers["Cache-Control"] == "no-store"
            assert response.json() == {"detail": "Tenant authorization unavailable"}
        finally:
            app.dependency_overrides.pop(get_tenant_binding, None)
            owner.execute("DROP SCHEMA identity CASCADE")
            owner.execute("DROP ROLE identity_test_reader")
