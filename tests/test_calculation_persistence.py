import os

import pytest
from datetime import date
from pathlib import Path
from uuid import uuid4

import pytest

from investment_ledger.calculation_persistence import persist_calculation_snapshot
from investment_ledger.migrations import apply_migrations


psycopg = pytest.importorskip("psycopg")
MIGRATIONS_DIR = Path(__file__).parents[1] / "db" / "migrations"


def test_calculation_snapshot_is_persisted_without_mutating_events():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with psycopg.connect(database_url, autocommit=True) as connection:
        connection.execute("DROP SCHEMA public CASCADE")
        connection.execute("CREATE SCHEMA public")
        apply_migrations(connection, MIGRATIONS_DIR)

        tenant_id = connection.execute(
            "INSERT INTO tenants (name, tax_residence_country) "
            "VALUES (%s, %s) RETURNING id",
            ("Calculation tenant", "PT"),
        ).fetchone()[0]
        subject_id = connection.execute(
            """
            INSERT INTO tax_subjects (tenant_id, subject_type, legal_name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (tenant_id, "INDIVIDUAL", "Calculation person"),
        ).fetchone()[0]
        profile_id = connection.execute(
            """
            INSERT INTO tax_profiles
                (
                    tenant_id, subject_id, jurisdiction_country, regime,
                    tax_year, policy_code, reporting_currency, effective_from
                )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                tenant_id,
                subject_id,
                "PT",
                "INVESTMENTS",
                2026,
                "PT_INVESTMENTS",
                "EUR",
                date(2026, 1, 1),
            ),
        ).fetchone()[0]
        run_id = uuid4()
        connection.execute(
            """
            INSERT INTO tax_calculation_runs
                (
                    id, tenant_id, subject_id, tax_profile_id,
                    policy_code, policy_version, method_code,
                    period_from, period_to
                )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                run_id,
                tenant_id,
                subject_id,
                profile_id,
                "PT_INVESTMENTS",
                "2026.1",
                "FIFO",
                date(2026, 1, 1),
                date(2026, 12, 31),
            ),
        )
        snapshot = {
            "run_id": str(run_id),
            "subject_id": str(subject_id),
            "policy_code": "PT_INVESTMENTS",
            "policy_version": "2026.1",
            "method_code": "FIFO",
            "period_from": "2026-01-01",
            "period_to": "2026-12-31",
            "input_event_ids": ["buy-001", "sell-001"],
            "allocations": [
                {"lot_id": "buy-001", "quantity": "1", "cost_basis": "100"}
            ],
            "remaining_lots": [],
        }

        result = persist_calculation_snapshot(
            connection,
            tenant_id=str(tenant_id),
            run_id=str(run_id),
            snapshot=snapshot,
        )

        assert result["run_id"] == str(run_id)
        assert result["status"] == "COMPLETED"

        with pytest.raises(ValueError, match="immutable"):
            persist_calculation_snapshot(
                connection,
                tenant_id=str(tenant_id),
                run_id=str(run_id),
                snapshot=snapshot,
            )
        stored = connection.execute(
            """
            SELECT status, input_event_ids, result_snapshot, completed_at
            FROM tax_calculation_runs
            WHERE id = %s
            """,
            (run_id,),
        ).fetchone()
        assert stored[0] == "COMPLETED"
        assert stored[1] == ["buy-001", "sell-001"]
        assert stored[2]["allocations"][0]["cost_basis"] == "100"
        assert stored[3] is not None
