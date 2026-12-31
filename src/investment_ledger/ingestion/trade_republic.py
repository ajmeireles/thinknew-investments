"""Trade Republic source adapter.

The existing CSV parser remains responsible only for Trade Republic-specific
format normalization. This adapter exposes it through the generic source
boundary.
"""

from __future__ import annotations

from investment_ledger.importers.trade_republic import parse_csv


class TradeRepublicAdapter:
    source_code = "trade_republic"
    source_kind = "BROKER_FILE_CSV"
    adapter_version = "1.0"

    def normalize(self, source: str | bytes) -> list[dict]:
        content = (
            source.decode("utf-8-sig")
            if isinstance(source, bytes)
            else source
        )
        return parse_csv(content)
