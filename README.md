# ThinkNew Investments

An auditable, provider-neutral investment ledger for multiple brokers, portfolios and tenants. Start small: import and reconcile original broker records, maintain a provider-neutral ledger, and expose validated ledger information through the independent frontend. External interoperability is deferred; Stock Events is suspended until explicit PO instruction. The product direction includes an instrument catalogue and an independent portfolio frontend backed by a read-only API. Portugal is the initial market, not the limit of the architecture.

The repository already includes normalized imports, PostgreSQL persistence, tenant isolation, custody-transfer lineage and deterministic FIFO BUY/SELL snapshots. Income/correction persistence, tenant isolation qualification, fiscal qualification and operational readiness remain incomplete. The React development preview uses synthetic fixtures; a minimal FastAPI HTTP foundation exposes health, capabilities and a fail-closed session boundary; private data access is not implemented.

## Run locally

Python 3.11+:

```sh
python -m pip install -e ".[dev]"
ruff check . --ignore I001
pytest
```

The regular suite skips PostgreSQL-only tests without a disposable test database. GitHub Actions runs the complete suite against isolated PostgreSQL with zero skips. Never point destructive tests at Neon or any real database. Never commit credentials, private statements or personal financial data.

## HTTP foundation

Run locally with synthetic/no private data:

```sh
python -m pip install -e ".[dev,server]"
uvicorn investment_ledger.http_api:app --host 127.0.0.1 --port 8000
```

Open `/docs` for OpenAPI documentation. `/health`, `/v1/capabilities` and `/v1/session` are the application endpoints. The session endpoint verifies WorkOS access tokens against the configured issuer and client ID, and denies tenant access without a trusted binding. The ordinary server has no membership source configured. Migration 028 and the read-only PostgreSQL resolver provide explicit issuer/client/subject-to-tenant binding, exercised via dependency injection on disposable PostgreSQL only. No automatic provisioning, live authentication, MFA assurance, operational database connection, CORS or API deployment is qualified.

## Project guide

- [Architecture and engineering decisions](docs/ARCHITECTURE.md)
- [Tax and cost basis](docs/TAX_AND_COST_BASIS.md)
- [Current status](docs/STATUS.md) and [backlog](https://github.com/ajmeireles/thinknew-investments/issues)
- [Contributing](CONTRIBUTING.md) and [security](SECURITY.md)

Historical documentation and acceptance evidence remain available at the [PR #17 consolidation revision](https://github.com/ajmeireles/thinknew-investments/tree/fd6335fc4a35537f5ddfeefb516748fc5c183fe6/docs). The repository remains public; actual financial records belong in private authorized environments.

This is software for financial records, not investment, tax or legal advice. See [DISCLAIMER.md](DISCLAIMER.md).


API contract generation and historical baseline: [API contract](docs/API_CONTRACT.md).
