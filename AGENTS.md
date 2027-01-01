# AI agent instructions

Read [README.md](README.md), [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/STATUS.md](docs/STATUS.md); recover current Git revision, any open PR, CI and the relevant issue. GitHub is authoritative project knowledge; Neon is private persistent development data and original documents are source evidence. Chat is coordination context only.

- Make the smallest tested change satisfying a concrete requirement; use a short branch from main and one standalone PR.
- Preserve immutable source evidence, exact Decimal values, tenant boundaries and provider-neutral canonical facts. Separate normalization, calculations and presentation.
- Never commit credentials, private financial data or unredacted source documents. Use synthetic fixtures.
- Do not invent accounting, tax, analytical or reporting interpretations. Investigate alternatives, record evidence and limitations, obtain explicit PO approval before implementation; leave source facts unchanged.
- Verify target branch/HEAD before writes, review the diff, run relevant tests and confirm CI for the exact revision. Record PASS/FAIL/BLOCKED/NOT TESTED honestly, with links to real evidence.
- Do not merge without explicit PO authorization and green CI. No Neon operation, external write or deployment without its own approval. No additional paid resources without approval.
- Independent audits are reserved for critical changes or operational, fiscal and production qualification milestones. Close the current PR before starting unrelated work; update status only when scope, durable decisions or the next task changes. Use Issues, PRs and Actions instead of duplicating logs.
