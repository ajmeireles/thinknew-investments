from datetime import date
from uuid import UUID, uuid4

from investment_ledger.tax_persistence import (
    create_tax_calculation_run,
    persist_tax_profile,
)
from investment_ledger.tax_profiles import (
    TaxCalculationContext,
    TaxPolicy,
    TaxProfile,
)


class _Transaction:
    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


class _Connection:
    def __init__(self):
        self.statements = []

    def transaction(self):
        return _Transaction()

    def execute(self, query, params):
        self.statements.append((query, params))


def _context() -> TaxCalculationContext:
    return TaxCalculationContext.from_profile(
        TaxProfile(
            profile_id=uuid4(),
            tenant_id=uuid4(),
            subject_id=uuid4(),
            jurisdiction_country="PT",
            regime="IRS",
            tax_year=2026,
            policy_code="PT-IRS-SECURITIES-2026",
            reporting_currency="EUR",
            effective_from=date(2026, 1, 1),
        ),
        TaxPolicy(
            code="PT-IRS-SECURITIES-2026",
            jurisdiction_country="PT",
            regime="IRS",
            asset_scope="SECURITIES",
            method_code="FIFO",
            version="2026.1",
            source_reference="CIRS Article 43",
        ),
    )


def test_tax_profile_is_persisted_after_validation() -> None:
    connection = _Connection()
    profile = _context().profile

    result = persist_tax_profile(connection, profile)

    assert result == profile
    assert connection.statements[0][1][3:7] == (
        "PT",
        "IRS",
        2026,
        "PT-IRS-SECURITIES-2026",
    )


def test_calculation_run_snapshots_policy_context() -> None:
    connection = _Connection()
    context = _context()

    run_id = create_tax_calculation_run(
        connection,
        context=context,
        period_from=date(2026, 1, 1),
        period_to=date(2026, 12, 31),
    )

    assert isinstance(run_id, UUID)
    assert connection.statements[0][1][4:8] == (
        "PT-IRS-SECURITIES-2026",
        "2026.1",
        "FIFO",
        date(2026, 1, 1),
    )
