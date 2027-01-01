# HTTP API contract history

Authoritative baseline: [PR #50 merge](https://github.com/ajmeireles/thinknew-investments/commit/1f357c43b79d494894734d9bb7a9ef4fe94d4715).
The existing frontend workflow exports OpenAPI into a seven-day artifact.
[Baseline frontend run](https://github.com/ajmeireles/thinknew-investments/actions/runs/53182775574).
Earlier revisions remain in Git; historical schemas have not yet been regenerated
or verified against their original dependency versions.

Current implemented HTTP surface: GET /health (getHealth), GET /v1/capabilities
(getCapabilities), GET /v1/session (getSession). Session uses bearer authentication,
trusted WorkOS verification and explicit tenant binding; 401, 403 and 503 are
possible. Migration 028 and disposable PostgreSQL tests qualify the resolver,
not operational provisioning. No private financial routes or live backend deployment.

Export locally: `python scripts/export_openapi.py /tmp/api-reference`.
CI generates the contract and validates export fidelity. The existing Pages
pipeline includes a static API reference at /thinknew-investments/api-reference/.
No live requests, credentials or private data are required. Git history preserves
the source; generated CI artifacts remain time-limited until a durable snapshot
mechanism is qualified. Historical reconstruction and breaking-change comparison
are follow-up acceptance requirements, not completed claims.
