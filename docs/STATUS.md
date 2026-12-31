# Current checkpoint

Date: 2026-12-31  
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

Real financial documents and personal data are not committed to this public repository.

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

Read the current repository and Neon state, identify one small justified increment, and present any unresolved business or domain choices to the Product Owner before implementation.

## Handoff procedure

At session end, update this checkpoint with the exact commit, changed files, tests and CI evidence, Neon state when applicable, limitations, pending decisions and next permitted task. Never claim a test or deployment that was not actually executed.

## Documentation and validation checkpoint

The documentation follows the canonical-record pattern used by ThinkNew CMS. The current set contains 13 documents with distinct responsibilities; reusable infrastructure knowledge remains in the common repositories.

Last executable change validated by CI: `7714a7e8564338b14f83761497a6d6eee3f950dc`.
Validation run: pending for the focused destructive-test remediation. Previous consolidated validation [53057447535](https://github.com/ajmeireles/thinknew-investments/actions/runs/53057447535) succeeded. Do not treat this checkpoint as final acceptance until the new run completes.

Neon remains a private development environment. The schema inventory was verified separately: 27 migrations, 19 public tables and 16 tenant RLS tables. Re-read Neon before every database operation.

Generic persistence still lacks replayable writes for service-period links, correction records and income-distribution details. The next functional increment should address that boundary before any frontend work.

No merge, production deployment, external synchronization or fiscal certification is authorized by this checkpoint.


## Process review

The integration-test workflow previously maintained a manual filename list. That allowed a new PostgreSQL test to exist and pass locally while being absent from CI. Automatic discovery now includes every `test_postgres_*.py` file. Destructive schema setup is centralized in `tests/postgres_test_helpers.py`, which requires the exact local `investments_test` database and `ALLOW_DESTRUCTIVE_TEST_DB=1`.

The first automatic-discovery run exposed that order dependency: run [53052869848](https://github.com/ajmeireles/thinknew-investments/actions/runs/53052869848) failed in `test_initial_schema_executes_in_postgresql` after another test had already applied migrations. The workflow was corrected and run [53053034830](https://github.com/ajmeireles/thinknew-investments/actions/runs/53053034830) passed with 11 PostgreSQL tests.

Process controls are recorded in `CONTRIBUTING.md`: bounded increments, explicit branch targeting, CI-driven test discovery, repeatable Neon operations, non-stale checkpoints and milestone-based independent audits.
