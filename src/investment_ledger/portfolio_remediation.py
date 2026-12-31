"""Validate explicit legacy portfolio remediations without writing to the database."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any
from uuid import UUID


_REQUIRED_FIELDS = frozenset(
    {
        "portfolio_id",
        "tenant_id",
        "subject_id",
        "financial_account_id",
        "evidence",
        "reason",
    }
)


@dataclass(frozen=True)
class PortfolioRemediation:
    """An explicit, human-reviewed target for one legacy portfolio."""

    portfolio_id: UUID
    tenant_id: UUID
    subject_id: UUID
    financial_account_id: UUID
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


def _parse_uuid(value: Any, field: str) -> UUID:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty UUID string")
    try:
        return UUID(value)
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid UUID") from exc


def parse_remediation_payload(payload: Any) -> list[PortfolioRemediation]:
    """Parse and strictly validate the private JSON payload before DB access."""
    if not isinstance(payload, list) or not payload:
        raise ValueError("remediation file must contain a non-empty JSON array")

    remediations: list[PortfolioRemediation] = []
    for index, item in enumerate(payload):
        if not isinstance(item, dict):
            raise TypeError(f"remediation item {index} must be a JSON object")
        keys = set(item)
        if keys != _REQUIRED_FIELDS:
            raise ValueError(
                f"remediation item {index} must contain exactly: "
                + ", ".join(sorted(_REQUIRED_FIELDS))
            )

        evidence = item["evidence"]
        reason = item["reason"]
        if not isinstance(evidence, str) or not evidence.strip():
            raise ValueError(f"remediation item {index} evidence must be non-empty text")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"remediation item {index} reason must be non-empty text")

        remediations.append(
            PortfolioRemediation(
                portfolio_id=_parse_uuid(item["portfolio_id"], "portfolio_id"),
                tenant_id=_parse_uuid(item["tenant_id"], "tenant_id"),
                subject_id=_parse_uuid(item["subject_id"], "subject_id"),
                financial_account_id=_parse_uuid(
                    item["financial_account_id"], "financial_account_id"
                ),
                evidence=evidence,
                reason=reason,
            )
        )
    return remediations


def validate_portfolio_remediations(
    connection: Any,
    remediations: Sequence[PortfolioRemediation],
) -> list[RemediationValidation]:
    """Validate explicit mappings using read-only queries only."""
    results: list[RemediationValidation] = []
    seen: set[UUID] = set()

    for remediation in remediations:
        issues: list[str] = []
        portfolio_key = remediation.portfolio_id

        if portfolio_key in seen:
            issues.append("DUPLICATE_PORTFOLIO_MAPPING")
        seen.add(portfolio_key)

        for value, issue in (
            (remediation.portfolio_id, "INVALID_PORTFOLIO_ID"),
            (remediation.tenant_id, "INVALID_TENANT_ID"),
            (remediation.subject_id, "INVALID_SUBJECT_ID"),
            (remediation.financial_account_id, "INVALID_FINANCIAL_ACCOUNT_ID"),
        ):
            if not isinstance(value, UUID):
                issues.append(issue)

        for value, issue in (
            (remediation.evidence, "MISSING_EVIDENCE"),
            (remediation.reason, "MISSING_REASON"),
        ):
            if not isinstance(value, str) or not value.strip():
                issues.append(issue)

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

                if portfolio_id != portfolio_key:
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
