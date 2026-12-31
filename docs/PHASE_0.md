# Phase 0 — Trade Republic Ingestion Contract

## Objective

Define the smallest safe contract for importing one Trade Republic statement into the canonical ledger.

## Scope

This increment covers the statement categories observed in the first source sample:

- BUY and SELL;
- DIVIDEND;
- INTEREST_PAYMENT;
- cash deposits and withdrawals;
- inbound and outbound transfers;
- fees and tax fields;
- original amount, currency, and FX rate;
- DELIVERY/MIGRATION technical movements;
- source transaction identifiers.

## Acceptance criteria

- Preserve the original source record and document reference.
- Classify every supported source type without silently dropping rows.
- Keep source tax, intermediary tax, domestic tax assumptions, and net cash separate.
- Exclude technical migration pairs from economic trade totals.
- Mark missing tax information as UNKNOWN rather than zero.
- Produce a reconciliation report before any external synchronization.
- Keep real personal data outside this public repository.

## Current implementation status

The Trade Republic CSV parser and anonymized fixture are now implemented and covered by CI. Database migrations, real-data ingestion, and reconciliation calculations remain the next increments.

## First test cases

The anonymized test fixture must include:

1. equity buy with fee;
2. equity sell;
3. cash deposit;
4. cash withdrawal;
5. ETF dividend with source tax unknown;
6. dividend with explicit withholding;
7. interest payment;
8. transfer;
9. paired technical migration;
10. malformed or incomplete source record.
