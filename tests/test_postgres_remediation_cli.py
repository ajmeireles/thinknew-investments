import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import pytest

from investment_ledger.migrations import apply_migrations


psycopg = pytest.importorskip("psycopg")
MIGRATIONS_DIR = Path(__file__).parents[1] / "db" / "migrations"
REPOSITORY_ROOT = Path(__file__).parents[1]


def _create_role(connection, name: str, bypass_rls: bool) -> None:
    connection.execute(f"DROP ROLE IF EXISTS {name}")
    bypass = "BYPASSRLS" if bypass_rls else "NOBYPASSRLS"
    connection.execute(f"CREATE ROLE {name} LOGIN PASSWORD 'test-password' {bypass}")
    connection.execute("GRANT CONNECT ON DATABASE investments_test TO " + name)
    connection.execute("GRANT USAGE ON SCHEMA public, app TO " + name)
    connection.execute("GRANT SELECT ON ALL TABLES IN SCHEMA public TO " + name)


def _run_cli(database_url: str, payload: list[dict]):
    with NamedTemporaryFile("w", suffix=".json", encoding="utf-8") as handle:
        json.dump(payload, handle)
        handle.flush()
        environment = os.environ.copy()
        environment["DATABASE_URL"] = database_url
        return subprocess.run(
            [
                sys.executable,
                "scripts/validate_portfolio_remediations.py",
                handle.name,
            ],
            cwd=REPOSITORY_ROOT,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )


def test_cli_exercises_allowed_and_denied_roles_end_to_end():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with psycopg.connect(database_url, autocommit=True) as setup:
        setup.execute("DROP SCHEMA public CASCADE")
        setup.execute("CREATE SCHEMA public")
        apply_migrations(setup, MIGRATIONS_DIR)

        tenant_id = setup.execute(
            "INSERT INTO tenants (name) VALUES (%s) RETURNING id",
            ("CLI tenant",),
        ).fetchone()[0]
        broker_id = setup.execute(
            """
            INSERT INTO brokers (provider_code, display_name)
            VALUES (%s, %s)
            RETURNING id
            """,
            ("CLI_TEST", "CLI broker"),
        ).fetchone()[0]
        subject_id = setup.execute(
            """
            INSERT INTO tax_subjects (tenant_id, subject_type, legal_name)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (tenant_id, "INDIVIDUAL", "CLI person"),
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
                "cli-account",
                "CLI portfolio",
                "EUR",
                subject_id,
                account_id,
            ),
        ).fetchone()[0]

        allowed_role = "remediation_cli_allowed"
        denied_role = "remediation_cli_denied"
        _create_role(setup, allowed_role, bypass_rls=True)
        _create_role(setup, denied_role, bypass_rls=False)

    base_url = database_url.replace("postgres:postgres@", "{}:test-password@")
    payload = [
        {
            "portfolio_id": str(portfolio_id),
            "tenant_id": str(tenant_id),
            "subject_id": str(subject_id),
            "financial_account_id": str(account_id),
            "evidence": "CLI integration fixture",
            "reason": "end-to-end audit test",
        }
    ]

    try:
        allowed = _run_cli(base_url.format(allowed_role), payload)
        assert allowed.returncode == 0, allowed.stderr
        assert json.loads(allowed.stdout)[0]["status"] == "READY"

        denied = _run_cli(base_url.format(denied_role), payload)
        assert denied.returncode != 0
        assert "BYPASSRLS" in denied.stderr
    finally:
        with psycopg.connect(database_url, autocommit=True) as cleanup:
            cleanup.execute("DROP OWNED BY " + allowed_role)
            cleanup.execute("DROP OWNED BY " + denied_role)
            cleanup.execute("DROP ROLE IF EXISTS " + allowed_role)
            cleanup.execute("DROP ROLE IF EXISTS " + denied_role)
