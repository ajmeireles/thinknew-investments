# Stock Events Integration

Stock Events is an external visualization and synchronization target, not the canonical ledger.

## Mapping

- one canonical portfolio -> one manual Stock Events watchlist;
- instrument alias -> Stock Events symbol;
- buy/sell event -> transaction;
- cash deposit/withdrawal -> CASH_<CURRENCY>;
- dividend -> DIVIDEND;
- symbol configuration -> dividend tax and cash settings.

## Restrictions

- do not send real data before canonical validation;
- use a dedicated test watchlist first;
- use idempotency keys;
- store the external transaction ID locally;
- never use a Stock Events calculation as a replacement for the auditable local ledger;
- record API limitations, including fields not supported by the external schema.
