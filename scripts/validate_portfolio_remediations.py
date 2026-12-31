"""Validate an explicit portfolio remediation JSON file without changing the database."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from investment_ledger.database import open_connection, set_read_only_transaction
from investment_ledger.portfolio_remediation import (
    parse_remediation_payload,
    validate_portfolio_remediations,
)


def _json_value(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _load_remediations(path: str):
    try:
        with open(path, encoding="utf-8") as handle:
            payload = json.load(handle)
        return parse_remediation_payload(payload)
    except (OSError, TypeError, ValueError) as exc:
        raise ValueError(f"invalid remediation input: {exc}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="JSON file containing explicit remediation mappings")
    args = parser.parse_args()

    try:
        remediations = _load_remediations(args.path)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    with open_connection() as connection:
        set_read_only_transaction(connection)
        mode = connection.execute("SHOW transaction_read_only").fetchone()
        if mode is None or str(mode[0]).lower() != "on":
            raise RuntimeError("remediation validation could not establish a read-only transaction")

        role = connection.execute(
            """
            SELECT rolbypassrls
            FROM pg_roles
            WHERE rolname = current_user
            """
        ).fetchone()
        if role is None or not role[0]:
            raise RuntimeError(
                "remediation validation requires a privileged read-only role with BYPASSRLS"
            )
        results = validate_portfolio_remediations(connection, remediations)

    output = [
        {
            "portfolio_id": _json_value(result.portfolio_id),
            "status": result.status,
            "issues": list(result.issues),
        }
        for result in results
    ]
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0 if all(item["status"] == "READY" for item in output) else 2


if __name__ == "__main__":
    raise SystemExit(main())
