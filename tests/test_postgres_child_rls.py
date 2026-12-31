import os
from pathlib import Path

import pytest

from investment_ledger.migrations import apply_migrations
from tests.postgres_test_helpers import reset_public_schema


psycopg = pytest.importorskip("psycopg")

MIGRATIONS_DIR = Path(__file__).parents[1] / "db" / "migrations"


def test_new_financial_tables_are_isolated_by_tenant():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with psycopg.connect(database_url, autocommit=True) as connection:
        reset_public_schema(connection, database_url)
        apply_migrations(connection, MIGRATIONS_DIR)

        tenant_ids = [
            connection.execute(
                "INSERT INTO tenants (name) VALUES (%s) RETURNING id",
                (f"RLS child tenant {index}",),
            ).fetchone()[0]
            for index in (1, 2)
        ]
        broker_id = connection.execute(
            """
            INSERT INTO brokers (provider_code, display_name)
            VALUES (%s, %s)
            RETURNING id
            """,
            ("RLS_CHILD_TEST", "RLS child test broker"),
        ).fetchone()[0]

        portfolios = []
        events = []
        for index, tenant_id in enumerate(tenant_ids, start=1):
            subject_id = connection.execute(
                """
                INSERT INTO tax_subjects (tenant_id, subject_type, legal_name)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (tenant_id, "INDIVIDUAL", f"RLS child person {index}"),
            ).fetchone()[0]
            account_id = connection.execute(
                """
                INSERT INTO financial_accounts
                    (tenant_id, subject_id, broker_id, account_type,
                     external_account_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    tenant_id,
                    subject_id,
                    broker_id,
                    "TAXABLE_BROKERAGE",
                    f"rls-child-account-{index}",
                ),
            ).fetchone()[0]
            portfolio_id = connection.execute(
                """
                INSERT INTO portfolios
                    (
                        tenant_id, broker_id, external_account_id,
                        display_name, base_currency, subject_id,
                        financial_account_id
                    )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    tenant_id,
                    broker_id,
                    f"rls-child-portfolio-{index}",
                    f"RLS child portfolio {index}",
                    "EUR",
                    subject_id,
                    account_id,
                ),
            ).fetchone()[0]
            event_id = connection.execute(
                """
                INSERT INTO financial_events
                    (portfolio_id, event_type, value_date, currency)
                VALUES (%s, %s, %s, %s)
                RETURNING id
                """,
                (portfolio_id, "DIVIDEND", "2026-01-01", "EUR"),
            ).fetchone()[0]
            connection.execute(
                """
                INSERT INTO portfolio_service_periods
                    (
                        portfolio_id, provider_branch_code, branch_country,
                        effective_from
                    )
                VALUES (%s, %s, %s, %s)
                """,
                (portfolio_id, f"RLS_BRANCH_{index}", "PT", "2026-01-01"),
            )
            connection.execute(
                """
                INSERT INTO financial_event_corrections
                    (
                        financial_event_id, correction_kind, requested_by,
                        reason, original_snapshot, corrected_snapshot
                    )
                VALUES (%s, %s, %s, %s, %s::jsonb, %s::jsonb)
                """,
                (
                    event_id,
                    "MANUAL_CORRECTION",
                    "test",
                    "RLS test",
                    "{}",
                    "{}",
                ),
            )
            connection.execute(
                """
                INSERT INTO income_distribution_details
                    (
                        financial_event_id, entitlement_quantity,
                        distribution_per_unit_amount, distribution_unit_currency
                    )
                VALUES (%s, %s, %s, %s)
                """,
                (event_id, "1.5", "0.25", "EUR"),
            )
            portfolios.append(portfolio_id)
            events.append(event_id)

        connection.execute("DO $$ BEGIN CREATE ROLE tenant_child_rls_test NOLOGIN; EXCEPTION WHEN duplicate_object THEN NULL; END $$")
        connection.execute("GRANT USAGE ON SCHEMA public, app TO tenant_child_rls_test")
        connection.execute(
            """
            GRANT SELECT ON portfolios, financial_events,
                portfolio_service_periods, financial_event_corrections,
                income_distribution_details
            TO tenant_child_rls_test
            """
        )
        connection.execute("SET ROLE tenant_child_rls_test")

        for tenant_id in tenant_ids:
            connection.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (str(tenant_id),),
            )
            assert connection.execute(
                "SELECT count(*) FROM portfolio_service_periods"
            ).fetchone() == (1,)
            assert connection.execute(
                "SELECT count(*) FROM financial_event_corrections"
            ).fetchone() == (1,)
            assert connection.execute(
                "SELECT count(*) FROM income_distribution_details"
            ).fetchone() == (1,)

        connection.execute("SELECT set_config('app.tenant_id', '', false)")
        assert connection.execute(
            "SELECT count(*) FROM portfolio_service_periods"
        ).fetchone() == (0,)
        assert connection.execute(
            "SELECT count(*) FROM financial_event_corrections"
        ).fetchone() == (0,)
        assert connection.execute(
            "SELECT count(*) FROM income_distribution_details"
        ).fetchone() == (0,)

        connection.execute("RESET ROLE")
        connection.execute("DROP OWNED BY tenant_child_rls_test")
        connection.execute("DROP ROLE tenant_child_rls_test")
