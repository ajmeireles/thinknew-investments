import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote
from uuid import uuid4

import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from investment_ledger.migrations import apply_migrations


psycopg = pytest.importorskip("psycopg")
MIGRATIONS_DIR = Path(__file__).parents[1] / "db" / "migrations"
REPOSITORY_ROOT = Path(__file__).parents[1]


@dataclass
class _IsolatedDatabase:
    admin_url: str
    database_url: str
    database_name: str
    roles: list[str] = field(default_factory=list)


@pytest.fixture
def isolated_database():
    source_url = os.getenv("TEST_DATABASE_URL")
    if not source_url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    source_info = conninfo_to_dict(source_url)
    source_database = source_info.get("dbname")
    if source_database != "investments_test":
        raise RuntimeError(
            "destructive integration test requires TEST_DATABASE_URL to target "
            "the isolated investments_test database"
        )

    temporary_name = "thinknew_remediation_" + uuid4().hex[:16]
    temporary_info = dict(source_info)
    temporary_info["dbname"] = temporary_name
    temporary_url = make_conninfo("postgresql://", **temporary_info)

    with psycopg.connect(source_url, autocommit=True) as admin:
        admin.execute(
            sql.SQL("CREATE DATABASE {}").format(sql.Identifier(temporary_name))
        )
        isolated = _IsolatedDatabase(
            admin_url=source_url,
            database_url=temporary_url,
            database_name=temporary_name,
        )
        try:
            yield isolated
        finally:
            try:
                with psycopg.connect(temporary_url, autocommit=True) as cleanup:
                    for role in isolated.roles:
                        cleanup.execute(
                            sql.SQL("DROP OWNED BY {}").format(sql.Identifier(role))
                        )
            finally:
                for role in isolated.roles:
                    admin.execute(
                        sql.SQL("REVOKE ALL PRIVILEGES ON DATABASE {} FROM {}").format(
                            sql.Identifier(temporary_name),
                            sql.Identifier(role),
                        )
                    )
                admin.execute(
                    sql.SQL("DROP DATABASE {} WITH (FORCE)").format(
                        sql.Identifier(temporary_name)
                    )
                )
                for role in isolated.roles:
                    admin.execute(
                        sql.SQL("DROP ROLE IF EXISTS {}").format(sql.Identifier(role))
                    )


def _create_role(connection, database_name: str, name: str, bypass_rls: bool) -> None:
    bypass = sql.SQL("BYPASSRLS") if bypass_rls else sql.SQL("NOBYPASSRLS")
    connection.execute(
        sql.SQL("CREATE ROLE {} LOGIN PASSWORD {} {}").format(
            sql.Identifier(name),
            sql.Literal("test-password"),
            bypass,
        )
    )
    connection.execute(
        sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
            sql.Identifier(database_name),
            sql.Identifier(name),
        )
    )


def _grant_audit_select(connection, role: str) -> None:
    connection.execute(
        sql.SQL("GRANT USAGE ON SCHEMA public, app TO {}").format(
            sql.Identifier(role)
        )
    )
    connection.execute(
        sql.SQL("GRANT SELECT ON ALL TABLES IN SCHEMA public TO {}").format(
            sql.Identifier(role)
        )
    )


def _role_url(database_url: str, role: str) -> str:
    role_info = conninfo_to_dict(database_url)
    role_info["user"] = role
    role_info["password"] = "test-password"
    normalized = conninfo_to_dict(make_conninfo(**role_info))
    host = normalized.get("host", "localhost")
    port = normalized.get("port", "5432")
    database = quote(normalized["dbname"], safe="")
    user = quote(normalized["user"], safe="")
    password = quote(normalized["password"], safe="")
    return f"postgresql://{user}:{password}@{host}:{port}/{database}"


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


def test_cli_exercises_isolated_database_and_roles_end_to_end(isolated_database):
    with psycopg.connect(isolated_database.database_url, autocommit=True) as setup:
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

        allowed_role = "remediation_cli_allowed_" + uuid4().hex[:8]
        denied_role = "remediation_cli_denied_" + uuid4().hex[:8]
        _create_role(
            setup,
            isolated_database.database_name,
            allowed_role,
            bypass_rls=True,
        )
        _create_role(
            setup,
            isolated_database.database_name,
            denied_role,
            bypass_rls=False,
        )
        _grant_audit_select(setup, allowed_role)
        _grant_audit_select(setup, denied_role)
        isolated_database.roles.extend((allowed_role, denied_role))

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

    allowed_url = _role_url(isolated_database.database_url, allowed_role)
    allowed = _run_cli(allowed_url, payload)
    assert allowed.returncode == 0, allowed.stderr
    assert json.loads(allowed.stdout)[0]["status"] == "READY"

    with psycopg.connect(allowed_url, autocommit=True) as role_connection:
        assert role_connection.execute("SELECT current_user").fetchone() == (
            allowed_role,
        )
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            role_connection.execute(
                "INSERT INTO tenants (name) VALUES (%s)",
                ("must fail",),
            )
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            role_connection.execute(
                "UPDATE portfolios SET display_name = %s WHERE id = %s",
                ("must fail", portfolio_id),
            )
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            role_connection.execute(
                "DELETE FROM portfolios WHERE id = %s",
                (portfolio_id,),
            )
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            role_connection.execute("CREATE TABLE must_fail (id integer)")

    denied = _run_cli(_role_url(isolated_database.database_url, denied_role), payload)
    assert denied.returncode != 0
    assert "BYPASSRLS" in denied.stderr
