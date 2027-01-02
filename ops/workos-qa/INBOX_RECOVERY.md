# Dedicated WorkOS QA inbox recovery

Scope: `auth@qa.thinknew.pt` and the existing QA Worker only. This is not a
general mailbox, production authentication, or an approval to register or
delete WorkOS identities.

The normal trust path is a direct HTTPS fetch of GitHub Actions' public JWKS.
The previous hosted probe failed at this transport boundary; the runner itself
could fetch the keys. See [Issue #52](https://github.com/ajmeireles/thinknew-investments/issues/52)
and [run 53292270150](https://github.com/ajmeireles/thinknew-investments/actions/runs/53292270150).
Use the bounded fallback only to unblock a separately authorized QA session
while the upstream fetch remains unavailable.

1. Dispatch the **QA inbox connectivity** workflow on approved `main`. Its
   public checks and key export do not use secrets or mailbox or WorkOS access.
   Require success and verify the exact main revision and artifact provenance;
   never use an artifact from a fork, unreviewed workflow, or an arbitrary URL.
2. Retrieve its `github-oidc-jwks-<run>-<attempt>` artifact. It contains only
   public issuer keys and the collection timestamp. Set the Worker plain-text
   configuration binding `GITHUB_OIDC_JWKS_SNAPSHOT` to the exact JSON with
   separate PO authorization for the QA Worker deployment. Preserve the existing
   INBOX binding, hostname, observability and routing; record the old version,
   new version and artifact/run/hash so rollback is possible.
3. The snapshot expires strictly two hours after retrieval. The Worker uses it
   only if HTTPS fetch throws, never if the issuer responds with a rejection,
   invalid key set or nonmatching key. Exact signed claims, signature, request
   bounds, recipient, KV TTL and fail-closed behavior remain mandatory.
   Key revocation/rotation within the two-hour window is a residual risk;
   immediately remove the binding if revocation is suspected. No auto-refresh
   or ongoing qualification is claimed. Restore direct issuer access and
   remove the snapshot for normal operations.
4. Only after separately authorized publication, dispatch the isolated hosted
   QA probe (`probe_only=true`, `confirm_cleanup=false`), with environment
   approval. Anonymous 401 and authenticated malformed 400 are required.
   No KV mailbox reads or WorkOS writes occur during this probe.
5. SMTP and an actual verification email remain unqualified until an approved
   isolated hosted test can run. Explicitly approve any WorkOS staging
   registration/deletion and keep the existing lifecycle safeguards.

A successful snapshot export or synthetic test does not qualify hosted email.
Do not enable a recurring deployment merely to refresh this contingency.
