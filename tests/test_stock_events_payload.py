from decimal import Decimal

import pytest

from investment_ledger.integrations.stock_events.payload import (
    build_stock_events_transaction,
)


def test_buy_payload_preserves_decimal_precision_and_maps_symbol():
    payload = build_stock_events_transaction(
        {
            "event_type": "BUY",
            "instrument_isin": "PTSON0AM0001",
            "trade_date": "2026-12-10",
            "quantity": Decimal("0.000000000123456789"),
            "unit_price": Decimal("12.345678901234567890"),
            "fee_amount": Decimal("0.01"),
            "currency": "EUR",
            "source_transaction_id": "trade-001",
        },
        watchlist_id="watchlist-001",
        symbol_map={"PTSON0AM0001": "SON"},
    )

    assert payload == {
        "watchlistId": "watchlist-001",
        "symbol": "SON",
        "date": "2026-12-10T00:00:00Z",
        "change": Decimal("0.000000000123456789"),
        "price": Decimal("12.345678901234567890"),
        "priceCurrency": "EUR",
        "toCash": True,
        "feesAmount": Decimal("0.01"),
        "feesPercent": Decimal(0),
        "feesCurrency": "EUR",
        "type": "DEFAULT",
        "notes": "Canonical ledger event trade-001",
    }


def test_cash_withdrawal_uses_synthetic_currency_symbol():
    payload = build_stock_events_transaction(
        {
            "event_type": "CASH_WITHDRAWAL",
            "value_date": "2026-12-11",
            "net_amount": Decimal("25.50"),
            "currency": "eur",
            "source_transaction_id": "cash-001",
        },
        watchlist_id="watchlist-001",
        symbol_map={},
    )

    assert payload["symbol"] == "CASH_EUR"
    assert payload["change"] == -1
    assert payload["price"] == Decimal("25.50")
    assert payload["toCash"] is True


@pytest.mark.parametrize("event_type", ["DIVIDEND", "INTEREST", "OTHER_INCOME"])
def test_tax_sensitive_income_requires_provider_qualification(event_type):
    with pytest.raises(ValueError, match="provider-specific qualification"):
        build_stock_events_transaction(
            {
                "event_type": event_type,
                "value_date": "2026-12-10",
                "trade_date": "2026-12-10",
                "net_amount": Decimal(10),
                "currency": "EUR",
                "instrument_isin": "PTSON0AM0001",
            },
            watchlist_id="watchlist-001",
            symbol_map={"PTSON0AM0001": "SON"},
        )


def test_trade_requires_explicit_symbol_mapping():
    with pytest.raises(ValueError, match="symbol mapping"):
        build_stock_events_transaction(
            {
                "event_type": "BUY",
                "instrument_isin": "UNKNOWN",
                "trade_date": "2026-12-10",
                "quantity": Decimal(1),
                "unit_price": Decimal(10),
                "currency": "EUR",
            },
            watchlist_id="watchlist-001",
            symbol_map={},
        )
