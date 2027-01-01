"""WorkOS AuthKit access-token verification; no tenant authorization."""
import jwt


def verify_access_token(token: str, key, *, issuer: str, client_id: str) -> str | None:
    """Verify using a trusted RSA public key, never a token-supplied key."""
    if not issuer or not client_id:
        return None
    try:
        claims = jwt.decode(
            token, key, algorithms=["RS256"], issuer=issuer,
            options={"require": ["iss", "sub", "exp", "iat", "sid", "client_id"],
                     "verify_aud": True},
        )
    except jwt.PyJWTError:
        return None
    if claims["client_id"] != client_id or "act" in claims or "sub_profile" in claims:
        return None
    subject = claims["sub"]
    if not isinstance(subject, str) or not subject.startswith("user_"):
        return None
    if not isinstance(claims["sid"], str) or not claims["sid"].startswith("session_"):
        return None
    return subject
