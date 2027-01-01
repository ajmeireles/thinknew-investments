from decimal import Decimal

from investment_ledger.importers.trade_republic import normalize_row


def test_trade_republic_interest_on_cash_balance_is_explicit():
    event = normalize_row(
        {
            "date": "2024-07-01",
            "type": "INTEREST_PAYMENT",
            "category": "CASH",
            "amount": "7.880000",
            "tax": "0.00",
            "currency": "EUR",
            "transaction_id": "interest-cash-001",
        }
    )

    assert event["event_type"] == "INTEREST"
    assert event["event_subtype"] == "CASH_BALANCE_INTEREST"
    assert event["instrument_isin"] is None
    assert event["quantity"] is None
    assert event["gross_amount"] == Decimal("7.880000")
    assert event["net_amount"] == Decimal("7.880000")
    assert event["source_withholding_amount"] == Decimal("0.00")
    assert event["tax_status"] == "CONFIRMED_ZERO"


def test_trade_republic_cash_interest_without_tax_stays_unknown():
    event = normalize_row(
        {
            "date": "2026-09-01",
            "type": "INTEREST_PAYMENT",
            "category": "CASH",
            "amount": "22.940000",
            "tax": "",
            "currency": "EUR",
            "transaction_id": "interest-cash-002",
        }
    )

    assert event["event_subtype"] == "CASH_BALANCE_INTEREST"
    assert event["gross_amount"] is None
    assert event["net_amount"] == Decimal("22.940000")
    assert event["source_withholding_amount"] is None
    assert event["tax_status"] == "UNKNOWN"
