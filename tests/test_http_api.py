from uuid import UUID

from fastapi.testclient import TestClient

from investment_ledger.http_api import (
    SessionIdentity, app, get_identity_verifier, get_tenant_binding,
)


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_capabilities_are_explicitly_unqualified():
    response = client.get("/v1/capabilities")
    assert response.status_code == 200
    assert response.json() == {
        "mode": "foundation", "authenticated_data": False, "private_data": False,
    }


def test_openapi_contract():
    schema = app.openapi()
    paths = schema["paths"]
    assert schema["openapi"].startswith("3.1.")
    assert paths["/health"]["get"]["operationId"] == "getHealth"
    assert paths["/v1/capabilities"]["get"]["operationId"] == "getCapabilities"
    response = paths["/v1/capabilities"]["get"]["responses"]["200"]
    assert response["content"]["application/json"]["schema"]["$ref"] == (
        "#/components/schemas/Capabilities"
    )
    assert set(paths) == {"/health", "/v1/capabilities", "/v1/session"}
    assert paths["/v1/session"]["get"]["security"] == [{"HTTPBearer": []}]
    assert "get" in paths["/v1/capabilities"]


def test_private_routes_and_writes_are_unavailable():
    assert client.get("/v1/portfolios").status_code == 404
    assert client.post("/v1/capabilities", json={}).status_code == 405


def test_session_fails_closed_without_verifier():
    assert client.get("/v1/session").status_code == 401
    assert client.get("/v1/session", headers={"Authorization": "Bearer synthetic"}).status_code == 503


def test_session_uses_verified_identity_only():
    tenants = {
        "user_alice": UUID(int=1),
        "user_bob": UUID(int=2),
    }

    def verify(token):
        if token in {"user_alice", "user_bob", "user_unbound"}:
            return SessionIdentity(subject=token)
        return None

    app.dependency_overrides[get_identity_verifier] = lambda: verify
    app.dependency_overrides[get_tenant_binding] = lambda: tenants.get
    try:
        for subject, tenant in tenants.items():
            response = client.get("/v1/session?subject=other&tenant_id=other", headers={
                "Authorization": f"Bearer {subject}", "X-User-Id": "other",
                "X-Tenant-Id": str(UUID(int=3)),
            })
            assert response.status_code == 200
            assert response.json() == {"subject": subject, "tenant_id": str(tenant)}
            assert response.headers["Cache-Control"] == "no-store"
        for token in ("invalid", "expired", "other"):
            response = client.get("/v1/session", headers={"Authorization": f"Bearer {token}"})
            assert response.status_code == 401
            assert response.headers["Cache-Control"] == "no-store"
        response = client.get("/v1/session", headers={"Authorization": "Bearer user_unbound"})
        assert response.status_code == 403
        assert response.headers["Cache-Control"] == "no-store"
        del app.dependency_overrides[get_tenant_binding]
        assert client.get("/v1/session", headers={
            "Authorization": "Bearer user_alice",
        }).status_code == 403
    finally:
        app.dependency_overrides.clear()


def test_documentation_http_routes_disabled_by_default():
    for path in ("/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"):
        assert client.get(path).status_code == 404


def test_documentation_explicit_opt_in(monkeypatch):
    import os
    import subprocess
    import sys

    monkeypatch.setenv("THINKNEW_ENABLE_API_DOCS", "true")
    code = """
from fastapi.testclient import TestClient
from investment_ledger.http_api import app
client = TestClient(app)
for path in ("/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"):
    assert client.get(path).status_code == 200, path
assert client.get("/openapi.json").json() == app.openapi()
"""
    subprocess.run([sys.executable, "-c", code], env=os.environ.copy(), check=True)
