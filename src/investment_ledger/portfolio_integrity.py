"""Read-only diagnostics for legacy portfolio ownership backfill."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PortfolioIntegrityFinding:
    """A portfolio that needs explicit human-reviewed remediation."""

    portfolio_id: Any
    tenant_id: Any
    subject_id: Any
    financial_account_id: Any
    issues: tuple[str, ...]


_AUDIT_SQL = """
WITH portfolio_checks AS (
    SELECT
        p.id,
        p.tenant_id,
        p.subject_id,
        p.financial_account_id,
        array_remove(
            ARRAY[
                CASE
                    WHEN p.subject_id IS NULL THEN 'MISSING_SUBJECT'
                    WHEN s.id IS NULL THEN 'INVALID_SUBJECT'
                    WHEN s.tenant_id <> p.tenant_id
                        THEN 'SUBJECT_TENANT_MISMATCH'
                END,
                CASE
                    WHEN p.financial_account_id IS NULL THEN 'MISSING_FINANCIAL_ACCOUNT'
                    WHEN a.id IS NULL THEN 'INVALID_FINANCIAL_ACCOUNT'
                    WHEN a.tenant_id <> p.tenant_id
                        THEN 'ACCOUNT_TENANT_MISMATCH'
                    WHEN a.subject_id IS DISTINCT FROM p.subject_id
                        THEN 'ACCOUNT_SUBJECT_MISMATCH'
                END
            ],
            NULL
        ) AS issues
    FROM portfolios p
    LEFT JOIN tax_subjects s ON s.id = p.subject_id
    LEFT JOIN financial_accounts a ON a.id = p.financial_account_id
)
SELECT id, tenant_id, subject_id, financial_account_id, issues
FROM portfolio_checks
WHERE cardinality(issues) > 0
ORDER BY tenant_id, id
"""


def audit_portfolio_integrity(connection: Any) -> list[PortfolioIntegrityFinding]:
    """Return legacy portfolio findings without changing database state."""
    rows = connection.execute(_AUDIT_SQL).fetchall()
    return [
        PortfolioIntegrityFinding(
            portfolio_id=row[0],
            tenant_id=row[1],
            subject_id=row[2],
            financial_account_id=row[3],
            issues=tuple(row[4]),
        )
        for row in rows
    ]
