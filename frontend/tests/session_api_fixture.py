"""Disposable HTTP acceptance fixture. Never use as a deployed server."""
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

import jwt
import uvicorn
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from investment_ledger.http_api import app, get_tenant_binding


def main():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    client_id = "client_TESTONLY123"
    issuer = f"https://api.workos.com/user_management/{client_id}"
    os.environ["WORKOS_TOKEN_ISSUER"] = issuer
    os.environ["WORKOS_CLIENT_ID"] = client_id
    os.environ["WORKOS_TOKEN_PUBLIC_KEY"] = key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    now = int(datetime.now(UTC).timestamp())

    def token(subject, signer):
        return jwt.encode({
            "iss": issuer, "sub": subject, "sid": "session_test",
            "client_id": client_id, "iat": now, "exp": now + 600,
        }, signer, algorithm="RS256")

    tokens = {
        "sign-up": token("user_test", key),
        "sign-in": token("user_test", key),
        "unbound": token("user_unbound", key),
        "invalid-token": token("user_test", other),
    }
    target = Path(os.environ["RUNNER_TEMP"]) / "synthetic-session-tokens.json"
    target.write_text(json.dumps(tokens))
    app.dependency_overrides[get_tenant_binding] = lambda: {"user_test": UUID(int=1)}.get
    uvicorn.run(app, host="127.0.0.1", port=8000, access_log=False)


if __name__ == "__main__":
    main()
