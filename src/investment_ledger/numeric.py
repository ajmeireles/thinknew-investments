"""Locale-aware exact decimal parsing for ingestion boundaries."""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal
from typing import Any


@dataclass(frozen=True)
class NumberFormatProfile:
    """Explicit numeric convention used by one input boundary."""

    code: str
    locale: str
    decimal_separator: str
    grouping_separator: str


PT_PORTUGAL = NumberFormatProfile(
    code="pt-PT-source-dot",
    locale="pt_PT",
    decimal_separator=",",
    grouping_separator=".",
)
PT_PORTUGAL_SPACE_GROUP = NumberFormatProfile(
    code="pt-PT-cldr-space",
    locale="pt_PT",
    decimal_separator=",",
    grouping_separator="\u00a0",
)
EN_US = NumberFormatProfile(
    code="en-US",
    locale="en_US",
    decimal_separator=".",
    grouping_separator=",",
)
DE_GERMANY = NumberFormatProfile(
    code="de-DE-source-dot",
    locale="de_DE",
    decimal_separator=",",
    grouping_separator=".",
)


@dataclass(frozen=True)
class ParsedDecimal:
    """Exact parsed value together with the original input text and profile."""

    raw_text: str
    value: Decimal
    profile_code: str


def _pattern(profile: NumberFormatProfile) -> re.Pattern[str]:
    decimal = re.escape(profile.decimal_separator)
    grouping = re.escape(profile.grouping_separator)
    integer = rf"(?:\d{{1,3}}(?:{grouping}\d{{3}})+|\d+)"
    return re.compile(rf"^[+-]?{integer}(?:{decimal}\d+)?$")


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
    if not _pattern(profile).match(raw_text):
        raise ValueError(
            f"invalid localized decimal for {field}: {raw_text!r} "
            f"(profile {profile.code})"
        )
    canonical_text = raw_text.replace(profile.grouping_separator, "")
    canonical_text = canonical_text.replace(profile.decimal_separator, ".")
    return ParsedDecimal(
        raw_text=raw_text,
        value=Decimal(canonical_text),
        profile_code=profile.code,
    )
