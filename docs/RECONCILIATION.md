# Reconciliation

Reconciliation compares independent representations without overwriting either source.

## Checks

- source row count and fingerprint;
- cash by currency;
- quantities by instrument;
- transaction totals;
- dividends gross/net/tax;
- fees and commissions;
- transfers;
- technical migrations;
- closing positions;
- external Stock Events holdings.

## Difference categories

- MATCH
- ROUNDING_DIFFERENCE
- MISSING_SOURCE_DATA
- CLASSIFICATION_DIFFERENCE
- UNRESOLVED
- EXPECTED_TECHNICAL_MOVEMENT

Every difference needs an explanation, evidence, and status.
