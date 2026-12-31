"""Persistence boundary for tenant display preferences."""

from __future__ import annotations

from typing import Any

from investment_ledger.tenant_preferences import TenantDisplayPreferences


def persist_tenant_display_preferences(
    connection: Any,
    *,
    tenant_id: str,
    preferences: TenantDisplayPreferences,
) -> TenantDisplayPreferences:
    """Validate and upsert current presentation preferences for one tenant."""
    normalized = preferences.normalized()

    with connection.transaction():
        connection.execute(
            """
            INSERT INTO tenant_preferences
                (
                    tenant_id, display_locale, display_timezone,
                    display_currency, display_calendar, updated_at
                )
            VALUES (%s, %s, %s, %s, %s, now())
            ON CONFLICT (tenant_id) DO UPDATE SET
                display_locale = EXCLUDED.display_locale,
                display_timezone = EXCLUDED.display_timezone,
                display_currency = EXCLUDED.display_currency,
                display_calendar = EXCLUDED.display_calendar,
                updated_at = now()
            """,
            (
                tenant_id,
                normalized.locale,
                normalized.timezone_name,
                normalized.display_currency,
                normalized.calendar,
            ),
        )

    return normalized
