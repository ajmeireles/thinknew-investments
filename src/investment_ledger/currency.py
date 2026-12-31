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
