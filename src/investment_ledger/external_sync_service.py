"""Orchestrate provider adapters and local external-sync state.

This layer is the only place that connects a provider-neutral adapter result to
the local persistence contract. It does not choose a provider implementation.
"""

from __future__ import annotations

from typing import Any

from .external_adapter import (
    ExternalSyncAdapter,
    RemoteReversalRequest,
    RemoteReversalResult,
)
from .external_reversal import record_external_reversal


def _load_sync_record(
    connection: Any, external_sync_record_id: str
) -> tuple[str, str, str | None, str]:
    record = connection.execute(
        """
        SELECT financial_event_id, provider, external_record_id, reversal_status
        FROM external_sync_records
        WHERE id = %s
        """,
        (external_sync_record_id,),
    ).fetchone()
    if record is None:
        raise ValueError(
            f"External sync record not found: {external_sync_record_id}"
        )
    financial_event_id, provider, external_record_id, reversal_status = record
    if not external_record_id:
        raise ValueError(
            f"External sync record has no external_record_id: "
            f"{external_sync_record_id}"
        )
    return str(financial_event_id), provider, external_record_id, reversal_status


def _validate_provider(adapter: ExternalSyncAdapter, provider: str) -> None:
    if adapter.provider_code != provider:
        raise ValueError(
            f"Adapter provider {adapter.provider_code!r} does not match "
            f"record provider {provider!r}"
        )


def _record_adapter_result(
    connection: Any,
    *,
    external_sync_record_id: str,
    result: RemoteReversalResult,
    reason: str,
    initiator: str,
    requested_by: str | None,
) -> dict[str, Any]:
    return record_external_reversal(
        connection,
        external_sync_record_id=external_sync_record_id,
        status=result.status,
        error=result.error,
        reason=reason,
        initiator=initiator,
        requested_by=requested_by,
        remote_request_id=result.remote_request_id,
    )


def request_external_reversal(
    connection: Any,
    *,
    external_sync_record_id: str,
    adapter: ExternalSyncAdapter,
    reason: str,
    requested_by: str | None,
    initiator: str = "USER",
) -> dict[str, Any]:
    """Request a provider reversal and record its normalized local outcome.

    The remote call happens outside the local database transaction. A provider
    exception is converted into FAILED, while the local event remains unchanged.
    """
    _, provider, external_record_id, _ = _load_sync_record(
        connection, external_sync_record_id
    )
    _validate_provider(adapter, provider)

    request = RemoteReversalRequest(
        provider=provider,
        external_record_id=external_record_id,
        reason=reason,
        requested_by=requested_by,
    )
    try:
        result = adapter.request_reversal(request)
    except Exception as exc:  # noqa: BLE001 - provider boundary normalizes failures
        result = RemoteReversalResult(status="FAILED", error=str(exc))

    return _record_adapter_result(
        connection,
        external_sync_record_id=external_sync_record_id,
        result=result,
        reason=reason,
        initiator=initiator,
        requested_by=requested_by,
    )


def refresh_external_reversal(
    connection: Any,
    *,
    external_sync_record_id: str,
    adapter: ExternalSyncAdapter,
    confirmation_reason: str,
    requested_by: str | None = None,
) -> dict[str, Any]:
    """Read provider state and apply only a terminal local outcome.

    A provider response of REQUESTED is returned to the caller but does not
    overwrite the original request audit fields. REVERSED, FAILED and BLOCKED
    are recorded locally.
    """
    _, provider, external_record_id, _ = _load_sync_record(
        connection, external_sync_record_id
    )
    _validate_provider(adapter, provider)

    try:
        result = adapter.get_reversal_status(external_record_id)
    except Exception as exc:  # noqa: BLE001 - provider boundary normalizes failures
        result = RemoteReversalResult(status="FAILED", error=str(exc))

    if result.status == "REQUESTED":
        return {
            "external_sync_record_id": external_sync_record_id,
            "status": "REQUESTED",
            "event_voided": False,
            "updated": False,
        }

    return _record_adapter_result(
        connection,
        external_sync_record_id=external_sync_record_id,
        result=result,
        reason=confirmation_reason,
        initiator="PROVIDER",
        requested_by=requested_by or adapter.provider_code,
    )
