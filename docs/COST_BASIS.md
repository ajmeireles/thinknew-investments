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
