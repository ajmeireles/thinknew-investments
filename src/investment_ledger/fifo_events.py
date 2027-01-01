"""Build explicit FIFO inputs from normalized financial events."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from investment_ledger.cost_basis import (
    CostBasisLot,
    CostBasisPoolKey,
    CostBasisResult,
    CostBasisStrategy,
)


def acquisition_lots_from_events(
    events: list[dict[str, Any]],
    *,
    pool_key: CostBasisPoolKey,
    instrument_isin: str,
    currency: str,
) -> tuple[CostBasisLot, ...]:
    """Build FIFO acquisition lots from BUY events for one explicit instrument pool.

    Technical migrations are deliberately rejected until their transfer lineage
    is available. Treating a migration as a new acquisition would distort FIFO.
    """
    lots: list[CostBasisLot] = []
    for sequence, event in enumerate(events, start=1):
        if event.get("instrument_isin") != instrument_isin:
            continue
        event_type = event.get("event_type")
        if event_type == "TECHNICAL_MIGRATION":
            raise ValueError(
                "technical migration requires transfer lineage before FIFO"
            )
        if event_type != "BUY":
            continue

        if event.get("currency") is not None and event["currency"] != currency:
            raise ValueError("BUY event currency differs from FIFO pool currency")

        event_date = event.get("date")
        quantity = event.get("quantity")
        unit_cost = event.get("unit_price")
        if not isinstance(event_date, str) or not event_date:
            raise ValueError("BUY event requires an acquisition date")
        if not isinstance(quantity, Decimal) or quantity <= 0:
            raise ValueError("BUY event requires a positive Decimal quantity")
        if not isinstance(unit_cost, Decimal) or unit_cost < 0:
            raise ValueError("BUY event requires a non-negative Decimal unit price")

        source_id = event.get("source_transaction_id")
        lot_id = str(source_id or f"event-{sequence}")
        lots.append(
            CostBasisLot(
                lot_id=lot_id,
                acquired_on=date.fromisoformat(event_date),
                quantity=quantity,
                unit_cost=unit_cost,
                currency=currency,
                pool_key=pool_key,
                sequence=sequence,
            )
        )

    return tuple(lots)


def allocate_sell_event(
    strategy: CostBasisStrategy,
    lots: tuple[CostBasisLot, ...],
    event: dict[str, Any],
    *,
    pool_key: CostBasisPoolKey,
    currency: str,
) -> CostBasisResult:
    """Allocate one normalized SELL event against the explicit FIFO pool."""
    if event.get("event_type") != "SELL":
        raise ValueError("FIFO allocation requires a SELL event")
    if event.get("currency") is not None and event["currency"] != currency:
        raise ValueError("SELL event currency differs from FIFO pool currency")
    quantity = event.get("quantity")
    if not isinstance(quantity, Decimal) or quantity == 0:
        raise ValueError("SELL event requires a non-zero Decimal quantity")

    return strategy.allocate(
        lots,
        quantity=abs(quantity),
        currency=currency,
        pool_key=pool_key,
    )
