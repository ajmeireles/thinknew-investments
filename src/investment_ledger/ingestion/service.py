"""Ingest any source adapter into the canonical ledger."""

from __future__ import annotations

from typing import Any

from investment_ledger.ingestion.contracts import (
    SourceAdapter,
    require_source_adapter,
)
from investment_ledger.ledger_records import build_ledger_records
from investment_ledger.persistence import persist_document
from investment_ledger.reconciliation import summarize_events


def ingest_source(
    connection: Any,
    *,
    adapter: SourceAdapter,
    portfolio_id: str,
    source_content: str | bytes,
    source_value: Any,
    source_filename: str | None = None,
) -> dict[str, Any]:
    """Normalize and persist one source through its adapter."""
    require_source_adapter(adapter)
    events = list(adapter.normalize(source_value))
    records = build_ledger_records(
        events,
        portfolio_id=portfolio_id,
        source_document_id="pending-document",
    )
    result = persist_document(
        connection,
        portfolio_id=portfolio_id,
        source_format=adapter.source_code,
        source_filename=source_filename,
        source_content=source_content,
        records=records,
    )
    return {
        **result,
        "source_code": adapter.source_code,
        "source_kind": adapter.source_kind,
        "normalized_event_count": len(events),
        "reconciliation": summarize_events(events),
    }
