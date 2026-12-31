"""Orchestrate a deterministic FIFO calculation from normalized events."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

from investment_ledger.calculation_runs import (
    CalculationRunMetadata,
    build_calculation_run_snapshot,
)
from investment_ledger.cost_basis import (
    CostBasisLot,
    CostBasisPoolKey,
    CostBasisStrategy,
)
from investment_ledger.fifo_events import acquisition_lots_from_events, allocate_sell_event


def build_fifo_calculation_snapshot(
    events: list[dict[str, Any]],
    *,
    metadata: CalculationRunMetadata,
    strategy: CostBasisStrategy,
    pool_key: CostBasisPoolKey,
    instrument_isin: str,
    currency: str,
) -> dict[str, Any]:
    """Run BUY/SELL events in order and return one auditable FIFO snapshot.

    This deliberately supports only BUY and SELL in this vertical slice.
    Transfers must first be resolved through explicit transfer lineage so that
    the caller cannot silently treat a custody transfer as a new acquisition.
    """
    relevant = [
        event
        for event in events
        if event.get("instrument_isin") == instrument_isin
    ]
    if not relevant:
        raise ValueError("FIFO calculation requires events for the instrument")

    ordered: list[tuple[int, dict[str, Any], date]] = []
    for position, event in enumerate(relevant):
        raw_date = event.get("date")
        if not isinstance(raw_date, str) or not raw_date:
            raise ValueError("FIFO event requires a date")
        try:
            event_date = date.fromisoformat(raw_date)
        except ValueError as exc:
            raise ValueError("FIFO event date is invalid") from exc
        ordered.append((position, event, event_date))

    ordered.sort(key=lambda item: (item[2], item[0]))
    lots: tuple[CostBasisLot, ...] = ()
    input_event_ids: list[str] = []
    allocations = []

    for sequence, event, _event_date in ordered:
        source_id = event.get("source_transaction_id") or event.get("event_id")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError("FIFO event requires a source identifier")
        input_event_ids.append(source_id)

        event_type = event.get("event_type")
        if event_type == "BUY":
            new_lots = acquisition_lots_from_events(
                [event],
                pool_key=pool_key,
                instrument_isin=instrument_isin,
                currency=currency,
            )
            lots = lots + tuple(
                replace(lot, sequence=sequence + 1) for lot in new_lots
            )
        elif event_type == "SELL":
            result = allocate_sell_event(
                strategy,
                lots,
                event,
                pool_key=pool_key,
                currency=currency,
            )
            allocations.append((source_id, result))
            lots = result.remaining_lots
        else:
            raise ValueError(
                "unsupported event type for FIFO calculation: "
                f"{event_type!r}"
            )

    return build_calculation_run_snapshot(
        metadata,
        input_event_ids=tuple(input_event_ids),
        allocations=tuple(allocations),
    )
