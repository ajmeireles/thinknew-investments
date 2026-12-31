# Trade Republic dividend timeline

This document records the development-fixture policy applied to dividend events.
It is an auditable business rule, not a replacement for the original broker data.

## Boundary

The dividend correction boundary is **2026-10-23 inclusive**.

The provider branch migration date remains **2026-09-17**, but it is not by itself
the dividend withholding boundary. The withholding boundary is based on the
confirmed Portuguese-branch payout document and the Product Owner's instruction.

## Before 2026-10-23

Foreign ETF dividend events with no withholding in the source export are treated
as:

- gross amount equal to the received net amount;
- source withholding equal to EUR 0.00;
- tax status CONFIRMED_ZERO;
- foreign-source reporting context preserved for the tax-policy layer;
- entitlement quantity and distribution-per-unit details retained.

This rule does not overwrite the raw CSV row. It is recorded as a manual correction
with before/after snapshots.

### Explicit exception

The Sonae dividend rows dated 2023-05-16 and 2024-05-16 contain explicit source
withholding in the CSV. They remain unchanged and are not included in the zero-
withholding ETF rule.

## From 2026-10-23

Dividend events are corrected using the Portuguese-branch payout basis:

- preserve the received net amount;
- calculate gross as net divided by 0.72;
- calculate withholding as gross minus net;
- round monetary values to cents;
- preserve original currency and FX data;
- record a manual correction snapshot.

The 2026-10-23 IE0003UVYC20 payout is documentary-confirmed. Other events using
this basis remain marked MANUAL_CALCULATION until their individual payout
documents are supplied.

## Distribution details

Every dividend event must preserve:

- entitlement quantity, including fractional units;
- distribution amount per unit;
- distribution currency;
- gross original amount;
- payment date;
- ex-date or record date when available.

Entitlement quantity is separate from the holdings quantity used by FIFO. It must
not create or remove acquisition lots.

## Frontend behaviour

A future correction screen must show the original CSV values beside the proposed
correction, require a reason, preserve evidence references and display the
calculation status. It must prevent a correction rule from silently crossing the
2026-10-23 boundary.
