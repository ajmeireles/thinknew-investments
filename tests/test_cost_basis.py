from datetime import date
from decimal import Decimal

import pytest

from investment_ledger.cost_basis import (
    CostBasisLot,
    FifoCostBasis,
    resolve_cost_basis_method,
)


def _lot(
    lot_id: str,
    acquired_on: date,
    quantity: str,
    unit_cost: str,
    sequence: int,
) -> CostBasisLot:
    return CostBasisLot(
        lot_id=lot_id,
        acquired_on=acquired_on,
        quantity=Decimal(quantity),
        unit_cost=Decimal(unit_cost),
        currency="EUR",
        sequence=sequence,
    )


def test_fifo_consumes_oldest_lots_first_and_supports_partial_lots() -> None:
    lots = (
        _lot("lot-new", date(2026, 2, 1), "3", "12.00", 2),
        _lot("lot-old", date(2026, 1, 10), "5", "10.00", 1),
    )

    result = FifoCostBasis().allocate(
        lots,
        quantity=Decimal("6"),
        currency="EUR",
    )

    assert result.method == "FIFO"
    assert [(a.lot_id, a.quantity, a.cost_basis) for a in result.allocations] == [
        ("lot-old", Decimal("5"), Decimal("50.00")),
        ("lot-new", Decimal("1"), Decimal("12.00")),
    ]
    assert [(lot.lot_id, lot.quantity) for lot in result.remaining_lots] == [
        ("lot-new", Decimal("2"))
    ]


def test_fifo_rejects_insufficient_inventory() -> None:
    with pytest.raises(ValueError, match="insufficient inventory"):
        FifoCostBasis().allocate(
            (_lot("lot-1", date(2026, 1, 1), "1", "10", 1),),
            quantity=Decimal("2"),
            currency="EUR",
        )


def test_method_resolution_keeps_future_methods_open() -> None:
    assert resolve_cost_basis_method("fifo").method_code == "FIFO"
    with pytest.raises(ValueError, match="not implemented"):
        resolve_cost_basis_method("LIFO")
