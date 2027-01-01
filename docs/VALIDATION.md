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

## PR #17 acceptance remediation — 2027-01-01

Executable revision: `2ee9c6604f75079d7a55affb6cadd9121996bb3c`.

[CI #392 / run 53059656140](https://github.com/ajmeireles/thinknew-investments/actions/runs/53059656140) completed successfully; exact job logs recovered:

| Job | Job ID | Outcome |
|---|---:|---|
| test | 164301277135 | Ruff PASS (I001 excluded); 146 collected, 138 passed, 8 skipped (no PostgreSQL service) |
| postgres-integration | 164301277259 | Full suite: 146 collected, 146 passed, zero skipped; no-skip gate PASS |

- `test_calculation_persistence.py`: passed with PostgreSQL after omission in CI #391.
- `test_postgres_test_helpers.py`: 14 tests passed in both jobs; remote targets, host-address/service indirection and mismatched connections rejected.
- `test_postgres_child_rls.py`: passed with write privileges for a non-owner role; own-row update succeeds, cross-tenant update/delete cannot target foreign rows and moving an owned row into another tenant is rejected.
- Migration application and repeated application passed on the CI PostgreSQL container. No persistent Neon operations, external writes, merges or deployments were performed.

Limitations: the RLS test does not independently exercise cross-tenant INSERT; loopback checks cannot prove the absence of local port forwarding; no persistent Neon checksum comparison occurred. GitHub emitted an action Node.js 20 deprecation warning. The six historical audit findings have not been independently closed. Production and tax correctness remain NOT QUALIFIED.
