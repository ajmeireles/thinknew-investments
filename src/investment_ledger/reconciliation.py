"""Reconciliation summaries for normalized financial events."""

from __future__ import annotations

from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any

from investment_ledger.ledger_records import TAX_RELEVANT_EVENT_TYPES


SUM_FIELDS = (
    "gross_amount",
    "net_amount",
    "fee_amount",
    "source_withholding_amount",
)


def summarize_events(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Return a deterministic summary without changing or persisting events."""
    totals = {field: Decimal(0) for field in SUM_FIELDS}
    event_types = Counter()
    tax_statuses = Counter()

    for event in events:
        event_types[event.get("event_type", "UNKNOWN")] += 1
        tax_statuses[event.get("tax_status", "UNKNOWN")] += 1
        for field in SUM_FIELDS:
            value = event.get(field)
            if value is not None:
                totals[field] += value

    return {
        "event_count": len(events),
        "event_type_counts": dict(sorted(event_types.items())),
        "tax_status_counts": dict(sorted(tax_statuses.items())),
        "technical_migration_count": event_types.get("TECHNICAL_MIGRATION", 0),
        "totals": totals,
    }


def reconcile_events(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a movement-level reconciliation report.

    The report intentionally describes movements found in the source document.
    It does not represent an account balance unless opening and closing balances
    are supplied separately by the source.
    """
    cash_by_currency: defaultdict[str, Decimal] = defaultdict(Decimal)
    quantity_by_instrument: defaultdict[str, Decimal] = defaultdict(Decimal)
    migration_quantity_by_instrument: defaultdict[str, Decimal] = defaultdict(Decimal)
    unknown_tax_events = 0

    for event in events:
        currency = event.get("currency")
        net_amount = event.get("net_amount")
        if currency and net_amount is not None:
            cash_by_currency[currency] += net_amount

        instrument = event.get("instrument_isin")
        quantity = event.get("quantity")
        if instrument and quantity is not None:
            quantity_by_instrument[instrument] += quantity
            if event.get("event_type") == "TECHNICAL_MIGRATION":
                migration_quantity_by_instrument[instrument] += quantity

        if (
            event.get("event_type") in TAX_RELEVANT_EVENT_TYPES
            and event.get("tax_status", "UNKNOWN") == "UNKNOWN"
        ):
            unknown_tax_events += 1

    return {
        "event_count": len(events),
        "cash_movement_by_currency": dict(sorted(cash_by_currency.items())),
        "quantity_movement_by_instrument": dict(
            sorted(quantity_by_instrument.items())
        ),
        "technical_migration_quantity_by_instrument": dict(
            sorted(migration_quantity_by_instrument.items())
        ),
        "unknown_tax_event_count": unknown_tax_events,
    }
