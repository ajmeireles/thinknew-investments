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

## Hosted QA automation candidate (2027-01-02)

The approved read-only preflight on main [53275270181](https://github.com/ajmeireles/thinknew-investments/actions/runs/53275270181) confirmed the Staging key and absence of the dedicated QA identity. The deployed QA inbox currently stores unindexed raw mail for 600 seconds with no HTTP retrieval. The PO authorized read-only inspection; no provider configuration was changed.

This candidate keeps the existing worker deployment untouched. Review `ops/workos-qa/inbox-worker.mjs`: the proposed same-worker replacement keeps the exact recipient, maximum size and TTL, adds trusted receipt time in a separate key prefix, and only returns fresh, unambiguous mail to a signed GitHub OIDC token for the exact repository ID, workflow, main, environment and dispatch event. No new Cloudflare account-wide key or permanent password is needed. The proposed endpoint is `https://auth-qa-inbox.thinknew.pt/v1/qa-mail`; it is **NOT DEPLOYED**. Record existing deployment/version and rollback before any separately authorized publish, verify its custom domain, deny unauthorized requests, verify actual MX authentication-result formatting and MIME delivery. Old raw keys are ignored. Candidate uses a conservative authentication-results subset, not a complete RFC 8601 parser; deviation fails closed. KV list eventual consistency and unsupported provider HTML/labels may block the test.

The workflow is disabled unless the repository variable `WORKOS_HOSTED_QA_ENABLED` is set to true, a manual main dispatch explicitly sets `confirm_cleanup=true`, and the protected `workos-staging` environment reviewer approves. Do not enable until independent audit and separate PO authorization for worker deployment, registration and deletion of **only the newly created run-owned QA account**. The preflight requires the exact address to be absent; no existing account is deleted. Cleanup independently confirms the exact email, first name, unique run/attempt last name, new creation time and valid identifier before deletion; a conflict or uncertain ownership blocks cleanup. A failed cleanup requires investigation; do not silently reuse the identity. Credentials and TOTP material are ephemeral in the runner, never committed, logged or uploaded. Existing Playwright lockfile is reused. No personal account, production, Neon, paid resource or DEV frontend change.

Local candidate tests: Python helpers/lifecycle 7/7 and Node Worker policy 7/7; syntax check of hosted runner. These are synthetic tests only. Real OIDC claims, actual mail formatting/delivery, hosted enrollment and authentication selectors, cleanup API response, MFA, restoration, logout and negative paths remain NOT TESTED. The runner is deliberately fail-closed on unrecognized provider screens and network origins. It does not yet independently exercise provider-side session revocation API, password rejection or full accessibility. No screenshots or traces containing authentication data. CI and independent audit required before merge; real qualification only after reviewed integration and separately authorized operational actions. Issue #52 stays open.


## Independent audit follow-up (PR #62)

The e7c73fd audit accepts only a disabled candidate, with P2 F-01–F-05 and P3 F-06–F-12. This follow-up stays on the same branch. No merge, provider registration, deletion, dispatch or worker publication is authorized.

- F-01: connect the actual hosted journey to a Playwright fixture; all browser requests are intercepted or denied, with synthetic enrollment, email, password and MFA. The fixture is not a real AuthKit UI or provider contract. Browser CI must pass before integration.
- F-02: the runner validates a unique provider-supplied otpauth URI through the existing tested helper. If AuthKit exposes only a QR or bare key, the run blocks rather than guessing account or TOTP parameters. Actual enrollment representation is NOT TESTED; a separately tested QR decoder may be necessary.
- F-03: npm audit/install and browser download run without OIDC or secrets. Only the tested tooling is packaged for an explicitly enabled main dispatch, and restored with a checksum before account preparation. Runtime Playwright remains trusted code under the job-wide OIDC permission; the browser subprocess and Python helper receive a filtered environment. Artifact transfer and target runner system dependencies are NOT TESTED live. This reduces installer exposure, not a complete isolation boundary.
- F-04: bounded parser accepts balanced MX comments without interpreting comment contents as claims, still rejects ambiguous DMARC, wrong domain, unsupported quoted syntax and untrusted first header. Actual mail formatting and delivery remain NOT TESTED.
- F-05/F-09: add password rejection, POST rejection response plus a newly visible error alert for invalid MFA, and history check when back returns to the application origin. The exact deployed root is the unified GitHub Pages institutional site established in PR #56. Provider-side revocation API remains NOT TESTED; real error formats may differ and block. No claim of full Issue #52 acceptance.
- F-06/F-07: cleanup flag derives from dispatch input; Actions pinned to revision and Node pinned. Other P3 reservations remain, including incomplete negative coverage, residual identity on timeout and inbound-mail denial of service.

The hosted workflow stays disabled. Real OIDC, email, selectors, MFA, cookies, revocation and cleanup are not qualified. No personal account used. Keep Issue #52 open. Independent follow-up and explicit PO merge authorization remain mandatory; worker publication and live registration/cleanup require separate authorization.
