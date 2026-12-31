"""Validation for tenant presentation preferences."""

from __future__ import annotations

import re
from dataclasses import dataclass
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from investment_ledger.currency import normalize_currency_code

_LOCALE = re.compile(r"^[A-Za-z]{2,3}(?:[-_][A-Za-z0-9]+)*$")
_CALENDAR = re.compile(r"^[a-z][a-z0-9_-]*$")


@dataclass(frozen=True)
class TenantDisplayPreferences:
    """Presentation settings; never reinterpret stored financial facts."""

    locale: str = "en-001"
    timezone_name: str = "UTC"
    display_currency: str | None = None
    calendar: str = "gregorian"

    def normalized(self) -> "TenantDisplayPreferences":
        locale = self.locale.strip().replace("_", "-")
        if not _LOCALE.fullmatch(locale):
            raise ValueError(f"invalid locale: {self.locale!r}")

        timezone_name = self.timezone_name.strip()
        try:
            ZoneInfo(timezone_name)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ValueError(
                f"invalid IANA timezone: {self.timezone_name!r}"
            ) from exc

        calendar = self.calendar.strip().lower()
        if not _CALENDAR.fullmatch(calendar):
            raise ValueError(f"invalid calendar: {self.calendar!r}")

        return TenantDisplayPreferences(
            locale=locale,
            timezone_name=timezone_name,
            display_currency=normalize_currency_code(
                self.display_currency,
                field="display_currency",
            ),
            calendar=calendar,
        )
