# AI agent instructions

Read [README.md](README.md), [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/STATUS.md](docs/STATUS.md); recover current Git revision, any open PR, CI and the relevant issue. GitHub is authoritative project knowledge; Neon is private persistent development data and original documents are source evidence. Chat is coordination context only.

- Make the smallest tested change satisfying a concrete requirement; use a short branch from main and one standalone PR.
- Preserve immutable source evidence, exact Decimal values, tenant boundaries and provider-neutral canonical facts. Separate normalization, calculations and presentation.
- Never commit credentials, private financial data or unredacted source documents. Use synthetic fixtures.
- Do not invent accounting, tax, analytical or reporting interpretations. Investigate alternatives, record evidence and limitations, obtain explicit PO approval before implementation; leave source facts unchanged.
- Verify target branch/HEAD before writes, review the diff, run relevant tests and confirm CI for the exact revision. Record PASS/FAIL/BLOCKED/NOT TESTED honestly, with links to real evidence.
- Do not merge without explicit PO authorization and green CI. No Neon operation, external write or deployment without its own approval. No additional paid resources without approval.
- Independent audits are reserved for critical changes or operational, fiscal and production qualification milestones. Close the current PR before starting unrelated work; update status only when scope, durable decisions or the next task changes. Use Issues, PRs and Actions instead of duplicating logs.

## Session continuity

- On entry or model change, reconstruct context from the repository, current branch and exact HEAD, open Issues/PRs, CI and recorded approvals. Treat chat summaries as hints only; resolve discrepancies against GitHub and ask the PO when authority is unclear.
- Before stopping, switching agents or reaching a context limit, preserve safe unfinished changes on the task branch and record in the existing Issue or PR: objective, exact revision, completed and remaining work, test evidence and limitations, blockers, approval scope and next executable action. Never commit secrets or private source data. If persistence fails, explicitly report what was not saved; do not claim a durable handoff.
- On resumption, verify the recorded revision against current Git state, inspect intervening changes and running jobs, and continue the existing task without duplicating work. Do not infer new permissions from a handoff. Update STATUS.md only for durable changes to scope, decisions or next task.
- Qualify continuity with a fresh session or independent LLM given only the repository URL and target ref, in read-only mode. Compare recovered scope, revision, active task, evidence, restrictions and next action against GitHub; record actual results in the relevant PR or Issue. Distinguish read-only recovery from interrupted-work replay and autonomous execution; unperformed tests remain NOT TESTED.
