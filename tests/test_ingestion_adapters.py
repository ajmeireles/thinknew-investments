from decimal import Decimal

import pytest

from investment_ledger.ingestion.contracts import require_source_adapter
from investment_ledger.ingestion.manual import ManualEntryAdapter
from investment_ledger.ingestion.trade_republic import TradeRepublicAdapter


def test_manual_entry_normalizes_to_source_independent_event():
    event = ManualEntryAdapter().normalize(
        {
            "entry_id": "manual-001",
            "event_type": "DIVIDEND",
            "date": "2026-12-10",
            "currency": "eur",
            "instrument_isin": "PTSON0AM0001",
            "gross_amount": "10.000000000000000001",
            "source_withholding_amount": "1.500000000000000000",
            "net_amount": "8.500000000000000001",
            "notes": "Manual confirmation",
        }
    )[0]

    assert event["source_transaction_id"] == "manual-001"
    assert event["currency"] == "EUR"
    assert event["gross_amount"] == Decimal("10.000000000000000001")
    assert event["source_withholding_amount"] == Decimal("1.500000000000000000")
    assert event["raw_numeric_fields"]["gross_amount"] == "10.000000000000000001"


def test_manual_entry_rejects_float_values():
    with pytest.raises(TypeError, match="binary float"):
        ManualEntryAdapter().normalize(
            {
                "entry_id": "manual-002",
                "event_type": "CASH_DEPOSIT",
                "date": "2026-12-10",
                "currency": "EUR",
                "net_amount": 10.5,
            }
        )


def test_trade_republic_is_a_source_adapter():
    adapter = require_source_adapter(TradeRepublicAdapter())
    assert adapter.source_code == "trade_republic"
    assert adapter.source_kind == "BROKER_FILE_CSV"


def test_manual_entry_rejects_unknown_event_type():
    with pytest.raises(ValueError, match="unsupported manual event type"):
        ManualEntryAdapter().normalize(
            {
                "entry_id": "manual-003",
                "event_type": "UNKNOWN",
                "date": "2026-12-10",
                "currency": "EUR",
            }
        )
