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
