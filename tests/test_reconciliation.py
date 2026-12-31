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
        "IE000TEST001": Decimal("-1")
    }
    assert report["technical_migration_quantity_by_instrument"] == {
        "IE000TEST001": Decimal("0")
    }
    assert report["unknown_tax_event_count"] == 8
