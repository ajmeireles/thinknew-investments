from decimal import Decimal

import pytest

from investment_ledger.numeric import EN_US, PT_PORTUGAL, parse_exact_decimal


@pytest.mark.parametrize(
    ("text", "profile", "expected"),
    [
        ("1,245678", PT_PORTUGAL, Decimal("1.245678")),
        ("1.234,56", PT_PORTUGAL, Decimal("1234.56")),
        ("1,234.56", EN_US, Decimal("1234.56")),
    ],
)
def test_locale_profile_parses_exact_decimal(text, profile, expected):
    parsed = parse_exact_decimal(text, profile=profile, field="amount")

    assert parsed is not None
    assert parsed.raw_text == text
    assert parsed.value == expected
    assert parsed.profile_code == profile.code


def test_wrong_grouping_is_rejected_in_strict_mode():
    with pytest.raises(ValueError, match="invalid localized decimal"):
        parse_exact_decimal(
            "1,23,4",
            profile=PT_PORTUGAL,
            field="amount",
        )


def test_float_is_rejected_before_parsing():
    with pytest.raises(TypeError, match="binary float"):
        parse_exact_decimal(1.245678, profile=PT_PORTUGAL, field="amount")
