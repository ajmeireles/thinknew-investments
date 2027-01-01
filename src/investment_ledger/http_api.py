"""HTTP presentation boundary; no private data access or database connection."""

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from typing import Annotated, Literal
from collections.abc import Callable


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Capabilities(BaseModel):
    mode: Literal["foundation"] = "foundation"
    authenticated_data: Literal[False] = False
    private_data: Literal[False] = False


app = FastAPI(title="ThinkNew Investments API", version="0.1.0")


@app.get("/health", response_model=Health, operation_id="getHealth")
def health() -> Health:
    return Health()


@app.get("/v1/capabilities", response_model=Capabilities, operation_id="getCapabilities")
def capabilities() -> Capabilities:
    return Capabilities()


class SessionIdentity(BaseModel):
    subject: str


# No provider is configured by default. Only a trusted server-side verifier
# may establish identity; browser claims are never accepted as identity.
def get_identity_verifier() -> Callable[[str], SessionIdentity | None]:
    raise HTTPException(status_code=503, detail="Identity verification unavailable")


bearer = HTTPBearer(auto_error=False)


def require_bearer(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> str:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Authentication required",
                            headers={"WWW-Authenticate": "Bearer"})
    return credentials.credentials


@app.get("/v1/session", response_model=SessionIdentity, operation_id="getSession")
def session(
    token: Annotated[str, Depends(require_bearer)],
    verify: Annotated[Callable[[str], SessionIdentity | None], Depends(get_identity_verifier)],
) -> SessionIdentity:
    identity = verify(token)
    if identity is None or not identity.subject.strip():
        raise HTTPException(status_code=401, detail="Invalid session",
                            headers={"WWW-Authenticate": "Bearer"})
    return identity
