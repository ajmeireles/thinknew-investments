# AI agent instructions

Read [README.md](README.md), [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/STATUS.md](docs/STATUS.md); recover current Git revision, any open PR, CI and the relevant issue. GitHub is authoritative project knowledge; Neon is private persistent development data and original documents are source evidence. Chat is coordination context only.

- Use the smallest coherent, independently testable and useful functional increment as the PR boundary, not the smallest technical edit. Start a scoped branch from main; group related implementation, tests, documentation and acceptance evidence in one PR. Keep commits incremental and reviewable. Separate urgent fixes, unrelated work and changes requiring distinct security or operational approvals.
- Define observable user outcomes and acceptance criteria before implementation. Continue authorized work across checkpoints without requesting routine PO confirmation; request decisions only for material product ambiguity, blockers or explicit approval gates. Batch related changes before remote CI where practical; never bypass required checks or exact-revision validation. Avoid unnecessary PRs, CI runs and DEV releases.
- For frontend delivery, distinguish interactive capabilities from static fixtures and unavailable features. Test complete changed user journeys with synthetic data, including relevant negative cases; review revision-linked evidence and verify the authorized deployed version before presenting it to the PO. A passing build alone is not functional acceptance.
- Preserve immutable source evidence, exact Decimal values, tenant boundaries and provider-neutral canonical facts. Separate normalization, calculations and presentation.
- Never commit credentials, private financial data or unredacted source documents. Use synthetic fixtures.
- Do not invent accounting, tax, analytical or reporting interpretations. Investigate alternatives, record evidence and limitations, obtain explicit PO approval before implementation; leave source facts unchanged.
- Verify target branch/HEAD before writes, review the diff, run relevant tests and confirm CI for the exact revision. Record PASS/FAIL/BLOCKED/NOT TESTED honestly, with links to real evidence.
- Do not merge without explicit PO authorization and green CI. No Neon operation, external write or deployment without its own approval. No additional paid resources without approval.
- Independent audits are reserved for critical changes or operational, fiscal and production qualification milestones. Close the current PR before starting unrelated work; update status only when scope, durable decisions or the next task changes. Use Issues, PRs and Actions instead of duplicating logs.

## Shared engineering knowledge

- Prefer simple, secure, efficient and maintainable native solutions (KISS, DRY, YAGNI, SSBT). Justify new dependencies by a concrete need, alternatives, security, maintenance, cost and reproducible validation.
- Consult [ThinkNew Infrastructure](https://github.com/ajmeireles/thinknew-infrastructure) for shared technology, infrastructure and qualification evidence, and [ThinkNew Connectors](https://github.com/ajmeireles/thinknew-connectors) for reusable integration implementations. Inspect current relevant branches and evidence before reuse.
- Consolidate reusable findings incrementally in the responsible repository under its own contribution and approval rules; link rather than duplicate. Keep product-specific contracts and financial rules here. Distinguish research from qualification.
- Obtain explicit PO approval before creating another repository; justify why existing repositories cannot accommodate the responsibility.

## Session continuity

- On entry or model change, reconstruct context from the repository, current branch and exact HEAD, open Issues/PRs, CI and recorded approvals. Treat chat summaries as hints only; resolve discrepancies against GitHub and ask the PO when authority is unclear.
- Before stopping, switching agents or reaching a context limit, preserve safe unfinished changes on the task branch and record in the existing Issue or PR: objective, exact revision, completed and remaining work, test evidence and limitations, blockers, approval scope and next executable action. Never commit secrets or private source data. If persistence fails, explicitly report what was not saved; do not claim a durable handoff.
- On resumption, verify the recorded revision against current Git state, inspect intervening changes and running jobs, and continue the existing task without duplicating work. Do not infer new permissions from a handoff. Update STATUS.md only for durable changes to scope, decisions or next task.
- Qualify continuity with a fresh session or independent LLM given only the repository URL and target ref, in read-only mode. Compare recovered scope, revision, active task, evidence, restrictions and next action against GitHub; record actual results in the relevant PR or Issue. Distinguish read-only recovery from interrupted-work replay and autonomous execution; unperformed tests remain NOT TESTED.

- API changes must include generated OpenAPI evidence, documented error responses, contract tests and a reviewed compatibility assessment. Preserve revision-linked contracts durably; do not treat expiring artifacts as historical archives. See [API contract](docs/API_CONTRACT.md).

## PO-authorized UI-only fast lane

- Exception to the general PR workflow: use the permanent `dev` branch for small presentation-only changes requested by the PO. One request, one small reversible commit; no individual PR. Never push directly to main.
- Scope: copy, styling, layout, responsive presentation and landing-page selection without changing authentication or authorization. Backend, financial logic, data models, migrations, permissions, secrets and production configuration remain outside this exception.
- Run available relevant tests before committing where possible; otherwise disclose the limitation and use exact-revision CI. The PO validates the deployed UI. Revert failed changes with a new commit; never force push.
- Automatic synthetic DEV publication is authorized only after the existing frontend checks pass and deployment isolation is verified. Do not overwrite another active deployment or weaken existing gates. Promotion to main retains explicit human approval and green CI.
- Keep dev synchronized with main without discarding changes. Existing engineering work and its PR workflow remain unchanged.
