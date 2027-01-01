"""Safety helpers for destructive PostgreSQL integration tests."""

from __future__ import annotations

import os
from typing import Any

from psycopg.conninfo import conninfo_to_dict


TEST_DATABASE_NAME = "investments_test"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
LOOPBACK_ADDRESSES = {"127.0.0.1", "::1"}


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
    if host not in LOCAL_HOSTS:
        raise RuntimeError(
            "destructive integration tests require a local PostgreSQL host"
        )
    if info.get("service") or os.getenv("PGSERVICE"):
        raise RuntimeError("destructive integration tests prohibit PostgreSQL service indirection")
    hostaddr = info.get("hostaddr") or os.getenv("PGHOSTADDR")
    if hostaddr and hostaddr not in LOOPBACK_ADDRESSES:
        raise RuntimeError("destructive integration tests require a loopback host address")
    return info


def require_connected_test_database(connection: Any) -> None:
    """Confirm the actual libpq connection before any destructive operation."""
    if os.getenv("ALLOW_DESTRUCTIVE_TEST_DB") != "1":
        raise RuntimeError("destructive integration tests require ALLOW_DESTRUCTIVE_TEST_DB=1")
    if connection.info.dbname != TEST_DATABASE_NAME:
        raise RuntimeError("destructive integration tests require the connected test database")
    if connection.info.hostaddr not in LOOPBACK_ADDRESSES:
        raise RuntimeError("destructive integration tests require a connected loopback address")


def reset_public_schema(connection: Any, database_url: str) -> None:
    """Reset only the explicitly authorized disposable test schema."""
    require_destructive_test_database(database_url)
    require_connected_test_database(connection)
    connection.execute("DROP SCHEMA IF EXISTS identity CASCADE")
    connection.execute("DROP SCHEMA public CASCADE")
    connection.execute("CREATE SCHEMA public")

