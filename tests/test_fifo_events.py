from decimal import Decimal

import pytest

from investment_ledger.cost_basis import CostBasisPoolKey, FifoCostBasis
from investment_ledger.fifo_events import (
    acquisition_lots_from_events,
    allocate_sell_event,
)


POOL = CostBasisPoolKey(
    tenant_id="tenant-1",
    subject_id="subject-1",
    instrument_id="instrument-1",
    institution_id="broker-1",
    financial_account_id="account-1",
)


def test_buy_and_sell_events_bridge_to_fifo():
    events = [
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
            "date": "2026-06-02",
            "quantity": Decimal(-1),
        },
    ]

    lots = acquisition_lots_from_events(
        events,
        pool_key=POOL,
        instrument_isin="IE000TEST001",
        currency="EUR",
    )
    result = allocate_sell_event(
        FifoCostBasis(),
        lots,
        events[1],
        pool_key=POOL,
        currency="EUR",
    )

    assert lots[0].lot_id == "buy-001"
    assert result.allocations[0].lot_id == "buy-001"
    assert result.allocations[0].quantity == Decimal(1)
    assert result.allocations[0].cost_basis == Decimal(100)
    assert result.remaining_lots[0].quantity == Decimal(1)


def test_fifo_bridge_rejects_migration_without_lineage():
    events = [
        {
            "event_type": "TECHNICAL_MIGRATION",
            "instrument_isin": "IE000TEST001",
            "date": "2026-05-02",
            "quantity": Decimal(2),
            "unit_price": Decimal(100),
        }
    ]

    with pytest.raises(ValueError, match="transfer lineage"):
        acquisition_lots_from_events(
            events,
            pool_key=POOL,
            instrument_isin="IE000TEST001",
            currency="EUR",
        )


def test_fifo_bridge_rejects_explicit_currency_mismatch():
    buy = {
        "event_type": "BUY", "instrument_isin": "IE000TEST001",
        "date": "2026-01-02", "quantity": Decimal(2),
        "unit_price": Decimal(100), "currency": "USD",
    }
    with pytest.raises(ValueError, match="BUY event currency"):
        acquisition_lots_from_events(
            [buy], pool_key=POOL, instrument_isin="IE000TEST001", currency="EUR"
        )
    lots = acquisition_lots_from_events(
        [{**buy, "currency": "EUR"}],
        pool_key=POOL, instrument_isin="IE000TEST001", currency="EUR",
    )
    with pytest.raises(ValueError, match="SELL event currency"):
        allocate_sell_event(
            FifoCostBasis(), lots,
            {"event_type": "SELL", "quantity": Decimal(-1), "currency": "USD"},
            pool_key=POOL, currency="EUR",
        )
