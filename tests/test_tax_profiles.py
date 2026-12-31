from datetime import date
from uuid import uuid4

import pytest

from investment_ledger.tax_profiles import (
    TaxCalculationContext,
    TaxPolicy,
    TaxProfile,
)


def _policy() -> TaxPolicy:
    return TaxPolicy(
        code="PT-IRS-SECURITIES-2026",
        jurisdiction_country="PT",
        regime="IRS",
        asset_scope="SECURITIES",
        method_code="FIFO",
        version="2026.1",
        source_reference="CIRS Article 43",
    )


def _profile() -> TaxProfile:
    return TaxProfile(
        profile_id=uuid4(),
        tenant_id=uuid4(),
        subject_id=uuid4(),
        jurisdiction_country="pt",
        regime="irs",
        tax_year=2026,
        policy_code="PT-IRS-SECURITIES-2026",
        reporting_currency="eur",
        effective_from=date(2026, 1, 1),
    )


def test_tax_profile_is_normalized_and_bound_to_policy() -> None:
    context = TaxCalculationContext.from_profile(_profile(), _policy())

    assert context.profile.jurisdiction_country == "PT"
    assert context.profile.regime == "IRS"
    assert context.profile.reporting_currency == "EUR"
    assert context.method_code == "FIFO"


def test_profile_rejects_mismatched_policy() -> None:
    policy = _policy()
    profile = _profile()
    mismatched = TaxPolicy(
        code=policy.code,
        jurisdiction_country="US",
        regime=policy.regime,
        asset_scope=policy.asset_scope,
        method_code=policy.method_code,
        version=policy.version,
        source_reference=policy.source_reference,
    )

    with pytest.raises(ValueError, match="jurisdictions"):
        TaxCalculationContext.from_profile(profile, mismatched)


def test_profile_rejects_invalid_effective_range() -> None:
    profile = _profile()
    invalid = TaxProfile(
        **{
            **profile.__dict__,
            "effective_to": date(2025, 12, 31),
        }
    )

    with pytest.raises(ValueError, match="effective_to"):
        invalid.validate()
