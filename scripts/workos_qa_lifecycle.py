"""Run-scoped QA account guard. No calls from PR jobs."""
import datetime
import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request

from scripts.workos_staging_preflight import QA_EMAIL, ENDPOINT, MAX_RESPONSE, NoRedirect


def marker():
    run = os.environ.get("GITHUB_RUN_ID", "")
    attempt = os.environ.get("GITHUB_RUN_ATTEMPT", "")
    if not re.fullmatch(r"[0-9]+", run) or not re.fullmatch(r"[0-9]+", attempt):
        raise ValueError
    return f"QA-{run}-{attempt}"


def request(method, url):
    key = os.environ.get("WORKOS_STAGING_API_KEY", "")
    if not re.fullmatch(r"sk_test_[A-Za-z0-9_]+", key):
        raise ValueError
    req = urllib.request.Request(url, method=method, headers={"Authorization": f"Bearer {key}", "Accept": "application/json"})
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=15) as result:
        if method == "DELETE":
            if result.status != 204:
                raise ValueError
            return None
        if result.status != 200:
            raise ValueError
        data = result.read(MAX_RESPONSE + 1)
    if len(data) > MAX_RESPONSE:
        raise ValueError
    return json.loads(data)


def lookup():
    payload = request("GET", ENDPOINT + "?" + urllib.parse.urlencode({"email": QA_EMAIL, "limit": 2}))
    users = payload.get("data")
    if not isinstance(users, list) or len(users) > 1 or any(
        not isinstance(u, dict) or u.get("email") != QA_EMAIL for u in users
    ):
        raise ValueError
    return users[0] if users else None


def cleanup_id(user, expected_marker, start):
    if user.get("email") != QA_EMAIL or user.get("first_name") != "ThinkNew" or user.get("last_name") != expected_marker:
        raise ValueError
    user_id = user.get("id", "")
    if not re.fullmatch(r"user_[A-Za-z0-9_]+", user_id):
        raise ValueError
    created_at = datetime.datetime.fromisoformat(user["created_at"])
    if created_at.tzinfo is None:
        raise ValueError
    created = created_at.timestamp()
    if not start <= created <= datetime.datetime.now(datetime.UTC).timestamp() + 10:
        raise ValueError
    return user_id


def main():
    if os.environ.get("GITHUB_REF") != "refs/heads/main" or os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch":
        raise ValueError
    if os.environ.get("QA_CLEANUP_AUTHORIZED") != "true":
        raise ValueError
    path = pathlib.Path(os.environ["RUNNER_TEMP"]) / "workos-qa-guard.json"
    expected_marker = marker()
    if sys.argv[1:] == ["prepare"]:
        if path.exists() or lookup() is not None:
            raise ValueError
        path.write_text(json.dumps({"marker": expected_marker, "start": datetime.datetime.now(datetime.UTC).timestamp()}))
        print("PASS: QA identity absent before registration.")
    elif sys.argv[1:] == ["cleanup"]:
        state = json.loads(path.read_text())
        if state["marker"] != expected_marker:
            raise ValueError
        user = lookup()
        if user is not None:
            user_id = cleanup_id(user, expected_marker, state["start"])
            request("DELETE", ENDPOINT + "/" + user_id)
            if lookup() is not None:
                raise ValueError
        print("PASS: no run-owned QA identity remains.")
    else:
        raise ValueError


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 - suppress all sensitive provider diagnostics at CLI boundary
        print("BLOCKED: QA identity guard failed; no sensitive details emitted.", file=sys.stderr)
        sys.exit(1)
