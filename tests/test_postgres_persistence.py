import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from investment_ledger.importers.trade_republic import parse_csv
from investment_ledger.ledger_records import build_ledger_records
from investment_ledger.migrations import apply_migrations
from investment_ledger.persistence import persist_document
from investment_ledger.reversal import reverse_document


psycopg = pytest.importorskip("psycopg")

FIXTURE = Path(__file__).parent / "fixtures" / "trade_republic_minimal.csv"
MIGRATIONS_DIR = Path(__file__).parents[1] / "db" / "migrations"


def test_document_persistence_is_transactional_and_idempotent():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    source_content = FIXTURE.read_bytes()
    events = parse_csv(source_content.decode())
    records = build_ledger_records(
        events,
        portfolio_id="portfolio-001",
        source_document_id="document-placeholder",
    )

    records[4]["financial_event"]["transfer_lineage_id"] = "migration-001"
    records[4]["financial_event"]["transfer_role"] = "TRANSFER_OUT"
    records[5]["financial_event"]["transfer_lineage_id"] = "migration-001"
    records[5]["financial_event"]["transfer_role"] = "TRANSFER_IN"

    with psycopg.connect(database_url, autocommit=True) as connection:
        connection.execute("DROP SCHEMA public CASCADE")
        connection.execute("CREATE SCHEMA public")
        assert apply_migrations(connection, MIGRATIONS_DIR) == [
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

        tenant_id = connection.execute(
            """
            INSERT INTO tenants (name, tax_residence_country)
            VALUES (%s, %s)
            RETURNING id
            """,
            ("Test tenant", "PT"),
        ).fetchone()[0]
        broker_id = connection.execute(
            """
            INSERT INTO brokers (provider_code, display_name)
            VALUES (%s, %s)
            RETURNING id
            """,
            ("TEST", "Test broker"),
        ).fetchone()[0]
        subject_id = connection.execute(
            """
            INSERT INTO tax_subjects (tenant_id, subject_type, legal_name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (tenant_id, "INDIVIDUAL", "Test person"),
        ).fetchone()[0]
        financial_account_id = connection.execute(
            """
            INSERT INTO financial_accounts
                (
                    tenant_id, subject_id, broker_id, account_type,
                    account_jurisdiction, external_account_id
                )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                tenant_id,
                subject_id,
                broker_id,
                "TAXABLE_BROKERAGE",
                "PT",
                "account-001",
            ),
        ).fetchone()[0]
        second_tenant_id = connection.execute(
            """
            INSERT INTO tenants (name, tax_residence_country)
            VALUES (%s, %s)
            RETURNING id
            """,
            ("Second tenant", "PT"),
        ).fetchone()[0]
        second_subject_id = connection.execute(
            """
            INSERT INTO tax_subjects (tenant_id, subject_type, legal_name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (second_tenant_id, "INDIVIDUAL", "Second person"),
        ).fetchone()[0]
        second_account_id = connection.execute(
            """
            INSERT INTO financial_accounts
                (
                    tenant_id, subject_id, broker_id, account_type,
                    account_jurisdiction, external_account_id
                )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                second_tenant_id,
                second_subject_id,
                broker_id,
                "TAXABLE_BROKERAGE",
                "PT",
                "account-001",
            ),
        ).fetchone()[0]
        assert second_account_id is not None

        with pytest.raises(psycopg.errors.UniqueViolation):
            connection.execute(
                """
                INSERT INTO financial_accounts
                    (
                        tenant_id, subject_id, broker_id, account_type,
                        account_jurisdiction, external_account_id
                    )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    tenant_id,
                    subject_id,
                    broker_id,
                    "TAXABLE_BROKERAGE",
                    "PT",
                    "account-001",
                ),
            )

        with pytest.raises(psycopg.errors.CheckViolation):
            connection.execute(
                """
                INSERT INTO portfolios
                    (
                        tenant_id, broker_id, external_account_id,
                        display_name, base_currency, financial_account_id
                    )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    tenant_id,
                    broker_id,
                    "incomplete-subject",
                    "Incomplete subject",
                    "EUR",
                    financial_account_id,
                ),
            )

        with pytest.raises(psycopg.errors.CheckViolation):
            connection.execute(
                """
                INSERT INTO portfolios
                    (
                        tenant_id, broker_id, external_account_id,
                        display_name, base_currency, subject_id
                    )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    tenant_id,
                    broker_id,
                    "incomplete-account",
                    "Incomplete account",
                    "EUR",
                    subject_id,
                ),
            )

        with pytest.raises(psycopg.errors.ForeignKeyViolation):
            connection.execute(
                """
                INSERT INTO portfolios
                    (
                        tenant_id, broker_id, external_account_id, display_name,
                        base_currency, subject_id, financial_account_id
                    )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    tenant_id,
                    broker_id,
                    "cross-tenant-ownership",
                    "Cross tenant ownership",
                    "EUR",
                    second_subject_id,
                    second_account_id,
                ),
            )

        portfolio_id = connection.execute(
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
                "account-001",
                "Test portfolio",
                "EUR",
                subject_id,
                financial_account_id,
            ),
        ).fetchone()[0]

        first = persist_document(
            connection,
            tenant_id=str(tenant_id),

            portfolio_id=str(portfolio_id),
            source_format="trade_republic_csv",
            source_filename="fixture.csv",
            source_content=source_content,
            records=records,
            source_kind="BROKER_FILE_CSV",
            source_system="trade_republic",
            source_reference="fixture-trade-republic",
            source_locale="pt-PT",
            source_timezone="Europe/Lisbon",
            source_calendar="gregorian",
        )
        second = persist_document(
            connection,
            tenant_id=str(tenant_id),

            portfolio_id=str(portfolio_id),
            source_format="trade_republic_csv",
            source_filename="fixture.csv",
            source_content=source_content,
            records=records,
        )

        assert first["inserted"] is True
        assert first["event_count"] == 10
        assert second["inserted"] is False
        assert second["source_document_id"] == first["source_document_id"]
        assert connection.execute(
            """
            SELECT source_transaction_id, transfer_lineage_id, transfer_role
            FROM financial_events
            WHERE source_transaction_id IN (%s, %s)
            ORDER BY source_transaction_id
            """,
            ("migration-001-in", "migration-001-out"),
        ).fetchall() == [
            ("migration-001-in", "migration-001", "TRANSFER_IN"),
            ("migration-001-out", "migration-001", "TRANSFER_OUT"),
        ]

        assert connection.execute(
            """
            SELECT source_kind, source_system, source_reference,
                   source_locale, source_timezone, source_calendar
            FROM source_documents
            WHERE id = %s
            """,
            (first["source_document_id"],),
        ).fetchone() == (
            "BROKER_FILE_CSV",
            "trade_republic",
            "fixture-trade-republic",
            "pt-PT",
            "Europe/Lisbon",
            "gregorian",
        )

        counts = {
            table: connection.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            for table in (
                "source_documents",
                "source_records",
                "financial_events",
                "tax_records",
            )
        }
        assert counts == {
            "source_documents": 1,
            "source_records": 10,
            "financial_events": 10,
            "tax_records": 3,
        }

        reversed_result = reverse_document(
            connection,
            source_document_id=first["source_document_id"],
            reason="Validation found an incorrect source mapping",
        )
        repeated_result = reverse_document(
            connection,
            source_document_id=first["source_document_id"],
            reason="Repeated reversal request",
        )

        assert reversed_result == {
            "source_document_id": first["source_document_id"],
            "reversed": True,
            "event_count": 10,
        }
        assert repeated_result == {
            "source_document_id": first["source_document_id"],
            "reversed": False,
            "event_count": 0,
        }
        assert connection.execute(
            "SELECT status FROM source_documents"
        ).fetchone() == ("REVERSED",)
        assert connection.execute(
            "SELECT count(*) FROM financial_events WHERE status = 'VOIDED'"
        ).fetchone() == (10,)

        concurrent_content = source_content + b"\n"

        def import_from_worker(_worker_number):
            with psycopg.connect(database_url, autocommit=True) as worker_connection:
                return persist_document(
                    worker_connection,
                    tenant_id=str(tenant_id),

                    portfolio_id=str(portfolio_id),
                    source_format="trade_republic_csv",
                    source_filename="concurrent-fixture.csv",
                    source_content=concurrent_content,
                    records=records,
                    source_kind="BROKER_FILE_CSV",
                    source_system="trade_republic",
                    source_locale="pt-PT",
                    source_timezone="Europe/Lisbon",
                )

        with ThreadPoolExecutor(max_workers=2) as executor:
            concurrent_results = list(executor.map(import_from_worker, (1, 2)))

        assert sum(result["inserted"] for result in concurrent_results) == 1
        assert sum(not result["inserted"] for result in concurrent_results) == 1
        assert len(
            {result["source_document_id"] for result in concurrent_results}
        ) == 1
        assert connection.execute(
            "SELECT count(*) FROM source_documents"
        ).fetchone() == (2,)
