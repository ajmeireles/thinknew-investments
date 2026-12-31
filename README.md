# ThinkNew Investments

Public, auditable foundation for a multi-broker and multi-portfolio investment ledger.

The project normalizes heterogeneous broker exports into a canonical financial model and supports:

- a multi-broker, multi-portfolio and multi-tenant model with future tax-residence extension points;
- immutable source evidence and reproducible imports;
- trades, cash movements, dividends, interest, fees and transfers; corporate-action support remains future scope;
- source and intermediary withholding facts, with Portuguese policy and foreign-tax-credit calculations kept as a qualified future layer;
- FIFO lot tracking and reconciliation;
- a controlled Stock Events payload boundary; remote synchronization remains unqualified.

## Current phase

The current Draft increment provides a validated provider-neutral vertical slice:

- normalized source events;
- PostgreSQL persistence with tenant RLS;
- custody-transfer lineage;
- FIFO BUY/SELL calculation snapshots;
- documentary evidence and auditable manual corrections;
- dividend entitlement and per-unit distribution details.

The project is not production-ready and does not claim complete Portuguese tax treatment or external synchronization. No personal financial data is stored in this public repository.

## Principles

1. Preserve original evidence.
2. Normalize only through versioned source adapters.
3. Keep source facts separate from derived calculations.
4. Make every calculation reproducible and auditable.
5. Treat broker and Stock Events data as integrations, not as the canonical ledger.
6. Never commit credentials or personal financial data.

## Planned layers

~~~text
Source evidence -> Broker adapter -> Canonical ledger -> Calculations -> Reports/integrations
~~~

Start with [docs/PROJECT.md](docs/PROJECT.md), then read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/DATA_MODEL.md](docs/DATA_MODEL.md), [docs/STATUS.md](docs/STATUS.md), [docs/VALIDATION.md](docs/VALIDATION.md), [docs/IMPORT_PIPELINE.md](docs/IMPORT_PIPELINE.md), and [docs/TAX_MODEL.md](docs/TAX_MODEL.md).

## Disclaimer

This is software engineering infrastructure, not tax, legal, or investment advice. See DISCLAIMER.md.
