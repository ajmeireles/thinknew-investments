# Current checkpoint

Date: 2026-12-31  
Repository: ajmeireles/thinknew-investments  
Active Draft PR: [#16](https://github.com/ajmeireles/thinknew-investments/pull/16)  
Development branch: feat/fifo-normalized-event-bridge  
Base branch: feat/trade-republic-csv-shape-validation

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
- Tests updated to include migrations 022–026.
- Development database inventory synchronized with Neon: 26 migrations, 19 public tables and 13 tenant RLS tables.

## Evidence to recover

Before continuing, inspect:

- the active PR HEAD and changed files;
- the latest CI runs and actual test results;
- the latest migration files and Neon migration state;
- relevant domain documents, especially DATA_MODEL.md, ARCHITECTURE.md, IMPORT_PIPELINE.md, NUMERIC_PRECISION.md and PERSISTENCE.md.

## Pending decisions

Analytical metrics, tax interpretations, reporting policies and future viewer behavior remain decision points. They must not be inferred or encoded merely because the database can support them.

## Next permitted action

Read the current repository and Neon state, identify one small justified increment, and present any unresolved business or domain choices to the Product Owner before implementation.

## Handoff procedure

At session end, update this checkpoint with the exact commit, changed files, tests and CI evidence, Neon state when applicable, limitations, pending decisions and next permitted task. Never claim a test or deployment that was not actually executed.


## Documentation consolidation

The documentation set was reduced by consolidating overlapping operational guidance:

- import, adapter, Trade Republic mapping, CLI, reconciliation and reporting guidance now lives in `docs/IMPORT_PIPELINE.md`;
- CI, Neon and application-boundary guidance now lives in `docs/DEVELOPMENT_DATABASE.md`;
- fiscal profiles and policy-run guidance now lives in `docs/TAX_MODEL.md`.

The redundant documents were removed. Domain documents with distinct responsibilities remain separate. No financial records or Neon data were deleted.

Latest completed CI after the consolidation: run 53047327729, both `test` and `postgres-integration` successful on commit `b723519af7062d7a4291fdb684ed38a9150c6136`.


## Second documentation consolidation

The documentation now follows the canonical-record pattern used by ThinkNew CMS:

- `docs/PROJECT.md` is the single product-scope entry point;
- persistence integrity, numeric precision and currency/FX contracts are in `docs/PERSISTENCE.md`;
- provider service periods are in `docs/IMPORT_PIPELINE.md`;
- Trade Republic dividend correction context is in `docs/MANUAL_CORRECTIONS.md`;
- shared infrastructure and connector consultation rules are in `docs/DEVELOPMENT_DATABASE.md`.

The superseded documents were removed after their content was integrated. No source evidence, financial data or database records were deleted. The remaining documents have distinct responsibilities.
