"""International date and time parsing at ingestion boundaries."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


@dataclass(frozen=True)
class TemporalProfile:
    """Source or user temporal convention."""

    code: str
    locale: str
    timezone_name: str
    date_patterns: tuple[str, ...] = ("%Y-%m-%d",)
    calendar: str = "gregorian"


PT_TEMPORAL = TemporalProfile(
    code="pt-PT",
    locale="pt-PT",
    timezone_name="Europe/Lisbon",
    date_patterns=("%Y-%m-%d", "%d/%m/%Y"),
)
US_TEMPORAL = TemporalProfile(
    code="en-US",
    locale="en-US",
    timezone_name="America/New_York",
    date_patterns=("%Y-%m-%d", "%m/%d/%Y"),
)
UTC_TEMPORAL = TemporalProfile(
    code="iso-UTC",
    locale="en-001",
    timezone_name="UTC",
)


@dataclass(frozen=True)
class ParsedLocalDate:
    raw_text: str
    iso_date: str
    profile_code: str
    timezone_name: str
    calendar: str


@dataclass(frozen=True)
class ParsedInstant:
    raw_text: str
    utc_iso: str
    source_timezone: str
    profile_code: str
    calendar: str


def _zone(profile: TemporalProfile) -> ZoneInfo:
    try:
        return ZoneInfo(profile.timezone_name)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(
            f"unknown IANA timezone: {profile.timezone_name}"
        ) from exc


def parse_local_date(
    value: str,
    *,
    profile: TemporalProfile,
    field: str,
) -> ParsedLocalDate:
    raw_text = value.strip()
    for pattern in profile.date_patterns:
        try:
            parsed = datetime.strptime(raw_text, pattern).date()
            return ParsedLocalDate(
                raw_text=raw_text,
                iso_date=parsed.isoformat(),
                profile_code=profile.code,
                timezone_name=profile.timezone_name,
                calendar=profile.calendar,
            )
        except ValueError:
            continue
    raise ValueError(
        f"invalid local date for {field}: {raw_text!r} "
        f"(profile {profile.code})"
    )


def parse_local_instant(
    value: str,
    *,
    profile: TemporalProfile,
    field: str,
) -> ParsedInstant:
    raw_text = value.strip()
    zone = _zone(profile)
    normalized = raw_text.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError(
            f"invalid datetime for {field}: {raw_text!r}"
        ) from exc

    if parsed.tzinfo is not None:
        utc_value = parsed.astimezone(UTC)
    else:
        first = parsed.replace(tzinfo=zone, fold=0)
        second = parsed.replace(tzinfo=zone, fold=1)
        first_utc = first.astimezone(UTC)
        second_utc = second.astimezone(UTC)
        first_round_trip = first_utc.astimezone(zone).replace(tzinfo=None)
        second_round_trip = second_utc.astimezone(zone).replace(tzinfo=None)

        if first_round_trip != parsed and second_round_trip != parsed:
            raise ValueError(
                f"nonexistent local datetime for {field}: {raw_text!r}"
            )
        if (
            first_round_trip == parsed
            and second_round_trip == parsed
            and first.utcoffset() != second.utcoffset()
        ):
            raise ValueError(
                f"ambiguous local datetime for {field}: {raw_text!r}; "
                "source offset or explicit fold is required"
            )
        utc_value = (
            first_utc if first_round_trip == parsed else second_utc
        )

    return ParsedInstant(
        raw_text=raw_text,
        utc_iso=utc_value.isoformat().replace("+00:00", "Z"),
        source_timezone=profile.timezone_name,
        profile_code=profile.code,
        calendar=profile.calendar,
    )
