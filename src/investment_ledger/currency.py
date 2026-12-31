"""Currency-code normalization at financial boundaries.

The core stores ISO 4217-style alphabetic codes as uppercase text. Currency
conversion is deliberately separate: normalizing a code never changes an
amount or applies an exchange rate.
"""

from __future__ import annotations

import re

_CURRENCY_CODE = re.compile(r"^[A-Z]{3}$")


def normalize_currency_code(
    value: str | None,
    *,
    field: str = "currency",
) -> str | None:
    """Return a canonical uppercase currency code or reject invalid input."""
    if value is None or value == "":
        return None
    code = value.strip().upper()
    if not _CURRENCY_CODE.fullmatch(code):
        raise ValueError(
            f"invalid {field} code: {value!r}; expected a three-letter "
            "ISO 4217-style code"
        )
    return code


def validate_event_currency_context(
    *,
    currency: str | None,
    original_currency: str | None,
    original_amount: object | None,
    fx_rate: object | None,
) -> tuple[str | None, str | None]:
    """Validate and normalize currencies associated with one event."""
    event_currency = normalize_currency_code(currency)
    source_currency = normalize_currency_code(
        original_currency,
        field="original_currency",
    )
    has_amount = original_amount is not None
    has_source_currency = source_currency is not None
    if has_amount != has_source_currency:
        raise ValueError(
            "original_amount and original_currency must be provided together"
        )
    if fx_rate is not None and (
        event_currency is None or source_currency is None or not has_amount
    ):
        raise ValueError(
            "fx_rate requires currency, original_currency and original_amount"
        )
    return event_currency, source_currency
