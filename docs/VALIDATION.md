# Validation

Record the tested revision, environment, command or procedure, outcome, evidence location and limitations. Distinguish PASS, FAIL, BLOCKED and NOT TESTED. Never claim execution from a plan or from an agent assertion alone.

## Engineering checks

Use the relevant available checks for each increment:

- lint and formatting;
- unit tests;
- PostgreSQL integration tests;
- migration checks;
- tenant-isolation and privilege checks;
- precision and reconciliation tests;
- adapter mapping tests;
- end-to-end tests when behavior crosses boundaries.

Record the exact commit and CI run. If logs are unavailable, state that limitation explicitly.

## Financial-data checks

For imported or corrected data, validate:

- source-to-normalized traceability;
- preserved source text and exact values;
- currency and exchange-rate provenance;
- arithmetic reconciliation;
- correction history;
- tenant, portfolio and account boundaries;
- documentary evidence links.

A successful technical test does not certify tax correctness.

## Continuity acceptance

A fresh agent without the previous conversation must be able to recover from GitHub:

- the correct revision and active Draft PR;
- project scope and architecture;
- decisions and pending decisions;
- evidence and test status;
- safety and authorization boundaries;
- the next permitted task.

The agent must then complete a bounded, read-only recovery task and report its evidence without relying on chat memory. This is separate from application correctness and does not authorize code changes.

## Current qualification

- Repository-based continuity documents: recorded.
- Independent continuity exercise on this repository: NOT TESTED.
- Neon persistence and current schema: must be re-verified from Neon before database work.
- Production readiness and fiscal correctness: NOT QUALIFIED.
