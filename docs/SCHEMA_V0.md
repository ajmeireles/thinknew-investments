# PostgreSQL Schema v0

The first database migration is deliberately small. It supports the minimum audit chain:

`source document -> source record -> normalized financial event -> tax records`

## What is protected

- Every imported document is identified by a SHA-256 digest.
- Every source row keeps its original JSON representation.
- Numeric source text can be retained in `raw_numeric_fields`.
- A normalized event points back to exactly one source row.
- Tax records are separate from the event amount, so source withholding, domestic tax, credits, and estimates are not conflated.
- A portfolio belongs to a tenant and broker, allowing multiple brokers and accounts.
- External synchronizations are mappings, not the source of truth.

## Numeric policy

Canonical numeric columns use PostgreSQL `NUMERIC` without a fixed scale in this first migration. This avoids an accidental database-side rounding decision while the supported precision policy is being finalized.

The application must:

1. parse source text to Python `Decimal`;
2. validate supported precision;
3. preserve source numeric text;
4. round only at an explicit reporting, broker, or tax boundary;
5. record the rounding rule when a rounded value is produced.

The database intentionally does not use PostgreSQL `money` or floating-point columns.

## Deliberate limits of v0

This migration does not yet include:

- FIFO lots and disposal allocations;
- corporate actions and instrument substitutions;
- exchange-rate source tables;
- user authentication or authorization;
- broker-specific staging tables;
- Stock Events upload execution;
- tax-rule calculations.

Those are separate increments so that each can be tested against real examples without making the initial ledger opaque.
