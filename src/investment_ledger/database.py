"""Provider-neutral PostgreSQL connection configuration."""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any
from uuid import UUID


_POSTGRES_PREFIXES = ("postgresql://", "postgres://")


def get_database_url(environ: Mapping[str, str] | None = None) -> str:
    """Return a PostgreSQL URL from the environment without exposing its value."""
    source = os.environ if environ is None else environ
    database_url = source.get("DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError("DATABASE_URL is required")
    if not database_url.startswith(_POSTGRES_PREFIXES):
        raise ValueError("DATABASE_URL must use a PostgreSQL URL")
    return database_url


def set_tenant_context(connection: Any, tenant_id: UUID | str) -> None:
    """Set the tenant for the current transaction.

    The caller must invoke this after opening a transaction and before any
    tenant-owned query. PostgreSQL RLS reads this transaction-local setting.
    """
    normalized = str(tenant_id)
    if not normalized:
        raise ValueError("tenant_id is required")
    connection.execute(
        "SELECT set_config('app.tenant_id', %s, true)",
        (normalized,),
    )


def set_read_only_transaction(connection: Any) -> None:
    """Make the current PostgreSQL transaction reject all write statements."""
    connection.execute("SET TRANSACTION READ ONLY")


def open_connection(environ: Mapping[str, str] | None = None) -> Any:
    """Open a psycopg connection using the configured PostgreSQL URL."""
    import psycopg

    return psycopg.connect(get_database_url(environ))
