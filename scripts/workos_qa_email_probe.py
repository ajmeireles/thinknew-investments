"""Dedicated staging email delivery probe; no browser, session or MFA access."""
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from scripts.workos_qa_helpers import MAX_MAIL_BYTES, verification_code
from scripts.workos_qa_lifecycle import cleanup_id, lookup, marker
from scripts.workos_staging_preflight import ENDPOINT, MAX_RESPONSE, QA_EMAIL, NoRedirect

INBOX = "https://auth-qa-inbox.thinknew.pt/v1/qa-mail"
AUDIENCE = "thinknew-workos-staging-qa-inbox"


def json_request(url, bearer, body=None, *, statuses=(200,), max_bytes=MAX_RESPONSE):
    headers = {"Authorization": "Bearer " + bearer, "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=15) as response:
        if response.status not in statuses:
            raise ValueError("unexpected status")
        raw = response.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("response too large")
    result = json.loads(raw)
    if not isinstance(result, dict):
        raise ValueError("unexpected response")
    return result


def oidc():
    url = urllib.parse.urlsplit(os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"])
    if (url.scheme != "https" or not url.hostname
            or not url.hostname.endswith(".actions.githubusercontent.com")
            or url.username or url.password or url.port not in (None, 443) or url.fragment):
        raise ValueError("untrusted token URL")
    query = urllib.parse.parse_qsl(url.query, keep_blank_values=True)
    if any(key == "audience" for key, _ in query):
        raise ValueError("unexpected token audience")
    query.append(("audience", AUDIENCE))
    result = json_request(urllib.parse.urlunsplit(url._replace(query=urllib.parse.urlencode(query))),
                          os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"])
    value = result.get("value")
    if not isinstance(value, str) or len(value) > 12000:
        raise ValueError("invalid token")
    return value


def receive(token, since, *, request=json_request, sleep=time.sleep, now=time.time):
    body = {"since": since, "run_id": os.environ["GITHUB_RUN_ID"],
            "run_attempt": os.environ["GITHUB_RUN_ATTEMPT"]}
    for _ in range(30):
        try:
            result = request(INBOX, token, body, max_bytes=6 * MAX_MAIL_BYTES + 4096)
        except urllib.error.HTTPError as error:
            status = error.code
            error.close()
            if status != 404:
                raise
            sleep(3)
            continue
        received = result.get("received_ms")
        raw = result.get("raw")
        if type(received) is not int or not isinstance(raw, str):
            raise ValueError("invalid receipt")
        if not since <= received <= int(now() * 1000):
            raise ValueError("invalid receipt time")
        if len(raw.encode()) > MAX_MAIL_BYTES:
            raise ValueError("invalid receipt size")
        print("PASS: dedicated inbox returned a fresh bounded message")
        return verification_code(raw.encode(), received / 1000, since / 1000, now())
    raise ValueError("mailbox delivery timeout")


def main():
    stage = "configuration"
    try:
        if os.environ.get("GITHUB_REF") != "refs/heads/main" or os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch":
            raise ValueError
        if os.environ.get("QA_CLEANUP_AUTHORIZED") != "true":
            raise ValueError
        key = os.environ.get("WORKOS_STAGING_API_KEY", "")
        if not re.fullmatch(r"sk_test_[A-Za-z0-9_]+", key):
            raise ValueError
        state = json.loads((pathlib.Path(os.environ["RUNNER_TEMP"]) / "workos-qa-guard.json").read_text())
        if state["marker"] != marker() or lookup() is not None:
            raise ValueError
        stage = "create unverified test identity"
        user = json_request(ENDPOINT, key, {
            "email": QA_EMAIL, "first_name": "ThinkNew", "last_name": marker(),
            "email_verified": False
        }, statuses=(200, 201))
        user_id = cleanup_id(user, marker(), state["start"])
        if user.get("email_verified") is not False:
            raise ValueError
        print("PASS: new run-owned unverified QA identity")
        stage = "inbox token"
        token = oidc()
        since = int(time.time() * 1000)
        stage = "request verification email"
        base = ENDPOINT + "/" + user_id + "/email_verification"
        sent = json_request(base + "/send", key, {}, statuses=(200, 201))
        if cleanup_id(sent["user"], marker(), state["start"]) != user_id:
            raise ValueError
        print("PASS: WorkOS accepted verification email request")
        stage = "receive and validate email"
        code = receive(token, since)
        print("PASS: fresh sender-authenticated verification message parsed")
        stage = "confirm code received through email"
        confirmed = json_request(base + "/confirm", key, {"code": code})
        verified = confirmed["user"]
        if cleanup_id(verified, marker(), state["start"]) != user_id or verified.get("email_verified") is not True:
            raise ValueError
        print("PASS: WorkOS accepted code received via the dedicated mailbox")
        print("NOT TESTED: hosted registration, session, MFA, cookies or logout")
        return 0
    except urllib.error.HTTPError as error:
        print(f"BLOCKED: {stage}; HTTP {error.code} (no provider response emitted)", file=sys.stderr)
        return 1
    except Exception:  # noqa: BLE001 - intentionally redact provider data and codes
        print(f"BLOCKED: {stage} (no sensitive diagnostics emitted)", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
