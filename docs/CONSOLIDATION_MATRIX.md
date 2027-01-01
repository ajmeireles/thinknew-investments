# Consolidation Matrix

## Purpose

This document records the read-only reconciliation of the development PR chain against the `main` baseline. It is a planning and traceability artefact; it does not authorize a merge, branch rewrite, database reset or production deployment.

## Historical development references (before PR #17)

- Repository: `ajmeireles/thinknew-investments`
- `main`: `d536a50544cf5300820c54218d0dcb5d06714961`
- Current development head: `341e62747a7da640482b2abd1a6e03be7669c9bf`
- Historical Draft PR: [#16](https://github.com/ajmeireles/thinknew-investments/pull/16)
- PR #16 delta from its base: 118 commits, 58 files, 2,276 additions and 601 deletions
- Full accumulated delta from `main`: 231 commits and 85 files

## Pull-request chain

| PR | Responsibility | Base branch | Head branch | Disposition |
|---:|---|---|---|---|
| 1 | Tenant account integrity and FIFO pool scope | `main` | `fix/multitenant-fifo-integrity` | Preserve |
| 2 | Tenant RLS and transaction context | `fix/multitenant-fifo-integrity` | `feat/tenant-rls-context` | Preserve |
| 3 | Read-only portfolio integrity audit | `feat/tenant-rls-context` | `feat/portfolio-backfill-audit` | Preserve as audit tooling |
| 4 | Portfolio remediation dry-run | `feat/portfolio-backfill-audit` | `feat/portfolio-remediation-dry-run` | Preserve security checks |
| 5 | Remediation audit coverage | `feat/portfolio-remediation-dry-run` | `feat/portfolio-remediation-cli-audit` | Consolidate with remediation tests |
| 6 | Isolated remediation test database | `feat/portfolio-remediation-cli-audit` | `feat/portfolio-remediation-test-isolation` | Preserve lifecycle safeguards |
| 7 | Cleanup and connection hardening | `feat/portfolio-remediation-test-isolation` | `feat/portfolio-remediation-cleanup-hardening` | Preserve, simplify fixtures later |
| 8 | Portugal-first product scope | `feat/portfolio-remediation-cleanup-hardening` | `docs/portugal-first-global-ready` | Move to canonical scope documentation |
| 9 | Duplicate Trade Republic identifiers | `docs/portugal-first-global-ready` | `feat/trade-republic-duplicate-validation` | Preserve adapter validation |
| 10 | Trade Republic reconciliation report | `feat/trade-republic-duplicate-validation` | `feat/trade-republic-reconciliation-report` | Preserve reconciliation contract |
| 11 | Opening and closing cash balances | `feat/trade-republic-reconciliation-report` | `feat/reconciliation-opening-closing-balances` | Preserve as optional reconciliation |
| 12 | Referral event subtype | `feat/reconciliation-opening-closing-balances` | `feat/referral-event-subtype` | Preserve independent event subtype |
| 13 | Source transaction identifiers | `feat/referral-event-subtype` | `fix/trade-republic-fixture-column-alignment` | Preserve provenance |
| 14 | Source adapter version | `fix/trade-republic-fixture-column-alignment` | `feat/source-adapter-version-provenance` | Preserve provenance contract |
| 15 | Malformed CSV rejection | `feat/source-adapter-version-provenance` | `feat/trade-republic-csv-shape-validation` | Preserve parser boundary |
| 16 | FIFO, transfers, evidence and calculation snapshots | `feat/trade-republic-csv-shape-validation` | `feat/fifo-normalized-event-bridge` | Historical source; consolidated into PR #17 |

## Functional reconciliation

| Capability | Evidence in development line | Consolidation decision |
|---|---|---|
| Multi-tenant integrity | Migrations 015–017 and tests | Preserve |
| FIFO pool isolation | Explicit pool key and FIFO tests | Preserve |
| Trade Republic parsing | Adapter tests and malformed-row validation | Preserve as an adapter |
| Source provenance | Source identifiers, adapter version and timestamps | Preserve |
| Cash reconciliation | Optional opening/closing balance contract | Preserve, without tax interpretation |
| Transfer lineage | Migrations 020 and transfer tests | Preserve |
| Calculation snapshots | Migrations 021 and immutable snapshot tests | Preserve, but validate multiple-sale remaining-lot semantics |
| Provider service periods | Migrations 022–023 and event assignment | Preserve as factual context |
| Documentary evidence | Migration 024 and evidence links | Preserve |
| Manual corrections | Migration 025 and correction snapshots | Preserve as audit history, not as a frontend |
| Dividend distribution details | Migration 026 and quantity/per-unit records | Preserve as factual data |
| Child-table RLS | Migration 027 and tenant-isolation test | Preserve |
| Generic persistence completeness | Does not yet persist all child structures | Keep explicitly incomplete; do not claim end-to-end support |
| External Stock Events writes | Not production-qualified | Keep out of the consolidation acceptance criteria |

## Known risks to resolve before integration

1. PostgreSQL integration tests now reset their own schema through a guarded helper. Destructive setup requires the exact `investments_test` database and `ALLOW_DESTRUCTIVE_TEST_DB=1`; the prior schema-order dependency is resolved for the current test set.
2. `build_calculation_run_snapshot()` previously accumulated `remaining_lots` from each allocation result. This was corrected in the consolidation workbench: `operation_states` now preserves per-sale states and `remaining_lots` is the final state. The multi-sale regression is covered by CI.
3. Generic persistence does not yet replay service-period links, correction records or income-distribution details from a generic imported document. This remains an explicit boundary; no implicit field mapping should be invented during consolidation.
4. The current branch contains unrelated historical concerns in one Draft PR. No new feature should be added until the consolidation boundary is decided.

## Neon development state verified read-only

The persistent development database was checked without mutation:

- 27 migrations recorded;
- latest migration: `027_enable_child_financial_table_rls.sql`;
- 19 public tables;
- 16 tenant RLS tables;
- 357 financial events;
- 357 source records.

The Neon database is not being reset. A reset would only be considered after a documented integrity check demonstrated unrecoverable corruption or an explicitly approved replacement plan.

## Consolidation acceptance checklist

A candidate may proceed to review only when all of the following are evidenced:

- [x] The candidate has one explicit parent baseline (`main`) and no dependency on the 16 Draft PR branches.
- [x] Repository migration integrity: 001–027 are present and ordered; all 27 Git blob hashes match historical PR #16 and migrations 001–015 match `main`. The CI migration runner computes and verifies SHA-256 on repeat application. Persistent Neon checksum comparison is explicitly deferred to the next authorized database qualification.
- [x] Canonical documentation retained against the cumulative historical PR #16: all 14 paths preserved; 10 identical blobs and four updated records (CONSOLIDATION_MATRIX.md, DECISIONS.md, STATUS.md, VALIDATION.md); the prior canonical validation record is restored in full. Historical references and open decisions remain recoverable.
- [x] Unit, lint and full-suite PostgreSQL integration checks pass with no integration skips on the latest executable revision (CI #392).
- [x] PostgreSQL schema reset and temporary database creation require the shared local test-database guard; CI #392 verifies the guard and existing integration paths. Local forwarding/proxy isolation remains an environment assumption.
- [x] FIFO snapshots distinguish allocations, per-operation remaining lots and final remaining lots.
- [x] Generic persistence limitations are documented and are not represented as completed functionality.
- [x] Historical Neon inventory evidence is retained and no persistent database operation is included in this repository-only consolidation. Live schema/checksum verification is a separate pending gate before any authorized database operation.
- [x] No external synchronization, tax certification, production deployment or merge is included in the candidate.

## Next controlled step

Submit the completed repository-only checklist and audit disposition in docs/VALIDATION.md for independent read-only acceptance. The missing original AUD17 finding definitions remain an explicit evidence exception, not formally closed findings. No merge, production deployment, external synchronization, database operation or fiscal certification is authorized by this matrix.

PR #17 acceptance follow-up: CI #391 confirmed the previous executable revision but omitted the calculation-persistence test from the PostgreSQL job. CI #392 on `2ee9c6604f75079d7a55affb6cadd9121996bb3c` verified 138 passed / 8 skipped in the regular job and 146 passed / zero skipped in PostgreSQL CI. The migration runner was exercised on the disposable database; the persistent Neon checksums were not re-read. Historical PR classifications above remain evidence; no historical branch is rewritten.

## Repository-only acceptance evidence — 2027-01-01

Compared candidate `6fa87b4e96f55ae940b732293589ff30586c3ea8` against historical Draft PR #16 `f5826807b3d41cabebd87ed81526fe62eb697f7c` and `main` `d536a50544cf5300820c54218d0dcb5d06714961` via GitHub recursive trees. Both trees were complete. All 27 migration paths and Git blob SHAs match PR #16; all 15 migrations in main retain their blob SHA. The 14 canonical documentation paths match PR #16; 11 blobs are identical, and CONSOLIDATION_MATRIX.md, STATUS.md and VALIDATION.md retain the historical scope and updated checkpoint/qualification evidence. The decision log was unchanged at that comparison revision; the governance follow-up changed it, so the current comparison is 10 identical and 4 updated. The original validation section and CI #392 evidence are restored in full from `6fa87b4`; the independent reviewer identified the previous loss of content as a documentary P1. This proves repository-file preservation against the cumulative historical line, not a fresh audit of every individual historical finding or the persistent Neon database. See docs/VALIDATION.md for the previous and final CI evidence and outstanding acceptance reservations.
