"""Ingest any source adapter into the canonical ledger."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from investment_ledger.ingestion.contracts import (
    SourceAdapter,
    require_source_adapter,
)
from investment_ledger.ledger_records import build_ledger_records
from investment_ledger.persistence import persist_document
from investment_ledger.reconciliation import reconcile_events, summarize_events


def ingest_source(
    connection: Any,
    *,
    tenant_id: str,
    adapter: SourceAdapter,
    portfolio_id: str,
    source_content: str | bytes,
    source_value: Any,
    source_filename: str | None = None,
    provenance: Mapping[str, str | None] | None = None,
    opening_cash_by_currency: Mapping[str, Decimal] | None = None,
    closing_cash_by_currency: Mapping[str, Decimal] | None = None,
) -> dict[str, Any]:
    """Normalize and persist one source through its adapter."""
    require_source_adapter(adapter)
    provenance = provenance or {}
    events = list(adapter.normalize(source_value))
    records = build_ledger_records(
        events,
        portfolio_id=portfolio_id,
        source_document_id="pending-document",
    )
    result = persist_document(
        connection,
        tenant_id=tenant_id,
        portfolio_id=portfolio_id,
        source_format=adapter.source_code,
        source_filename=source_filename,
        source_content=source_content,
        records=records,
        source_kind=adapter.source_kind,
        source_system=provenance.get("source_system", adapter.source_code),
        adapter_version=adapter.adapter_version,
        entered_by=provenance.get("entered_by"),
        entry_reason=provenance.get("entry_reason"),
        source_reference=provenance.get("source_reference"),
        source_locale=provenance.get("source_locale"),
        source_timezone=provenance.get("source_timezone"),
        source_calendar=provenance.get("source_calendar", "gregorian"),
    )
    return {
        **result,
        "source_code": adapter.source_code,
        "source_kind": adapter.source_kind,
        "normalized_event_count": len(events),
        "reconciliation": summarize_events(events),
        "movement_reconciliation": reconcile_events(
            events,
            opening_cash_by_currency=opening_cash_by_currency,
            closing_cash_by_currency=closing_cash_by_currency,
        ),
    }
