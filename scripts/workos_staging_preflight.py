"""Read-only live WorkOS Staging preflight; never log credentials or provider data."""

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

QA_EMAIL = "auth@qa.thinknew.pt"
ENDPOINT = "https://api.workos.com/user_management/users"
MAX_RESPONSE = 65536


class PreflightError(Exception):
    """Only fixed, non-sensitive error messages may be displayed."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def preflight(key, opener=None):
    if not key:
        raise PreflightError("BLOCKED: WORKOS_STAGING_API_KEY is missing.")
    if not re.fullmatch(r"sk_test_[A-Za-z0-9_]+", key):
        raise PreflightError("BLOCKED: expected a Staging API key; no request sent.")
    opener = opener or urllib.request.build_opener(NoRedirect())
    query = urllib.parse.urlencode({"email": QA_EMAIL, "limit": 2})
    request = urllib.request.Request(
        f"{ENDPOINT}?{query}",
        method="GET",
        headers={"Authorization": f"Bearer {key}", "Accept": "application/json"},
    )
    try:
        with opener.open(request, timeout=15) as response:
            if response.status != 200:
                raise PreflightError("FAIL: unexpected WorkOS response status.")
            body = response.read(MAX_RESPONSE + 1)
        if len(body) > MAX_RESPONSE:
            raise PreflightError("FAIL: unexpected response size.")
        payload = json.loads(body)
    except urllib.error.HTTPError as error:
        raise PreflightError(f"FAIL: WorkOS returned HTTP {error.code}.") from None
    except (OSError, ValueError):
        raise PreflightError("FAIL: WorkOS transport or response parsing failed.") from None
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise PreflightError("FAIL: invalid WorkOS list response.")
    users = payload["data"]
    if len(users) > 1 or any(
        not isinstance(user, dict) or user.get("email") != QA_EMAIL for user in users
    ):
        raise PreflightError("FAIL: lookup did not return only the dedicated QA identity.")
    return "PASS: Staging credential accepted; QA identity " + (
        "exists." if users else "not yet registered."
    )


def main():
    try:
        print(preflight(os.environ.get("WORKOS_STAGING_API_KEY")))
    except PreflightError as error:
        print(error, file=sys.stderr)
        return 1
    print("NOT TESTED: registration, email delivery, MFA, cookies, logout and revocation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
