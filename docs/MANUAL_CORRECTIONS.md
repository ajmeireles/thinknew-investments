# Manual correction workflow

Manual corrections are a controlled operation over imported financial facts. The
future frontend must not erase the original CSV row.

## Workflow

1. Select the normalized event that needs correction.
2. Enter the corrected value and a reason.
3. Attach documentary evidence when available.
4. Save the original and corrected snapshots in financial_event_corrections.
5. Apply the corrected normalized fact.
6. Reconcile the arithmetic and mark the correction as APPLIED.
7. Keep the original source row and document hash available for audit.

## Interest payout example

For the Trade Republic interest event dated 2026-10-01:

- CSV fact: net EUR 15.26; gross and source withholding absent.
- Documentary evidence: gross EUR 21.19; withholding EUR 5.93; net EUR 15.26.
- Correction kind: SUPPLEMENT_EVIDENCE.
- Result: EUR 21.19 - EUR 5.93 = EUR 15.26.

This is a manual evidence supplementation, not a new transaction and not a sale.
The correction does not change the original CSV values.

## Manual 28 percent correction

Following the Product Owner's instruction, the post-migration interest events
without individual payout PDFs were corrected using the 28 percent calculation
shown by the supplied Portuguese-branch payout:

- 2026-11-01: net EUR 18.41 -> gross EUR 25.57, withholding EUR 7.16.
- 2026-12-01: net EUR 18.21 -> gross EUR 25.29, withholding EUR 7.08.

These two records are marked MANUAL_CALCULATION, not documentary confirmation.
The supplied October PDF is a method reference; it is not evidence that the
November or December amounts appeared on the same PDF.

## Safety rules

- A blank source tax field remains distinguishable from an explicit zero.
- A correction requires a reason and preserves before/after snapshots.
- Manual calculation must be labelled separately from direct documentary evidence.
- Every corrected event must satisfy gross minus withholding equals net.


## Trade Republic dividend timeline

The development-fixture dividend correction boundary is 2026-10-23 inclusive. It is distinct from the 2026-09-17 provider-service boundary.

Before 2026-10-23, the approved development correction for foreign ETF dividends with no source withholding records gross equal to received net, source withholding EUR 0.00 and `CONFIRMED_ZERO`. The two Sonae rows with explicit source withholding remain unchanged. From 2026-10-23, the approved manual basis preserves net, calculates gross as net divided by 0.72, calculates withholding as gross minus net, rounds monetary values to cents, and preserves original currency and FX. The documentary-confirmed 2026-10-23 line is distinct from later `MANUAL_CALCULATION` records.

Every dividend correction retains entitlement quantity, per-unit distribution, distribution currency, gross original amount, payment date and available ex/record date. Entitlement quantity is separate from holdings quantity and never changes FIFO lots. A future correction screen must show original and proposed values, require a reason and evidence reference, display calculation status and prevent a rule from crossing the boundary silently.


## Current implementation status

The correction table and development records exist, but the reusable correction
service/API is not implemented yet. The workflow above is the target contract for
the future frontend. Until that service exists, corrections must be treated as
explicit development operations with preserved evidence, not as a capability of
the generic import command.
