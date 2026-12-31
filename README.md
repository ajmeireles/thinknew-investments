# ThinkNew Investments

Public, auditable foundation for a multi-broker and multi-portfolio investment ledger.

The project normalizes heterogeneous broker exports into a canonical financial model and supports:

- multiple brokers, accounts, portfolios, currencies, and tax residences;
- immutable source evidence and reproducible imports;
- trades, cash movements, dividends, interest, fees, transfers, and corporate events;
- source withholding, broker withholding, Portuguese tax assumptions, and foreign-tax credits;
- FIFO lot tracking and reconciliation;
- controlled synchronization with Stock Events.

## Current phase

Phase 0 establishes the data contract and safe ingestion architecture. No real personal financial data is stored in this repository.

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

See docs/DATA_MODEL.md, docs/IMPORT_PIPELINE.md, and docs/TAX_MODEL.md.

## Disclaimer

This is software engineering infrastructure, not tax, legal, or investment advice. See DISCLAIMER.md.
