"""HTTP presentation boundary; no private data access or database connection."""

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from typing import Annotated, Literal
from collections.abc import Callable
import os
from uuid import UUID

from investment_ledger.identity_bindings import TenantBindingUnavailable
from investment_ledger.workos_tokens import JWKSUnavailableError, verify_access_token, verify_jwks_token


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Capabilities(BaseModel):
    mode: Literal["foundation"] = "foundation"
    authenticated_data: Literal[False] = False
    private_data: Literal[False] = False


# Enable only for local development or behind a qualified access boundary.
docs_enabled = os.getenv("THINKNEW_ENABLE_API_DOCS") == "true"
app = FastAPI(
    title="ThinkNew Investments API", version="0.1.0",
    docs_url="/docs" if docs_enabled else None,
    redoc_url="/redoc" if docs_enabled else None,
    openapi_url="/openapi.json" if docs_enabled else None,
)


@app.get("/health", response_model=Health, operation_id="getHealth")
def health() -> Health:
    return Health()


@app.get("/v1/capabilities", response_model=Capabilities, operation_id="getCapabilities")
def capabilities() -> Capabilities:
    return Capabilities()


class SessionIdentity(BaseModel):
    subject: str


class AuthorizedSession(SessionIdentity):
    tenant_id: UUID


def get_tenant_binding() -> Callable[[str], UUID | None]:
    # No operational membership source is enabled. Disposable tests inject
    # the trusted resolver; the normal API denies all tenants.
    return lambda subject: None


@app.middleware("http")
async def prevent_session_caching(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.rstrip("/") == "/v1/session":
        response.headers["Cache-Control"] = "no-store"
    return response


# No provider is configured by default. Only a trusted server-side verifier
# may establish identity; browser claims are never accepted as identity.
def get_identity_verifier() -> Callable[[str], SessionIdentity | None]:
    issuer = os.getenv("WORKOS_TOKEN_ISSUER")
    client_id = os.getenv("WORKOS_CLIENT_ID")
    public_key = os.getenv("WORKOS_TOKEN_PUBLIC_KEY")
    if not issuer or not client_id:
        raise HTTPException(status_code=503, detail="Identity verification unavailable")

    def verify(token: str) -> SessionIdentity | None:
        try:
            subject = (
                verify_access_token(token, public_key, issuer=issuer, client_id=client_id)
                if public_key else verify_jwks_token(token, issuer=issuer, client_id=client_id)
            )
        except JWKSUnavailableError as exc:
            raise HTTPException(
                status_code=503, detail="Identity verification temporarily unavailable",
            ) from exc
        return SessionIdentity(subject=subject) if subject else None

    return verify


bearer = HTTPBearer(auto_error=False)


def require_bearer(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> str:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Authentication required",
                            headers={"WWW-Authenticate": "Bearer"})
    return credentials.credentials


@app.get(
    "/v1/session", response_model=AuthorizedSession, operation_id="getSession",
    responses={401: {"description": "Authentication required or invalid session"},
               403: {"description": "No authorized tenant"},
               503: {"description": "Identity or tenant authorization unavailable"}},
)
def session(
    token: Annotated[str, Depends(require_bearer)],
    verify: Annotated[Callable[[str], SessionIdentity | None], Depends(get_identity_verifier)],
    bind: Annotated[Callable[[str], UUID | None], Depends(get_tenant_binding)],
) -> AuthorizedSession:
    identity = verify(token)
    if identity is None or not identity.subject.strip():
        raise HTTPException(status_code=401, detail="Invalid session",
                            headers={"WWW-Authenticate": "Bearer"})
    try:
        tenant = bind(identity.subject)
    except TenantBindingUnavailable as exc:
        raise HTTPException(status_code=503, detail="Tenant authorization unavailable") from exc
    if tenant is None:
        raise HTTPException(status_code=403, detail="No authorized tenant")
    return AuthorizedSession(subject=identity.subject, tenant_id=tenant)

