import os
from pathlib import Path
from uuid import UUID

import pytest

from investment_ledger.migrations import apply_migrations
from postgres_test_helpers import reset_public_schema
from investment_ledger.database import set_read_only_transaction
from investment_ledger.portfolio_remediation import (
    PortfolioRemediation,
    remediation_is_complete,
    validate_portfolio_remediations,
)


psycopg = pytest.importorskip("psycopg")
MIGRATIONS_DIR = Path(__file__).parents[1] / "db" / "migrations"


def test_remediation_read_only_transaction_rejects_writes():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with psycopg.connect(database_url, autocommit=True) as setup:
        reset_public_schema(setup, database_url)
        apply_migrations(setup, MIGRATIONS_DIR)

        tenant_id = setup.execute(
            "INSERT INTO tenants (name) VALUES (%s) RETURNING id",
            ("Remediation tenant",),
        ).fetchone()[0]
        broker_id = setup.execute(
            """
            INSERT INTO brokers (provider_code, display_name)
            VALUES (%s, %s)
            RETURNING id
            """,
            ("REMEDIATION_TEST", "Remediation broker"),
        ).fetchone()[0]
        subject_id = setup.execute(
            """
            INSERT INTO tax_subjects (tenant_id, subject_type, legal_name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (tenant_id, "INDIVIDUAL", "Remediation person"),
        ).fetchone()[0]
        account_id = setup.execute(
            """
            INSERT INTO financial_accounts
                (tenant_id, subject_id, broker_id, account_type)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            """,
            (tenant_id, subject_id, broker_id, "TAXABLE_BROKERAGE"),
        ).fetchone()[0]
        portfolio_id = setup.execute(
            """
            INSERT INTO portfolios
                (
                    tenant_id, broker_id, external_account_id, display_name,
                    base_currency, subject_id, financial_account_id
                )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                tenant_id,
                broker_id,
                "remediation-account",
                "Remediation portfolio",
                "EUR",
                subject_id,
                account_id,
            ),
        ).fetchone()[0]

    remediation = PortfolioRemediation(
        portfolio_id=UUID(str(portfolio_id)),
        tenant_id=UUID(str(tenant_id)),
        subject_id=UUID(str(subject_id)),
        financial_account_id=UUID(str(account_id)),
        evidence="integration fixture",
        reason="read-only boundary test",
    )

    with psycopg.connect(database_url) as connection:
        set_read_only_transaction(connection)
        results = validate_portfolio_remediations(connection, [remediation])

        assert remediation_is_complete(results)
        with pytest.raises(psycopg.errors.ReadOnlySqlTransaction):
            connection.execute(
                "UPDATE portfolios SET display_name = %s WHERE id = %s",
                ("must fail", portfolio_id),
            )
