from decimal import Decimal
from pathlib import Path

from investment_ledger.importers.trade_republic import parse_csv
from investment_ledger.ledger_records import build_ledger_records


FIXTURE = Path(__file__).parent / "fixtures" / "trade_republic_minimal.csv"


def test_adapter_links_source_event_and_tax_payloads():
    events = parse_csv(FIXTURE.read_text())
    records = build_ledger_records(
        events,
        portfolio_id="portfolio-001",
        source_document_id="document-001",
    )

    assert len(records) == 10
    first = records[0]
    assert first["source_record"]["row_number"] == 1
    assert first["source_record"]["source_document_id"] == "document-001"
    assert first["financial_event"]["portfolio_id"] == "portfolio-001"
    assert first["financial_event"]["source_record_key"] == "document-001:1"
    assert first["financial_event"]["quantity"] == Decimal(2)
    assert first["financial_event"]["event_timestamp"] == "2026-01-01T10:00:00+00:00"
    assert first["financial_event"]["fx_rate_timestamp"] is None
    assert first["tax_records"] == []

    dividend = records[2]
    assert dividend["financial_event"]["event_type"] == "DIVIDEND"
    assert dividend["tax_records"][0]["tax_kind"] == "SOURCE_WITHHOLDING"
    assert dividend["tax_records"][0]["amount"] == Decimal("2.86")

    interest = records[3]
    assert interest["tax_records"][0]["status"] == "CONFIRMED"
    assert interest["tax_records"][0]["amount"] == Decimal(0)


def test_adapter_retains_unknown_tax_as_unknown():
    event = {
        "source_transaction_id": "dividend-unknown",
        "event_type": "DIVIDEND",
        "date": "2026-01-01",
        "currency": "EUR",
        "tax_status": "UNKNOWN",
        "raw": {"type": "DIVIDEND", "tax": ""},
        "raw_numeric_fields": {},
    }

    records = build_ledger_records(
        [event],
        portfolio_id="portfolio-001",
        source_document_id="document-001",
    )

    assert records[0]["tax_records"][0]["status"] == "UNKNOWN"
    assert records[0]["tax_records"][0]["amount"] is None


def test_adapter_rejects_empty_scope_identifiers():
    event = {"event_type": "CASH_DEPOSIT"}

    try:
        build_ledger_records(
            [event],
            portfolio_id="",
            source_document_id="document-001",
        )
    except ValueError as exc:
        assert "portfolio_id" in str(exc)
    else:
        raise AssertionError("Expected empty portfolio_id to be rejected")


def test_adapter_preserves_transfer_lineage_fields():
    event = {
        "event_type": "TRANSFER_OUT",
        "transfer_lineage_id": "transfer-001",
        "transfer_role": "TRANSFER_OUT",
        "date": "2026-01-01",
        "quantity": Decimal(1),
        "currency": "EUR",
    }

    records = build_ledger_records(
        [event],
        portfolio_id="portfolio-001",
        source_document_id="document-001",
    )

    assert records[0]["financial_event"]["transfer_lineage_id"] == "transfer-001"
    assert records[0]["financial_event"]["transfer_role"] == "TRANSFER_OUT"
