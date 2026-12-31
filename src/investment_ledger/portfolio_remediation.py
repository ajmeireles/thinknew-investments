"""Validate explicit legacy portfolio remediations without writing to the database."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class PortfolioRemediation:
    """An explicit, human-reviewed target for one legacy portfolio."""

    portfolio_id: Any
    tenant_id: Any
    subject_id: Any
    financial_account_id: Any
    evidence: str
    reason: str


@dataclass(frozen=True)
class RemediationValidation:
    """The dry-run result for one proposed remediation."""

    portfolio_id: Any
    status: str
    issues: tuple[str, ...]


_REMEDIATION_SQL = """
SELECT
    p.id,
    p.tenant_id,
    s.id,
    s.tenant_id,
    a.id,
    a.tenant_id,
    a.subject_id
FROM portfolios p
LEFT JOIN tax_subjects s ON s.id = %(subject_id)s
LEFT JOIN financial_accounts a ON a.id = %(financial_account_id)s
WHERE p.id = %(portfolio_id)s
"""


def _required(value: Any) -> bool:
    return value is not None and str(value).strip() != ""


def validate_portfolio_remediations(
    connection: Any,
    remediations: Sequence[PortfolioRemediation],
) -> list[RemediationValidation]:
    """Validate explicit mappings using read-only queries only."""
    results: list[RemediationValidation] = []
    seen: set[str] = set()

    for remediation in remediations:
        issues: list[str] = []
        portfolio_key = str(remediation.portfolio_id)

        if portfolio_key in seen:
            issues.append("DUPLICATE_PORTFOLIO_MAPPING")
        seen.add(portfolio_key)

        for value, issue in (
            (remediation.portfolio_id, "MISSING_PORTFOLIO_ID"),
            (remediation.tenant_id, "MISSING_TENANT_ID"),
            (remediation.subject_id, "MISSING_SUBJECT_ID"),
            (remediation.financial_account_id, "MISSING_FINANCIAL_ACCOUNT_ID"),
            (remediation.evidence, "MISSING_EVIDENCE"),
            (remediation.reason, "MISSING_REASON"),
        ):
            if not _required(value):
                issues.append(issue)

        row = None
        if not issues:
            row = connection.execute(
                _REMEDIATION_SQL,
                {
                    "portfolio_id": remediation.portfolio_id,
                    "subject_id": remediation.subject_id,
                    "financial_account_id": remediation.financial_account_id,
                },
            ).fetchone()

            if row is None:
                issues.append("PORTFOLIO_NOT_FOUND")
            else:
                (
                    portfolio_id,
                    portfolio_tenant_id,
                    subject_id,
                    subject_tenant_id,
                    account_id,
                    account_tenant_id,
                    account_subject_id,
                ) = row

                if str(portfolio_id) != portfolio_key:
                    issues.append("PORTFOLIO_NOT_FOUND")
                if portfolio_tenant_id != remediation.tenant_id:
                    issues.append("PORTFOLIO_TENANT_MISMATCH")
                if subject_id is None:
                    issues.append("SUBJECT_NOT_FOUND")
                elif subject_tenant_id != remediation.tenant_id:
                    issues.append("SUBJECT_TENANT_MISMATCH")
                if account_id is None:
                    issues.append("FINANCIAL_ACCOUNT_NOT_FOUND")
                elif account_tenant_id != remediation.tenant_id:
                    issues.append("ACCOUNT_TENANT_MISMATCH")
                if account_id is not None and account_subject_id != remediation.subject_id:
                    issues.append("ACCOUNT_SUBJECT_MISMATCH")

        results.append(
            RemediationValidation(
                portfolio_id=remediation.portfolio_id,
                status="READY" if not issues else "BLOCKED",
                issues=tuple(dict.fromkeys(issues)),
            )
        )

    return results


def remediation_is_complete(results: Sequence[RemediationValidation]) -> bool:
    """Return whether every proposed remediation is safe to review for execution."""
    return bool(results) and all(result.status == "READY" for result in results)
