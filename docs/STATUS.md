# Current status

This is a short entry point, not a second work log. GitHub is authoritative.

## Resume work

1. Read [AGENTS.md](../AGENTS.md) and [CONTRIBUTING.md](../CONTRIBUTING.md).
2. Inspect [open PRs](https://github.com/ajmeireles/thinknew-investments/pulls?q=is%3Apr+is%3Aopen), the [backlog](https://github.com/ajmeireles/thinknew-investments/issues), actual main/branch HEAD and [Actions](https://github.com/ajmeireles/thinknew-investments/actions). Use the active PR or issue for exact revision, acceptance, evidence, approvals and next action. Do not infer current HEAD from this file.
3. Current restructuring scope: [Issue #72](https://github.com/ajmeireles/thinknew-investments/issues/72). [PO decision](https://github.com/ajmeireles/thinknew-investments/pull/71#issuecomment-8310541755): independent audits deferred until restructuring completion; assess need then. Continue normal technical review and exact-revision CI. No operational qualification or permission is implied.

## Last integrated development increment

[PR #71](https://github.com/ajmeireles/thinknew-investments/pull/71) merged into main at `314416e9c862f91232486ac097648fcf1fa988de`. Application shell, navigation, presentation and account-session boundaries separated. Exact PR-head backend, PostgreSQL, emulator and frontend browser checks passed; see the PR for evidence, WebKit iPhone 13 emulation, visual contrast reservation and limitations. Post-merge [CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53320053450), [emulator](https://github.com/ajmeireles/thinknew-investments/actions/runs/53320053480) and [DEV publication](https://github.com/ajmeireles/thinknew-investments/actions/runs/53320053499) are the authoritative run records; do not infer success from this checkpoint. Independent review was deferred, not passed.

## Product scope and qualifications

- Frontend React and FastAPI are the primary development priorities. Deliver coherent user journeys with synthetic fixtures; progress the domain, ingestion, persistence and calculations only as needed. [Institutional/account journey #52](https://github.com/ajmeireles/thinknew-investments/issues/52) remains the operational qualification tracker.
- Preview overview, financial metrics and transactions are static synthetic fixtures; CSV import is disabled. Catalogue and browser-local selection are interactive, not real holdings persistence. Catalogue values are provisional unless exact issuer documents and dates are recorded.
- AuthKit emulator/intercepted browser checks do not qualify real hosted MFA, provider cookies/revocation/logout, identity-to-tenant binding in an operational environment, or real-device testing. API denies access without trusted tenant binding; no private financial routes or live backend qualification.
- Retain immutable evidence, exact decimal arithmetic, provider-neutral canonical facts, tenant isolation, FIFO and existing migrations. See [architecture](ARCHITECTURE.md), [tax and cost basis](TAX_AND_COST_BASIS.md) and [API contract](API_CONTRACT.md).
- Stock Events remains suspended until explicit contrary PO instruction; defer external interoperability [#35](https://github.com/ajmeireles/thinknew-investments/issues/35). No Neon, real financial data, production, fiscal interpretation or paid resources authorized by this page. Merge and deployment retain separate explicit approval.
- Existing reservations remain tracked: replayable income/corrections [#18](https://github.com/ajmeireles/thinknew-investments/issues/18), tenant isolation [#19](https://github.com/ajmeireles/thinknew-investments/issues/19), mixed currency FIFO [#20](https://github.com/ajmeireles/thinknew-investments/issues/20), Neon [#21](https://github.com/ajmeireles/thinknew-investments/issues/21), fiscal [#22](https://github.com/ajmeireles/thinknew-investments/issues/22), transaction identity [#33](https://github.com/ajmeireles/thinknew-investments/issues/33).

## Evidence and history

Required checks are not relaxed. Ruff additional diagnostics are already named advisory in CI; mandatory lint, compilation, tests, PostgreSQL zero skips, acceptance metadata and OpenAPI checks remain. Seven-day non-documentation Actions artifacts are transient; new API contract digests are versioned in Git; generated contract history is stored privately in R2. Link durable qualification decisions to exact revisions in PRs or issues, preserving relevant hashes and limitations rather than copying all logs.

Historical status, catalogue source links, baseline reservations, evidence and previous instructions: [pre-restructuring status at the exact PR #71 integration revision](https://github.com/ajmeireles/thinknew-investments/blob/314416e9c862f91232486ac097648fcf1fa988de/docs/STATUS.md). These are historical records, not current next actions. [PR #17 consolidation archive](https://github.com/ajmeireles/thinknew-investments/tree/archive/pre-consolidation-20261231) remains available.
