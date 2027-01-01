"""Build deterministic, auditable snapshots of cost-basis calculations."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any

from investment_ledger.cost_basis import CostBasisLot, CostBasisResult


@dataclass(frozen=True)
class CalculationRunMetadata:
    """Immutable metadata that identifies one reproducible calculation."""

    run_id: str
    subject_id: str
    policy_code: str
    policy_version: str
    method_code: str
    period_from: date
    period_to: date


def _decimal_text(value: Decimal) -> str:
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError("calculation values must be Decimal")
    if not value.is_finite():
        raise ValueError("calculation values must be finite")
    return str(value)


def build_calculation_run_snapshot(
    metadata: CalculationRunMetadata,
    *,
    input_event_ids: tuple[str, ...],
    allocations: tuple[tuple[str, CostBasisResult], ...],
    final_lots: tuple[CostBasisLot, ...] | None = None,
) -> dict[str, Any]:
    """Build a JSON-safe calculation snapshot without mutating source records."""
    if not metadata.run_id.strip():
        raise ValueError("run_id is required")
    if not metadata.subject_id.strip():
        raise ValueError("subject_id is required")
    if metadata.period_to < metadata.period_from:
        raise ValueError("calculation period is invalid")
    if not input_event_ids or any(not event_id.strip() for event_id in input_event_ids):
        raise ValueError("calculation requires non-empty input event IDs")
    if len(set(input_event_ids)) != len(input_event_ids):
        raise ValueError("input event IDs must be unique")
    if not allocations:
        raise ValueError("calculation requires at least one allocation result")

    serialized_allocations: list[dict[str, Any]] = []
    operation_states: list[dict[str, Any]] = []

    def serialize_lot(lot: CostBasisLot) -> dict[str, Any]:
        return {
            "pool": lot.pool_key.__dict__.copy(),
            "lot_id": lot.lot_id,
            "acquired_on": lot.acquired_on.isoformat(),
            "quantity": _decimal_text(lot.quantity),
            "unit_cost": _decimal_text(lot.unit_cost),
            "currency": lot.currency,
            "sequence": lot.sequence,
        }

    for disposition_event_id, result in allocations:
        if not disposition_event_id.strip():
            raise ValueError("disposition event ID is required")
        if result.method != metadata.method_code:
            raise ValueError("result method differs from calculation method")
        for allocation in result.allocations:
            serialized_allocations.append(
                {
                    "disposition_event_id": disposition_event_id,
                    "pool": result.pool_key.__dict__.copy(),
                    "lot_id": allocation.lot_id,
                    "quantity": _decimal_text(allocation.quantity),
                    "unit_cost": _decimal_text(allocation.unit_cost),
                    "cost_basis": _decimal_text(allocation.cost_basis),
                }
            )
        operation_states.append(
            {
                "disposition_event_id": disposition_event_id,
                "remaining_lots": [
                    serialize_lot(lot) for lot in result.remaining_lots
                ],
            }
        )

    if final_lots is None:
        if len(allocations) > 1:
            raise ValueError(
                "final_lots is required when multiple allocation results are provided"
            )
        final_lots = allocations[-1][1].remaining_lots

    return {
        "run_id": metadata.run_id,
        "subject_id": metadata.subject_id,
        "policy_code": metadata.policy_code,
        "policy_version": metadata.policy_version,
        "method_code": metadata.method_code,
        "period_from": metadata.period_from.isoformat(),
        "period_to": metadata.period_to.isoformat(),
        "input_event_ids": list(input_event_ids),
        "allocations": serialized_allocations,
        "operation_states": operation_states,
        "remaining_lots": [serialize_lot(lot) for lot in final_lots],
    }
