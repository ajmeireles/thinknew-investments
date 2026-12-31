# Import Pipeline

## Flow

~~~text
Broker/bank API, original file, or manual entry
-> source adapter
-> fingerprint and evidence
-> staging validation
-> canonical events
-> reconciliation
-> calculations
-> optional external sync
~~~

Every source enters through an adapter. The canonical core receives the same
source-independent event shape regardless of whether the source is a broker,
bank, file, API or manual entry.

## Source adapters

Each source adapter has a stable source code and source kind. It owns only the
source-specific concerns:

- authentication and API transport, when applicable;
- column or response mapping;
- sign conventions;
- date and timezone rules;
- currency and FX rules;
- event classification rules;
- tax semantics;
- special technical movements;
- known limitations and fixtures.

The adapter must not redefine the canonical financial model or become the
authoritative tax record.

## Manual entry

Manual entries use the same boundary as automated sources. Each manual entry
requires an explicit identifier, event type, date and currency. Decimal values
must be supplied as exact decimal text or Decimal values; binary floats are
rejected.

Manual entries preserve:

- the entered values;
- the operator-provided identifier;
- notes and raw fields;
- source kind MANUAL_ENTRY;
- the same audit, reconciliation and reversal rules as imported data.

## Trade Republic adapter

Trade Republic is the first concrete source adapter. Its current CSV adapter
covers:

- BUY and SELL;
- CUSTOMER_INBOUND and outbound transfers;
- DIVIDEND;
- INTEREST_PAYMENT;
- fees and tax fields;
- original currency and FX rate;
- DELIVERY/MIGRATION as technical movements;
- duplicate and reconciliation checks.

Future Trade Republic API support will be another transport implementation
behind the same source boundary; it must not change the canonical core.

## Safety gates

No external upload is permitted until:

1. import validation passes;
2. cash and quantity reconciliation is reviewed;
3. tax ambiguities are recorded;
4. a small controlled Stock Events test is approved.


### FX evidence rule

If a source export contains an FX rate or an explicit FX date/timestamp, the adapter
must map it to `fx_rate` and `fx_rate_timestamp` and retain the original text in the
raw source record. If the source does not provide either value, the fields remain
`NULL`; the importer must not infer a rate or use the event date as an FX date.


Currency codes are normalized and validated by the source adapter before records reach the provider-independent core. The raw source row remains unchanged, so normalization never removes the evidence needed for reconciliation.


### Numeric fidelity

The Trade Republic adapter compares each normalized decimal with its source text before emitting the canonical event. Direct fields must remain exactly equal as `Decimal` values; only documented absolute-value transformations for taxes and fees are allowed. Dividend/interest share counts remain source metadata and are not converted into holdings.


### API sources

`JsonApiAdapter` provides a transport-neutral boundary for JSON broker/bank APIs. Authentication, HTTP transport, retries and pagination remain outside the core. A provider adapter supplies only the record mapping and then emits the same canonical events as file and manual adapters.


### Trade Republic cash-balance interest

Trade Republic `INTEREST_PAYMENT` rows with category `CASH` are normalized as
`event_type=INTEREST` and `event_subtype=CASH_BALANCE_INTEREST`. They are not
holdings and therefore have no instrument or quantity. The adapter preserves the
following states without inference:

- `tax=0.00`: confirmed zero source withholding;
- a positive `tax`: source withholding is recorded and gross is reconstructed as
  net plus withholding;
- a blank `tax`: gross and withholding remain unknown while the net payment is
  preserved.


## Normalized persistence contract

For each normalized event, the ledger boundary emits:

1. one `source_record`, retaining the original row and numeric text;
2. one `financial_event`, containing canonical financial facts;
3. zero or more `tax_records`, keeping withholding separate from event cash.

The source document identifier and source row number form the idempotent source key. Persistence resolves source keys to database identifiers in one transaction. Explicit source tax creates confirmed `SOURCE_WITHHOLDING`; missing tax remains `UNKNOWN` with a null amount. This adapter does not connect to PostgreSQL, calculate FIFO, infer fund-level withholding, upload externally, or mutate source evidence.

## Trade Republic mapping

The first versioned mapping is:

| Source category | Canonical event | Economic impact |
| --- | --- | --- |
| BUY / TRADING | BUY | quantity increase and cash outflow |
| SELL / TRADING | SELL | quantity decrease and cash inflow |
| DIVIDEND / CASH | DIVIDEND | income and cash inflow |
| INTEREST_PAYMENT / CASH | INTEREST | income and cash inflow |
| CUSTOMER_INBOUND / CASH | CASH_DEPOSIT | cash inflow |
| CUSTOMER_OUTBOUND_REQUEST / CASH | CASH_WITHDRAWAL | cash outflow |
| TRANSFER_INBOUND or TRANSFER_INSTANT_INBOUND | CASH_TRANSFER_IN | cash inflow |
| TRANSFER_OUT / CASH | CASH_TRANSFER_OUT | cash outflow |
| REFERRAL / CASH | OTHER_INCOME | cash inflow |
| MIGRATION / DELIVERY | TECHNICAL_MIGRATION | no economic impact when paired |

Trade Republic BUY quantities are positive with negative amounts; SELL quantities are negative with positive amounts; cash inflows are positive and outflows negative. Fees and taxes may be negative. Dividend share quantities are informational and are not added to holdings. Non-zero tax is confirmed withholding, explicit zero is confirmed zero, and blank tax is UNKNOWN. ETF fund-level taxation is not investor withholding without evidence. Paired technical movements remain in the ledger but are excluded from economic totals only when net quantity and value are zero.

## Local import command

```sh
DATABASE_URL='postgresql://...' python scripts/import_trade_republic.py \
  --portfolio-id '<portfolio-id>' --file '/path/to/Extrato_Trade_Republic.csv'
```

The command reads the CSV locally, applies checked migrations, normalizes it, and persists the source document, events and tax records transactionally. It prints migration and count metadata only. It does not upload to Stock Events or commit source files. Use an approved secret store or ephemeral environment variable; never put a real connection string in the repository, shared shell history, issues or logs.

## Reconciliation and report

Every import is reconciled without overwriting either representation. Checks include source count/fingerprint, cash by currency, instrument quantities, transaction totals, dividends gross/net/tax, fees, transfers, technical migrations, closing positions and optional external holdings. Differences are classified as `MATCH`, `ROUNDING_DIFFERENCE`, `MISSING_SOURCE_DATA`, `CLASSIFICATION_DIFFERENCE`, `UNRESOLVED` or `EXPECTED_TECHNICAL_MOVEMENT`; each requires an explanation, evidence and status.

Before external synchronization, the import report includes source/portfolio, period and row counts, event counts, cash and positions, dividends/interest, withholding confidence, technical movements, reconciliation differences, pending decisions and next action. Real reports and source files remain private; the repository may contain only anonymized summaries and fixtures.


## Provider service periods

A provider branch or service-entity change is temporal context, not a change to canonical financial facts. The model records the provider branch, country, effective dates, evidence and confirmation status, with event-level assignment for source documents spanning more than one period.

For the Trade Republic development fixture, the Product Owner confirmed that the technical MIGRATION/DELIVERY pair dated 2026-09-17 represents the change from the German branch to the Portuguese branch. Events before that date belong to the German service period; events on or after it belong to the Portuguese period. The pair remains technical and is not a disposal.

This context does not decide Portuguese IRS classification. Future policy must still consider payer, source country, income type and withholding actually observed. Original rows, numeric text, source withholding and branch provenance remain preserved.
