# Status

**Consolidated development baseline:** [PR #17](https://github.com/ajmeireles/thinknew-investments/pull/17), integrated into main at `fd6335fc4a35537f5ddfeefb516748fc5c183fe6`. Independent acceptance: ACCEPT WITH P2 RESERVATIONS. [Post-merge CI #396](https://github.com/ajmeireles/thinknew-investments/actions/runs/53062929811) passed; use GitHub Actions for current test results rather than copying logs here.

- Historical PRs #1–16 closed as consolidated; their original development history remains reachable through [archive/pre-consolidation-20261231](https://github.com/ajmeireles/thinknew-investments/tree/archive/pre-consolidation-20261231). The full consolidation documentation is preserved at the [baseline commit](https://github.com/ajmeireles/thinknew-investments/tree/fd6335fc4a35537f5ddfeefb516748fc5c183fe6/docs).
- Migrations 001–027, existing tests, calculation snapshots and RLS are retained. The historical findings' original definitions were unavailable; the accepted evidence exception does not assert formal per-ID closure. Independent continuity exercise was NOT TESTED.
- Neon is private development only. No live checksum verification, external synchronization, production readiness or Portuguese fiscal certification is claimed. No operational authorization changes.

## Next

1. Complete [replayable income/correction persistence (#18)](https://github.com/ajmeireles/thinknew-investments/issues/18) in small tested increments, starting with normalized Trade Republic facts and one supported structure.
2. Reconcile import and derive FIFO, dividends and withholding; qualify [annual Portuguese reporting (#22)](https://github.com/ajmeireles/thinknew-investments/issues/22).
3. Use [GitHub Issues](https://github.com/ajmeireles/thinknew-investments/issues) as the backlog for residual work. Tenant/Neon gates and mixed-currency validation must be resolved before the corresponding operational or FX milestone.

Start from main and inspect any open PR and its CI before working. Keep this page short; durable decisions belong in Architecture or Tax and cost basis, details in Issues/PRs/Actions. No further document-control audits for routine PRs. Preserve explicit approval for operational and fiscal actions.
