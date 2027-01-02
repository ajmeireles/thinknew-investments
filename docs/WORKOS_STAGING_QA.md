# WorkOS Staging QA qualification

Related to issue #52. The existing emulator and intercepted SDK suites remain synthetic. This first operational gate qualifies the restricted Staging API key using an exact lookup of the dedicated QA email; it does not sign in, register, send mail, change a user or retrieve verification codes.

## Execution

- Before enabling the manual job, verify that GitHub environment `workos-staging` restricts deployments to the protected `main` branch. Store the scoped Staging key only as environment secret `WORKOS_STAGING_API_KEY`; never print or commit it.
- Run WorkOS Staging preflight manually on main after reviewed integration. PR jobs run only offline unit tests and never receive the environment secret.
- A successful lookup may return no QA account or one matching account. Neither proves registration, login or MFA. Missing key, wrong scope, unexpected identity or provider/transport error fails the job.
- All network requests use the official HTTPS WorkOS endpoint, no redirects and a bounded response. No response bodies or account identifiers are logged.

## Next qualification gate

The existing Cloudflare Email Routing literal recipient `auth@qa.thinknew.pt` is bound to the private `thinknew-auth-qa-inbox` KV Worker (600-second TTL). Management access was tested with a non-secret probe, not SMTP delivery. Before using it from a runner, qualify sender authentication, freshness/correlation, MIME parsing and a restricted retrieval mechanism; do not grant an account-wide KV credential merely for this mailbox. Use only a dedicated technical identity, no personal accounts.

The next hosted browser test must cover fresh registration and real email verification; TOTP enrollment and valid/invalid codes; sign-in, callback cleanup, protected route access, reload restoration (or explicit failure), institutional logout, provider-side session revocation and denial of protected routes after logout. Keep `devMode=false`. Do not upload screenshots/traces containing secrets, QR codes, OTPs, tokens or identity data. Record each result separately and keep #52 open.

References: [WorkOS user API](https://workos.com/docs/reference/authkit/user), [scopes](https://workos.com/docs/reference/scopes), [session API](https://workos.com/docs/reference/authkit/session).
