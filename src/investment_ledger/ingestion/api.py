"""Transport-neutral JSON API source adapter boundary."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any


class JsonApiAdapter:
    """Apply a provider-specific record normalizer to a JSON API payload.

    HTTP transport, authentication, retries and pagination stay outside this
    class. The adapter only validates the payload envelope and delegates each
    record to the provider mapping function.
    """

    source_kind = "BROKER_API"

    def __init__(
        self,
        *,
        source_code: str,
        normalizer: Callable[[Mapping[str, Any]], Mapping[str, Any]],
        records_key: str = "transactions",
        adapter_version: str = "UNVERSIONED",
    ):
        self.source_code = source_code
        self.adapter_version = adapter_version
        self._normalizer = normalizer
        self._records_key = records_key

    def normalize(self, source: Mapping[str, Any]) -> list[Mapping[str, Any]]:
        payload = source.get(self._records_key)
        if not isinstance(payload, list):
            raise TypeError(
                f"API payload must contain a list at {self._records_key!r}"
            )

        normalized = []
        for index, record in enumerate(payload, start=1):
            if not isinstance(record, Mapping):
                raise TypeError(f"API record {index} must be an object")
            normalized.append(dict(self._normalizer(record)))
        return normalized
