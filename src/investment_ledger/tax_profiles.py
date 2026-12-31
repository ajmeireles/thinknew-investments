"""Versioned, jurisdiction-aware tax calculation profiles."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from uuid import UUID

from investment_ledger.currency import normalize_currency_code


@dataclass(frozen=True)
class TaxPolicy:
    """Declarative policy metadata; calculation engines implement the method."""

    code: str
    jurisdiction_country: str
    regime: str
    asset_scope: str
    method_code: str
    version: str
    source_reference: str


@dataclass(frozen=True)
class TaxProfile:
    """A tenant's fiscal context for a bounded period."""

    profile_id: UUID
    tenant_id: UUID
    subject_id: UUID
    jurisdiction_country: str
    regime: str
    tax_year: int
    policy_code: str
    reporting_currency: str
    effective_from: date
    effective_to: date | None = None

    def validate(self) -> TaxProfile:
        country = self.jurisdiction_country.strip().upper()
        if len(country) != 2 or not country.isalpha():
            raise ValueError("jurisdiction_country must be a two-letter code")
        if not self.regime.strip():
            raise ValueError("regime must not be empty")
        if not 1900 <= self.tax_year <= 2200:
            raise ValueError("tax_year is outside the supported range")
        if not self.policy_code.strip():
            raise ValueError("policy_code must not be empty")
        if self.effective_to is not None and self.effective_to < self.effective_from:
            raise ValueError("effective_to cannot precede effective_from")

        return TaxProfile(
            profile_id=self.profile_id,
            tenant_id=self.tenant_id,
            subject_id=self.subject_id,
            jurisdiction_country=country,
            regime=self.regime.strip().upper(),
            tax_year=self.tax_year,
            policy_code=self.policy_code.strip(),
            reporting_currency=normalize_currency_code(
                self.reporting_currency,
                field="reporting_currency",
            ),
            effective_from=self.effective_from,
            effective_to=self.effective_to,
        )


@dataclass(frozen=True)
class TaxCalculationContext:
    """Immutable snapshot used by one calculation run."""

    profile: TaxProfile
    policy: TaxPolicy
    method_code: str

    @classmethod
    def from_profile(
        cls,
        profile: TaxProfile,
        policy: TaxPolicy,
    ) -> TaxCalculationContext:
        normalized_profile = profile.validate()
        if normalized_profile.policy_code != policy.code:
            raise ValueError("profile and policy codes do not match")
        if normalized_profile.jurisdiction_country != policy.jurisdiction_country:
            raise ValueError("profile and policy jurisdictions do not match")
        if normalized_profile.regime != policy.regime:
            raise ValueError("profile and policy regimes do not match")
        return cls(
            profile=normalized_profile,
            policy=policy,
            method_code=policy.method_code,
        )
