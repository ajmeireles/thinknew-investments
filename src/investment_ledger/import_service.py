"""End-to-end import services for supported broker formats."""

from __future__ import annotations

from typing import Any

from investment_ledger.importers.trade_republic import parse_csv
from investment_ledger.ledger_records import build_ledger_records
from investment_ledger.persistence import persist_document
from investment_ledger.reconciliation import summarize_events


def import_trade_republic(
    connection: Any,
    *,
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
    events = parse_csv(content)
    records = build_ledger_records(
        events,
        portfolio_id=portfolio_id,
        source_document_id="pending-document",
    )
    result = persist_document(
        connection,
        portfolio_id=portfolio_id,
        source_format="trade_republic_csv",
        source_filename=source_filename,
        source_content=source_content,
        records=records,
    )
    return {
        **result,
        "normalized_event_count": len(events),
        "reconciliation": summarize_events(events),
    }
