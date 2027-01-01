from fastapi.testclient import TestClient

from investment_ledger.http_api import SessionIdentity, app, get_identity_verifier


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
    schema = client.get("/openapi.json").json()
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
    def verify(token):
        return SessionIdentity(subject="synthetic-user") if token == "valid-fixture" else None

    app.dependency_overrides[get_identity_verifier] = lambda: verify
    try:
        response = client.get("/v1/session?subject=other", headers={
            "Authorization": "Bearer valid-fixture", "X-User-Id": "other",
        })
        assert response.status_code == 200
        assert response.json() == {"subject": "synthetic-user"}
        for token in ("invalid", "expired", "other"):
            assert client.get("/v1/session", headers={
                "Authorization": f"Bearer {token}",
            }).status_code == 401
    finally:
        app.dependency_overrides.clear()
