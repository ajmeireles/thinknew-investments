"""Persist reproducible calculation snapshots without mutating the ledger."""

from __future__ import annotations

import json
from typing import Any

from investment_ledger.database import set_tenant_context


def persist_calculation_snapshot(
    connection: Any,
    *,
    tenant_id: str,
    run_id: str,
    snapshot: dict[str, Any],
) -> dict[str, Any]:
    """Store one completed calculation snapshot transactionally."""
    if not tenant_id.strip():
        raise ValueError("tenant_id is required")
    if not run_id.strip():
        raise ValueError("run_id is required")
    if snapshot.get("run_id") != run_id:
        raise ValueError("snapshot run_id does not match the calculation run")
    input_event_ids = snapshot.get("input_event_ids")
    if not isinstance(input_event_ids, list) or not input_event_ids:
        raise ValueError("snapshot requires input_event_ids")

    snapshot_json = json.dumps(
        snapshot,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    input_event_ids_json = json.dumps(
        input_event_ids,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    with connection.transaction():
        set_tenant_context(connection, tenant_id)
        run = connection.execute(
            """
            SELECT id, result_snapshot
            FROM tax_calculation_runs
            WHERE id = %s
            """,
            (run_id,),
        ).fetchone()
        if run is None:
            raise ValueError("calculation run does not belong to the requested tenant")
        if run[1] is not None:
            raise ValueError("calculation run snapshot is immutable")

        updated = connection.execute(
            """
            UPDATE tax_calculation_runs
            SET input_event_ids = %s::jsonb,
                result_snapshot = %s::jsonb,
                status = 'COMPLETED',
                completed_at = now()
            WHERE id = %s
            RETURNING id, status, completed_at
            """,
            (input_event_ids_json, snapshot_json, run_id),
        ).fetchone()

    return {
        "run_id": str(updated[0]),
        "status": updated[1],
        "completed_at": updated[2],
    }
