"""Persist normalized ledger records in PostgreSQL."""

from __future__ import annotations

import hashlib
import json
from datetime import date
from decimal import Decimal
from typing import Any
from uuid import uuid4

from investment_ledger.currency import normalize_currency_code, validate_event_currency_context
from investment_ledger.database import set_tenant_context


def _as_date(value: str | None) -> date | None:
    if value is None or value == "":
        return None
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"Invalid event date: {value!r}") from exc


def _document_hash(content: str | bytes) -> str:
    payload = content.encode("utf-8") if isinstance(content, str) else content
    return hashlib.sha256(payload).hexdigest()


def _persist_dividend_details(connection, event_id, event_data, details):
    if event_data.get("event_type") != "DIVIDEND" or details.get("income_kind", "DIVIDEND") != "DIVIDEND":
        raise ValueError("Only dividend distribution details are supported")
    if details.get("evidence_source_document_id") is not None:
        raise ValueError("External evidence references are not supported")
    quantity = details["entitlement_quantity"]
    amount = details["distribution_per_unit_amount"]
    gross = details.get("gross_original_amount")
    for value in (quantity, amount, gross):
        if value is not None and (
            not isinstance(value, Decimal) or not value.is_finite()
        ):
            raise ValueError("Distribution amounts must be finite Decimal values")
    currency = normalize_currency_code(details["distribution_unit_currency"])
    gross_currency = normalize_currency_code(details.get("gross_original_currency"))
    if currency is None or (gross is None) != (gross_currency is None):
        raise ValueError("Distribution currency or original amount/currency pair is invalid")
    connection.execute(
        """
        INSERT INTO income_distribution_details (
            financial_event_id, income_kind, entitlement_quantity,
            distribution_per_unit_amount, distribution_unit_currency,
            gross_original_amount, gross_original_currency, ex_date,
            record_date, calculation_status
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            event_id, "DIVIDEND", quantity, amount, currency, gross,
            gross_currency, _as_date(details.get("ex_date")),
            _as_date(details.get("record_date")), details["calculation_status"],
        ),
    )


def _validate_service_period(connection, portfolio_id, period_id):
    if period_id is None:
        return
    period = connection.execute(
        "SELECT id FROM portfolio_service_periods WHERE id = %s AND portfolio_id = %s",
        (period_id, portfolio_id),
    ).fetchone()
    if period is None:
        raise ValueError("service period does not belong to the requested portfolio")


def _correction_json(value):
    if isinstance(value, Decimal) and value.is_finite():
        return str(value)
    raise ValueError("Unsupported correction snapshot value")


def _validate_correction_snapshot(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError("Correction snapshot keys must be strings")
            _validate_correction_snapshot(item)
    elif isinstance(value, list):
        for item in value:
            _validate_correction_snapshot(item)
    elif isinstance(value, float):
        raise ValueError("Correction snapshots must not contain floats")


def _persist_requested_correction(connection, event_id, correction):
    if correction.get("status", "REQUESTED") != "REQUESTED":
        raise ValueError("Only requested corrections are supported")
    if any(correction.get(key) is not None for key in (
        "evidence_source_document_id", "applied_at", "applied_by", "requested_at"
    )):
        raise ValueError("External evidence or supplied lifecycle metadata is not supported")
    for key in ("requested_by", "reason"):
        if not isinstance(correction.get(key), str) or not correction[key].strip():
            raise ValueError("Correction operator and reason are required")
    snapshots = []
    for key in ("original_snapshot", "corrected_snapshot"):
        snapshot = correction[key]
        if not isinstance(snapshot, dict) or not snapshot:
            raise ValueError("Correction snapshots must be nonempty objects")
        _validate_correction_snapshot(snapshot)
        snapshots.append(json.dumps(snapshot, default=_correction_json, allow_nan=False))
    connection.execute(
        """
        INSERT INTO financial_event_corrections
            (financial_event_id, correction_kind, requested_by, reason,
             original_snapshot, corrected_snapshot, status)
        VALUES (%s, %s, %s, %s, %s, %s, 'REQUESTED')
        """,
        (
            event_id, correction["correction_kind"], correction["requested_by"],
            correction["reason"], *snapshots,
        ),
    )


def persist_document(
    connection: Any,
    *,
    tenant_id: str,
    portfolio_id: str,
    source_format: str,
    source_filename: str | None,
    source_content: str | bytes,
    records: list[dict[str, Any]],
    source_kind: str = "UNKNOWN",
    source_system: str | None = None,
    entered_by: str | None = None,
    entry_reason: str | None = None,
    source_reference: str | None = None,
    source_locale: str | None = None,
    source_timezone: str | None = None,
    source_calendar: str = "gregorian",
    adapter_version: str = "UNVERSIONED",
    portfolio_service_period_id: str | None = None,
) -> dict[str, Any]:
    """Insert one source document and its records exactly once.

    The caller supplies an open psycopg connection. All inserts happen in one
    transaction. A repeated portfolio/document hash returns without inserting
    duplicate source rows or financial events.

    A transaction-scoped PostgreSQL advisory lock serializes the existence check
    and insert for the same portfolio/content hash. This closes the race where
    two workers could both observe no row before either worker commits.
    """
    content_sha256 = _document_hash(source_content)

    with connection.transaction():
        set_tenant_context(connection, tenant_id)
        portfolio = connection.execute(
            """
            SELECT tenant_id
            FROM portfolios
            WHERE id = %s
            """,
            (portfolio_id,),
        ).fetchone()
        if portfolio is None or str(portfolio[0]) != str(tenant_id):
            raise ValueError("portfolio does not belong to the requested tenant")

        connection.execute(
            """
            SELECT pg_advisory_xact_lock(
                hashtextextended(%s || ':' || %s, 0)
            )
            """,
            (str(portfolio_id), content_sha256),
        )
        existing = connection.execute(
            """
            SELECT id
            FROM source_documents
            WHERE portfolio_id = %s AND content_sha256 = %s
            """,
            (portfolio_id, content_sha256),
        ).fetchone()
        if existing is not None:
            return {
                "source_document_id": str(existing[0]),
                "inserted": False,
                "event_count": 0,
            }

        _validate_service_period(connection, portfolio_id, portfolio_service_period_id)
        source_document_id = uuid4()
        connection.execute(
            """
            INSERT INTO source_documents
                (
                    id, portfolio_id, source_format, source_filename,
                    content_sha256, source_kind, source_system,
                    adapter_version, entered_by, entry_reason, source_reference,
                    source_locale, source_timezone, source_calendar, portfolio_service_period_id
                )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
            """,
            (
                source_document_id,
                portfolio_id,
                source_format,
                source_filename,
                content_sha256,
                source_kind,
                source_system,
                adapter_version,
                entered_by,
                entry_reason,
                source_reference,
                source_locale,
                source_timezone,
                source_calendar,
                portfolio_service_period_id,
            ),
        )

        for record in records:
            source_record_data = record["source_record"]
            source_record_id = uuid4()
            connection.execute(
                """
                INSERT INTO source_records
                    (
                        id, source_document_id, row_number,
                        source_transaction_id, raw_row, raw_numeric_fields,
                        normalization_status, normalization_warnings
                    )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    source_record_id,
                    source_document_id,
                    source_record_data["row_number"],
                    source_record_data.get("source_transaction_id"),
                    json.dumps(source_record_data.get("raw_row", {})),
                    json.dumps(source_record_data.get("raw_numeric_fields", {})),
                    source_record_data.get("normalization_status", "NORMALIZED"),
                    json.dumps(source_record_data.get("normalization_warnings", [])),
                ),
            )

            event_data = record["financial_event"]
            event_period_id = event_data.get("portfolio_service_period_id")
            _validate_service_period(connection, portfolio_id, event_period_id)
            event_currency, original_currency = validate_event_currency_context(
                currency=event_data.get("currency"),
                original_currency=event_data.get("original_currency"),
                original_amount=event_data.get("original_amount"),
                fx_rate=event_data.get("fx_rate"),
            )
            instrument_id = None
            instrument_isin = event_data.get("instrument_isin")
            if instrument_isin:
                instrument = connection.execute(
                    "SELECT id FROM instruments WHERE isin = %s",
                    (instrument_isin,),
                ).fetchone()
                if instrument is None:
                    instrument_id = uuid4()
                    connection.execute(
                        """
                        INSERT INTO instruments
                            (id, isin, canonical_name, asset_class, quote_currency)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            instrument_id,
                            instrument_isin,
                            event_data.get("instrument_name") or instrument_isin,
                            event_data.get("asset_class"),
                            event_currency,
                        ),
                    )
                else:
                    instrument_id = instrument[0]

            financial_event_id = uuid4()
            connection.execute(
                """
                INSERT INTO financial_events
                    (
                        id, portfolio_id, source_record_id, instrument_id,
                        source_transaction_id, event_type, event_subtype,
                        transfer_lineage_id, transfer_role, status,
                        trade_date, value_date, settlement_date, event_timestamp,
                        quantity, unit_price, gross_amount, fee_amount,
                        source_withholding_amount, domestic_tax_amount, net_amount,
                        currency, original_amount, original_currency, fx_rate,
                        fx_rate_source, fx_rate_timestamp,
                        raw_numeric_fields, normalization_warnings, portfolio_service_period_id
                    )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
                """,
                (
                    financial_event_id,
                    portfolio_id,
                    source_record_id,
                    instrument_id,
                    event_data.get("source_transaction_id"),
                    event_data.get("event_type", "UNKNOWN"),
                    event_data.get("event_subtype"),
                    event_data.get("transfer_lineage_id"),
                    event_data.get("transfer_role"),
                    event_data.get("status", "POSTED"),
                    _as_date(event_data.get("trade_date")),
                    _as_date(event_data.get("value_date")),
                    _as_date(event_data.get("settlement_date")),
                    event_data.get("event_timestamp"),
                    event_data.get("quantity"),
                    event_data.get("unit_price"),
                    event_data.get("gross_amount"),
                    event_data.get("fee_amount"),
                    event_data.get("source_withholding_amount"),
                    event_data.get("domestic_tax_amount"),
                    event_data.get("net_amount"),
                    event_currency,
                    event_data.get("original_amount"),
                    original_currency,
                    event_data.get("fx_rate"),
                    event_data.get("fx_rate_source"),
                    event_data.get("fx_rate_timestamp"),
                    json.dumps(event_data.get("raw_numeric_fields", {})),
                    json.dumps(event_data.get("normalization_warnings", [])),
                    event_period_id,
                ),
            )

            if "income_distribution_details" in record:
                _persist_dividend_details(
                    connection, financial_event_id, event_data,
                    record["income_distribution_details"],
                )

            for correction in record.get("corrections", []):
                _persist_requested_correction(connection, financial_event_id, correction)

            for tax_data in record.get("tax_records", []):
                connection.execute(
                    """
                    INSERT INTO tax_records
                        (
                            id, financial_event_id, tax_kind, jurisdiction,
                            amount, rate, status, evidence, rule_version
                        )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        uuid4(),
                        financial_event_id,
                        tax_data["tax_kind"],
                        tax_data.get("jurisdiction"),
                        tax_data.get("amount"),
                        tax_data.get("rate"),
                        tax_data.get("status", "UNKNOWN"),
                        tax_data.get("evidence"),
                        tax_data.get("rule_version"),
                    ),
                )

    return {
        "source_document_id": str(source_document_id),
        "inserted": True,
        "event_count": len(records),
    }
