"""Contracts shared by all financial data source adapters."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Protocol


class SourceAdapter(Protocol):
    """Normalize one external or manual source into canonical event dictionaries."""

    source_code: str
    source_kind: str
    adapter_version: str

    def normalize(self, source: Any) -> list[Mapping[str, Any]]:
        """Return source-independent event dictionaries."""
        ...


def require_source_adapter(adapter: SourceAdapter) -> SourceAdapter:
    """Validate the minimum metadata required by the ingestion boundary."""
    if not adapter.source_code.strip():
        raise ValueError("source adapter source_code must not be empty")
    if not adapter.source_kind.strip():
        raise ValueError("source adapter source_kind must not be empty")
    if not adapter.adapter_version.strip():
        raise ValueError("source adapter adapter_version must not be empty")
    if not callable(adapter.normalize):
        raise TypeError("source adapter must provide normalize()")
    return adapter
