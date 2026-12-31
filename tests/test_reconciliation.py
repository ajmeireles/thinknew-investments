from decimal import Decimal
from pathlib import Path

from investment_ledger.importers.trade_republic import parse_csv
from investment_ledger.reconciliation import reconcile_events, summarize_events


FIXTURE = Path(__file__).parent / "fixtures" / "trade_republic_minimal.csv"


def test_reconciliation_summary_preserves_event_categories_and_totals():
    events = parse_csv(FIXTURE.read_text())
    summary = summarize_events(events)

    assert summary["event_count"] == 10
    assert summary["event_type_counts"] == {
        "BUY": 1,
        "CASH_DEPOSIT": 1,
        "CASH_TRANSFER_IN": 1,
        "CASH_WITHDRAWAL": 1,
        "DIVIDEND": 1,
        "INTEREST": 1,
        "OTHER_INCOME": 1,
        "SELL": 1,
        "TECHNICAL_MIGRATION": 2,
    }
    assert summary["tax_status_counts"] == {
        "CONFIRMED_WITHHOLDING": 1,
        "CONFIRMED_ZERO": 1,
        "UNKNOWN": 8,
    }
    assert summary["technical_migration_count"] == 2
    assert summary["totals"] == {
        "gross_amount": Decimal("11.25"),
        "net_amount": Decimal("616.39"),
        "fee_amount": Decimal(2),
        "source_withholding_amount": Decimal("2.86"),
    }


def test_movement_reconciliation_separates_cash_quantities_and_tax_gaps():
    events = parse_csv(FIXTURE.read_text())
    report = reconcile_events(events)

    assert report["event_count"] == 10
    assert report["cash_movement_by_currency"] == {
        "EUR": Decimal("616.39")
    }
    assert report["quantity_movement_by_instrument"] == {
        "IE000TEST001": Decimal(1)
    }
    assert report["technical_migration_quantity_by_instrument"] == {
        "IE000TEST001": Decimal(0)
    }
    assert report["unknown_tax_event_count"] == 1


def test_reconciliation_matches_optional_opening_and_closing_cash():
    events = parse_csv(FIXTURE.read_text())
    report = reconcile_events(
        events,
        opening_cash_by_currency={"EUR": Decimal("1000.00")},
        closing_cash_by_currency={"EUR": Decimal("1616.39")},
    )

    assert report["cash_balance_checks"]["EUR"] == {
        "opening": Decimal("1000.00"),
        "movement": Decimal("616.39"),
        "expected_closing": Decimal("1616.39"),
        "actual_closing": Decimal("1616.39"),
        "difference": Decimal(0),
        "status": "MATCH",
    }


def test_reconciliation_marks_balance_mismatch():
    events = parse_csv(FIXTURE.read_text())
    report = reconcile_events(
        events,
        opening_cash_by_currency={"EUR": Decimal("1000.00")},
        closing_cash_by_currency={"EUR": Decimal("1600.00")},
    )

    assert report["cash_balance_checks"]["EUR"]["status"] == "MISMATCH"
    assert report["cash_balance_checks"]["EUR"]["difference"] == Decimal("-16.39")


def test_reconciliation_marks_missing_balances_not_available():
    events = parse_csv(FIXTURE.read_text())
    report = reconcile_events(events)

    assert report["cash_balance_checks"]["EUR"]["status"] == "NOT_AVAILABLE"
