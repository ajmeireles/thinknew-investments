# Architecture

## Objective

Create an auditable investment ledger that can ingest different broker formats into one canonical model without losing the original evidence.

## Layers

1. Source evidence: original CSV, XLSX, PDF, screenshot, API response, checksum, and import metadata.
2. Staging: parsed source rows and source-specific classifications.
3. Canonical ledger: broker-independent accounts, instruments, events, cash, taxes, and links to evidence.
4. Derived calculations: positions, FIFO lots, realized/unrealized P/L, dividend summaries, tax projections, and reconciliations.
5. Integrations: Stock Events and other read/write destinations.

## Core rule

Source facts are immutable. Normalization and calculations are versioned and reproducible.

The canonical core must not depend on a broker, Stock Events, a database vendor,
an API provider or a deployment platform. Provider-specific formats and
semantics belong in adapters at the integration boundary. An adapter may
translate canonical facts or return external results, but it must not redefine
the canonical ledger or become the source of tax evidence.

## Factual data and analytical independence

The canonical database stores observed or explicitly corrected financial facts independently from business interpretations, analytical metrics and presentation choices.

The persistence layer may store:

- source and normalized event identity;
- instrument, portfolio and account references;
- event dates and timestamps;
- quantities and entitlement quantities;
- per-unit distribution amounts;
- original and reporting currencies;
- original amounts, exchange-rate data and converted amounts;
- observed source withholding and net amounts;
- source-document provenance, hashes and correction history;
- calculation evidence and status.

Database constraints protect structural integrity through keys, tenant boundaries,
types, required structural values, technical uniqueness and valid relationships.
They must not silently encode an unapproved interpretation of investment performance,
dividend growth, tax treatment or reporting methodology.

Analytical results are derived through queries, views, APIs or calculation services.
They may include annual totals, trailing-period totals, dividend-per-unit evolution,
gross/withholding/net presentations, growth metrics, projections and tax reports.
No analytical metric is canonical unless explicitly approved and documented with its
calculation method, input period, currency and assumptions.

Regular views are preferred for current derived read models. Materialized views
may be introduced only when measured performance requires persisted query results.
They are caches/read models, not authoritative sources, and their refresh state must
be explicit. Derived values must never replace or overwrite canonical facts.

## Multi-portfolio model

Every financial event belongs to a portfolio/account. Consolidated reports are queries over portfolios; they do not erase portfolio boundaries.

## Integration boundary

The dependency direction is:

source adapters -> staging -> canonical core -> derived calculations
canonical core -> provider adapters

The core owns the contracts and audit state. Each provider adapter owns only
the translation, authentication and provider limitations for that external
system. Replacing an integration must not require changing the canonical schema
or financial calculations.

## Public/private boundary

Code, documentation, schemas, tests, and anonymized fixtures are public. Real financial documents, database contents, identifiers, and credentials remain private.

## Regional display preferences

Each tenant can have independent presentation preferences: locale, IANA timezone,
display currency and calendar. These preferences affect presentation and new user
input defaults only. They never reinterpret historical amounts, dates, source locale,
or exchange-rate evidence stored in the ledger.

Application boundaries normalize locale separators, validate IANA timezones and normalize display currency codes before preferences are stored. Invalid regional settings are rejected rather than silently falling back.

Preference updates use an idempotent upsert per tenant. The normalized profile is returned to the caller, while ledger events and source provenance remain untouched.
