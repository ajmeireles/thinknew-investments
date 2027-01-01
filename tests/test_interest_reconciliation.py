from datetime import date
from decimal import Decimal

import pytest

from investment_ledger.interest_reconciliation import InterestPolicy, reconcile_interest


POLICY = InterestPolicy("synthetic-account", date(2025, 6, 1), Decimal("0.28"))


def event(day, amount="72.00"):
    return {
        "event_type": "INTEREST",
        "currency": "EUR",
        "date": day,
        "net_amount": Decimal(amount),
        "source_withholding_amount": None,
    }


@pytest.mark.parametrize(
    ("day", "gross", "tax"),
    [("2025-05-31", "72.00", "0.00"), ("2025-06-01", "100.00", "28.00"),
     ("2025-06-02", "100.00", "28.00")],
)
def test_account_policy_boundary(day, gross, tax):
    source = event(day)
    original = source.copy()
    result = reconcile_interest(source, account_id="synthetic-account", policy=POLICY)
    assert result["credited_amount"] == Decimal(72)
    assert result["estimated_gross_amount"] == Decimal(gross)
    assert result["estimated_domestic_withholding"] == Decimal(tax)
    assert result["status"] == "DERIVED_FROM_ACCOUNT_POLICY"
    assert source == original


@pytest.mark.parametrize(
    "changes",
    [{"event_type": "DIVIDEND"}, {"currency": "USD"},
     {"source_withholding_amount": Decimal(0)}, {"net_amount": Decimal("NaN")},
     {"net_amount": Decimal("1.001")}],
)
def test_reject_unsupported_source(changes):
    with pytest.raises(ValueError):
        reconcile_interest(
            {**event("2025-06-01"), **changes},
            account_id="synthetic-account", policy=POLICY,
        )


def test_reject_other_account():
    with pytest.raises(ValueError, match="account mismatch"):
        reconcile_interest(event("2025-06-01"), account_id="other", policy=POLICY)
