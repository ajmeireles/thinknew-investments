"""WorkOS AuthKit access-token verification; no tenant authorization."""
from functools import lru_cache
from urllib.error import URLError
import http.client

import jwt
from jwt import PyJWKClient



def verify_access_token(token: str, key, *, issuer: str, client_id: str) -> str | None:
    """Verify using a trusted RSA public key, never a token-supplied key."""
    if not issuer or not client_id or len(token) > 16384:
        return None
    try:
        claims = jwt.decode(
            token, key, algorithms=["RS256"], issuer=issuer,
            options={"require": ["iss", "sub", "exp", "iat", "sid", "client_id"],
                     "verify_aud": True},
        )
    except (jwt.PyJWTError, TypeError, ValueError, OverflowError):
        return None
    if claims["client_id"] != client_id or any(
        name in claims for name in ("act", "sub_profile", "impersonator")
    ):
        return None
    subject = claims["sub"]
    if not isinstance(subject, str) or not subject.startswith("user_"):
        return None
    if not isinstance(claims["sid"], str) or not claims["sid"].startswith("session_"):
        return None
    return subject


@lru_cache(maxsize=4)
def jwks_client(client_id: str) -> PyJWKClient:
    """Use only the configured WorkOS client identifier, never token URLs."""
    if not client_id.startswith("client_") or not client_id[7:].isalnum():
        raise ValueError("Invalid WorkOS client identifier")
    return PyJWKClient(
        f"https://api.workos.com/sso/jwks/{client_id}",
        cache_jwk_set=True, lifespan=300, timeout=3,
    )


class JWKSUnavailableError(Exception):
    """Trusted JWKS service is temporarily unreachable; deny the request."""


def verify_jwks_token(token: str, *, issuer: str, client_id: str) -> str | None:
    if len(token) > 16384:
        return None
    try:
        header = jwt.get_unverified_header(token)
        if header.get("alg") != "RS256" or not isinstance(header.get("kid"), str):
            return None
        key = jwks_client(client_id).get_signing_key_from_jwt(token).key
    except (jwt.PyJWKClientConnectionError, URLError, TimeoutError, OSError, http.client.HTTPException) as exc:
        raise JWKSUnavailableError from exc
    except (jwt.PyJWTError, ValueError):
        return None
    return verify_access_token(token, key, issuer=issuer, client_id=client_id)
