"""Apply versioned migrations to the configured development database."""

from __future__ import annotations

import os
from pathlib import Path

import psycopg

from investment_ledger.migrations import apply_migrations


def main() -> None:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise SystemExit("DATABASE_URL is required")

    migrations_dir = Path(__file__).parents[1] / "db" / "migrations"
    with psycopg.connect(database_url) as connection:
        applied = apply_migrations(connection, migrations_dir)

    print(f"Applied migrations: {applied or 'none'}")


if __name__ == "__main__":
    main()
