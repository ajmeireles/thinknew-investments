# Factual Data and Analytical Independence

## Purpose

The canonical database stores financial facts independently from business interpretations, analytical metrics and presentation choices.

This separation is mandatory. A viewer, report or analytical service may present different interpretations of the same facts without changing the canonical records.

## Canonical facts

The persistence layer may store observed or explicitly corrected facts, including:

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

Values must be preserved with exact financial types and sufficient scale. Source values and normalized values must remain traceable.

## Database integrity is not business interpretation

Database constraints protect structural integrity. They may enforce:

- primary and foreign keys;
- tenant boundaries;
- required structural values;
- valid data types;
- technical uniqueness;
- non-contradictory relationships.

These constraints must not silently encode an unapproved interpretation of investment performance, dividend growth, tax treatment or reporting methodology.

## Derived analysis

Analytical results must be calculated outside the canonical fact model, through queries, views, APIs or dedicated calculation services. Examples include:

- payment-level comparisons;
- annual totals;
- trailing-period totals;
- dividend-per-unit evolution;
- gross, withholding and net presentations;
- growth rates, CAGR or other metrics;
- projections and tax reports.

No analytical metric is the canonical truth. Each metric must identify its calculation method, input period, currency and relevant assumptions.

## Views and materialized views

A regular database view is preferred for derived read models when current results are required.

A materialized view may be introduced only when measured performance requires persisted query results. It is a cache/read model, not an authoritative source, and its refresh state must be explicit.

Derived values must not replace or overwrite the underlying facts.

## Decision boundary

Before adding a calculation, report or viewer:

1. investigate the relevant technical and domain methodologies;
2. present the alternatives, evidence and consequences to the Product Owner;
3. obtain an explicit decision on the chosen interpretation;
4. implement the interpretation in the analytical layer;
5. leave canonical facts unchanged.

Until that decision exists, the system must preserve the data needed to support multiple interpretations rather than selecting one prematurely.

## Scope

This principle applies to:

- broker and bank imports;
- manual entries and corrections;
- dividends and interest;
- positions and cost basis;
- currency conversions;
- tax calculations;
- external-provider exports;
- all future analytical viewers.

The core database is therefore a provider-neutral, fact-preserving source of truth. It is not a preselected reporting view.
