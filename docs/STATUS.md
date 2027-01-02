# Status

**Consolidated development baseline:** [PR #17](https://github.com/ajmeireles/thinknew-investments/pull/17), integrated into main at `fd6335fc4a35537f5ddfeefb516748fc5c183fe6`. Independent acceptance: ACCEPT WITH P2 RESERVATIONS. [Post-merge CI #396](https://github.com/ajmeireles/thinknew-investments/actions/runs/53062929811) passed; use GitHub Actions for current test results rather than copying logs here.

- Historical PRs #1–16 closed as consolidated; their original development history remains reachable through [archive/pre-consolidation-20261231](https://github.com/ajmeireles/thinknew-investments/tree/archive/pre-consolidation-20261231). The full consolidation documentation is preserved at the [baseline commit](https://github.com/ajmeireles/thinknew-investments/tree/fd6335fc4a35537f5ddfeefb516748fc5c183fe6/docs).
- Migrations 001–027, existing tests, calculation snapshots and RLS are retained. The historical findings' original definitions were unavailable; the accepted evidence exception does not assert formal per-ID closure. Independent continuity exercise was NOT TESTED.
- Neon is private development only. No live checksum verification, external synchronization, production readiness or Portuguese fiscal certification is claimed. No operational authorization changes.

## Current development baseline

[PR #36](https://github.com/ajmeireles/thinknew-investments/pull/36) merged at `251edda8488801f74f2b6217552e07190448d002`. Independent [follow-up audit](https://github.com/ajmeireles/thinknew-investments/pull/36#issuecomment-8279379329): ACCEPT WITH P2 RESERVATIONS; both P1 closed. [Backend CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53128691896) and [frontend/DEV publication](https://github.com/ajmeireles/thinknew-investments/actions/runs/53128691895) passed after merge. Synthetic-only DEV publication is authorized; no production or live database qualification. PRs #31 and #34 closed without merge; issue #33 remains open.

React supersedes the static preview. Preserve the Python structure. Static diagnostics are advisory, limited to src, include type-only imports and package edges, and do not establish runtime reachability or semantic duplication; path enumeration may scale poorly. Remaining reservations: action SHA and Node patch pinning, browser downloads, historical branch cleanup (separate approval), and Pages environment policy review before non-synthetic publication. Restrict the maintained Pages workflow to main; historical branch workflow and environment rule must also be retired separately to fully prevent prototype publication.

## Catalogue increment (draft PR #38)

Public listing identity reviewed on 2027-01-01 against Deutsche Börse instrument pages (ticker, ISIN, EUR trading currency and Xetra trading context):

| Ticker | ISIN | Evidence |
| --- | --- | --- |
| FTWD | IE0000QLH0G6 | [Listing](https://live.deutsche-boerse.com/en/etf/invesco-ftse-all-world-ucits-etf-dist?mic=XETR) |
| JGPI | IE0003UVYC20 | [Listing](https://live.deutsche-boerse.com/en/etf/jpm-global-equity-premium-income-active-ucits-etf-usd-dist?currency=EUR) |
| JEIP | IE000U5MJOZ6 | [Listing](https://live.deutsche-boerse.com/en/etf/jpm-us-equity-premium-income-active-ucits-etf-usd-dist) |
| JEQP | IE000U9J8HX9 | [Listing](https://live.deutsche-boerse.com/en/etf/jpm-nasdaq-equity-premium-income-active-ucits-etf-usd-dist?mic=XETR) |
| VGWD | IE00B8GKDB10 | [Listing](https://live.deutsche-boerse.com/en/etf/vanguard-ftse-all-world-high-dividend-yield-ucits-etf?mic=XETR) |
| FGEQ | IE00BYXVGZ48 | [Listing](https://live.deutsche-boerse.com/en/etf/fidelity-global-quality-income-ucits-etf-inc-usd?mic=XETR) |

Static public reference metadata only; not holdings, prices or authenticated API data. TER and distribution frequency remain unverified in the catalogue. Browser tests check search and source-link domain, not external navigation. [Backend CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53130085554) and [frontend CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53130085319) passed at `5140106460d4e105dbdf1d1808d7b60237f4a67f`. Publication of public reference metadata requires explicit PO approval; portfolio examples remain synthetic. No merge or deployment performed.

## Reference metadata maintenance (PR #39)

The PO authorized displaying available charges and distribution policies without waiting for perfect freshness. All six values are provisional until exact issuer documents and document dates are recorded. Issuer landing pages are navigation aids, not documentary proof. Review date is the catalogue review date, not the document effective date. Maintain each record in frontend/src/pages/Catalogue.tsx through a reviewed PR: compare the exact share-class ISIN against issuer documents, record the document URL and effective date, update the value and qualification together, and adjust browser expectations. Review when an issuer announces changes or before relying on the values. No automated refresh, live pricing or actual dividend calculation is implemented. Portfolio data remains synthetic.

## Frontend acceptance gate (PR #40)

Before requesting PO acceptance, each frontend increment must identify user journeys, expected observable results, synthetic fixtures, unavailable capabilities and limitations. Exercise changed journeys in Chromium against the built application; include negative and reset paths where applicable. Retain revision-linked screenshots and acceptance report in the frontend-acceptance Actions artifact (seven-day retention). Review the evidence before requesting merge authorization. After authorized DEV deployment, verify the deployed application and record the result before delivery. A successful build, screenshot capture or deployment alone does not establish functional or visual acceptance. Missing evidence or failed required checks blocks delivery; unavailable capabilities must not be presented as working. The current overview is static and CSV import is disabled. Catalogue search is interactive. No persistence or live financial calculations are qualified. This increment automates local browser evidence only; visual review and deployed-site verification remain separate steps.

## Demo portfolio journey

Synthetic selection only: browse, filter, inspect, add and remove known instrument ISINs; persist selections in browser local storage and report write failures. No quantities, actual holdings, valuation or financial calculations. Browser acceptance covers detail, two selections, reload, removal and empty state. Overview remains static; unavailable features remain outside this milestone.

## Account access increment

WorkOS AuthKit hosted identity is the selected staging candidate. The official React SDK is integrated into the synthetic preview behind an explicit public client ID; default and PR preview builds remain unconfigured; main DEV uses the public WORKOS_CLIENT_ID repository variable if configured. CI tests the actual SDK redirect, PKCE callback and logout against intercepted synthetic provider responses; it must not be interpreted as live sign-in or MFA qualification. Details, configuration and security gates: [frontend README](../frontend/README.md). WorkOS account/environment configuration, real provider credentials, actual registration and mandatory MFA, first-party session restoration, authenticated API and identity-to-tenant binding remain unqualified. No Neon or production operation.

## Current product priorities (PO direction, 2027-01-01)

Frontend React and FastAPI are the primary development priorities. Deliver coherent, observable user journeys across the presentation and API boundaries. Progressively evolve the domain, persistence, ingestion, calculations, security and infrastructure only as needed to enable these journeys; reuse existing qualified work and avoid speculative expansion. Preserve all precision, provenance, tenant isolation, fiscal and operational gates.

- Recover the actual frontend and API implementation before selecting the next increment. Complete administration and account journeys, distinguish synthetic behavior from live capabilities, and qualify authentication and tenant binding.
- Incrementally establish the authenticated FastAPI contract and connect frontend journeys to it using synthetic fixtures and disposable test infrastructure first.
- Evolve catalogue, portfolios, broker accounts and transactions according to concrete product needs and existing canonical contracts.
- Stock Events integration is suspended until explicit contrary PO instruction: no further investigation, implementation, testing or synchronization targeting that integration. Defer the external interoperability objective in issue #35; retain existing work.

Tenant isolation (#19), mixed-currency FIFO (#20), Neon qualification (#21) and replayable income/corrections (#18) remain open. No live database or production changes are authorized by this document. GitHub Issues, PRs and Actions retain detailed evidence.

## HTTP foundation increment

FastAPI health and capability contracts with OpenAPI and negative tests; no private routes, database access, authentication, CORS or deployment. Next qualify identity and frontend integration against the HTTP contract. CI evidence belongs to the implementation PR.

## Account and API foundation checkpoint (2027-01-01)

PR #48 and [PR #49](https://github.com/ajmeireles/thinknew-investments/pull/49) are integrated. Main baseline: `3778a400df665fc6eaeb075f8f5d52f5b2b1a43f`; [backend CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53177327892) and [frontend/DEV CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53177327863). No private API or operational authorization is qualified.

The account-management increment hoists the existing AuthKit session to the application shell, exposes a verified demo identity in the header across navigation, retains hosted registration/sign-in/sign-out, and automatically checks the same-origin loopback session endpoint with explicit retry and cancellation. The API still denies tenant access by default. Migration 028 adds explicit issuer/client/subject-to-tenant bindings in a separate restricted schema; the read-only resolver is exercised through FastAPI and disposable PostgreSQL only. No automatic account-to-tenant provisioning, real provider credentials, real data, Neon, operational deployment or charges are authorized.

Next: after exact-revision CI, browser evidence and independent security review, obtain explicit PO merge authorization. Operational WorkOS cookie restoration, MFA assurance, least-privilege deployment credentials, backend hosting and live tenant provisioning remain separate qualification tasks. Stock Events remains suspended.

## API documentation priority (2027-01-01)

PR #50 merged at `1f357c43b79d494894734d9bb7a9ef4fe94d4715`; backend and Pages CI passed. PO prioritizes automated API documentation and historical traceability before login/logout UX and operational API hosting. See [API contract](API_CONTRACT.md). Historical reconstruction and durable snapshot qualification remain pending. No new operational authorization.

## Institutional journey stabilization (2027-01-01)

PRs #51, #53, #54 and #55 are integrated. Main baseline at stabilization start: `d92c68db1b7efe3b97b05b103b7b27ac02dcfb5b`. [Issue #52](https://github.com/ajmeireles/thinknew-investments/issues/52) remains open. PR #51 introduced durable API reference and reconstructed historical contracts; reconstruction does not prove original runtime dependency equivalence. The institutional, login and application routes share one React frontend on GitHub Pages.

[PR #56](https://github.com/ajmeireles/thinknew-investments/pull/56), branch `fix/issue-52-stabilization`, functional revision `9ff823f532e58dab777e31b7046b84cf794332a6`: [CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53217812324) and [frontend](https://github.com/ajmeireles/thinknew-investments/actions/runs/53217812036) PASS; deploy skipped. The code implements hosted authentication controls, denial of nonverified configured sessions, exact institutional-root logout, synthetic session restoration positive and revoked-marker negative controls, brand contrast, six-width overflow checks, and keyboard-accessible transaction scrolling. The independent revision-2 audit found no P0/P1 code defects; it requested documentation and evidence remediation (P1-01–03). This documentation-only follow-up preserves the audited code and records [original evidence, SHA-256 manifest and nine-image visual review](evidence/pr56-9ff823f/README.md). The images are synthetic and linked to the original functional revision, not regenerated for the documentation commit. Exact documentation-head CI and independent follow-up are tracked in the PR.

Remaining P2 reservations: real WorkOS session revocation, provider cookies/MFA and logout allowlist NOT TESTED; unconfigured access is synthetic DEV only; configured-build browser-smoke coverage is partial (intercepted SDK flow tested separately); accessibility checks are targeted, not full conformance. P3: conditional browser history coverage, section anchor naming, mobile section navigation and CSS maintainability. At 320 px the transaction table scrolls horizontally; mobile section navigation is hidden. No real tenant access, Neon, operational deployment or production qualification. Stock Events remains suspended.

Next: finish exact documentation-head CI and independent review of P1-01–03, then seek separate explicit PO authorization for merge and synthetic DEV publication. Keep Issue #52 open for operational qualification. No merge or deployment authorized by this checkpoint.
