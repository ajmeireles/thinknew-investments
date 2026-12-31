# Canonical Data Model

## Main entities

- Person/Tenant: owner and tax residence.
- Broker: provider of an account or statement.
- Portfolio: one logical investment account at one broker.
- SourceDocument: immutable imported evidence.
- SourceRecord: original row or extracted record linked to a source document.
- Instrument: security identified primarily by ISIN, with broker symbols as aliases.
- FinancialEvent: normalized event such as buy, sell, dividend, interest, deposit, withdrawal, transfer, fee, or migration.
- TaxRecord: source withholding, broker withholding, applicable domestic tax, credit, and evidence.
- Lot: acquisition lot used by FIFO.
- ExternalSyncRecord: mapping to Stock Events or another external system.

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
