# Contributing

## Language

Repository content is written in English. Coordination may happen in other languages.

## Data protection

Never commit real CSV files, statements, screenshots, account identifiers, IBANs, balances, API keys, or other personal financial data.

Use anonymized fixtures with synthetic identifiers and amounts.

## Development workflow

1. Read AGENTS.md and docs/STATUS.md.
2. Verify the actual branch, commit and active Draft PR.
3. Identify the requirement, scope, acceptance criteria and relevant existing implementation.
4. Investigate existing solutions and document alternatives before introducing new abstractions or business interpretations.
5. Implement the smallest sufficient change on a separate development branch or the authorized existing branch.
6. Run relevant targeted tests, lint, type checks and integration checks.
7. Review the diff for data protection, tenant isolation, precision, provenance and unnecessary complexity.
8. Update decisions, validation evidence and the continuity checkpoint.
9. Submit or update a Draft PR. Submission is not approval.

## Data and domain boundaries

- Keep source evidence, normalized records and derived calculations separate.
- Add tests for every new broker mapping or approved classification rule.
- Do not infer tax or reporting rules without explicit Product Owner approval.
- Do not allow a provider, Stock Events or database vendor to redefine the canonical model.
- Do not enable live writes to external services without an explicit quality gate.

## Documentation

Record durable decisions in docs/DECISIONS.md and actual validation evidence in docs/VALIDATION.md. Keep the current handoff in docs/STATUS.md. No essential project state may exist only in a chat.


## Failure-prevention controls

- Treat one Draft PR increment as one bounded change. Stop after its acceptance criteria and validation are met; do not chain unrelated features, data corrections and documentation reorganizations in the same increment.
- Before every repository write, re-read the active PR head and pass the target branch explicitly. Never assume that a write targets the branch being discussed.
- PostgreSQL CI must run the full pytest suite against the disposable database, with no silent skips, irrespective of test filenames. A new integration test is incomplete until CI executes it.
- Schema changes are applied to Neon only through the versioned migration runner or a documented, repeatable data-operation script. Direct ad hoc SQL is not a project operation.
- Keep the migration files as the schema authority and Neon as the persistent development state. After a migration, verify both independently and record any difference.
- A checkpoint records the last validated code revision and its evidence. Documentation-only commits do not require changing that revision, and a pending CI run must never be reported as completed.
- Run the internal validation checklist before requesting an independent audit. Audits are milestone-based and evidence-driven, not a substitute for ordinary development validation.
- Keep one canonical document per responsibility. Consolidate instead of adding a new document when the subject already has an owner.
