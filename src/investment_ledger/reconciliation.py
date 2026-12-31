"""Reconciliation summaries for normalized financial events."""

from __future__ import annotations

from collections import Counter
from decimal import Decimal
from typing import Any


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
