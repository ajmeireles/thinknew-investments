from datetime import date
from decimal import Decimal

import pytest

from investment_ledger.calculation_runs import CalculationRunMetadata
from investment_ledger.cost_basis import CostBasisPoolKey, FifoCostBasis
from investment_ledger.fifo_calculation import build_fifo_calculation_snapshot


POOL = CostBasisPoolKey(
    tenant_id="tenant-1",
    subject_id="subject-1",
    instrument_id="instrument-1",
    institution_id="broker-1",
    financial_account_id="account-1",
)


def test_normalized_buy_sell_events_produce_a_fifo_snapshot():
    metadata = CalculationRunMetadata(
        run_id="run-001",
        subject_id="subject-1",
        policy_code="PT_INVESTMENTS",
        policy_version="2026.1",
        method_code="FIFO",
        period_from=date(2026, 1, 1),
        period_to=date(2026, 12, 31),
    )
    events = [
        {
            "event_type": "BUY",
            "source_transaction_id": "buy-002",
            "instrument_isin": "IE000TEST001",
            "date": "2026-02-01",
            "quantity": Decimal(1),
            "unit_price": Decimal(120),
        },
        {
            "event_type": "BUY",
            "source_transaction_id": "buy-001",
            "instrument_isin": "IE000TEST001",
            "date": "2026-01-02",
            "quantity": Decimal(2),
            "unit_price": Decimal(100),
        },
        {
            "event_type": "SELL",
            "source_transaction_id": "sell-001",
            "instrument_isin": "IE000TEST001",
            "date": "2026-03-01",
            "quantity": Decimal(-1),
        },
    ]

    snapshot = build_fifo_calculation_snapshot(
        events,
        metadata=metadata,
        strategy=FifoCostBasis(),
        pool_key=POOL,
        instrument_isin="IE000TEST001",
        currency="EUR",
    )

    assert snapshot["input_event_ids"] == ["buy-001", "buy-002", "sell-001"]
    assert snapshot["allocations"][0]["lot_id"] == "buy-001"
    assert snapshot["allocations"][0]["quantity"] == "1"
    assert snapshot["allocations"][0]["cost_basis"] == "100"
    assert snapshot["remaining_lots"][0]["lot_id"] == "buy-001"
    assert snapshot["remaining_lots"][0]["quantity"] == "1"
    assert snapshot["remaining_lots"][1]["lot_id"] == "buy-002"


def test_fifo_orchestrator_rejects_unresolved_transfer_event():
    metadata = CalculationRunMetadata(
        run_id="run-001",
        subject_id="subject-1",
        policy_code="PT_INVESTMENTS",
        policy_version="2026.1",
        method_code="FIFO",
        period_from=date(2026, 1, 1),
        period_to=date(2026, 12, 31),
    )
    events = [
        {
            "event_type": "TRANSFER_IN",
            "source_transaction_id": "transfer-in-001",
            "instrument_isin": "IE000TEST001",
            "date": "2026-01-02",
            "quantity": Decimal(1),
        }
    ]

    with pytest.raises(ValueError, match="unsupported event type"):
        build_fifo_calculation_snapshot(
            events,
            metadata=metadata,
            strategy=FifoCostBasis(),
            pool_key=POOL,
            instrument_isin="IE000TEST001",
            currency="EUR",
        )


def test_multiple_sales_preserve_operation_states_and_final_lots():
    metadata = CalculationRunMetadata(
        run_id="run-multiple-sales",
        subject_id="subject-1",
        policy_code="PT_INVESTMENTS",
        policy_version="2026.1",
        method_code="FIFO",
        period_from=date(2026, 1, 1),
        period_to=date(2026, 12, 31),
    )
    events = [
        {
            "event_type": "BUY",
            "source_transaction_id": "buy-001",
            "instrument_isin": "IE000TEST001",
            "date": "2026-01-02",
            "quantity": Decimal(3),
            "unit_price": Decimal(100),
        },
        {
            "event_type": "SELL",
            "source_transaction_id": "sell-001",
            "instrument_isin": "IE000TEST001",
            "date": "2026-02-01",
            "quantity": Decimal(-1),
        },
        {
            "event_type": "SELL",
            "source_transaction_id": "sell-002",
            "instrument_isin": "IE000TEST001",
            "date": "2026-03-01",
            "quantity": Decimal(-1),
        },
    ]

    snapshot = build_fifo_calculation_snapshot(
        events,
        metadata=metadata,
        strategy=FifoCostBasis(),
        pool_key=POOL,
        instrument_isin="IE000TEST001",
        currency="EUR",
    )

    assert [
        state["disposition_event_id"]
        for state in snapshot["operation_states"]
    ] == ["sell-001", "sell-002"]
    assert [
        lot["quantity"]
        for lot in snapshot["operation_states"][0]["remaining_lots"]
    ] == ["2"]
    assert [
        lot["quantity"]
        for lot in snapshot["operation_states"][1]["remaining_lots"]
    ] == ["1"]
    assert [
        lot["quantity"] for lot in snapshot["remaining_lots"]
    ] == ["1"]
