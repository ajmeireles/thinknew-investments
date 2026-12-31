"""Build validated Stock Events transaction payloads without network calls.

The canonical ledger remains the source of truth. This module only translates
the subset whose semantics are explicit in the Stock Events OpenAPI contract.
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any


SUPPORTED_EVENT_TYPES = {
    "BUY",
    "SELL",
    "CASH_DEPOSIT",
    "CASH_WITHDRAWAL",
    "CASH_TRANSFER_IN",
    "CASH_TRANSFER_OUT",
}
REVIEW_REQUIRED_EVENT_TYPES = {
    "DIVIDEND",
    "INTEREST",
    "OTHER_INCOME",
    "TECHNICAL_MIGRATION",
}


def _require(value: Any, field: str) -> Any:
    if value is None or value == "":
        raise ValueError(f"{field} is required for Stock Events mapping")
    return value


def _positive_amount(value: Decimal | None, field: str) -> Decimal:
    amount = _require(value, field)
    if amount <= 0:
        raise ValueError(f"{field} must be positive for Stock Events mapping")
    return amount


def _cash_symbol(currency: str) -> str:
    normalized = currency.upper()
    if len(normalized) != 3 or not normalized.isalpha():
        raise ValueError(f"Invalid ISO currency for Stock Events cash: {currency!r}")
    return f"CASH_{normalized}"


def _date(value: str | None) -> str:
    return _require(value, "trade_date")


def _trade_payload(
    event: Mapping[str, Any],
    *,
    watchlist_id: str,
    symbol_map: Mapping[str, str],
) -> dict[str, Any]:
    event_type = event["event_type"]
    isin = _require(event.get("instrument_isin"), "instrument_isin")
    symbol = _require(symbol_map.get(isin), f"symbol mapping for {isin}")
    quantity = _positive_amount(event.get("quantity"), "quantity")
    unit_price = _positive_amount(event.get("unit_price"), "unit_price")
    currency = _require(event.get("currency"), "currency")
    fee = event.get("fee_amount") or Decimal(0)
    if fee < 0:
        raise ValueError("fee_amount must not be negative")

    return {
        "watchlistId": _require(watchlist_id, "watchlist_id"),
        "symbol": symbol,
        "date": f"{_date(event.get('trade_date'))}T00:00:00Z",
        "change": quantity if event_type == "BUY" else -quantity,
        "price": unit_price,
        "priceCurrency": currency,
        "toCash": True,
        "feesAmount": fee,
        "feesPercent": Decimal(0),
        "feesCurrency": currency,
        "type": "DEFAULT",
        "notes": f"Canonical ledger event {event.get('source_transaction_id') or ''}".strip(),
    }


def _cash_payload(
    event: Mapping[str, Any],
    *,
    watchlist_id: str,
) -> dict[str, Any]:
    amount = _positive_amount(event.get("net_amount"), "net_amount")
    currency = _require(event.get("currency"), "currency")
    event_type = event["event_type"]
    is_deposit = event_type in {"CASH_DEPOSIT", "CASH_TRANSFER_IN"}

    return {
        "watchlistId": _require(watchlist_id, "watchlist_id"),
        "symbol": _cash_symbol(currency),
        "date": f"{_date(event.get('value_date'))}T00:00:00Z",
        "change": 1 if is_deposit else -1,
        "price": amount,
        "priceCurrency": currency,
        "toCash": True,
        "feesAmount": Decimal(0),
        "feesPercent": Decimal(0),
        "type": "DEFAULT",
        "notes": f"Canonical ledger event {event.get('source_transaction_id') or ''}".strip(),
    }


def build_stock_events_transaction(
    event: Mapping[str, Any],
    *,
    watchlist_id: str,
    symbol_map: Mapping[str, str],
) -> dict[str, Any]:
    """Build one API request body, or reject an unqualified event type.

    Decimal values are deliberately retained. An HTTP adapter must choose an
    explicit JSON numeric policy and must not silently convert them to float.
    """
    event_type = event.get("event_type")
    if event_type in {"BUY", "SELL"}:
        return _trade_payload(
            event,
            watchlist_id=watchlist_id,
            symbol_map=symbol_map,
        )
    if event_type in {
        "CASH_DEPOSIT",
        "CASH_WITHDRAWAL",
        "CASH_TRANSFER_IN",
        "CASH_TRANSFER_OUT",
    }:
        return _cash_payload(event, watchlist_id=watchlist_id)
    if event_type in REVIEW_REQUIRED_EVENT_TYPES:
        raise ValueError(
            f"{event_type} requires provider-specific qualification before "
            "Stock Events upload"
        )
    raise ValueError(f"Unsupported event type for Stock Events: {event_type!r}")
