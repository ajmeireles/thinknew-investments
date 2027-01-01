from datetime import UTC, datetime

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from investment_ledger.workos_tokens import verify_access_token


@pytest.fixture(scope="module")
def key():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def claims():
    now = int(datetime.now(UTC).timestamp())
    return {"iss": "https://api.workos.com/user_management/client_fixture",
            "sub": "user_fixture", "client_id": "client_fixture",
            "sid": "session_fixture", "iat": now, "exp": now + 300}


def verify(token, key):
    return verify_access_token(token, key.public_key(),
                               issuer=claims()["iss"], client_id="client_fixture")


def test_signed_token(key):
    assert verify(jwt.encode(claims(), key, algorithm="RS256"), key) == "user_fixture"


@pytest.mark.parametrize("changes", [
    {"iss": "https://invalid.example"}, {"client_id": "client_other"},
    {"exp": 1}, {"sub": "client_fixture"}, {"sid": "consent_fixture"},
    {"act": {"sub": "admin"}}, {"aud": "other"}, {"sub_profile": "ai_agent"},
    {"impersonator": {"email": "admin@example.invalid"}}, {"exp": None}, {"iat": []},
])
def test_invalid_claims(key, changes):
    assert verify(jwt.encode(claims() | changes, key, algorithm="RS256"), key) is None


def test_wrong_signature(key):
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    assert verify(jwt.encode(claims(), other, algorithm="RS256"), key) is None


def test_missing_expiry(key):
    payload = claims()
    del payload["exp"]
    assert verify(jwt.encode(payload, key, algorithm="RS256"), key) is None


def test_unsigned_token(key):
    assert verify(jwt.encode(claims(), "", algorithm="none"), key) is None


def test_http_session_with_signed_token(key, monkeypatch):
    from cryptography.hazmat.primitives import serialization
    from fastapi.testclient import TestClient

    from investment_ledger.http_api import app, get_tenant_binding
    from uuid import UUID

    monkeypatch.setenv("WORKOS_TOKEN_ISSUER", claims()["iss"])
    monkeypatch.setenv("WORKOS_CLIENT_ID", "client_fixture")
    monkeypatch.setenv("WORKOS_TOKEN_PUBLIC_KEY", key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode())
    client = TestClient(app)
    token = jwt.encode(claims(), key, algorithm="RS256")
    response = client.get("/v1/session", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403  # Valid identity is not tenant authorization.
    app.dependency_overrides[get_tenant_binding] = lambda: {"user_fixture": UUID(int=1)}.get
    try:
        response = client.get("/v1/session", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json() == {"subject": "user_fixture", "tenant_id": str(UUID(int=1))}
    finally:
        app.dependency_overrides.pop(get_tenant_binding, None)
    expired = jwt.encode(claims() | {"exp": 1}, key, algorithm="RS256")
    assert client.get("/v1/session", headers={"Authorization": f"Bearer {expired}"}).status_code == 401


def test_jwks_signature_and_rotation(key, monkeypatch):
    from types import SimpleNamespace

    from investment_ledger import workos_tokens

    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    keys = {"first": key.public_key(), "second": other.public_key()}

    class FixtureClient:
        def get_signing_key_from_jwt(self, token):
            kid = jwt.get_unverified_header(token)["kid"]
            if kid not in keys:
                raise jwt.PyJWKClientError("Unknown key")
            return SimpleNamespace(key=keys[kid])

    monkeypatch.setattr(workos_tokens, "jwks_client", lambda client_id: FixtureClient())
    for kid, signer in (("first", key), ("second", other), ("unknown", key)):
        token = jwt.encode(claims(), signer, algorithm="RS256", headers={"kid": kid})
        result = workos_tokens.verify_jwks_token(
            token, issuer=claims()["iss"], client_id="client_fixture",
        )
        assert result == (None if kid == "unknown" else "user_fixture")


@pytest.mark.parametrize("failure", [
    TimeoutError("JWKS timeout"),
    OSError("JWKS network unavailable"),
    jwt.PyJWKClientConnectionError("JWKS connection failed"),
])
def test_jwks_transport_failure_fails_closed(key, monkeypatch, failure):
    from fastapi.testclient import TestClient

    from investment_ledger import workos_tokens
    from investment_ledger.http_api import app, get_tenant_binding

    class OfflineJwksClient:
        def get_signing_key_from_jwt(self, token):
            raise failure

    monkeypatch.setattr(workos_tokens, "jwks_client", lambda client_id: OfflineJwksClient())
    monkeypatch.setenv("WORKOS_TOKEN_ISSUER", claims()["iss"])
    monkeypatch.setenv("WORKOS_CLIENT_ID", "client_fixture")
    monkeypatch.delenv("WORKOS_TOKEN_PUBLIC_KEY", raising=False)
    signed = jwt.encode(claims(), key, algorithm="RS256", headers={"kid": "kid_fixture"})

    # An unavailable JWKS service is a controlled 503, not an invalid-credential 401.
    with pytest.raises(workos_tokens.JWKSUnavailableError):
        workos_tokens.verify_jwks_token(
            signed, issuer=claims()["iss"], client_id="client_fixture",
        )
    app.dependency_overrides[get_tenant_binding] = lambda: {"user_fixture": "00000000-0000-0000-0000-000000000001"}.get
    try:
        response = TestClient(app, raise_server_exceptions=True).get(
            "/v1/session", headers={"Authorization": f"Bearer {signed}"},
        )
        assert response.status_code == 503
        assert response.json() == {"detail": "Identity verification temporarily unavailable"}
        assert response.headers["Cache-Control"] == "no-store"
    finally:
        app.dependency_overrides.pop(get_tenant_binding, None)
