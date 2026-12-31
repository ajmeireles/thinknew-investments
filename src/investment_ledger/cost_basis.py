"""Extensible cost-basis strategies, starting with FIFO."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol


@dataclass(frozen=True)
class CostBasisPoolKey:
    """The legally relevant inventory boundary for one cost-basis calculation."""

    tenant_id: str
    subject_id: str
    instrument_id: str
    institution_id: str | None
    financial_account_id: str


@dataclass(frozen=True)
class CostBasisLot:
    """An acquisition lot available for later disposition."""

    lot_id: str
    acquired_on: date
    quantity: Decimal
    unit_cost: Decimal
    currency: str
    pool_key: CostBasisPoolKey
    sequence: int = 0


@dataclass(frozen=True)
class CostBasisAllocation:
    """The part of a disposition matched to one acquisition lot."""

    lot_id: str
    quantity: Decimal
    unit_cost: Decimal
    cost_basis: Decimal


@dataclass(frozen=True)
class CostBasisResult:
    """Auditable result of consuming lots for one disposition."""

    method: str
    pool_key: CostBasisPoolKey
    allocations: tuple[CostBasisAllocation, ...]
    remaining_lots: tuple[CostBasisLot, ...]


class CostBasisStrategy(Protocol):
    method_code: str

    def allocate(
        self,
        lots: tuple[CostBasisLot, ...],
        *,
        quantity: Decimal,
        currency: str,
        pool_key: CostBasisPoolKey,
    ) -> CostBasisResult:
        """Allocate a positive disposition quantity to one explicit lot pool."""
        ...


def _require_decimal(value: Decimal, field: str) -> None:
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(f"{field} must be Decimal")
    if not value.is_finite():
        raise ValueError(f"{field} must be finite")


class FifoCostBasis:
    """First-in, first-out allocation within one explicit inventory pool."""

    method_code = "FIFO"

    def allocate(
        self,
        lots: tuple[CostBasisLot, ...],
        *,
        quantity: Decimal,
        currency: str,
        pool_key: CostBasisPoolKey,
    ) -> CostBasisResult:
        _require_decimal(quantity, "quantity")
        if quantity <= 0:
            raise ValueError("disposition quantity must be positive")
        if not currency or currency != currency.upper():
            raise ValueError("currency must be an uppercase code")

        for lot in lots:
            if lot.pool_key != pool_key:
                raise ValueError(
                    "all lots must belong to the requested cost-basis pool"
                )

        ordered = sorted(lots, key=lambda lot: (lot.acquired_on, lot.sequence, lot.lot_id))
        remaining_to_allocate = quantity
        allocations: list[CostBasisAllocation] = []
        remaining_lots: list[CostBasisLot] = []

        for lot in ordered:
            _require_decimal(lot.quantity, "lot quantity")
            _require_decimal(lot.unit_cost, "lot unit_cost")
            if lot.quantity <= 0:
                raise ValueError(f"lot {lot.lot_id} quantity must be positive")
            if lot.currency != currency:
                raise ValueError(
                    f"lot {lot.lot_id} currency {lot.currency} differs from {currency}"
                )

            if remaining_to_allocate == 0:
                remaining_lots.append(lot)
                continue

            consumed = min(lot.quantity, remaining_to_allocate)
            allocations.append(
                CostBasisAllocation(
                    lot_id=lot.lot_id,
                    quantity=consumed,
                    unit_cost=lot.unit_cost,
                    cost_basis=consumed * lot.unit_cost,
                )
            )
            residual = lot.quantity - consumed
            if residual > 0:
                remaining_lots.append(
                    CostBasisLot(
                        lot_id=lot.lot_id,
                        acquired_on=lot.acquired_on,
                        quantity=residual,
                        unit_cost=lot.unit_cost,
                        currency=lot.currency,
                        pool_key=lot.pool_key,
                        sequence=lot.sequence,
                    )
                )
            remaining_to_allocate -= consumed

        if remaining_to_allocate > 0:
            raise ValueError(
                f"insufficient inventory: {remaining_to_allocate} {currency} units remain"
            )

        return CostBasisResult(
            method=self.method_code,
            pool_key=pool_key,
            allocations=tuple(allocations),
            remaining_lots=tuple(remaining_lots),
        )


def resolve_cost_basis_method(method: str) -> CostBasisStrategy:
    """Resolve a strategy without coupling the core to one calculation method."""
    normalized = method.strip().upper()
    if normalized == "FIFO":
        return FifoCostBasis()
    raise ValueError(
        f"cost-basis method {method!r} is not implemented; "
        "available method: FIFO"
    )
