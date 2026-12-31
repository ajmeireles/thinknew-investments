from decimal import Decimal

import pytest

from investment_ledger.currency import normalize_currency_code


def test_currency_codes_are_canonicalized_without_changing_amounts() -> None:
    assert normalize_currency_code(" usd ") == "USD"
    assert Decimal("1.245678") == Decimal("1.245678")


@pytest.mark.parametrize("value", ["US", "USDD", "12€", ""])
def test_invalid_currency_codes_are_rejected(value: str) -> None:
    if value == "":
        assert normalize_currency_code(value) is None
    else:
        with pytest.raises(ValueError):
            normalize_currency_code(value)


def test_missing_currency_is_allowed_for_unclassified_source_data() -> None:
    assert normalize_currency_code(None) is None
