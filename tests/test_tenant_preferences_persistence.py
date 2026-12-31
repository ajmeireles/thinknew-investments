from investment_ledger.tenant_preferences import TenantDisplayPreferences
from investment_ledger.tenant_preferences_persistence import (
    persist_tenant_display_preferences,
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


def test_preferences_are_normalized_before_upsert() -> None:
    connection = _Connection()

    result = persist_tenant_display_preferences(
        connection,
        tenant_id="tenant-1",
        preferences=TenantDisplayPreferences(
            locale="pt_PT",
            timezone_name="Europe/Lisbon",
            display_currency="eur",
        ),
    )

    assert result.locale == "pt-PT"
    assert result.display_currency == "EUR"
    assert connection.statements[0][1] == (
        "tenant-1",
        "pt-PT",
        "Europe/Lisbon",
        "EUR",
        "gregorian",
    )


def test_invalid_preferences_never_reach_database() -> None:
    connection = _Connection()

    try:
        persist_tenant_display_preferences(
            connection,
            tenant_id="tenant-1",
            preferences=TenantDisplayPreferences(
                timezone_name="Mars/Nowhere",
            ),
        )
    except ValueError:
        pass
    else:
        raise AssertionError("invalid preferences were accepted")

    assert connection.statements == []
