"""Provider-neutral contract for remote synchronization adapters.

This module defines data structures and a protocol only. It never performs a
network request. A concrete provider adapter must be implemented and qualified
before it is used by an orchestration layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol


RemoteReversalStatus = Literal["REQUESTED", "REVERSED", "FAILED", "BLOCKED"]
REMOTE_REVERSAL_STATUSES = {
    "REQUESTED",
    "REVERSED",
    "FAILED",
    "BLOCKED",
}


@dataclass(frozen=True)
class RemoteReversalRequest:
    """The minimum information a provider adapter needs to request a reversal."""

    provider: str
    external_record_id: str
    reason: str
    requested_by: str | None = None

    def __post_init__(self) -> None:
        if not self.provider:
            raise ValueError("provider is required")
        if not self.external_record_id:
            raise ValueError("external_record_id is required")
        if not self.reason:
            raise ValueError("reason is required")


@dataclass(frozen=True)
class RemoteReversalResult:
    """A normalized result returned by a provider adapter."""

    status: RemoteReversalStatus
    remote_request_id: str | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        if self.status not in REMOTE_REVERSAL_STATUSES:
            raise ValueError(f"Unsupported remote reversal status: {self.status}")
        if self.status == "FAILED" and not self.error:
            raise ValueError("FAILED result requires an error")
        if self.status == "REVERSED" and self.error:
            raise ValueError("REVERSED result cannot contain an error")


class ExternalSyncAdapter(Protocol):
    """Contract for a provider-specific external synchronization adapter."""

    provider_code: str

    def request_reversal(
        self, request: RemoteReversalRequest
    ) -> RemoteReversalResult:
        """Request reversal remotely; never update the local database directly."""
        ...

    def get_reversal_status(
        self, external_record_id: str
    ) -> RemoteReversalResult:
        """Read the provider status and normalize it to the shared contract."""
        ...
