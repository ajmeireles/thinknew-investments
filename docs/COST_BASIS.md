# Cost Basis Methods

## Design

The ledger stores financial events independently of the calculation method. Cost-basis
calculation is a replaceable strategy that consumes acquisition lots and returns
auditable allocations.

Each allocation records:

- acquisition lot identifier;
- quantity consumed;
- unit acquisition cost;
- resulting cost basis;
- selected method;
- the explicit inventory pool used.

## Current priority: FIFO

FIFO consumes the oldest acquisition lots first, ordered by acquisition date, source
sequence and lot identifier. Partial lot consumption is supported, and the remaining
quantity is returned as a new immutable lot state.

Every calculation must provide a CostBasisPoolKey containing:

- tenant;
- tax subject;
- instrument;
- institution/depository, when applicable;
- financial account.

Lots from another institution or account are rejected. The pool is independent of
the presentation portfolio, because the applicable tax policy determines which lots
compete in a disposition.

The implementation does not round Decimal values and rejects insufficient inventory,
mixed currencies and non-Decimal quantities.

## Future methods

The strategy boundary is intentionally open for:

- AVERAGE / weighted average;
- LIFO;
- jurisdiction-specific variants;
- user-selected or portfolio-specific policies.

These methods must be implemented and qualified independently. Adding them must not
change the canonical ledger or the FIFO audit trail.

## Normalized-event bridge

The FIFO boundary consumes normalized ledger events, not broker-specific rows. The
bridge applies the following rules:

- BUY events for the requested instrument and explicit pool become acquisition lots;
- the original source transaction identifier is retained as the lot identifier when
  available;
- SELL events pass their absolute quantity to the selected cost-basis strategy;
- event dates and quantities must be present and represented with exact Decimal
  values;
- events for another instrument are ignored by the instrument-scoped bridge;
- TECHNICAL_MIGRATION events are rejected until transfer lineage is available.

A technical migration must not be treated as a new acquisition: doing so could create
an artificial cost basis and distort a later disposition. The future transfer-lineage
model must link the outgoing and incoming custody events and preserve the original
acquisition lots before migrations can participate in FIFO.

This boundary keeps broker adapters and source formats outside the FIFO strategy.
Trade Republic, bank APIs, manual entries and other providers must first produce the
same normalized event contract.

## End-to-end FIFO calculation slice

The `build_fifo_calculation_snapshot` orchestration now runs the supported BUY/SELL
vertical slice in event-date order and produces one deterministic calculation snapshot.
The snapshot records the ordered input event identifiers, every SELL allocation and the
remaining lots after the final disposition.

This slice intentionally rejects unresolved transfer events. A transfer must first be
validated through explicit transfer lineage and complete-lot carry-forward; it must not
be inferred as a purchase. Tax-specific treatment, reporting and partial transfers are
outside this milestone.
