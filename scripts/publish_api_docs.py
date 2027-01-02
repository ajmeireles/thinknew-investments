"""Publish only a verified canonical contract to private R2 (no schema logging)."""
import hashlib
import json
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from verify_api_digest import verify


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class R2:
    def __init__(self, account, token):
        if not re.fullmatch(r"[0-9a-f]{32}", account) or not token:
            raise ValueError("Missing or invalid R2 configuration")
        self.base = (
            f"https://api.cloudflare.com/client/v4/accounts/{account}"
            "/r2/buckets/thinknew-api-docs"
        )
        self.token = token
        self.opener = build_opener(NoRedirect())

    def request(self, path, body=None, *, missing_ok=False):
        headers = {"Authorization": f"Bearer {self.token}"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = Request(self.base + path, data=body, headers=headers,
                          method="GET" if body is None else "PUT")
        try:
            with self.opener.open(request, timeout=30) as response:
                return response.read()
        except HTTPError as error:
            if error.code == 404 and missing_ok and body is None:
                return None
            raise RuntimeError(f"R2 request failed: HTTP {error.code}") from None

    def get(self, key):
        return self.request("/objects/" + key, missing_ok=True)

    def put(self, key, body):
        self.request("/objects/" + key, body)

    def check_private(self):
        managed = json.loads(self.request("/domains/managed"))
        custom = json.loads(self.request("/domains/custom"))
        if (not managed["success"] or not custom["success"]
                or managed["result"]["enabled"] or custom["result"]["domains"]):
            raise RuntimeError("Unexpected bucket access configuration")


def publish(r2, schema, digest, commit):
    if not re.fullmatch(r"[0-9a-f]{40}", commit) or not verify(digest, schema):
        raise ValueError("Invalid source revision or contract digest")
    r2.check_private()
    digest = hashlib.sha256(schema).hexdigest()
    prefix = f"investments/history/{commit}/"
    facts = {
        "schema_version": 1,
        "project": "thinknew-investments",
        "document": "openapi.json",
        "source_repository": "ajmeireles/thinknew-investments",
        "source_ref": "main",
        "source_commit": commit,
        "sha256": digest,
        "content_type": "application/json",
        "storage": "cloudflare-r2",
        "visibility": "private",
    }
    schema_key, manifest_key = prefix + "openapi.json", prefix + "manifest.json"
    archived_schema, archived_manifest = r2.get(schema_key), r2.get(manifest_key)
    if archived_schema is not None and archived_schema != schema:
        raise RuntimeError("Existing history schema differs")
    if archived_manifest is not None:
        manifest = json.loads(archived_manifest)
        if any(manifest.get(key) != value for key, value in facts.items()):
            raise RuntimeError("Existing history manifest differs")
    else:
        manifest = dict(facts, generated_at_utc=datetime.now(UTC).isoformat())
        archived_manifest = (json.dumps(manifest, indent=2) + "\n").encode()
    if archived_schema is None:
        r2.put(schema_key, schema)
    if r2.get(schema_key) != schema:
        raise RuntimeError("History schema readback mismatch")
    if r2.get(manifest_key) is None:
        r2.put(manifest_key, archived_manifest)
    if r2.get(manifest_key) != archived_manifest:
        raise RuntimeError("History manifest readback mismatch")
    if r2.get("investments/openapi.json") != schema:
        r2.put("investments/openapi.json", schema)
    if r2.get("investments/openapi.json") != schema:
        raise RuntimeError("Latest schema readback mismatch")
    if r2.get("investments/manifest.json") != archived_manifest:
        r2.put("investments/manifest.json", archived_manifest)
    if r2.get("investments/manifest.json") != archived_manifest:
        raise RuntimeError("Latest manifest readback mismatch")


if __name__ == "__main__":
    try:
        publish(R2(os.environ["CLOUDFLARE_ACCOUNT_ID"], os.environ["CLOUDFLARE_API_TOKEN"]),
                Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]).read_text(),
                os.environ["SOURCE_COMMIT"])
        print("Private contract and revision history verified")
    except (KeyError, ValueError, OSError, RuntimeError) as error:
        print(f"Private publication failed: {type(error).__name__}", file=sys.stderr)
        sys.exit(1)
