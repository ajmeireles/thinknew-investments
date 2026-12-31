# Stock Events Integration

Stock Events is an external visualization and synchronization target, not the canonical ledger.

The core financial model, persistence and calculations must not depend on Stock
Events. Provider-specific code lives under
src/investment_ledger/integrations/stock_events/
and can be replaced without changing the canonical ledger.

## Current API evidence

The mapping in
src/investment_ledger/integrations/stock_events/payload.py
is based on the Stock Events OpenAPI document supplied for this project:

https://stockevents.app/api/v1/openapi.yaml

The API uses:

- Bearer API keys;
- POST /transactions with optional Idempotency-Key;
- CASH_<CURRENCY> synthetic symbols for standalone cash movements;
- toCash: true for cash movements;
- type: DEFAULT for normal transactions;
- type: DIVIDEND as a write value, but without a source-withholding field.

## Qualified mapping scope

The local payload builder currently supports only event types whose semantics are explicit:

| Canonical event | Stock Events mapping |
| --- | --- |
| BUY | mapped symbol, positive quantity, unit price, DEFAULT |
| SELL | mapped symbol, negative quantity, unit price, DEFAULT |
| CASH_DEPOSIT | CASH_<CURRENCY>, change 1, positive amount |
| CASH_WITHDRAWAL | CASH_<CURRENCY>, change -1, positive amount |
| CASH_TRANSFER_IN | CASH_<CURRENCY>, change 1, positive amount |
| CASH_TRANSFER_OUT | CASH_<CURRENCY>, change -1, positive amount |

The builder retains Python Decimal values and never silently converts them to
binary floating point. A future HTTP adapter must define and test the JSON
numeric serialization policy before upload.

## Events requiring qualification

DIVIDEND, INTEREST, OTHER_INCOME and TECHNICAL_MIGRATION are rejected by
the builder until their provider semantics are qualified.

This is deliberate:

- the canonical ledger stores gross income, source withholding and net cash separately;
- the API transaction schema has no explicit source-withholding field;
- Stock Events documents cash-interest entries as provider-managed/read-only;
- sending a dividend as if it were an ordinary cash movement could distort both
  cash and dividend calculations.

Therefore, the canonical tax records remain authoritative. Stock Events tax
settings must not be treated as evidence of the actual broker withholding.

## Operational restrictions

- do not send real data before canonical validation;
- use a dedicated test watchlist first;
- use idempotency keys derived from the canonical event identity;
- store the external transaction ID locally;
- never use a Stock Events calculation as a replacement for the auditable local ledger;
- the API supports deleting transactions, but remote deletion is not yet enabled
  as a reversal operation;
- record API limitations, including fields not supported by the external schema.

## Sources consulted

- Stock Events OpenAPI: https://stockevents.app/api/v1/openapi.yaml
- Stock Events API help: https://stockevents.app/en/help/use-the-stock-events-api
- Stock Events transaction history: https://stockevents.app/en/help/view-your-transaction-history
- Stock Events export/import guidance:
  https://stockevents.app/en/help/export-your-transactions-and-portfolio-data
