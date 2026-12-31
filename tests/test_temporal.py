import pytest

from investment_ledger.temporal import (
    PT_TEMPORAL,
    US_TEMPORAL,
    parse_local_date,
    parse_local_instant,
)


def test_date_format_is_normalized_without_timezone_shift():
    parsed = parse_local_date(
        "31/12/2026",
        profile=PT_TEMPORAL,
        field="trade_date",
    )

    assert parsed.iso_date == "2026-12-31"
    assert parsed.raw_text == "31/12/2026"
    assert parsed.timezone_name == "Europe/Lisbon"


def test_same_instant_is_presented_in_source_timezone_context():
    parsed = parse_local_instant(
        "2026-12-31T23:30:00-05:00",
        profile=US_TEMPORAL,
        field="executed_at",
    )

    assert parsed.utc_iso == "2027-01-01T04:30:00Z"


def test_nonexistent_dst_local_time_is_rejected():
    with pytest.raises(ValueError, match="nonexistent"):
        parse_local_instant(
            "2026-03-08T02:30:00",
            profile=US_TEMPORAL,
            field="executed_at",
        )


def test_ambiguous_dst_local_time_requires_explicit_offset():
    with pytest.raises(ValueError, match="ambiguous"):
        parse_local_instant(
            "2026-11-01T01:30:00",
            profile=US_TEMPORAL,
            field="executed_at",
        )
