import os
from pathlib import Path

import pytest

from investment_ledger.migrations import apply_migrations


psycopg = pytest.importorskip("psycopg")


MIGRATIONS_DIR = Path(__file__).parents[1] / "db" / "migrations"


def test_initial_schema_executes_in_postgresql():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with psycopg.connect(database_url, autocommit=True) as connection:
        first_run = apply_migrations(connection, MIGRATIONS_DIR)
        second_run = apply_migrations(connection, MIGRATIONS_DIR)

        assert first_run == [
            "001_initial_ledger.sql",
            "002_allow_event_dependent_quantities.sql",
            "003_add_document_reversal.sql",
            "004_add_external_reversal_state.sql",
            "005_add_reversal_request_origin.sql",
            "006_add_source_provenance.sql",
            "007_add_temporal_provenance.sql",
            "008_add_fx_rate_provenance.sql",
            "009_validate_fx_context.sql",
            "010_add_tenant_display_preferences.sql",
            "011_add_event_timestamp.sql",
            "012_enforce_currency_code_format.sql",
            "013_validate_original_amount_context.sql",
            "014_add_global_tax_subject_model.sql",
            "015_enforce_tenant_isolation.sql",
            "016_harden_tenant_account_and_portfolio_integrity.sql",
            "017_enable_tenant_rls.sql",
            "018_add_event_subtype.sql",
            "019_add_source_adapter_version.sql",
            "020_add_transfer_lineage.sql",
            "021_add_calculation_snapshot.sql",
            "022_add_portfolio_service_periods.sql",
            "023_add_event_service_period.sql",
            "024_add_documentary_evidence_links.sql",
            "025_add_event_corrections.sql",
            "026_add_income_distribution_details.sql",
        ]
        assert second_run == []
        assert connection.execute(
            "SELECT count(*) FROM schema_migrations"
        ).fetchone() == (26,)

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
            "tenant_preferences",
            "tax_subjects",
            "tax_residencies",
            "tax_profiles",
            "financial_accounts",
            "tax_calculation_runs",
        } <= table_names

        preference_columns = {
            row[0]
            for row in connection.execute(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND table_name = 'tenant_preferences'
                """
            )
        }
        assert {
            "display_locale",
            "display_timezone",
            "display_currency",
            "display_calendar",
        } <= preference_columns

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

        tenant_scoped_tables = (
            "tax_residencies",
            "tax_profiles",
            "financial_accounts",
            "tax_calculation_runs",
        )
        for table_name in tenant_scoped_tables:
            columns = {
                row[0]
                for row in connection.execute(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                      AND table_name = %s
                    """,
                    (table_name,),
                )
            }
            assert "tenant_id" in columns

        assert connection.execute(
            """
            SELECT conname
            FROM pg_constraint
            WHERE conrelid = 'financial_accounts'::regclass
              AND conname = 'financial_accounts_tenant_broker_external_unique'
            """
        ).fetchone() == ("financial_accounts_tenant_broker_external_unique",)

        assert connection.execute(
            """
            SELECT conname, convalidated
            FROM pg_constraint
            WHERE conrelid = 'portfolios'::regclass
              AND conname = 'portfolios_subject_account_required'
            """
        ).fetchone() == ("portfolios_subject_account_required", False)

        event_columns = {
            row[0]
            for row in connection.execute(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND table_name = 'financial_events'
                """
            )
        }
        assert "event_timestamp" in event_columns
        calculation_columns = {
            row[0]
            for row in connection.execute(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND table_name = 'tax_calculation_runs'
                """
            )
        }
        assert {
            "input_event_ids",
            "result_snapshot",
            "completed_at",
        } <= calculation_columns
        assert {"fx_rate_source", "fx_rate_timestamp"} <= event_columns
        assert {"transfer_lineage_id", "transfer_role"} <= event_columns

        transfer_role_constraint = connection.execute(
            """
            SELECT conname
            FROM pg_constraint
            WHERE conrelid = 'financial_events'::regclass
              AND conname = 'financial_events_transfer_lineage_required'
            """
        ).fetchone()
        assert transfer_role_constraint == (
            "financial_events_transfer_lineage_required",
        )

        provenance_columns = {
            row[0]
            for row in connection.execute(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND table_name = 'source_documents'
                """
            )
        }
        assert {
            "source_kind",
            "source_system",
            "entered_by",
            "entry_reason",
            "source_reference",
            "source_locale",
            "source_timezone",
            "source_calendar",
        } <= provenance_columns


def test_rls_isolates_tenants_for_non_owner_role():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with psycopg.connect(database_url, autocommit=True) as connection:
        assert connection.execute(
        """
        SELECT relrowsecurity, relforcerowsecurity
        FROM pg_class
        WHERE oid = 'portfolios'::regclass
        """
    ).fetchone() == (True, True)

        connection.execute(
            "DO $$ BEGIN CREATE ROLE tenant_rls_test_user NOLOGIN; "
            "EXCEPTION WHEN duplicate_object THEN NULL; END $$"
        )
        tenant_one = connection.execute(
            "INSERT INTO tenants (name) VALUES (%s) RETURNING id",
            ("RLS tenant one",),
        ).fetchone()[0]
        tenant_two = connection.execute(
            "INSERT INTO tenants (name) VALUES (%s) RETURNING id",
            ("RLS tenant two",),
        ).fetchone()[0]
        broker_id = connection.execute(
            """
            INSERT INTO brokers (provider_code, display_name)
            VALUES (%s, %s)
            RETURNING id
            """,
            ("RLS_TEST", "RLS test broker"),
        ).fetchone()[0]
        subject_one = connection.execute(
            """
            INSERT INTO tax_subjects (tenant_id, subject_type, legal_name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (tenant_one, "INDIVIDUAL", "RLS person one"),
        ).fetchone()[0]
        subject_two = connection.execute(
            """
            INSERT INTO tax_subjects (tenant_id, subject_type, legal_name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (tenant_two, "INDIVIDUAL", "RLS person two"),
        ).fetchone()[0]
        account_one = connection.execute(
            """
            INSERT INTO financial_accounts
                (
                    tenant_id, subject_id, broker_id, account_type,
                    external_account_id
                )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
            """,
            (tenant_one, subject_one, broker_id, "TAXABLE_BROKERAGE", "rls-one"),
        ).fetchone()[0]
        account_two = connection.execute(
            """
            INSERT INTO financial_accounts
                (
                    tenant_id, subject_id, broker_id, account_type,
                    external_account_id
                )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
            """,
            (tenant_two, subject_two, broker_id, "TAXABLE_BROKERAGE", "rls-two"),
        ).fetchone()[0]
        connection.execute(
            """
            INSERT INTO portfolios
                (
                    tenant_id, broker_id, external_account_id, display_name,
                    base_currency, subject_id, financial_account_id
                )
            VALUES (%s, %s, %s, %s, %s, %s, %s),
                   (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                tenant_one, broker_id, "rls-one", "RLS one", "EUR",
                subject_one, account_one,
                tenant_two, broker_id, "rls-two", "RLS two", "EUR",
                subject_two, account_two,
            ),
        )
        connection.execute(
            "GRANT USAGE ON SCHEMA public, app TO tenant_rls_test_user"
        )
        connection.execute(
            "GRANT SELECT ON tenants, portfolios TO tenant_rls_test_user"
        )
        connection.execute("SET ROLE tenant_rls_test_user")

        connection.execute(
            "SELECT set_config('app.tenant_id', %s, false)",
            (str(tenant_one),),
        )
        assert connection.execute(
            "SELECT count(*) FROM portfolios"
        ).fetchone() == (1,)
        assert connection.execute(
            "SELECT tenant_id FROM portfolios"
        ).fetchone() == (tenant_one,)

        connection.execute(
            "SELECT set_config('app.tenant_id', %s, false)",
            (str(tenant_two),),
        )
        assert connection.execute(
            "SELECT count(*) FROM portfolios"
        ).fetchone() == (1,)
        assert connection.execute(
            "SELECT tenant_id FROM portfolios"
        ).fetchone() == (tenant_two,)

        connection.execute(
            "SELECT set_config('app.tenant_id', '', false)"
        )
        assert connection.execute(
            "SELECT count(*) FROM portfolios"
        ).fetchone() == (0,)

        connection.execute("RESET ROLE")
        connection.execute("DROP OWNED BY tenant_rls_test_user")
        connection.execute("DROP ROLE tenant_rls_test_user")
