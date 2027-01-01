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
        invalid["source_record"] = {**records[2]["source_record"], "source_transaction_id": "invalid-new"}
        invalid["financial_event"] = {**records[2]["financial_event"], "source_transaction_id": "invalid-new"}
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

        with pytest.raises(psycopg.errors.RaiseException, match="identity is immutable"), connection.transaction():
            connection.execute(
                """
                UPDATE financial_events SET source_transaction_id = 'changed-identity'
                WHERE portfolio_id = %s
                """,
                (portfolio_id,),
            )

        with pytest.raises(psycopg.errors.RaiseException, match="document provenance is immutable"), connection.transaction():
            connection.execute(
                "UPDATE source_documents SET source_format = 'other' WHERE id = %s",
                (first["source_document_id"],),
            )
        with pytest.raises(psycopg.errors.RaiseException, match="source provenance is immutable"), connection.transaction():
            connection.execute(
                "UPDATE source_records SET source_transaction_id = 'changed' WHERE source_document_id = %s",
                (first["source_document_id"],),
            )

        # Direct SQL must not bypass the account-scoped unique index.
        with pytest.raises(psycopg.errors.UniqueViolation), connection.transaction():
            duplicate_source = connection.execute(
                """
                INSERT INTO source_records (
                    source_document_id, row_number, source_transaction_id, raw_row
                )
                SELECT source_document_id, 9999, source_transaction_id, raw_row
                FROM source_records WHERE source_document_id = %s AND row_number = 1
                RETURNING id, source_transaction_id
                """,
                (first["source_document_id"],),
            ).fetchone()
            connection.execute(
                """
                INSERT INTO financial_events (
                    portfolio_id, source_record_id, source_transaction_id, event_type
                ) VALUES (%s, %s, %s, 'BUY')
                """,
                (portfolio_id, duplicate_source[0], duplicate_source[1]),
            )

        overlap = persist_document(
            connection, tenant_id=str(tenant_id), portfolio_id=str(portfolio_id),
            source_format="trade_republic", source_filename="overlap.csv",
            source_content=source_content + b"\n", records=records,
        )
        assert overlap["event_count"] == 0
        assert connection.execute(
            "SELECT count(*) FROM financial_events"
        ).fetchone() == (10,)
        assert connection.execute(
            "SELECT count(*) FROM source_records WHERE normalization_status = 'DUPLICATE'"
        ).fetchone() == (10,)
        conflict = {
            **records[0],
            "source_record": {
                **records[0]["source_record"],
                "raw_row": {"changed": "synthetic"},
            },
        }
        with pytest.raises(ValueError, match="Conflicting Trade Republic"):
            persist_document(
                connection, tenant_id=str(tenant_id), portfolio_id=str(portfolio_id),
                source_format="trade_republic", source_filename=None,
                source_content=b"conflicting synthetic evidence", records=[conflict],
            )

        # A distinct export contains both an existing and a new transaction.
        new_record = {
            **records[0],
            "source_record": {
                **records[0]["source_record"],
                "source_transaction_id": "synthetic-new",
                "row_number": 2,
            },
            "financial_event": {
                **records[0]["financial_event"],
                "source_transaction_id": "synthetic-new",
            },
        }
        def import_overlap(suffix):
            with psycopg.connect(database_url, autocommit=True) as worker:
                return persist_document(
                    worker, tenant_id=str(tenant_id), portfolio_id=str(portfolio_id),
                    source_format="trade_republic", source_filename=None,
                    source_content=b"synthetic overlapping export " + suffix,
                    records=[records[0], new_record],
                )

        with ThreadPoolExecutor(max_workers=2) as executor:
            mixed_results = list(executor.map(import_overlap, (b"A", b"B")))
        assert sum(result["event_count"] for result in mixed_results) == 1
        assert connection.execute(
            "SELECT count(*) FROM financial_events WHERE source_transaction_id = %s",
            ("synthetic-new",),
        ).fetchone() == (1,)

        other_portfolio = connection.execute(
            """
            INSERT INTO portfolios (
                tenant_id, broker_id, external_account_id, display_name,
                base_currency, subject_id, financial_account_id
            ) VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
            """,
            (tenant_id, broker_id, "other-portfolio", "Other portfolio",
             "EUR", subject_id, financial_account_id),
        ).fetchone()[0]
        with pytest.raises(ValueError, match="another portfolio"):
            persist_document(
                connection, tenant_id=str(tenant_id),
                portfolio_id=str(other_portfolio), source_format="trade_republic",
                source_filename=None, source_content=source_content, records=records,
            )

        # Identical provider transaction IDs in another tenant/account are independent.
        independent_portfolio = connection.execute(
            """
            INSERT INTO portfolios (
                tenant_id, broker_id, external_account_id, display_name,
                base_currency, subject_id, financial_account_id
            ) VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
            """,
            (second_tenant_id, broker_id, "account-001", "Independent portfolio",
             "EUR", second_subject_id, second_account_id),
        ).fetchone()[0]
        independent = persist_document(
            connection, tenant_id=str(second_tenant_id),
            portfolio_id=str(independent_portfolio), source_format="trade_republic",
            source_filename=None, source_content=b"independent synthetic export",
            records=[records[0]],
        )
        assert independent["event_count"] == 1

        with pytest.raises(RuntimeError, match="active overlapping evidence"):
            reverse_document(
                connection, source_document_id=first["source_document_id"],
                reason="Unsafe reversal",
            )
        reverse_document(
            connection, source_document_id=overlap["source_document_id"],
            reason="Test cleanup",
        )
        for result in sorted(mixed_results, key=lambda item: item["event_count"]):
            reverse_document(
                connection, source_document_id=result["source_document_id"],
                reason="Test cleanup",
            )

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
            "SELECT status FROM source_documents WHERE id = %s", (first["source_document_id"],)
        ).fetchone() == ("REVERSED",)
        assert connection.execute(
            "SELECT count(*) FROM financial_events WHERE status = 'VOIDED'"
        ).fetchone() == (11,)

        concurrent_content = source_content + b"\n\n"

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
        ).fetchone() == (6,)
