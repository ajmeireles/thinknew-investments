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

## Safety rules

- A blank source tax field remains distinguishable from an explicit zero.
- A correction requires a reason and preserves before/after snapshots.
- The system must not invent gross or withholding values for other interest events.
- Events from 2026-11-01 and 2026-12-01 remain pending documentary evidence in
  the current development fixture.
