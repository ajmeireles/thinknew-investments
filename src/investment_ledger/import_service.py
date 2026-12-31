"""End-to-end ingestion services for supported source adapters."""

from __future__ import annotations

from typing import Any

from investment_ledger.ingestion.service import ingest_source
from investment_ledger.ingestion.trade_republic import TradeRepublicAdapter


def import_trade_republic(
    connection: Any,
    *,
    tenant_id: str,
    portfolio_id: str,
    source_content: str | bytes,
    source_filename: str | None = None,
) -> dict[str, Any]:
    """Normalize and persist one Trade Republic CSV document."""
    content = (
        source_content.decode("utf-8-sig")
        if isinstance(source_content, bytes)
        else source_content
    )
    return ingest_source(
        connection,
        tenant_id=tenant_id,
        adapter=TradeRepublicAdapter(),
        portfolio_id=portfolio_id,
        source_content=source_content,
        source_value=content,
        source_filename=source_filename,
    )
