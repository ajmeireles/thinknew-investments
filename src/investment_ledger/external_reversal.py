"""Record external reversal outcomes without calling a provider API."""

from __future__ import annotations

from typing import Any


REVERSAL_STATUSES = {"REQUESTED", "REVERSED", "FAILED", "BLOCKED"}
REVERSAL_INITIATORS = {"USER", "SYSTEM", "PROVIDER"}


def record_external_reversal(
    connection: Any,
    *,
    external_sync_record_id: str,
    status: str,
    error: str | None = None,
    reason: str | None = None,
    initiator: str | None = None,
    requested_by: str | None = None,
    remote_request_id: str | None = None,
) -> dict[str, Any]:
    """Record an external reversal state and close the local event on success."""
    if status not in REVERSAL_STATUSES:
        raise ValueError(f"Unsupported external reversal status: {status}")
    if status == "FAILED" and not error:
        raise ValueError("FAILED reversal status requires an error")
    if status == "REVERSED" and not reason:
        raise ValueError("REVERSED reversal status requires a reason")
    if status == "REQUESTED":
        if initiator not in REVERSAL_INITIATORS:
            raise ValueError("REQUESTED reversal requires a valid initiator")
        if not reason:
            raise ValueError("REQUESTED reversal requires a reason")

    with connection.transaction():
        record = connection.execute(
            """
            SELECT financial_event_id, reversal_status
            FROM external_sync_records
            WHERE id = %s
            FOR UPDATE
            """,
            (external_sync_record_id,),
        ).fetchone()
        if record is None:
            raise ValueError(
                f"External sync record not found: {external_sync_record_id}"
            )

        if record[1] == "REVERSED":
            return {
                "external_sync_record_id": external_sync_record_id,
                "status": "REVERSED",
                "event_voided": False,
            }

        if status == "REQUESTED":
            connection.execute(
                """
                UPDATE external_sync_records
                SET reversal_status = 'REQUESTED',
                    reversal_requested_at = now(),
                    reversal_initiator = %s,
                    reversal_requested_by = %s,
                    reversal_request_reason = %s,
                    reversal_remote_id = %s,
                    reversal_error = NULL
                WHERE id = %s
                """,
                (
                    initiator,
                    requested_by,
                    reason,
                    remote_request_id,
                    external_sync_record_id,
                ),
            )
            return {
                "external_sync_record_id": external_sync_record_id,
                "status": "REQUESTED",
                "event_voided": False,
                "initiator": initiator,
            }

        if status == "REVERSED":
            connection.execute(
                """
                UPDATE external_sync_records
                SET reversal_status = 'REVERSED',
                    reversed_at = now(),
                    reversal_error = NULL,
                    reversal_initiator = COALESCE(reversal_initiator, %s),
                    reversal_request_reason = COALESCE(
                        reversal_request_reason, %s
                    )
                WHERE id = %s
                """,
                (initiator, reason, external_sync_record_id),
            )
            connection.execute(
                """
                UPDATE financial_events
                SET status = 'VOIDED', voided_at = now(), void_reason = %s
                WHERE id = %s
                """,
                (reason, record[0]),
            )
            return {
                "external_sync_record_id": external_sync_record_id,
                "status": "REVERSED",
                "event_voided": True,
            }

        connection.execute(
            """
            UPDATE external_sync_records
            SET reversal_status = %s,
                reversal_error = %s
            WHERE id = %s
            """,
            (status, error, external_sync_record_id),
        )
        return {
            "external_sync_record_id": external_sync_record_id,
            "status": status,
            "event_voided": False,
        }
