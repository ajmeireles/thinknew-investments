"""Reverse imported documents without deleting financial evidence."""

from __future__ import annotations

from typing import Any


def reverse_document(
    connection: Any,
    *,
    source_document_id: str,
    reason: str,
) -> dict[str, Any]:
    """Mark a committed document and its events as reversed."""
    if not source_document_id.strip():
        raise ValueError("source_document_id must not be empty")
    if not reason.strip():
        raise ValueError("A reversal reason is required")

    with connection.transaction():
        scope = connection.execute(
            """
            SELECT d.source_format, p.financial_account_id
            FROM source_documents d JOIN portfolios p ON p.id = d.portfolio_id
            WHERE d.id = %s
            """,
            (source_document_id,),
        ).fetchone()
        if scope and scope[0] in {"trade_republic", "trade_republic_csv"}:
            connection.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (str(scope[1]),),
            )
        document = connection.execute(
            """
            SELECT status
            FROM source_documents
            WHERE id = %s
            FOR UPDATE
            """,
            (source_document_id,),
        ).fetchone()
        if document is None:
            raise ValueError(f"Source document not found: {source_document_id}")

        if document[0] == "REVERSED":
            return {
                "source_document_id": source_document_id,
                "reversed": False,
                "event_count": 0,
            }

        if scope and scope[0] in {"trade_republic", "trade_republic_csv"}:
            overlap = connection.execute(
                """
                SELECT EXISTS (
                    SELECT 1 FROM financial_events e
                    JOIN source_records original ON original.id = e.source_record_id
                    JOIN source_records duplicate
                      ON duplicate.source_transaction_id = e.source_transaction_id
                    JOIN source_documents d ON d.id = duplicate.source_document_id
                    WHERE original.source_document_id = %s
                      AND d.id <> original.source_document_id
                      AND d.portfolio_id = e.portfolio_id
                      AND d.source_format IN ('trade_republic', 'trade_republic_csv')
                      AND d.status <> 'REVERSED'
                      AND duplicate.normalization_status = 'DUPLICATE'
                      AND e.status <> 'VOIDED'
                )
                """,
                (source_document_id,),
            ).fetchone()[0]
            if overlap:
                raise RuntimeError("Document has active overlapping evidence; reconcile it first")

        synced = connection.execute(
            """
            SELECT count(*)
            FROM external_sync_records esr
            JOIN financial_events fe ON fe.id = esr.financial_event_id
            JOIN source_records sr ON sr.id = fe.source_record_id
            WHERE sr.source_document_id = %s
              AND esr.sync_status = 'SYNCED'
            """,
            (source_document_id,),
        ).fetchone()[0]
        if synced:
            raise RuntimeError(
                "Document has externally synced events; reconcile the external system first"
            )

        event_count = connection.execute(
            """
            UPDATE financial_events fe
            SET status = 'VOIDED', voided_at = now(), void_reason = %s
            FROM source_records sr
            WHERE fe.source_record_id = sr.id
              AND sr.source_document_id = %s
            """,
            (reason, source_document_id),
        ).rowcount

        connection.execute(
            """
            UPDATE source_documents
            SET status = 'REVERSED', reversed_at = now(), reversal_reason = %s
            WHERE id = %s
            """,
            (reason, source_document_id),
        )

    return {
        "source_document_id": source_document_id,
        "reversed": True,
        "event_count": event_count,
    }
