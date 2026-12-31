# Portfolio Backfill Procedure

Migration 016 blocks new incomplete portfolios but deliberately leaves the
constraint NOT VALID so that historical rows can be reviewed safely.

## Read-only audit

Run:

    python scripts/audit_portfolio_integrity.py

The command only executes read-only queries and requires a dedicated privileged audit role with BYPASSRLS. It must not use the normal application role. It returns findings such as:

- MISSING_SUBJECT;
- INVALID_SUBJECT;
- SUBJECT_TENANT_MISMATCH;
- MISSING_FINANCIAL_ACCOUNT;
- INVALID_FINANCIAL_ACCOUNT;
- ACCOUNT_TENANT_MISMATCH;
- ACCOUNT_SUBJECT_MISMATCH.

The command does not modify data and must be run before any remediation.

## Remediation rule

There is no automatic backfill by inference. Each finding must be resolved from
the source evidence or an explicit Product Owner/accounting decision:

1. identify the correct tax subject and financial account;
2. confirm that both belong to the portfolio tenant;
3. record the evidence and operator/reason;
4. update the legacy portfolio in a reviewed transaction;
5. rerun the read-only audit.

A portfolio with ambiguous ownership must remain blocked for calculations and
must not be silently assigned to an account.

## Final validation

Only when the audit returns an empty list:

    ALTER TABLE portfolios
        VALIDATE CONSTRAINT portfolios_subject_account_required;

After validation, a later migration may make subject_id and financial_account_id
NOT NULL, subject to a final compatibility review.

This procedure is intentionally separate from normal imports. It must not be
run automatically against production data, and no personal financial data
belongs in the public repository.
