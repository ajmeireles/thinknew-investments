"""End-to-end ingestion services for supported source adapters."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from investment_ledger.database import set_tenant_context
from investment_ledger.interest_reconciliation import InterestPolicy, reconcile_interest
from investment_ledger.ingestion.service import ingest_source
from investment_ledger.ingestion.trade_republic import TradeRepublicAdapter


def import_trade_republic(
    connection: Any,
    *,
    tenant_id: str,
    portfolio_id: str,
    source_content: str | bytes,
    source_filename: str | None = None,
    opening_cash_by_currency: Mapping[str, Decimal] | None = None,
    closing_cash_by_currency: Mapping[str, Decimal] | None = None,
    interest_policy: InterestPolicy | None = None,
) -> dict[str, Any]:
    """Normalize and persist one Trade Republic CSV document."""
    if interest_policy is not None:
        with connection.transaction():
            set_tenant_context(connection, tenant_id)
            account = connection.execute(
                """
                SELECT financial_account_id FROM portfolios
                WHERE id = %s AND tenant_id = %s
                FOR SHARE
                """,
                (portfolio_id, tenant_id),
            ).fetchone()
            if account is None or account[0] is None or str(account[0]) != interest_policy.account_id:
                raise ValueError("Interest policy account mismatch")
            estimates = [
                {"source_transaction_id": event["source_transaction_id"],
                 **reconcile_interest(event, account_id=str(account[0]), policy=interest_policy)}
                for event in TradeRepublicAdapter().normalize(source_content)
                if event["event_type"] == "INTEREST"
                and event["source_withholding_amount"] is None
            ]
            result = import_trade_republic(
                connection, tenant_id=tenant_id, portfolio_id=portfolio_id,
                source_content=source_content, source_filename=source_filename,
                opening_cash_by_currency=opening_cash_by_currency,
                closing_cash_by_currency=closing_cash_by_currency,
            )
            return {**result, "interest_estimates": estimates}
    return ingest_source(
        connection,
        tenant_id=tenant_id,
        adapter=TradeRepublicAdapter(),
        portfolio_id=portfolio_id,
        source_content=source_content,
        source_value=source_content,
        source_filename=source_filename,
        opening_cash_by_currency=opening_cash_by_currency,
        closing_cash_by_currency=closing_cash_by_currency,
    )
