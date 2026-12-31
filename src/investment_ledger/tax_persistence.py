"""Persistence for versioned tax profiles and calculation runs."""

from __future__ import annotations

from datetime import date
from typing import Any
from uuid import UUID, uuid4

from investment_ledger.tax_profiles import TaxCalculationContext, TaxProfile


def persist_tax_profile(connection: Any, profile: TaxProfile) -> TaxProfile:
    """Insert one validated fiscal profile without rewriting previous profiles."""
    normalized = profile.validate()
    with connection.transaction():
        connection.execute(
            """
            INSERT INTO tax_profiles
                (
                    id, tenant_id, subject_id, jurisdiction_country, regime, tax_year,
                    policy_code, reporting_currency, effective_from,
                    effective_to, confirmation_status
                )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                normalized.profile_id,
                normalized.tenant_id,
                normalized.subject_id,
                normalized.jurisdiction_country,
                normalized.regime,
                normalized.tax_year,
                normalized.policy_code,
                normalized.reporting_currency,
                normalized.effective_from,
                normalized.effective_to,
                "CONFIRMED",
            ),
        )
    return normalized


def create_tax_calculation_run(
    connection: Any,
    *,
    context: TaxCalculationContext,
    period_from: date,
    period_to: date,
) -> UUID:
    """Snapshot a policy context for one reproducible calculation run."""
    if period_to < period_from:
        raise ValueError("period_to cannot precede period_from")

    run_id = uuid4()
    with connection.transaction():
        connection.execute(
            """
            INSERT INTO tax_calculation_runs
                (
                    id, tenant_id, subject_id, tax_profile_id, policy_code,
                    policy_version, method_code, period_from, period_to,
                    status
                )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                run_id,
                context.profile.tenant_id,
                context.profile.subject_id,
                context.profile.profile_id,
                context.policy.code,
                context.policy.version,
                context.method_code,
                period_from,
                period_to,
                "CREATED",
            ),
        )
    return run_id
