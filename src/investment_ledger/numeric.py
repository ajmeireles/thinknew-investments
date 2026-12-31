"""Locale-aware exact decimal parsing for ingestion boundaries."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from babel.numbers import NumberFormatError, parse_decimal


@dataclass(frozen=True)
class NumberFormatProfile:
    """Explicit numeric convention used by one input boundary."""

    code: str
    locale: str


PT_PORTUGAL = NumberFormatProfile(code="pt-PT", locale="pt_PT")
EN_US = NumberFormatProfile(code="en-US", locale="en_US")
DE_GERMANY = NumberFormatProfile(code="de-DE", locale="de_DE")


@dataclass(frozen=True)
class ParsedDecimal:
    """Exact parsed value together with the original input text and profile."""

    raw_text: str
    value: Decimal
    profile_code: str


def parse_exact_decimal(
    value: Any,
    *,
    profile: NumberFormatProfile,
    field: str,
) -> ParsedDecimal | None:
    """Parse one localized decimal without using binary floating point."""
    if value is None or value == "":
        return None
    if isinstance(value, float):
        raise TypeError(f"{field} must not use binary float")
    raw_text = str(value).strip()
    if not raw_text:
        return None
    try:
        parsed = parse_decimal(raw_text, locale=profile.locale, strict=True)
    except NumberFormatError as exc:
        raise ValueError(
            f"invalid localized decimal for {field}: {raw_text!r} "
            f"(profile {profile.code})"
        ) from exc
    return ParsedDecimal(
        raw_text=raw_text,
        value=parsed,
        profile_code=profile.code,
    )
