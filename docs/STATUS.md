# Status

**Consolidated development baseline:** [PR #17](https://github.com/ajmeireles/thinknew-investments/pull/17), integrated into main at `fd6335fc4a35537f5ddfeefb516748fc5c183fe6`. Independent acceptance: ACCEPT WITH P2 RESERVATIONS. [Post-merge CI #396](https://github.com/ajmeireles/thinknew-investments/actions/runs/53062929811) passed; use GitHub Actions for current test results rather than copying logs here.

- Historical PRs #1–16 closed as consolidated; their original development history remains reachable through [archive/pre-consolidation-20261231](https://github.com/ajmeireles/thinknew-investments/tree/archive/pre-consolidation-20261231). The full consolidation documentation is preserved at the [baseline commit](https://github.com/ajmeireles/thinknew-investments/tree/fd6335fc4a35537f5ddfeefb516748fc5c183fe6/docs).
- Migrations 001–027, existing tests, calculation snapshots and RLS are retained. The historical findings' original definitions were unavailable; the accepted evidence exception does not assert formal per-ID closure. Independent continuity exercise was NOT TESTED.
- Neon is private development only. No live checksum verification, external synchronization, production readiness or Portuguese fiscal certification is claimed. No operational authorization changes.

## Current consolidation

PR #36 is the sole active PR; #31 and #34 closed without merge. Issue #33 remains open. React supersedes the static preview. Preserve the Python structure: static diagnostics found no import cycles or exact nontrivial AST duplicate bodies across 40 modules. Diagnostics are advisory, limited to src, include type-only imports and package edges, and do not establish runtime reachability or semantic duplication; path enumeration may scale poorly. Do not treat these as regression gates.

Independent audit of b954bfe: no P0, two P1 governance/documentation findings, eleven P2 findings. Conditional acceptance with reservations after P1 closure. PO authorization is [recorded](https://github.com/ajmeireles/thinknew-investments/pull/36#issuecomment-8279213651); PR metadata corrected. Pages environment policy verification remains blocked by connector access. Follow-up fixes and final qualification are tracked in [PR #36](https://github.com/ajmeireles/thinknew-investments/pull/36); consult Actions for exact-revision results. Browser smoke passed at audited revision; compiled-build requalification pending. No merge authorization.

## Next

1. Complete consolidation: static analysis, dependency qualification, frontend interaction tests and independent review. Avoid speculative directory moves.
2. Qualify instrument catalogue and authenticated read-only API; preserve existing ledger and migrations.
3. Continue interoperability milestone #35. Fiscal reporting is a separate backlog item, not the immediate product objective.

Tenant isolation (#19), mixed-currency FIFO (#20), Neon qualification (#21) and replayable income/corrections (#18) remain open. No live database or production changes are authorized by this document. GitHub Issues, PRs and Actions retain detailed evidence.
