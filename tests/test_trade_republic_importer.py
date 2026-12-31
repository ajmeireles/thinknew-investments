from pathlib import Path

from investment_ledger.importers.trade_republic import parse_csv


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
    assert buy["quantity"] == 2
    assert buy["net_amount"] == -201
    assert buy["fee_amount"] == 1

    assert dividend["quantity"] is None
    assert dividend["net_amount"] == 7.14
    assert dividend["source_withholding_amount"] == 2.86
    assert dividend["gross_amount"] == 10
    assert dividend["tax_status"] == "CONFIRMED_WITHHOLDING"

    assert interest["tax_status"] == "CONFIRMED_ZERO"


def test_migration_rows_remain_auditable():
    events = parse_csv(FIXTURE.read_text())
    migration = events[4:6]

    assert all(event["event_type"] == "TECHNICAL_MIGRATION" for event in migration)
    assert [event["quantity"] for event in migration] == [-2, 2]
    assert all(event["raw"]["description"] == "" for event in migration)
