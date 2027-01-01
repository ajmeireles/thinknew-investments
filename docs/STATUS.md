# Current checkpoint

Date: 2027-01-01  
Repository: ajmeireles/thinknew-investments  
Active Draft PR: [#17](https://github.com/ajmeireles/thinknew-investments/pull/17)  
Development branch: consolidation/workbench-20261231  
Base branch: main

## Current scope

The active increment connects normalized events to the provider-neutral FIFO boundary and preserves:

- custody-transfer lineage;
- documentary evidence;
- auditable manual corrections;
- dividend entitlement quantities and per-unit distributions;
- source and normalized financial facts.

Trade Republic is an input adapter only. The canonical core is not adapted to its file format.

## Persistent development data

Neon development project: thinknew-investments-dev. The current schema and data state must be re-read from Neon before any database operation. Versioned migrations in db/migrations/ remain the schema source of truth.

Private financial data, credentials and unredacted source documents must not be committed to this public repository. Existing manual-correction examples contain no demonstrated direct personal identifiers; their real/synthetic provenance is not established. The PO decision and residual risk are recorded in docs/DECISIONS.md.

## Completed in the current increment

- Repository continuity and engineering workflow aligned with the ThinkNew CMS methodology.
- Canonical fact and analytical independence recorded in docs/ARCHITECTURE.md.
- Tests updated to include migrations 022–027.
- Migration 027 protects service periods, corrections and income-distribution details with tenant RLS.
- Development database inventory synchronized with Neon: 27 migrations, 19 public tables and 16 tenant RLS tables.

## Evidence to recover

Before continuing, inspect:

- the active PR HEAD and changed files;
- the latest CI runs and actual test results;
- the latest migration files and Neon migration state;
- relevant domain documents, especially DATA_MODEL.md, ARCHITECTURE.md, IMPORT_PIPELINE.md and PERSISTENCE.md.

## Pending decisions

Analytical metrics, tax interpretations, reporting policies and future viewer behavior remain decision points. They must not be inferred or encoded merely because the database can support them.

## Next permitted action

Obtain an independent read-only disposition on the completed repository-only consolidation checklist and documented evidence exception in docs/VALIDATION.md. No new features, Neon operations or merge before the relevant authorization gate.

## Handoff procedure

At session end, update this checkpoint with the exact commit, changed files, tests and CI evidence, Neon state when applicable, limitations, pending decisions and next permitted task. Never claim a test or deployment that was not actually executed.

## Documentation and validation checkpoint

The documentation follows the canonical-record pattern used by ThinkNew CMS. The current set contains 14 documents with distinct responsibilities; reusable infrastructure knowledge remains in the common repositories.

Last executable change validated by CI: `2ee9c6604f75079d7a55affb6cadd9121996bb3c`.
Validation run: [53059656140 / CI #392](https://github.com/ajmeireles/thinknew-investments/actions/runs/53059656140) — Ruff passed (I001 excluded); 138 tests passed and 8 skipped in the regular job; 146 tests passed with zero skips in the full PostgreSQL job. Logs retrieved and associated with the exact executable revision.

Neon remains a private development environment. The schema inventory was verified separately: 27 migrations, 19 public tables and 16 tenant RLS tables. Re-read Neon before every database operation.

Generic persistence still lacks replayable writes for service-period links, correction records and income-distribution details. The next functional increment should address that boundary before any frontend work.

No merge, production deployment, external synchronization or fiscal certification is authorized by this checkpoint.


## Process review

The integration-test workflow previously maintained a manual filename list. That allowed a new PostgreSQL test to exist and pass locally while being absent from CI. PostgreSQL CI now executes the full pytest suite irrespective of filenames and fails on any skipped test (CI #392 and #393). Destructive schema setup is centralized in `tests/postgres_test_helpers.py`, which requires the exact local `investments_test` database and `ALLOW_DESTRUCTIVE_TEST_DB=1`.

The first automatic-discovery run exposed that order dependency: run [53052869848](https://github.com/ajmeireles/thinknew-investments/actions/runs/53052869848) failed in `test_initial_schema_executes_in_postgresql` after another test had already applied migrations. The workflow was corrected and run [53053034830](https://github.com/ajmeireles/thinknew-investments/actions/runs/53053034830) passed with 11 PostgreSQL tests.

Process controls are recorded in `CONTRIBUTING.md`: bounded increments, explicit branch targeting, CI-driven test discovery, repeatable Neon operations, non-stale checkpoints and milestone-based independent audits.

## PR #17 acceptance remediation (CI verified)

The read-only review of `71d6edaa34fed303fbb3cede8ea5ee6e177208c6` recovered [CI #391](https://github.com/ajmeireles/thinknew-investments/actions/runs/53058173339): 124 passed, 8 skipped in the regular job; 11 passed in PostgreSQL CI. The calculation-persistence integration test was skipped in the former and absent in the latter. The isolated remediation database also lacked the shared authorization/host gate. This increment applies the common connection guard, uses full-suite PostgreSQL discovery with a no-skip gate, and adds negative tenant-write tests. CI #392 passed on the executable revision identified above. The omitted calculation-persistence test now ran successfully; 14 shared-guard tests passed in both jobs, and the child RLS test verified cross-tenant UPDATE and DELETE rejection or invisibility. Cross-tenant INSERT and forwarding through a local proxy are not independently qualified. No Neon operation, migration change, external synchronization, merge or deployment is included.

## Consolidation governance checkpoint — 2027-01-01

The PO directed retention of public visibility and existing numerical examples without history rewrite. The two repository-only checklist criteria were resolved against GitHub trees and the cumulative historical PR #16; the persistent Neon checksum comparison is deferred to authorized database qualification. Original AUD17-F01–F06 definitions were not recovered from GitHub; thematic evidence and the independent review's residual findings are recorded in docs/VALIDATION.md without inventing identifier mappings or asserting formal independent closure. Exact logs of [CI #393](https://github.com/ajmeireles/thinknew-investments/actions/runs/53059844649) confirm the tested documentation HEAD `6fa87b4e96f55ae940b732293589ff30586c3ea8`: 138 passed / 8 skipped in the regular job; 146 passed / zero skipped in PostgreSQL CI; Ruff passed excluding I001. The last executable revision remains unchanged. This follow-up is documentation-only; no tests are manually triggered, and no operations on Neon, migration changes, external writes, merges or deployments are authorized. Final independent acceptance is still pending.
