# Canonical Data Model

## Main entities

- Tenant: technical isolation boundary.
- Person/TaxSubject: individual or legal entity whose fiscal obligations are calculated.
- TaxSubject: person or legal entity whose fiscal profile is calculated.
- Broker: provider of an account or statement.
- FinancialAccount: fiscal/operational account held with a broker.
- Portfolio: one logical investment view linked to one tenant, subject, financial account and broker.
- SourceDocument: immutable imported evidence.
- SourceRecord: original row or extracted record linked to a source document.
- Instrument: security identified primarily by ISIN, with broker symbols as aliases.
- FinancialEvent: normalized event such as buy, sell, dividend, interest, deposit, withdrawal, transfer, fee, or migration.
- TaxRecord: source withholding, broker withholding, applicable domestic tax, credit, and evidence.
- Lot: acquisition lot used by FIFO.
- ExternalSyncRecord: mapping to Stock Events or another external system.

A new Portfolio must have both a TaxSubject and FinancialAccount. Existing legacy
portfolios may remain incomplete temporarily while the controlled backfill is
performed. The database also enforces that the linked subject and account belong
to the same tenant.

FinancialAccount uniqueness is scoped by tenant, broker and external account
identifier. external_account_id remains nullable because manual accounts or
accounts before provider identification may not have an external identifier.
PostgreSQL permits multiple NULL values under the unique constraint by design;
when an identifier exists, duplicate values within the same tenant and broker
are rejected.

## Required event facts

Each event should preserve:

- portfolio and source document;
- source transaction identifier;
- event type and status;
- trade/value/settlement dates where available;
- instrument, quantity, unit price, gross amount, fees, tax, net amount;
- original currency, reporting currency, and FX evidence;
- raw source payload and normalization warnings.

## Tax separation

A tax record must distinguish:

- tax withheld by the source country;
- tax withheld or reported by an intermediary;
- tax applicable in Portugal;
- foreign-tax credit considered;
- additional tax estimate;
- confidence and supporting evidence.

unknown is a valid state and must not be silently converted to zero.
