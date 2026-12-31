"""Safety helpers for destructive PostgreSQL integration tests."""

from __future__ import annotations

import os
from typing import Any

from psycopg.conninfo import conninfo_to_dict


TEST_DATABASE_NAME = "investments_test"


def require_destructive_test_database(database_url: str) -> dict[str, Any]:
    """Allow destructive setup only for an explicitly authorized test database."""
    info = conninfo_to_dict(database_url)
    if info.get("dbname") != TEST_DATABASE_NAME:
        raise RuntimeError(
            "destructive integration tests require database "
            f"{TEST_DATABASE_NAME!r}"
        )
    if os.getenv("ALLOW_DESTRUCTIVE_TEST_DB") != "1":
        raise RuntimeError(
            "destructive integration tests require "
            "ALLOW_DESTRUCTIVE_TEST_DB=1"
        )
    host = info.get("host", "")
    if host not in {"localhost", "127.0.0.1", "::1"}:
        raise RuntimeError(
            "destructive integration tests require a local PostgreSQL host"
        )
    return info


def reset_public_schema(connection: Any, database_url: str) -> None:
    """Reset only the explicitly authorized disposable test schema."""
    require_destructive_test_database(database_url)
    connection.execute("DROP SCHEMA public CASCADE")
    connection.execute("CREATE SCHEMA public")
