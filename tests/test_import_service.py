import os
from decimal import Decimal
from pathlib import Path

import pytest

from investment_ledger.external_reversal import record_external_reversal
from investment_ledger.import_service import import_trade_republic
from investment_ledger.migrations import apply_migrations
from postgres_test_helpers import reset_public_schema


psycopg = pytest.importorskip("psycopg")

FIXTURE = Path(__file__).parent / "fixtures" / "trade_republic_minimal.csv"
MIGRATIONS_DIR = Path(__file__).parents[1] / "db" / "migrations"


def test_trade_republic_import_service_persists_fixture():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with psycopg.connect(database_url, autocommit=True) as connection:
        reset_public_schema(connection, database_url)
        apply_migrations(connection, MIGRATIONS_DIR)

        tenant_id = connection.execute(
            """
            INSERT INTO tenants (name, tax_residence_country)
            VALUES (%s, %s)
            RETURNING id
            """,
            ("Import test tenant", "PT"),
        ).fetchone()[0]
        broker_id = connection.execute(
            """
            INSERT INTO brokers (provider_code, display_name)
            VALUES (%s, %s)
            RETURNING id
            """,
            ("TRADE_REPUBLIC_TEST", "Trade Republic test"),
        ).fetchone()[0]
        subject_id = connection.execute(
            """
            INSERT INTO tax_subjects (tenant_id, subject_type, legal_name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (tenant_id, "INDIVIDUAL", "Import test person"),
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
                "account-import-001",
            ),
        ).fetchone()[0]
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
                "account-import-001",
                "Import test",
                "EUR",
                subject_id,
                financial_account_id,
            ),
        ).fetchone()[0]

        result = import_trade_republic(
            connection,
            tenant_id=str(tenant_id),
            portfolio_id=str(portfolio_id),
            source_content=FIXTURE.read_bytes(),
            source_filename=FIXTURE.name,
        )

        assert result["inserted"] is True
        assert result["normalized_event_count"] == 10
        assert result["event_count"] == 10
        assert result["movement_reconciliation"]["cash_movement_by_currency"] == {
            "EUR": Decimal("616.39")
        }
        assert result["movement_reconciliation"][
            "technical_migration_quantity_by_instrument"
        ] == {"IE000TEST001": Decimal(0)}
        assert connection.execute(
            "SELECT count(*) FROM financial_events"
        ).fetchone() == (10,)
        assert connection.execute(
            """
            SELECT source_kind, source_system, source_filename, adapter_version
            FROM source_documents
            """
        ).fetchone() == (
            "BROKER_FILE_CSV",
            "trade_republic",
            FIXTURE.name,
            "1.0",
        )

        event_id = connection.execute(
            """
            SELECT id
            FROM financial_events
            WHERE source_transaction_id = %s
            """,
            ("dividend-001",),
        ).fetchone()[0]
        assert connection.execute(
            """
            SELECT event_type, event_subtype
            FROM financial_events
            WHERE source_transaction_id = %s
            """,
            ("referral-001",),
        ).fetchone() == ("OTHER_INCOME", "REFERRAL_BONUS")

        sync_id = connection.execute(
            """
            INSERT INTO external_sync_records
                (financial_event_id, provider, external_record_id, sync_status)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            """,
            (event_id, "stock_events", "se-dividend-001", "SYNCED"),
        ).fetchone()[0]

        requested_result = record_external_reversal(
            connection,
            external_sync_record_id=str(sync_id),
            status="REQUESTED",
            initiator="USER",
            requested_by="test-user",
            reason="User requested correction",
            remote_request_id="request-001",
        )
        assert requested_result["status"] == "REQUESTED"
        assert requested_result["event_voided"] is False
        assert connection.execute(
            """
            SELECT reversal_initiator, reversal_requested_by,
                   reversal_request_reason, reversal_remote_id
            FROM external_sync_records
            WHERE id = %s
            """,
            (sync_id,),
        ).fetchone() == (
            "USER",
            "test-user",
            "User requested correction",
            "request-001",
        )

        reversed_result = record_external_reversal(
            connection,
            external_sync_record_id=str(sync_id),
            status="REVERSED",
            reason="Provider confirmed remote reversal",
        )
        repeated_result = record_external_reversal(
            connection,
            external_sync_record_id=str(sync_id),
            status="REVERSED",
            reason="Repeated confirmation",
        )

        assert reversed_result["event_voided"] is True
        assert repeated_result["event_voided"] is False
        assert connection.execute(
            "SELECT status FROM financial_events WHERE id = %s",
            (event_id,),
        ).fetchone() == ("VOIDED",)
