"""Import a Trade Republic CSV into an existing PostgreSQL portfolio."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from investment_ledger.database import open_connection
from investment_ledger.import_service import import_trade_republic
from investment_ledger.migrations import apply_migrations


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Import a Trade Republic CSV into an existing portfolio."
    )
    parser.add_argument("--portfolio-id", required=True)
    parser.add_argument("--file", required=True, type=Path)
    parser.add_argument(
        "--migrations-dir",
        type=Path,
        default=Path(__file__).parents[1] / "db" / "migrations",
    )
    return parser


def main() -> int:
    args = _parser().parse_args()
    source_content = args.file.read_bytes()

    with open_connection() as connection:
        applied_migrations = apply_migrations(connection, args.migrations_dir)
        result = import_trade_republic(
            connection,
            portfolio_id=args.portfolio_id,
            source_content=source_content,
            source_filename=args.file.name,
        )

    print(json.dumps({"applied_migrations": applied_migrations, **result}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
