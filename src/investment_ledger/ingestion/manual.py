"""Manual financial event adapter.

Manual entries use the same normalized event shape as broker adapters and are
kept auditable through an explicit entry identifier and raw input fields.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from investment_ledger.currency import (
    normalize_currency_code,
    validate_event_currency_context,
)
from investment_ledger.numeric import (
    PT_PORTUGAL,
    NumberFormatProfile,
    parse_exact_decimal,
)

from investment_ledger.temporal import UTC_TEMPORAL, parse_local_date


MANUAL_EVENT_TYPES = {
    "BUY",
    "SELL",
    "DIVIDEND",
    "INTEREST",
    "OTHER_INCOME",
    "CASH_DEPOSIT",
    "CASH_WITHDRAWAL",
}


def _required(entry: Mapping[str, Any], field: str) -> Any:
    value = entry.get(field)
    if value is None or value == "":
        raise ValueError(f"manual entry requires {field}")
    return value


class ManualEntryAdapter:
    source_code = "manual"
    source_kind = "MANUAL_ENTRY"
    adapter_version = "1.0"

    def __init__(self, *, number_format: NumberFormatProfile = PT_PORTUGAL):
        self.number_format = number_format

    def _decimal(
        self,
        entry: Mapping[str, Any],
        field: str,
    ):
        parsed = parse_exact_decimal(
            entry.get(field),
            profile=self.number_format,
            field=f"manual entry {field}",
        )
        return parsed.value if parsed is not None else None

    def normalize(
        self,
        source: Mapping[str, Any] | list[Mapping[str, Any]],
    ) -> list[dict[str, Any]]:
        entries = source if isinstance(source, list) else [source]
        normalized: list[dict[str, Any]] = []

        for entry in entries:
            event_type = _required(entry, "event_type")
            if event_type not in MANUAL_EVENT_TYPES:
                raise ValueError(f"unsupported manual event type: {event_type}")
            entry_id = str(_required(entry, "entry_id"))
            date = parse_local_date(
                str(_required(entry, "date")), profile=UTC_TEMPORAL, field="manual entry date"
            ).iso_date
            currency = normalize_currency_code(
                str(_required(entry, "currency"))
            )

            numeric_fields = (
                "quantity",
                "unit_price",
                "gross_amount",
                "net_amount",
                "source_withholding_amount",
                "fee_amount",
                "original_amount",
                "fx_rate",
            )
            decimals = {
                field: self._decimal(entry, field) for field in numeric_fields
            }
            raw_numeric_fields = {
                field: str(entry[field])
                for field in numeric_fields
                if field in entry and entry[field] not in (None, "")
            }

            original_currency = normalize_currency_code(
                entry.get("original_currency"),
                field="original_currency",
            )
            event_currency, original_currency = validate_event_currency_context(
                currency=currency,
                original_currency=original_currency,
                original_amount=decimals["original_amount"],
                fx_rate=decimals["fx_rate"],
            )

            normalized.append(
                {
                    "source_transaction_id": entry_id,
                    "event_type": event_type,
                    "date": date,
                    "currency": event_currency,
                    "instrument_isin": entry.get("instrument_isin"),
                    "instrument_name": entry.get("instrument_name"),
                    **decimals,
                    "original_currency": original_currency,
                    "tax_status": (
                        "CONFIRMED_WITHHOLDING"
                        if decimals["source_withholding_amount"] is not None
                        else "UNKNOWN"
                    ),
                    "raw_numeric_fields": raw_numeric_fields,
                    "raw": dict(entry),
                }
            )

        return normalized
