"""Command-line entry points for investment imports."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from investment_ledger.database import open_connection
from investment_ledger.import_service import import_trade_republic
from investment_ledger.importers.trade_republic import parse_csv
from investment_ledger.migrations import apply_migrations
from investment_ledger.reconciliation import summarize_events


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Import a Trade Republic CSV into an existing portfolio."
    )
    parser.add_argument("--tenant-id")
    parser.add_argument("--portfolio-id")
    parser.add_argument("--file", required=True, type=Path)
    parser.add_argument(
        "--migrations-dir",
        type=Path,
        default=Path(__file__).parents[2] / "db" / "migrations",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Normalize and summarize without connecting to PostgreSQL.",
    )
    return parser


def main() -> int:
    args = _parser().parse_args()
    source_content = args.file.read_bytes()
    content = source_content.decode("utf-8-sig")

    if args.dry_run:
        events = parse_csv(content)
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "reconciliation": summarize_events(events),
                },
                default=str,
            )
        )
        return 0

    if not args.portfolio_id:
        raise SystemExit("--portfolio-id is required unless --dry-run is used")

    if not args.tenant_id:
        raise SystemExit("--tenant-id is required unless --dry-run is used")

    with open_connection() as connection:
        applied_migrations = apply_migrations(connection, args.migrations_dir)
        result = import_trade_republic(
            connection,
            tenant_id=args.tenant_id,
            portfolio_id=args.portfolio_id,
            source_content=source_content,
            source_filename=args.file.name,
        )

    print(json.dumps({"applied_migrations": applied_migrations, **result}, default=str))
    return 0
