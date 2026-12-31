"""Trade Republic CSV normalization for the canonical ledger."""

from __future__ import annotations

import csv
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from investment_ledger.currency import normalize_currency_code


EVENT_SUBTYPE_MAP = {
    "REFERRAL": "REFERRAL_BONUS",
    "INTEREST_PAYMENT": "CASH_BALANCE_INTEREST",
}

EVENT_MAP = {
    "BUY": "BUY",
    "SELL": "SELL",
    "DIVIDEND": "DIVIDEND",
    "INTEREST_PAYMENT": "INTEREST",
    "CUSTOMER_INBOUND": "CASH_DEPOSIT",
    "CUSTOMER_OUTBOUND_REQUEST": "CASH_WITHDRAWAL",
    "TRANSFER_INBOUND": "CASH_TRANSFER_IN",
    "TRANSFER_INSTANT_INBOUND": "CASH_TRANSFER_IN",
    "TRANSFER_OUT": "CASH_TRANSFER_OUT",
    "REFERRAL": "OTHER_INCOME",
    "MIGRATION": "TECHNICAL_MIGRATION",
}

REQUIRED_COLUMNS = {"date", "type", "amount", "currency", "transaction_id"}
NUMERIC_SOURCE_COLUMNS = (
    "shares",
    "price",
    "amount",
    "tax",
    "fee",
    "original_amount",
    "fx_rate",
)


def _decimal(value: str | None) -> Decimal | None:
    if value is None or value.strip() == "":
        return None
    try:
        return Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid decimal value: {value!r}") from exc


def _withholding(value: str | None) -> Decimal | None:
    amount = _decimal(value)
    if amount is None:
        return None
    return abs(amount)


def _event_type(row: dict[str, str]) -> str:
    return EVENT_MAP.get(row.get("type", ""), "UNKNOWN")


def _transfer_fields(row: dict[str, str]) -> tuple[str | None, str | None]:
    """Preserve explicit transfer lineage fields when the export provides them."""
    lineage_id = (row.get("transfer_lineage_id") or "").strip() or None
    role = (row.get("transfer_role") or "").strip() or None
    if (lineage_id is None) != (role is None):
        raise ValueError(
            "transfer_lineage_id and transfer_role must be provided together"
        )
    if role not in {None, "TRANSFER_OUT", "TRANSFER_IN"}:
        raise ValueError(f"Unsupported transfer_role: {role!r}")
    return lineage_id, role


def _raw_numeric_fields(row: dict[str, str]) -> dict[str, str]:
    """Retain source numeric text; its scale is part of the audit evidence."""
    return {
        field: row[field]
        for field in NUMERIC_SOURCE_COLUMNS
        if row.get(field) not in (None, "")
    }


def _fx_rate_timestamp(row: dict[str, str]) -> str | None:
    """Keep an explicit source FX timestamp when the export provides one."""
    for field in (
        "fx_rate_timestamp",
        "exchange_rate_timestamp",
        "fx_rate_date",
        "exchange_rate_date",
    ):
        value = row.get(field)
        if value not in (None, ""):
            return value
    return None


def _assert_numeric_fidelity(
    row: dict[str, str],
    result: dict[str, Any],
    event_type: str,
) -> None:
    """Reject any normalization that changes a source decimal unexpectedly."""
    mappings = (
        ("shares", "quantity", False),
        ("price", "unit_price", False),
        ("amount", "net_amount", False),
        ("tax", "source_withholding_amount", True),
        ("fee", "fee_amount", True),
        ("original_amount", "original_amount", False),
        ("fx_rate", "fx_rate", False),
    )
    for source_field, event_field, absolute in mappings:
        raw_value = row.get(source_field)
        if raw_value in (None, ""):
            continue
        # Dividend and interest share counts are eligibility metadata, not holdings.
        if source_field == "shares" and event_type in {"DIVIDEND", "INTEREST"}:
            continue
        expected = _decimal(raw_value)
        if absolute and expected is not None:
            expected = abs(expected)
        if result.get(event_field) != expected:
            raise ValueError(
                f"numeric normalization mismatch for {source_field}: "
                f"source={raw_value!r}, normalized={result.get(event_field)!r}"
            )


def _event_timestamp(row: dict[str, str]) -> str | None:
    """Return only an explicit timezone-aware source timestamp."""
    for field in ("event_timestamp", "timestamp", "datetime"):
        value = row.get(field)
        if value in (None, ""):
            continue
        normalized = value.strip().replace("Z", "+00:00")
        try:
            parsed = datetime.fromisoformat(normalized)
        except ValueError as exc:
            raise ValueError(f"Invalid event timestamp: {value!r}") from exc
        if parsed.tzinfo is None:
            raise ValueError(
                f"Event timestamp requires an explicit timezone: {value!r}"
            )
        return value
    return None


def normalize_row(row: dict[str, str]) -> dict[str, Any]:
    missing = REQUIRED_COLUMNS.difference(row)
    if missing:
        raise ValueError(f"Missing Trade Republic columns: {sorted(missing)}")

    source_type = row.get("type", "")
    event_type = _event_type(row)
    net_amount = _decimal(row.get("amount"))
    source_tax = _withholding(row.get("tax"))
    transfer_lineage_id, transfer_role = _transfer_fields(row)

    result: dict[str, Any] = {
        "source_transaction_id": row.get("transaction_id"),
        "source_type": source_type,
        "source_category": row.get("category") or None,
        "event_type": event_type,
        "event_subtype": EVENT_SUBTYPE_MAP.get(source_type),
        "transfer_lineage_id": transfer_lineage_id,
        "transfer_role": transfer_role,
        "date": row.get("date") or None,
        "event_timestamp": _event_timestamp(row),
        "currency": normalize_currency_code(row.get("currency")),
        "asset_class": row.get("asset_class") or None,
        "instrument_isin": row.get("symbol") or None,
        "instrument_name": row.get("name") or None,
        "quantity": _decimal(row.get("shares")),
        "unit_price": _decimal(row.get("price")),
        "net_amount": net_amount,
        "source_withholding_amount": source_tax,
        "gross_amount": (
            net_amount + source_tax
            if net_amount is not None and source_tax is not None
            else None
        ),
        "fee_amount": _withholding(row.get("fee")),
        "original_amount": _decimal(row.get("original_amount")),
        "original_currency": normalize_currency_code(
            row.get("original_currency"),
            field="original_currency",
        ),
        "fx_rate": _decimal(row.get("fx_rate")),
        "fx_rate_timestamp": _fx_rate_timestamp(row),
        "tax_status": (
            "CONFIRMED_WITHHOLDING"
            if source_tax is not None and source_tax > 0
            else "CONFIRMED_ZERO"
            if row.get("tax") == "0.00"
            else "UNKNOWN"
        ),
        "raw_numeric_fields": _raw_numeric_fields(row),
        "raw": dict(row),
    }

    # Dividend share counts describe eligibility and must not change holdings.
    if event_type in {"DIVIDEND", "INTEREST"}:
        result["quantity"] = None

    _assert_numeric_fidelity(row, result, event_type)
    return result


def parse_csv(content: str) -> list[dict[str, Any]]:
    """Parse and normalize a Trade Republic CSV export."""
    reader = csv.DictReader(io.StringIO(content))
    if reader.fieldnames is None:
        raise ValueError("Trade Republic CSV has no header")

    events: list[dict[str, Any]] = []
    seen_transaction_ids: dict[str, int] = {}
    for row_number, row in enumerate(reader, start=2):
        if None in row:
            raise ValueError(
                f"Unexpected extra CSV columns at Trade Republic row {row_number}"
            )
        missing_required = [
            field for field in REQUIRED_COLUMNS if row.get(field) is None
        ]
        if missing_required:
            raise ValueError(
                f"Missing required CSV values at Trade Republic row "
                f"{row_number}: {sorted(missing_required)}"
            )

        transaction_id = (row.get("transaction_id") or "").strip()
        if transaction_id:
            previous_row = seen_transaction_ids.get(transaction_id)
            if previous_row is not None:
                raise ValueError(
                    f"Duplicate transaction_id {transaction_id!r} at CSV rows "
                    f"{previous_row} and {row_number}"
                )
            seen_transaction_ids[transaction_id] = row_number
        events.append(normalize_row(row))

    return events
