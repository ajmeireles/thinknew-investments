"""Tenant-aware creation of tax subjects and financial accounts."""

from __future__ import annotations

from datetime import date
from typing import Any
from uuid import UUID, uuid4


def create_tax_subject(
    connection: Any,
    *,
    tenant_id: UUID,
    subject_type: str,
    legal_name: str,
    birth_or_incorporation_date: date | None = None,
    country_of_incorporation: str | None = None,
) -> UUID:
    if not subject_type.strip():
        raise ValueError("subject_type must not be empty")
    if not legal_name.strip():
        raise ValueError("legal_name must not be empty")

    subject_id = uuid4()
    with connection.transaction():
        connection.execute(
            """
            INSERT INTO tax_subjects
                (
                    id, tenant_id, subject_type, legal_name,
                    birth_or_incorporation_date, country_of_incorporation
                )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                subject_id,
                tenant_id,
                subject_type.strip().upper(),
                legal_name.strip(),
                birth_or_incorporation_date,
                country_of_incorporation,
            ),
        )
    return subject_id


def create_financial_account(
    connection: Any,
    *,
    tenant_id: UUID,
    subject_id: UUID,
    broker_id: UUID | None,
    account_type: str,
    account_jurisdiction: str | None = None,
    external_account_id: str | None = None,
) -> UUID:
    if not account_type.strip():
        raise ValueError("account_type must not be empty")

    account_id = uuid4()
    with connection.transaction():
        owner = connection.execute(
            """
            SELECT 1
            FROM tax_subjects
            WHERE id = %s AND tenant_id = %s
            """,
            (subject_id, tenant_id),
        ).fetchone()
        if owner is None:
            raise ValueError("subject does not belong to tenant")

        connection.execute(
            """
            INSERT INTO financial_accounts
                (
                    id, tenant_id, subject_id, broker_id, account_type,
                    account_jurisdiction, external_account_id
                )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                account_id,
                tenant_id,
                subject_id,
                broker_id,
                account_type.strip().upper(),
                account_jurisdiction,
                external_account_id,
            ),
        )
    return account_id
