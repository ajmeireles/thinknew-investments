from decimal import Decimal

import pytest

from investment_ledger.ingestion.contracts import require_source_adapter
from investment_ledger.ingestion.manual import ManualEntryAdapter
from investment_ledger.ingestion.trade_republic import TradeRepublicAdapter
from investment_ledger.importers.trade_republic import normalize_row
from investment_ledger.numeric import EN_US


def test_manual_entry_normalizes_to_source_independent_event():
    event = ManualEntryAdapter().normalize(
        {
            "entry_id": "manual-001",
            "event_type": "DIVIDEND",
            "date": "2026-12-10",
            "currency": "eur",
            "instrument_isin": "PTSON0AM0001",
            "gross_amount": "10.000.000,000000000001",
            "source_withholding_amount": "1.500.000,000000000000",
            "net_amount": "8.500.000,000000000001",
            "notes": "Manual confirmation",
        }
    )[0]

    assert event["source_transaction_id"] == "manual-001"
    assert event["currency"] == "EUR"
    assert event["gross_amount"] == Decimal("10000000.000000000001")
    assert event["source_withholding_amount"] == Decimal("1500000.000000000000")
    assert event["raw_numeric_fields"]["gross_amount"] == "10.000.000,000000000001"


def test_manual_entry_supports_another_explicit_locale():
    event = ManualEntryAdapter(number_format=EN_US).normalize(
        {
            "entry_id": "manual-us-001",
            "event_type": "CASH_DEPOSIT",
            "date": "2026-12-10",
            "currency": "USD",
            "net_amount": "1,234.56",
        }
    )[0]

    assert event["net_amount"] == Decimal("1234.56")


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
    assert adapter.adapter_version == "1.0"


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


def test_manual_entry_rejects_invalid_currency() -> None:
    with pytest.raises(ValueError, match="currency"):
        ManualEntryAdapter().normalize(
            {
                "entry_id": "manual-004",
                "event_type": "CASH_DEPOSIT",
                "date": "2026-12-10",
                "currency": "EURO",
            }
        )


def test_manual_entry_requires_complete_fx_context() -> None:
    with pytest.raises(ValueError, match="original_amount"):
        ManualEntryAdapter().normalize(
            {
                "entry_id": "manual-005",
                "event_type": "CASH_DEPOSIT",
                "date": "2026-12-10",
                "currency": "EUR",
                "original_currency": "USD",
                "fx_rate": "0,9",
            }
        )


def test_trade_republic_preserves_explicit_transfer_lineage():
    event = normalize_row(
        {
            "date": "2026-12-10",
            "type": "TRANSFER_OUT",
            "amount": "-10",
            "currency": "EUR",
            "transaction_id": "transfer-out-001",
            "transfer_lineage_id": "transfer-001",
            "transfer_role": "TRANSFER_OUT",
        }
    )

    assert event["transfer_lineage_id"] == "transfer-001"
    assert event["transfer_role"] == "TRANSFER_OUT"


def test_trade_republic_rejects_incomplete_transfer_lineage():
    with pytest.raises(ValueError, match="provided together"):
        normalize_row(
            {
                "date": "2026-12-10",
                "type": "TRANSFER_OUT",
                "amount": "-10",
                "currency": "EUR",
                "transaction_id": "transfer-out-001",
                "transfer_lineage_id": "transfer-001",
            }
        )


@pytest.mark.parametrize("invalid_date", ["2026-02-30", "not-a-date", "2026-12-10T12:00:00"])
def test_manual_entry_rejects_invalid_date(invalid_date):
    with pytest.raises(ValueError, match="invalid local date"):
        ManualEntryAdapter().normalize(
            {
                "entry_id": "manual-invalid-date",
                "event_type": "CASH_DEPOSIT",
                "date": invalid_date,
                "currency": "EUR",
                "net_amount": "10",
            }
        )
