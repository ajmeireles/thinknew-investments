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
