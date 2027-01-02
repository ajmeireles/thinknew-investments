# Contributing

Repository content is in English. Use synthetic fixtures only. Never commit real statements, CSVs, screenshots, account identifiers, IBANs, balances, credentials or private financial information. See [SECURITY.md](SECURITY.md).

## Workflow

1. Read [AGENTS.md](AGENTS.md), [docs/STATUS.md](docs/STATUS.md), and the relevant issue. Check main, the actual branch/HEAD and any open PR.
2. Define a small outcome and acceptance criteria. Investigate existing solutions before adding abstractions or proposing business rules.
3. Use one short branch from main, one bounded change and one PR; do not chain drafts or unrelated increments. Recheck the target before each write.
4. Run relevant lint and tests; review precision, provenance, privacy, tenant isolation, migration integrity and reconciliation. The PostgreSQL CI job runs the full pytest suite against a disposable database and fails on skips, regardless of filename. Preserve shared destructive-operation safeguards and existing tests.
5. Link actual CI evidence to the exact revision; label results PASS, FAIL, BLOCKED or NOT TESTED, with limitations. Do not claim a pending run passed. Financial-data validation includes source traceability, exact arithmetic, FX/currency evidence, correction history and tenant boundaries; technical tests do not certify tax.
6. Merge only with green CI and explicit PO authorization; delete the short-lived branch after integration. No routine independent audit; arrange focused review at critical changes and before authorized Neon operations, use of tax calculations or production. During the specifically authorized restructuring, follow the temporary audit sequencing decision in AGENTS.md; retain technical review and all operational qualification gates. Keep open issues for backlog.

## Durable knowledge and operations

Keep architecture/decisions in [Architecture](docs/ARCHITECTURE.md), domain rules in [Tax and cost basis](docs/TAX_AND_COST_BASIS.md), and a short current checkpoint in [Status](docs/STATUS.md). Issues, PRs and Actions carry task and validation evidence; do not copy CI logs into docs or create control records for each increment. A fresh agent must be able to recover scope, revision, decisions, risks and next task from GitHub without chat history.

Migrations remain versioned and immutable. Neon operations require explicit authorization, verified environment and migration checksums, and versioned runner or repeatable scripts (no ad hoc SQL). No live external writes, credential changes, production action or paid resources without explicit approval. Fiscal interpretations require qualified evidence and PO approval before implementation.
