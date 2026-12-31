"""Validate custody transfers without changing acquisition history."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from investment_ledger.cost_basis import CostBasisLot, CostBasisPoolKey


@dataclass(frozen=True)
class TransferLineage:
    """Validated link between one outgoing and one incoming custody event."""

    lineage_id: str
    instrument_isin: str
    quantity: Decimal
    currency: str
    outgoing_pool_key: CostBasisPoolKey
    incoming_pool_key: CostBasisPoolKey


def validate_transfer_pair(
    outgoing: dict[str, Any],
    incoming: dict[str, Any],
    *,
    outgoing_pool_key: CostBasisPoolKey,
    incoming_pool_key: CostBasisPoolKey,
) -> TransferLineage:
    """Validate a complete transfer pair and return its explicit lineage.

    The pair must describe the same instrument and quantity. A transfer must
    cross an institution or financial account; otherwise it is not a custody
    transfer. Quantities may be signed differently by source systems, so their
    absolute values are compared.
    """
    if outgoing.get("event_type") != "TRANSFER_OUT":
        raise ValueError("outgoing event must be TRANSFER_OUT")
    if incoming.get("event_type") != "TRANSFER_IN":
        raise ValueError("incoming event must be TRANSFER_IN")

    lineage_id = outgoing.get("transfer_lineage_id")
    if not isinstance(lineage_id, str) or not lineage_id.strip():
        raise ValueError("transfer pair requires a transfer_lineage_id")
    if incoming.get("transfer_lineage_id") != lineage_id:
        raise ValueError("transfer events must share the same lineage")

    instrument_isin = outgoing.get("instrument_isin")
    if not isinstance(instrument_isin, str) or not instrument_isin:
        raise ValueError("transfer pair requires an instrument ISIN")
    if incoming.get("instrument_isin") != instrument_isin:
        raise ValueError("transfer events must share the same instrument")

    outgoing_quantity = outgoing.get("quantity")
    incoming_quantity = incoming.get("quantity")
    if not isinstance(outgoing_quantity, Decimal) or not isinstance(
        incoming_quantity, Decimal
    ):
        raise TypeError("transfer quantities must be Decimal")
    if outgoing_quantity == 0 or incoming_quantity == 0:
        raise ValueError("transfer quantity must be non-zero")
    if abs(outgoing_quantity) != abs(incoming_quantity):
        raise ValueError("transfer quantities must match")

    currency = outgoing.get("currency")
    if not isinstance(currency, str) or not currency:
        raise ValueError("transfer pair requires a currency")
    if incoming.get("currency") != currency:
        raise ValueError("transfer currencies must match")

    if (
        outgoing_pool_key.institution_id == incoming_pool_key.institution_id
        and outgoing_pool_key.financial_account_id
        == incoming_pool_key.financial_account_id
    ):
        raise ValueError("transfer must change institution or financial account")

    return TransferLineage(
        lineage_id=lineage_id,
        instrument_isin=instrument_isin,
        quantity=abs(outgoing_quantity),
        currency=currency,
        outgoing_pool_key=outgoing_pool_key,
        incoming_pool_key=incoming_pool_key,
    )


def carry_forward_full_transfer(
    lots: tuple[CostBasisLot, ...],
    lineage: TransferLineage,
) -> tuple[CostBasisLot, ...]:
    """Move a complete holding to the incoming pool without resetting cost basis.

    Partial transfers require allocation-level lineage and are deliberately not
    inferred by this function.
    """
    if any(lot.pool_key != lineage.outgoing_pool_key for lot in lots):
        raise ValueError("all lots must belong to the outgoing transfer pool")
    if any(lot.currency != lineage.currency for lot in lots):
        raise ValueError("all lots must use the transfer currency")

    total_quantity = sum((lot.quantity for lot in lots), Decimal(0))
    if total_quantity != lineage.quantity:
        raise ValueError("only complete transfers are supported")

    return tuple(
        CostBasisLot(
            lot_id=lot.lot_id,
            acquired_on=lot.acquired_on,
            quantity=lot.quantity,
            unit_cost=lot.unit_cost,
            currency=lot.currency,
            pool_key=lineage.incoming_pool_key,
            sequence=lot.sequence,
        )
        for lot in lots
    )
