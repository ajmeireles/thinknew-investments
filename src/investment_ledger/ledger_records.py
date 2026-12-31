"""Build persistence-ready records from normalized broker events."""

from __future__ import annotations

from typing import Any


TAX_RELEVANT_EVENT_TYPES = {"DIVIDEND", "INTEREST", "OTHER_INCOME"}


def build_ledger_records(
    events: list[dict[str, Any]],
    *,
    portfolio_id: str,
    source_document_id: str,
) -> list[dict[str, Any]]:
    """Build auditable source, event, and tax payloads without writing to a database.

    The database UUIDs are intentionally resolved by the future persistence layer.
    Each payload carries the source document and row number needed to establish
    the foreign-key chain transactionally.
    """
    if not portfolio_id.strip():
        raise ValueError("portfolio_id must not be empty")
    if not source_document_id.strip():
        raise ValueError("source_document_id must not be empty")

    records: list[dict[str, Any]] = []
    for row_number, event in enumerate(events, start=1):
        source_record_key = f"{source_document_id}:{row_number}"
        source_record = {
            "source_document_id": source_document_id,
            "row_number": row_number,
            "source_transaction_id": event.get("source_transaction_id"),
            "raw_row": event.get("raw", {}),
            "raw_numeric_fields": event.get("raw_numeric_fields", {}),
            "normalization_status": "NORMALIZED",
            "normalization_warnings": [],
        }

        financial_event = {
            "portfolio_id": portfolio_id,
            "source_record_key": source_record_key,
            "source_transaction_id": event.get("source_transaction_id"),
            "event_type": event.get("event_type", "UNKNOWN"),
            "event_subtype": event.get("event_subtype"),
            "transfer_lineage_id": event.get("transfer_lineage_id"),
            "transfer_role": event.get("transfer_role"),
            "status": "POSTED",
            "trade_date": event.get("date"),
            "value_date": event.get("date"),
            "settlement_date": event.get("date"),
            "event_timestamp": event.get("event_timestamp"),
            "instrument_isin": event.get("instrument_isin"),
            "instrument_name": event.get("instrument_name"),
            "quantity": event.get("quantity"),
            "unit_price": event.get("unit_price"),
            "gross_amount": event.get("gross_amount"),
            "fee_amount": event.get("fee_amount"),
            "source_withholding_amount": event.get("source_withholding_amount"),
            "net_amount": event.get("net_amount"),
            "currency": event.get("currency"),
            "original_amount": event.get("original_amount"),
            "original_currency": event.get("original_currency"),
            "fx_rate": event.get("fx_rate"),
            "fx_rate_source": event.get("fx_rate_source"),
            "fx_rate_timestamp": event.get("fx_rate_timestamp"),
            "raw_numeric_fields": event.get("raw_numeric_fields", {}),
            "normalization_warnings": [],
        }

        tax_records = []
        source_tax = event.get("source_withholding_amount")
        event_type = event.get("event_type")
        if source_tax is not None:
            tax_records.append(
                {
                    "financial_event_key": source_record_key,
                    "tax_kind": "SOURCE_WITHHOLDING",
                    "jurisdiction": None,
                    "amount": source_tax,
                    "rate": None,
                    "status": "CONFIRMED",
                    "evidence": "source_field:tax",
                    "rule_version": None,
                }
            )
        elif (
            event_type in TAX_RELEVANT_EVENT_TYPES
            and event.get("tax_status") == "UNKNOWN"
        ):
            tax_records.append(
                {
                    "financial_event_key": source_record_key,
                    "tax_kind": "SOURCE_WITHHOLDING",
                    "jurisdiction": None,
                    "amount": None,
                    "rate": None,
                    "status": "UNKNOWN",
                    "evidence": "source_field:tax_missing",
                    "rule_version": None,
                }
            )

        records.append(
            {
                "source_record": source_record,
                "financial_event": financial_event,
                "tax_records": tax_records,
            }
        )

    return records
