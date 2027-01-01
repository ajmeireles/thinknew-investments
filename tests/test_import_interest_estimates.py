from contextlib import nullcontext
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from investment_ledger.import_service import import_trade_republic
from investment_ledger.interest_reconciliation import InterestPolicy


CSV = "date,type,amount,currency,transaction_id,tax\n2025-06-01,INTEREST_PAYMENT,72.00,EUR,synthetic,\n"
POLICY = InterestPolicy("account", date(2025, 6, 1), Decimal("0.28"))


def test_import_estimates_separate_from_source(monkeypatch):
    connection = Mock()
    connection.transaction.return_value = nullcontext()
    connection.execute.return_value.fetchone.return_value = ("account",)
    ingest = Mock(return_value={"inserted": True})
    monkeypatch.setattr("investment_ledger.import_service.ingest_source", ingest)
    result = import_trade_republic(
        connection, tenant_id="tenant", portfolio_id="portfolio",
        source_content=CSV, interest_policy=POLICY,
    )
    assert result["interest_estimates"][0]["estimated_gross_amount"] == Decimal("100")
    assert result["interest_estimates"][0]["credited_amount"] == Decimal("72")
    assert ingest.call_args.kwargs["source_content"] == CSV
    assert ingest.call_count == 1


def test_import_rejects_mismatched_account(monkeypatch):
    connection = Mock()
    connection.transaction.return_value = nullcontext()
    connection.execute.return_value.fetchone.return_value = ("other",)
    ingest = Mock()
    monkeypatch.setattr("investment_ledger.import_service.ingest_source", ingest)
    with pytest.raises(ValueError, match="account mismatch"):
        import_trade_republic(
            connection, tenant_id="tenant", portfolio_id="portfolio",
            source_content=CSV, interest_policy=POLICY,
        )
    ingest.assert_not_called()
