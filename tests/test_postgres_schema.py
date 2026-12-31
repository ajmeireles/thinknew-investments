import os
from pathlib import Path

import pytest

psycopg = pytest.importorskip("psycopg")


MIGRATION = Path(__file__).parents[1] / "db" / "migrations" / "001_initial_ledger.sql"


def test_initial_schema_executes_in_postgresql():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with psycopg.connect(database_url, autocommit=True) as connection:
        connection.execute(MIGRATION.read_text())

        table_names = {
            row[0]
            for row in connection.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                """
            )
        }

        assert {
            "tenants",
            "brokers",
            "portfolios",
            "source_documents",
            "source_records",
            "instruments",
            "financial_events",
            "tax_records",
            "external_sync_records",
        } <= table_names

        quantity_type = connection.execute(
            """
            SELECT data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name = 'financial_events'
              AND column_name = 'quantity'
            """
        ).fetchone()

        assert quantity_type == ("numeric",)
