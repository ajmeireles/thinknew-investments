from decimal import Decimal
from pathlib import Path

import pytest

from investment_ledger.importers.trade_republic import (
    _assert_numeric_fidelity,
    normalize_row,
    parse_csv,
)


FIXTURE = Path(__file__).parent / "fixtures" / "trade_republic_minimal.csv"


def test_trade_republic_fixture_is_normalized():
    events = parse_csv(FIXTURE.read_text())

    assert len(events) == 10
    assert [event["event_type"] for event in events] == [
        "BUY",
        "CASH_DEPOSIT",
        "DIVIDEND",
        "INTEREST",
        "TECHNICAL_MIGRATION",
        "TECHNICAL_MIGRATION",
        "SELL",
        "CASH_WITHDRAWAL",
        "OTHER_INCOME",
        "CASH_TRANSFER_IN",
    ]
    assert [event["source_transaction_id"] for event in events] == [
        "buy-001",
        "deposit-001",
        "dividend-001",
        "interest-001",
        "migration-001-out",
        "migration-001-in",
        "sell-001",
        "withdrawal-001",
        "referral-001",
        "transfer-001",
    ]


def test_trade_republic_signs_and_tax_status_are_preserved():
    events = parse_csv(FIXTURE.read_text())

    buy, _, dividend, interest, *_ = events
    assert buy["quantity"] == Decimal(2)
    assert buy["net_amount"] == Decimal(-201)
    assert buy["fee_amount"] == Decimal(1)

    assert dividend["quantity"] is None
    assert dividend["net_amount"] == Decimal("7.14")
    assert dividend["source_withholding_amount"] == Decimal("2.86")
    assert dividend["gross_amount"] == Decimal(10)
    assert dividend["tax_status"] == "CONFIRMED_WITHHOLDING"

    assert interest["tax_status"] == "CONFIRMED_ZERO"

    referral = events[8]
    assert referral["source_type"] == "REFERRAL"
    assert referral["event_type"] == "OTHER_INCOME"
    assert referral["event_subtype"] == "REFERRAL_BONUS"


def test_migration_rows_remain_auditable():
    events = parse_csv(FIXTURE.read_text())
    migration = events[4:6]

    assert all(event["event_type"] == "TECHNICAL_MIGRATION" for event in migration)
    assert [event["quantity"] for event in migration] == [Decimal(-2), Decimal(2)]
    assert all(event["raw"]["description"] == "" for event in migration)


def test_decimal_precision_is_preserved():
    row = {
        "date": "2026-01-01",
        "type": "BUY",
        "amount": "-0.000000000000000123",
        "currency": "EUR",
        "transaction_id": "precision-001",
        "shares": "0.000000123456789012",
        "price": "0.000000987654321098",
        "fee": "",
        "tax": "",
    }

    event = normalize_row(row)

    assert event["quantity"] == Decimal("0.000000123456789012")
    assert event["unit_price"] == Decimal("0.000000987654321098")
    assert event["net_amount"] == Decimal("-0.000000000000000123")
    assert event["raw_numeric_fields"] == {
        "shares": "0.000000123456789012",
        "price": "0.000000987654321098",
        "amount": "-0.000000000000000123",
    }


def test_source_fx_rate_and_timestamp_are_preserved() -> None:
    row = {
        "date": "2026-01-01",
        "type": "BUY",
        "amount": "-100.00",
        "currency": "EUR",
        "transaction_id": "fx-001",
        "original_amount": "-110.00",
        "original_currency": "USD",
        "fx_rate": "0.9090909090909091",
        "fx_rate_timestamp": "2026-01-01T14:30:00Z",
    }

    event = normalize_row(row)

    assert event["fx_rate"] == Decimal("0.9090909090909091")
    assert event["fx_rate_timestamp"] == "2026-01-01T14:30:00Z"
    assert event["raw"]["fx_rate"] == "0.9090909090909091"
    assert event["raw"]["fx_rate_timestamp"] == "2026-01-01T14:30:00Z"


def test_currency_codes_are_normalized_at_ingestion() -> None:
    row = {
        "date": "2026-01-01",
        "type": "BUY",
        "amount": "-10.00",
        "currency": "eur",
        "transaction_id": "currency-001",
    }

    event = normalize_row(row)

    assert event["currency"] == "EUR"
    assert event["raw"]["currency"] == "eur"


def test_invalid_source_currency_is_rejected_at_ingestion() -> None:
    row = {
        "date": "2026-01-01",
        "type": "BUY",
        "amount": "-10.00",
        "currency": "EURO",
        "transaction_id": "currency-002",
    }

    try:
        normalize_row(row)
    except ValueError as exc:
        assert "currency" in str(exc)
    else:
        raise AssertionError("invalid source currency was accepted")


def test_explicit_event_timestamp_requires_timezone() -> None:
    row = {
        "date": "2026-01-01",
        "event_timestamp": "2026-01-01T14:30:00Z",
        "type": "BUY",
        "amount": "-10.00",
        "currency": "EUR",
        "transaction_id": "timestamp-001",
    }

    assert normalize_row(row)["event_timestamp"] == row["event_timestamp"]


def test_naive_event_timestamp_is_not_silently_interpreted() -> None:
    row = {
        "date": "2026-01-01",
        "event_timestamp": "2026-01-01T14:30:00",
        "type": "BUY",
        "amount": "-10.00",
        "currency": "EUR",
        "transaction_id": "timestamp-002",
    }

    try:
        normalize_row(row)
    except ValueError as exc:
        assert "timezone" in str(exc)
    else:
        raise AssertionError("naive timestamp was accepted")


def test_numeric_fidelity_rejects_unexpected_normalization_change() -> None:
    with pytest.raises(ValueError, match="normalization mismatch"):
        _assert_numeric_fidelity(
            {"amount": "-10.00"},
            {"net_amount": Decimal("-10.01")},
            "BUY",
        )


def test_duplicate_transaction_id_is_rejected() -> None:
    lines = FIXTURE.read_text().splitlines()
    duplicate_content = "\n".join([lines[0], lines[1], lines[1]]) + "\n"

    with pytest.raises(ValueError, match="Duplicate transaction_id"):
        parse_csv(duplicate_content)


def test_missing_transaction_id_is_preserved() -> None:
    lines = FIXTURE.read_text().splitlines()
    fields = lines[0].split(",")
    values = lines[1].split(",")
    values[fields.index("transaction_id")] = ""
    source_content = "\n".join([lines[0], ",".join(values)]) + "\n"

    events = parse_csv(source_content)

    assert events[0]["source_transaction_id"] == ""


def test_extra_csv_columns_are_rejected() -> None:
    lines = FIXTURE.read_text().splitlines()
    malformed_content = "\n".join(
        [lines[0], lines[1] + ",unexpected-extra-value"]
    ) + "\n"

    with pytest.raises(ValueError, match="Unexpected extra CSV columns"):
        parse_csv(malformed_content)


def test_missing_required_csv_value_is_rejected() -> None:
    lines = FIXTURE.read_text().splitlines()
    values_without_transaction_id = lines[1].split(",")[:-1]
    malformed_content = "\n".join(
        [lines[0], ",".join(values_without_transaction_id)]
    ) + "\n"

    with pytest.raises(ValueError, match="Missing required CSV values"):
        parse_csv(malformed_content)
