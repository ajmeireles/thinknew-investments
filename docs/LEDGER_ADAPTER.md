# Normalized Ledger Adapter

The adapter in `src/investment_ledger/ledger_records.py` is the boundary between broker-specific normalization and database persistence.

## Contract

For each normalized event it emits:

1. one `source_record`, retaining the original row and original numeric text;
2. one `financial_event`, containing canonical financial facts;
3. zero or more `tax_records`, keeping withholding separate from the event cash amount.

The adapter includes the source document identifier and row number in `source_record_key`. The future persistence layer will resolve this key to the PostgreSQL UUIDs inside one transaction.

## Tax behavior

- An explicit source tax amount creates a confirmed `SOURCE_WITHHOLDING` record.
- A missing source tax field creates an `UNKNOWN` record with a null amount.
- Missing tax is never converted to zero.
- Domestic Portuguese tax calculations are not performed by this adapter.

## Deliberate boundary

This module does not:

- connect to PostgreSQL;
- calculate FIFO;
- infer fund-level withholding from a broker UI;
- upload to Stock Events;
- mutate or delete source evidence.

The next persistence increment should use this contract with idempotent document hashing and transactional inserts.
