# Web frontend

React, TypeScript and Vite DEV preview. Public reference catalogue and synthetic demonstration only; no private financial API or live operations. Use Node 24, `npm ci`, `npm test`, `npm run dev` and `npm run build`. CI audits dependencies and runs Chromium smoke tests against the compiled build. GitHub Pages is DEV only and publishes from main after separately approved integration.

## WorkOS AuthKit (identity-only staging)

The application-wide session provider uses the official AuthKit React SDK for hosted sign-up, sign-in and sign-out. Authentication is disabled by default; the public PR preview uses an empty client ID; the main DEV build uses the configured public WORKOS_CLIENT_ID repository variable, if present. The separate CI test build uses a fake public client ID and intercepted provider endpoints, never live credentials.

To qualify a real staging environment (separate operational approval):

1. Create/select a free WorkOS staging application, enable hosted AuthKit, email verification, Google OAuth and the approved email method. Enable Microsoft/Apple only after qualifying their provider requirements and costs. Set MFA to **Required**, not Optional; do not enable enterprise SSO, impersonation or delegated authentication for this qualification. See [Social Login](https://workos.com/docs/authkit/social-login) and [MFA](https://workos.com/docs/authkit/mfa).
2. Register the exact app URL as the sign-in redirect URL, the institutional URL specified below as the logout return URL, and the exact app origin in allowed CORS origins. Local Vite defaults to `http://localhost:5173/thinknew-investments/`; use the actual origin and path. Set only the public `VITE_WORKOS_CLIENT_ID=client_...` for a separately authorized staging build. Never pass an API key or secret as a Vite variable.

For the approved institutional navigation journey, set the public `VITE_INSTITUTIONAL_SITE_URL` to `https://thinknew-financial-historical-layout-preview-20270101.fantasticroot65.chatgpt.site/`. The frontend accepts only an HTTPS return URL and falls back to that approved institutional preview URL when the variable is missing or invalid. WorkOS must also contain the exact same URL as an allowed logout return URL. Logout requests AuthKit session termination and institutional navigation; real provider-side invalidation remains unqualified. The private institutional preview requires its own access authentication; qualify a publicly accessible institutional destination before operational use. This is a staging navigation contract, not production qualification.
3. The application explicitly disables SDK dev mode (no refresh token in localStorage). Session restoration requires compatible cookie configuration; GitHub Pages and the default WorkOS API are cross-site and cannot be assumed to provide persistent sessions. Qualify an appropriate first-party auth domain or a server-side session/BFF before relying on reload or refresh. No custom domain or paid resource is provisioned here.
4. Test real registration/login, email verification, required TOTP enrollment and challenge including Google, logout, refresh/expiry, recovery, cancellation and rejected credentials in staging. Provider configuration, real MFA and cookie behavior are NOT TESTED by mocked browser tests. Do not expose private data.
5. The session boundary validates signatures, issuer, expiration and application client ID and denies unbound identities. Before private data access, qualify operational provisioning and membership enforcement with RLS, and require session-bound MFA assurance appropriate to the provider. WorkOS tokens lack intrinsic MFA-completion claims; never infer MFA from email, token existence, enrolled factors or timestamps. See [Sessions](https://workos.com/docs/authkit/sessions) and [MFA verification](https://workos.com/docs/authkit/mfa). Do not use the frontend identity as authorization.

The demo instrument selections are deliberately anonymous and synthetic, not an account's personal holdings. No database or production changes.

## API connectivity

The Refresh control checks the FastAPI capability contract, not portfolio data. Set `VITE_API_BASE_URL=http://127.0.0.1:5173` for local Vite development with the FastAPI server on port 8000 (Vite proxies `/v1`). Leave unset for the public Pages preview. No credentials are sent by the Refresh control. The separate automatic loopback-only Account session check uses an SDK access token against the same-origin `/v1/session` proxy, only when `VITE_SESSION_API_ENABLED=true`. The dedicated `tests/session_api_fixture.py` server generates disposable signing keys and injects a synthetic tenant binding; the ordinary API denies unbound identities. The header displays the verified demo identity across navigation; the account shows verification status, supports an explicit retry and cancels in-flight checks on logout or identity change. Chromium exercises valid, unbound, unverified, unavailable and invalid-signature sessions using intercepted WorkOS and the actual local API (the unavailable response is simulated). A separate disposable PostgreSQL integration test injects the persistent resolver into FastAPI and verifies scope, revocation, privileges and failure handling. No live provider call, operational membership provisioning, MFA assurance, cross-origin deployment or private data access is qualified.


### OpenAPI contract

CI exports the authoritative FastAPI schema. Automatic TypeScript generation is deferred pending security and reproducibility qualification in thinknew-infrastructure issue #7. The small public capability response is checked at runtime; no generator dependency is required for local builds.



## Unified institutional journey

The DEV frontend is one React application. The institutional homepage is the root route, the branded sign-in page is `#/login`, and the protected investments workspace is `#/app`. The previous Sites preview was imported as React components and SVG assets; it is no longer a separate application boundary.

The intended journey is:

``
Institutional homepage → Login → Investments workspace → Sign out → Institutional homepage
```

GitHub Pages uses hash routes during DEV because it is static hosting. A future owned custom domain may replace these with clean server-backed routes. The current DEV build remains synthetic and does not qualify real WorkOS provider invalidation, MFA, cookies or private portfolio access.

The default logout destination is now the public GitHub Pages institutional root (`https://ajmeireles.github.io/thinknew-investments/`). If `VITE_INSTITUTIONAL_SITE_URL` is supplied for a separately qualified environment, it must point to the same owned institutional surface and be registered as an allowed WorkOS logout return URL.
