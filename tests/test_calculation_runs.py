from datetime import date
from decimal import Decimal

import pytest

from investment_ledger.calculation_runs import (
    CalculationRunMetadata,
    build_calculation_run_snapshot,
)
from investment_ledger.cost_basis import CostBasisPoolKey, FifoCostBasis, CostBasisLot


POOL = CostBasisPoolKey(
    tenant_id="tenant-1",
    subject_id="subject-1",
    instrument_id="instrument-1",
    institution_id="broker-1",
    financial_account_id="account-1",
)


def test_calculation_snapshot_is_json_safe_and_reproducible():
    lot = CostBasisLot(
        lot_id="buy-001",
        acquired_on=date(2026, 1, 2),
        quantity=Decimal(2),
        unit_cost=Decimal(100),
        currency="EUR",
        pool_key=POOL,
        sequence=1,
    )
    result = FifoCostBasis().allocate(
        (lot,),
        quantity=Decimal(1),
        currency="EUR",
        pool_key=POOL,
    )
    metadata = CalculationRunMetadata(
        run_id="run-001",
        subject_id="subject-1",
        policy_code="PT_INVESTMENTS",
        policy_version="2026.1",
        method_code="FIFO",
        period_from=date(2026, 1, 1),
        period_to=date(2026, 12, 31),
    )

    snapshot = build_calculation_run_snapshot(
        metadata,
        input_event_ids=("buy-001", "sell-001"),
        allocations=(("sell-001", result),),
    )

    assert snapshot["method_code"] == "FIFO"
    assert snapshot["policy_version"] == "2026.1"
    assert snapshot["allocations"][0]["quantity"] == "1"
    assert snapshot["allocations"][0]["unit_cost"] == "100"
    assert snapshot["allocations"][0]["cost_basis"] == "100"
    assert snapshot["remaining_lots"][0]["quantity"] == "1"
    assert snapshot["remaining_lots"][0]["acquired_on"] == "2026-01-02"


def test_calculation_snapshot_rejects_duplicate_input_events():
    metadata = CalculationRunMetadata(
        run_id="run-001",
        subject_id="subject-1",
        policy_code="PT_INVESTMENTS",
        policy_version="2026.1",
        method_code="FIFO",
        period_from=date(2026, 1, 1),
        period_to=date(2026, 12, 31),
    )

    with pytest.raises(ValueError, match="unique"):
        build_calculation_run_snapshot(
            metadata,
            input_event_ids=("event-001", "event-001"),
            allocations=(),
        )
