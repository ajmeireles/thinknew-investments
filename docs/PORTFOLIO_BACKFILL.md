# Portfolio Backfill Procedure

Migration 016 blocks new incomplete portfolios but deliberately leaves the
constraint NOT VALID so that historical rows can be reviewed safely.

## Step 1: read-only audit

Run:

    python scripts/audit_portfolio_integrity.py

The command only executes read-only queries and requires a dedicated privileged
audit role with BYPASSRLS. It must not use the normal application role. It returns findings such as:

- MISSING_SUBJECT;
- INVALID_SUBJECT;
- SUBJECT_TENANT_MISMATCH;
- MISSING_FINANCIAL_ACCOUNT;
- INVALID_FINANCIAL_ACCOUNT;
- ACCOUNT_TENANT_MISMATCH;
- ACCOUNT_SUBJECT_MISMATCH.

The command does not modify data and must be run before any remediation.

## Step 2: explicit remediation dry-run

Create a private JSON file outside the public repository. Do not put personal
financial data or identifiers in GitHub. All four identifiers must be canonical
UUID strings. Each item must contain exactly:

    [
      {
        "portfolio_id": "00000000-0000-0000-0000-000000000001",
        "tenant_id": "00000000-0000-0000-0000-000000000002",
        "subject_id": "00000000-0000-0000-0000-000000000003",
        "financial_account_id": "00000000-0000-0000-0000-000000000004",
        "evidence": "source document reference",
        "reason": "review decision"
      }
    ]

Validate the proposed mappings:

    python scripts/validate_portfolio_remediations.py /private/path/remediations.json

The command establishes SET TRANSACTION READ ONLY, verifies that the
transaction remains read-only, and requires a dedicated privileged role with
BYPASSRLS. That role must be configured outside the repository with SELECT-only
permissions and must not be used by the application. Exit code 0 means every
mapping is READY. Exit code 2 means invalid input or at least one mapping is
BLOCKED; no write operation is permitted.

The validator blocks missing values, duplicate portfolio mappings, unknown
portfolios, cross-tenant references, and subject/account mismatches. A READY
result is a validation result, not an authorization to write.

## Step 3: reviewed remediation

There is no automatic backfill by inference. After a successful dry-run, a
separate reviewed operation must:

1. obtain explicit Product Owner/accounting approval;
2. execute only the approved mappings in a transaction;
3. record operator, evidence, reason and timestamp;
4. rerun the read-only audit;
5. roll back if any post-write invariant fails.

A portfolio with ambiguous ownership remains blocked for calculations and must
not be silently assigned to an account.

## Step 4: final validation

Only when the audit returns an empty list:

    ALTER TABLE portfolios
        VALIDATE CONSTRAINT portfolios_subject_account_required;

After validation, a later migration may make subject_id and financial_account_id
NOT NULL, subject to a final compatibility review.

This procedure is intentionally separate from normal imports. It must not be
run automatically against production data, and no personal financial data
belongs in the public repository.
