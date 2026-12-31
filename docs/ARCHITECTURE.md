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

## Multi-portfolio model

Every financial event belongs to a portfolio/account. Consolidated reports are queries over portfolios; they do not erase portfolio boundaries.

## Public/private boundary

Code, documentation, schemas, tests, and anonymized fixtures are public. Real financial documents, database contents, identifiers, and credentials remain private.
