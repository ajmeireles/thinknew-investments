# Status

**Consolidated development baseline:** [PR #17](https://github.com/ajmeireles/thinknew-investments/pull/17), integrated into main at `fd6335fc4a35537f5ddfeefb516748fc5c183fe6`. Independent acceptance: ACCEPT WITH P2 RESERVATIONS. [Post-merge CI #396](https://github.com/ajmeireles/thinknew-investments/actions/runs/53062929811) passed; use GitHub Actions for current test results rather than copying logs here.

- Historical PRs #1–16 closed as consolidated; their original development history remains reachable through [archive/pre-consolidation-20261231](https://github.com/ajmeireles/thinknew-investments/tree/archive/pre-consolidation-20261231). The full consolidation documentation is preserved at the [baseline commit](https://github.com/ajmeireles/thinknew-investments/tree/fd6335fc4a35537f5ddfeefb516748fc5c183fe6/docs).
- Migrations 001–027, existing tests, calculation snapshots and RLS are retained. The historical findings' original definitions were unavailable; the accepted evidence exception does not assert formal per-ID closure. Independent continuity exercise was NOT TESTED.
- Neon is private development only. No live checksum verification, external synchronization, production readiness or Portuguese fiscal certification is claimed. No operational authorization changes.

## Current consolidation

PR #36 is the sole active PR; #31 and #34 were closed without merge, preserving history. Issue #33 remains open. The static frontend prototype was superseded by React. The exact cleanup revision `916abc059f3c4a419a369ea0e2998db6ae5beadc` passed [backend CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53125234344), [frontend CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53125234363) and [Pages deployment](https://github.com/ajmeireles/thinknew-investments/actions/runs/53125229225).

### Consolidation qualification — 2027-01-01

- Revision `327ab44026ac751da35d1fdccf1c046d842c283d`: [backend CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53126290709) passed (151 regular tests, 8 database-only skips; 159 PostgreSQL tests, no skips). [Frontend CI](https://github.com/ajmeireles/thinknew-investments/actions/runs/53126290692) passed.
- Static structure diagnostics: 40 modules, zero detected static import cycles and zero identical AST function body groups of at least three statements. Ruff reported 31 complexity/style findings before adding the audit script. These checks do not establish runtime reachability or semantic duplication.
- Retain Python directory structure; no speculative moves or persistence refactoring in this consolidation. Revisit persistence complexity when a concrete functional change requires it.
- Frontend pages and search logic separated; four search tests, committed npm lock, npm ci and blocking high/critical npm audit. Vite 6.4.6 correction yielded zero reported vulnerabilities in [run 53125962114](https://github.com/ajmeireles/thinknew-investments/actions/runs/53125962114). Pages deployment succeeded with locked dependencies in [run 53126181462](https://github.com/ajmeireles/thinknew-investments/actions/runs/53126181462). Browser interaction and independent review remain pending.

## Next

1. Complete consolidation: static analysis, dependency qualification, frontend interaction tests and independent review. Avoid speculative directory moves.
2. Qualify instrument catalogue and authenticated read-only API; preserve existing ledger and migrations.
3. Continue interoperability milestone #35. Fiscal reporting is a separate backlog item, not the immediate product objective.

Tenant isolation (#19), mixed-currency FIFO (#20), Neon qualification (#21) and replayable income/corrections (#18) remain open. No live database or production changes are authorized by this document. GitHub Issues, PRs and Actions retain detailed evidence.
