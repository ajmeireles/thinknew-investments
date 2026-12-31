from datetime import date
from decimal import Decimal

import pytest

from investment_ledger.cost_basis import CostBasisLot, CostBasisPoolKey
from investment_ledger.transfer_lineage import (
    carry_forward_full_transfer,
    validate_transfer_pair,
)


OUTGOING_POOL = CostBasisPoolKey(
    tenant_id="tenant-1",
    subject_id="subject-1",
    instrument_id="instrument-1",
    institution_id="broker-1",
    financial_account_id="account-1",
)
INCOMING_POOL = CostBasisPoolKey(
    tenant_id="tenant-1",
    subject_id="subject-1",
    instrument_id="instrument-1",
    institution_id="broker-2",
    financial_account_id="account-2",
)


def test_complete_transfer_preserves_original_lots_and_cost_basis():
    outgoing = {
        "event_type": "TRANSFER_OUT",
        "transfer_lineage_id": "transfer-001",
        "instrument_isin": "IE000TEST001",
        "quantity": Decimal(3),
        "currency": "EUR",
    }
    incoming = {
        "event_type": "TRANSFER_IN",
        "transfer_lineage_id": "transfer-001",
        "instrument_isin": "IE000TEST001",
        "quantity": Decimal(-3),
        "currency": "EUR",
    }
    lineage = validate_transfer_pair(
        outgoing,
        incoming,
        outgoing_pool_key=OUTGOING_POOL,
        incoming_pool_key=INCOMING_POOL,
    )
    lots = (
        CostBasisLot(
            lot_id="buy-001",
            acquired_on=date(2026, 1, 2),
            quantity=Decimal(2),
            unit_cost=Decimal(100),
            currency="EUR",
            pool_key=OUTGOING_POOL,
            sequence=1,
        ),
        CostBasisLot(
            lot_id="buy-002",
            acquired_on=date(2026, 2, 2),
            quantity=Decimal(1),
            unit_cost=Decimal(110),
            currency="EUR",
            pool_key=OUTGOING_POOL,
            sequence=2,
        ),
    )

    moved = carry_forward_full_transfer(lots, lineage)

    assert [lot.lot_id for lot in moved] == ["buy-001", "buy-002"]
    assert [lot.quantity for lot in moved] == [Decimal(2), Decimal(1)]
    assert [lot.unit_cost for lot in moved] == [Decimal(100), Decimal(110)]
    assert all(lot.pool_key == INCOMING_POOL for lot in moved)


def test_transfer_lineage_rejects_mismatched_quantity():
    outgoing = {
        "event_type": "TRANSFER_OUT",
        "transfer_lineage_id": "transfer-001",
        "instrument_isin": "IE000TEST001",
        "quantity": Decimal(3),
        "currency": "EUR",
    }
    incoming = {
        "event_type": "TRANSFER_IN",
        "transfer_lineage_id": "transfer-001",
        "instrument_isin": "IE000TEST001",
        "quantity": Decimal(2),
        "currency": "EUR",
    }

    with pytest.raises(ValueError, match="quantities must match"):
        validate_transfer_pair(
            outgoing,
            incoming,
            outgoing_pool_key=OUTGOING_POOL,
            incoming_pool_key=INCOMING_POOL,
        )


def test_partial_transfer_is_not_inferred():
    outgoing = {
        "event_type": "TRANSFER_OUT",
        "transfer_lineage_id": "transfer-001",
        "instrument_isin": "IE000TEST001",
        "quantity": Decimal(3),
        "currency": "EUR",
    }
    incoming = {
        "event_type": "TRANSFER_IN",
        "transfer_lineage_id": "transfer-001",
        "instrument_isin": "IE000TEST001",
        "quantity": Decimal(3),
        "currency": "EUR",
    }
    lineage = validate_transfer_pair(
        outgoing,
        incoming,
        outgoing_pool_key=OUTGOING_POOL,
        incoming_pool_key=INCOMING_POOL,
    )
    lots = (
        CostBasisLot(
            lot_id="buy-001",
            acquired_on=date(2026, 1, 2),
            quantity=Decimal(2),
            unit_cost=Decimal(100),
            currency="EUR",
            pool_key=OUTGOING_POOL,
        ),
    )

    with pytest.raises(ValueError, match="complete transfers"):
        carry_forward_full_transfer(lots, lineage)
