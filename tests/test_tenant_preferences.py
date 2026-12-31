import pytest

from investment_ledger.tenant_preferences import TenantDisplayPreferences


def test_preferences_normalize_for_display() -> None:
    result = TenantDisplayPreferences(
        locale="pt_PT",
        timezone_name="Europe/Lisbon",
        display_currency="eur",
    ).normalized()

    assert result.locale == "pt-PT"
    assert result.timezone_name == "Europe/Lisbon"
    assert result.display_currency == "EUR"
    assert result.calendar == "gregorian"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("locale", "not a locale"),
        ("timezone_name", "Mars/Nowhere"),
        ("display_currency", "EURO"),
        ("calendar", "not a calendar"),
    ],
)
def test_invalid_preferences_are_rejected(field: str, value: str) -> None:
    preferences = TenantDisplayPreferences(**{field: value})
    with pytest.raises(ValueError):
        preferences.normalized()
