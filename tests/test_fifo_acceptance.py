from decimal import Decimal

from investment_ledger.cost_basis import CostBasisPoolKey, FifoCostBasis
from investment_ledger.fifo_events import acquisition_lots_from_events, allocate_sell_event
from investment_ledger.ledger_records import build_ledger_records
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


def test_normalized_events_reach_fifo_after_complete_custody_transfer():
    events = [
        {
            "event_type": "BUY",
            "source_transaction_id": "buy-001",
            "instrument_isin": "IE000TEST001",
            "date": "2026-01-02",
            "quantity": Decimal(2),
            "unit_price": Decimal(100),
            "currency": "EUR",
        },
        {
            "event_type": "TRANSFER_OUT",
            "source_transaction_id": "transfer-out-001",
            "transfer_lineage_id": "transfer-001",
            "transfer_role": "TRANSFER_OUT",
            "instrument_isin": "IE000TEST001",
            "date": "2026-03-02",
            "quantity": Decimal(2),
            "currency": "EUR",
        },
        {
            "event_type": "TRANSFER_IN",
            "source_transaction_id": "transfer-in-001",
            "transfer_lineage_id": "transfer-001",
            "transfer_role": "TRANSFER_IN",
            "instrument_isin": "IE000TEST001",
            "date": "2026-03-03",
            "quantity": Decimal(2),
            "currency": "EUR",
        },
        {
            "event_type": "SELL",
            "source_transaction_id": "sell-001",
            "instrument_isin": "IE000TEST001",
            "date": "2026-06-02",
            "quantity": Decimal(-1),
            "currency": "EUR",
        },
    ]

    records = build_ledger_records(
        events,
        portfolio_id="portfolio-001",
        source_document_id="document-001",
    )
    assert records[1]["financial_event"]["transfer_lineage_id"] == "transfer-001"
    assert records[2]["financial_event"]["transfer_role"] == "TRANSFER_IN"

    outgoing_lots = acquisition_lots_from_events(
        events,
        pool_key=OUTGOING_POOL,
        instrument_isin="IE000TEST001",
        currency="EUR",
    )
    lineage = validate_transfer_pair(
        events[1],
        events[2],
        outgoing_pool_key=OUTGOING_POOL,
        incoming_pool_key=INCOMING_POOL,
    )
    incoming_lots = carry_forward_full_transfer(outgoing_lots, lineage)

    result = allocate_sell_event(
        FifoCostBasis(),
        incoming_lots,
        events[3],
        pool_key=INCOMING_POOL,
        currency="EUR",
    )

    assert result.pool_key == INCOMING_POOL
    assert result.allocations[0].lot_id == "buy-001"
    assert result.allocations[0].quantity == Decimal(1)
    assert result.allocations[0].unit_cost == Decimal(100)
    assert result.allocations[0].cost_basis == Decimal(100)
    assert result.remaining_lots[0].quantity == Decimal(1)
