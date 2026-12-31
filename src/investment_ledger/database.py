"""Provider-neutral PostgreSQL connection configuration."""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any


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


def open_connection(environ: Mapping[str, str] | None = None) -> Any:
    """Open a psycopg connection using the configured PostgreSQL URL."""
    import psycopg

    return psycopg.connect(get_database_url(environ))
