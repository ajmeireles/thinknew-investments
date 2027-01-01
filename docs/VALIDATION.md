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

## Final repository-only consolidation assessment — 2027-01-01

Reviewed HEAD `6fa87b4e96f55ae940b732293589ff30586c3ea8`, base `d536a50544cf5300820c54218d0dcb5d06714961`, and cumulative historical PR #16 `f5826807b3d41cabebd87ed81526fe62eb697f7c` using GitHub. All 86 per-file PR patches were recoverable; the independent reviewer reported reviewing them and all test files. The coordinator's earlier source scan found guarded schema resets and temporary-database lifecycle setup, and the independent reviewer reported no bypass in the test set. Original finding definitions AUD17-F01–F06 were not found in GitHub: at that comparison checkpoint PR #17 had no comments and the repository issue/PR search returned no matches for AUD17. Do not invent mappings or assert their formal closure. The later independent review reported REQUEST CHANGES on privacy/governance rather than a new P0 or code-blocking defect. The PO directed resolution of the documented governance gates while retaining public visibility and existing numbers.

### Confirmed evidence

| Check | Evidence |
|---|---|
| Exact final audited CI | [CI #393 / 53059844649](https://github.com/ajmeireles/thinknew-investments/actions/runs/53059844649), head `6fa87b4e96f55ae940b732293589ff30586c3ea8`, SUCCESS |
| Regular job | [164301903829](https://github.com/ajmeireles/thinknew-investments/actions/runs/53059844649/job/164301903829): Ruff PASS (I001 excluded); 146 collected, 138 passed, 8 skipped |
| PostgreSQL job | [164301903511](https://github.com/ajmeireles/thinknew-investments/actions/runs/53059844649/job/164301903511): 146 collected, 146 passed, zero skipped; no-skip gate PASS |
| Migration preservation | 27/27 Git blob IDs match historical PR #16; 15/15 existing main migrations unchanged; runner SHA-256 verification exercised on repeat application in disposable PostgreSQL |
| Canonical documentation | 14/14 paths retained from PR #16; at the comparison revision `6fa87b4`, 11 identical and 3 updated; after the governance follow-up, 10 identical and 4 updated; see docs/CONSOLIDATION_MATRIX.md |

Neither the repository comparison nor CI proves checksums of the live Neon database. No Neon connection was made.

### Audit finding disposition and residual work

| Finding / theme | Coordinator disposition for repository-only consolidation |
|---|---|
| Historical AUD17-F01–F06 | Original definitions unavailable; formal per-ID closure NOT DEMONSTRATED. Preserve the thematic evidence below and request independent acceptance of this explicit evidence exception, or identify a recoverable original record. |
| CI #391 omitted calculation persistence | Resolved in CI #392 and #393; complete suite and zero PostgreSQL skips. |
| Shared destructive-operation protection and order dependency | Resolved for the identified test paths in CI #392/#393; local forwarding remains a P2 environment assumption. |
| FIFO multi-sale snapshots | Corrected and tested; mixed-currency acquisition validation is a P2 prerequisite before FX support. |
| RLS write isolation | UPDATE/DELETE tested with non-owner role; INSERT and negative tenant-boundary persistence tests with non-superuser roles remain P2 before operational qualification. |
| Generic persistence completeness | Documented P2; service periods, corrections and income distribution replay not yet implemented. |
| N1 — public financial examples | Reviewer classified P1; no direct personal identifier demonstrated in the reviewed document. Real/synthetic provenance is unverified and indirect association is possible. PO decision D008 retains current visibility and values; proposed non-blocking P2, independently unconfirmed. Existing privacy policy unchanged. No identifying details reproduced in this record. |
| N2 — scoped manual calculation decision | D009 records the existing documented development-only calculation scope; Portuguese tax interpretations remain open. No fiscal validation claimed. |
| N3 — two checklist items | Repository migration/document preservation evidenced and checklist updated; live Neon checksum comparison explicitly deferred. |
| N4 — Neon environment gate | Workflow is manual and references development environment; its protection rules and live checksums remain unverified. P2 for repository-only consolidation; verify before any authorized Neon operation. |
| N5 — outdated discovery description | Corrected in docs/STATUS.md; PostgreSQL CI runs full suite with no-skip gate. |

Coordinator disposition: **READY FOR INDEPENDENT ACCEPTANCE REVIEW**, not independent ACCEPT. All repository-only checklist items are evidenced or scoped with explicit deferral. No original finding is silently closed. Production, tax correctness, external synchronization and operational multi-tenant persistence remain NOT QUALIFIED. A subsequent merge requires explicit PO authorization and independent acceptance disposition.

## Independent acceptance follow-up — 2027-01-01

The independent reviewer of `e6d18b43ffedb0c93c744f17a293e786c54c643f` reported one documentary P1: the append operation had lost the canonical validation content and introduced a literal undefined marker. This follow-up restores the complete prior validated document from `6fa87b4e96f55ae940b732293589ff30586c3ea8` (including the original PR #16 blob `d49ebea7826d3dfabb384b201d89713463fa8f58` and CI #392 evidence) and preserves the governance assessment above. The decision-table formatting and current canonical document counts are corrected. The reviewer accepted N1 as a non-blocking P2 under D008, with reopening if real provenance is confirmed, and accepted the AUD17-F01–F06 missing-definition exception without formal per-ID closure. The expected independent disposition after verifying the fix is ACCEPT WITH P2 RESERVATIONS; it is not asserted here as an issued final acceptance.

The coordinator retrieved exact logs of [CI #394 / 53061735561](https://github.com/ajmeireles/thinknew-investments/actions/runs/53061735561) on `e6d18b43ffedb0c93c744f17a293e786c54c643f`: [regular job 164308127985](https://github.com/ajmeireles/thinknew-investments/actions/runs/53061735561/job/164308127985), Ruff PASS (I001 excluded), 146 collected, 138 passed and 8 skipped; [PostgreSQL job 164308128373](https://github.com/ajmeireles/thinknew-investments/actions/runs/53061735561/job/164308128373), 146 collected, 146 passed and zero skipped. Both jobs succeeded. No executable revision or operational authorization changes in this correction. A new automatic CI run, if created, must be checked at its exact HEAD.
