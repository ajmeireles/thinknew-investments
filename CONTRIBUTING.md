# Contributing

## Language

Repository content is written in English. Coordination may happen in other languages.

## Data protection

Never commit real CSV files, statements, screenshots, account identifiers, IBANs, balances, API keys, or other personal financial data.

Use anonymized fixtures with synthetic identifiers and amounts.

## Development rules

- Keep source evidence, normalized records, and derived calculations separate.
- Add tests for every new broker mapping or classification rule.
- Document assumptions and unresolved ambiguities.
- Prefer small, reviewable increments.
- Do not enable live writes to external services without an explicit quality gate.
