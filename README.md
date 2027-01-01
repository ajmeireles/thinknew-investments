# ThinkNew Investments

An auditable, provider-neutral investment ledger for multiple brokers, portfolios and tenants. Start small: the first useful workflow is Trade Republic CSV → normalized events → reconciliation → FIFO lots → dividend and withholding summaries → an annual Portugal-oriented report.

The repository already includes normalized imports, PostgreSQL persistence, tenant isolation, custody-transfer lineage and deterministic FIFO BUY/SELL snapshots. Complete income/correction persistence, fiscal qualification and operational readiness are still pending.

## Run locally

Python 3.11+:

```sh
python -m pip install -e ".[dev]"
ruff check . --ignore I001
pytest
```

The regular suite skips PostgreSQL-only tests without a disposable test database. GitHub Actions runs the complete suite against isolated PostgreSQL with zero skips. Never point destructive tests at Neon or any real database. Never commit credentials, private statements or personal financial data.

## Project guide

- [Architecture and engineering decisions](docs/ARCHITECTURE.md)
- [Tax and cost basis](docs/TAX_AND_COST_BASIS.md)
- [Current status](docs/STATUS.md) and [backlog](https://github.com/ajmeireles/thinknew-investments/issues)
- [Contributing](CONTRIBUTING.md) and [security](SECURITY.md)

Historical documentation and acceptance evidence remain available at the [PR #17 consolidation revision](https://github.com/ajmeireles/thinknew-investments/tree/fd6335fc4a35537f5ddfeefb516748fc5c183fe6/docs). The repository remains public; actual financial records belong in private authorized environments.

This is software for financial records, not investment, tax or legal advice. See [DISCLAIMER.md](DISCLAIMER.md).
