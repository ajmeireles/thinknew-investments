import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from decimal import Decimal

import pytest

from investment_ledger.importers.trade_republic import parse_csv
from investment_ledger.ledger_records import build_ledger_records
from investment_ledger.migrations import apply_migrations
from investment_ledger.persistence import persist_document
from investment_ledger.reversal import reverse_document
from postgres_test_helpers import reset_public_schema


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

    records[2]["income_distribution_details"] = {
        "entitlement_quantity": Decimal("2.123456789"),
        "distribution_per_unit_amount": Decimal("0.123456789"),
        "distribution_unit_currency": "USD",
        "calculation_status": "DOCUMENTARY_CONFIRMED",
    }

    records[2]["corrections"] = [{
        "correction_kind": "MANUAL_CORRECTION",
        "requested_by": "synthetic-operator",
        "reason": "Synthetic correction request",
        "original_snapshot": {"net_amount": Decimal("7.14")},
        "corrected_snapshot": {"net_amount": Decimal("7.123456789")},
    }]

    records[4]["financial_event"]["transfer_lineage_id"] = "migration-001"
    records[4]["financial_event"]["transfer_role"] = "TRANSFER_OUT"
    records[5]["financial_event"]["transfer_lineage_id"] = "migration-001"
    records[5]["financial_event"]["transfer_role"] = "TRANSFER_IN"

    with psycopg.connect(database_url, autocommit=True) as connection:
        reset_public_schema(connection, database_url)
        expected_migrations = sorted(
            migration.name for migration in MIGRATIONS_DIR.glob("*.sql")
        )
        assert apply_migrations(connection, MIGRATIONS_DIR) == expected_migrations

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

        period_id = connection.execute(
            """
            INSERT INTO portfolio_service_periods
                (portfolio_id, provider_branch_code, branch_country, effective_from)
            VALUES (%s, %s, %s, %s) RETURNING id
            """,
            (portfolio_id, "TEST", "PT", "2020-01-01"),
        ).fetchone()[0]
        records[2]["financial_event"]["portfolio_service_period_id"] = str(period_id)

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
            portfolio_service_period_id=str(period_id),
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

        assert connection.execute(
            "SELECT portfolio_service_period_id FROM source_documents"
        ).fetchone() == (period_id,)
        assert connection.execute(
            "SELECT portfolio_service_period_id FROM financial_events "
            "WHERE portfolio_service_period_id IS NOT NULL"
        ).fetchall() == [(period_id,)]
        invalid_period = dict(records[2])
        invalid_period["financial_event"] = {
            **records[2]["financial_event"],
            "portfolio_service_period_id": "00000000-0000-0000-0000-000000000001",
        }
        with pytest.raises(ValueError, match="service period does not belong"):
            persist_document(
                connection, tenant_id=str(tenant_id), portfolio_id=str(portfolio_id),
                source_format="trade_republic_csv", source_filename=None,
                source_content=b"invalid period", records=[invalid_period],
            )
        assert connection.execute(
            """
            SELECT c.status, c.original_snapshot, c.corrected_snapshot,
                   c.applied_at, c.applied_by, e.net_amount
            FROM financial_event_corrections c
            JOIN financial_events e ON e.id = c.financial_event_id
            """
        ).fetchall() == [
            ("REQUESTED", {"net_amount": "7.14"}, {"net_amount": "7.123456789"},
             None, None, Decimal("7.14"))
        ]
        invalid_correction = dict(records[2])
        invalid_correction["corrections"] = [
            {**records[2]["corrections"][0], "status": "APPLIED"}
        ]
        with pytest.raises(ValueError, match="Only requested corrections"):
            persist_document(
                connection, tenant_id=str(tenant_id), portfolio_id=str(portfolio_id),
                source_format="trade_republic_csv", source_filename=None,
                source_content=b"invalid correction", records=[invalid_correction],
            )
        assert connection.execute(
            "SELECT count(*) FROM financial_event_corrections"
        ).fetchone() == (1,)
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

        assert connection.execute(
            """
            SELECT e.source_transaction_id, d.entitlement_quantity,
                   d.distribution_per_unit_amount, d.distribution_unit_currency,
                   d.calculation_status
            FROM income_distribution_details d
            JOIN financial_events e ON e.id = d.financial_event_id
            """
        ).fetchall() == [
            ("dividend-001", Decimal("2.123456789"), Decimal("0.123456789"),
             "USD", "DOCUMENTARY_CONFIRMED")
        ]
        invalid = dict(records[2])
        invalid["income_distribution_details"] = {
            **records[2]["income_distribution_details"],
            "entitlement_quantity": Decimal(-1),
        }
        with pytest.raises(psycopg.errors.CheckViolation):
            persist_document(
                connection, tenant_id=str(tenant_id),
                portfolio_id=str(portfolio_id), source_format="trade_republic_csv",
                source_filename="invalid.csv", source_content=b"invalid synthetic",
                records=[invalid],
            )
        assert connection.execute(
            "SELECT count(*) FROM source_documents"
        ).fetchone() == (1,)
        assert connection.execute(
            "SELECT count(*) FROM financial_events"
        ).fetchone() == (10,)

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
