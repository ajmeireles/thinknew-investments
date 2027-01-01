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

    from investment_ledger.http_api import app

    monkeypatch.setenv("WORKOS_TOKEN_ISSUER", claims()["iss"])
    monkeypatch.setenv("WORKOS_CLIENT_ID", "client_fixture")
    monkeypatch.setenv("WORKOS_TOKEN_PUBLIC_KEY", key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode())
    client = TestClient(app)
    token = jwt.encode(claims(), key, algorithm="RS256")
    response = client.get("/v1/session", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json() == {"subject": "user_fixture"}
    expired = jwt.encode(claims() | {"exp": 1}, key, algorithm="RS256")
    assert client.get("/v1/session", headers={"Authorization": f"Bearer {expired}"}).status_code == 401
