# Account acceptance

Revision: 2c067fb94f3ac44231ccf9f117b723e12b63b27b

PASS: SDK registration and login authorization URLs, S256 PKCE exchange, synthetic identity display, callback cleanup, synthetic institutional logout navigation and anonymous direct-route denial, rejection, cancellation, unsolicited callback, no WorkOS tokens stored in localStorage; actual local FastAPI signature verification and synthetic tenant authorization, automatic session verification, navigation without duplicate requests, retry, header identity and logout clearing, unverified identity rejection, unknown tenant denial, API unavailability and invalid signature denial. PASS: sign-in session restoration after reload using the SDK cookie-marker contract, followed by logout and rejection of a stale marker against a simulated revoked provider session. All WorkOS requests intercepted; no real authentication, MFA, provider cookie behavior, provider-side revocation or provider configuration qualified.
