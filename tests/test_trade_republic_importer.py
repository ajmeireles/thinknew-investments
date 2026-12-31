from decimal import Decimal
from pathlib import Path

from investment_ledger.importers.trade_republic import normalize_row, parse_csv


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
