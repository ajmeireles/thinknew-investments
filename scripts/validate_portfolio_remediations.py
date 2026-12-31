"""Validate an explicit portfolio remediation JSON file without changing the database."""

from __future__ import annotations

import argparse
import json
from typing import Any

from investment_ledger.database import open_connection
from investment_ledger.portfolio_remediation import (
    PortfolioRemediation,
    validate_portfolio_remediations,
)


def _json_value(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _load_remediations(path: str) -> list[PortfolioRemediation]:
    with open(path, encoding="utf-8") as handle:
        payload = json.load(handle)

    if not isinstance(payload, list):
        raise ValueError("remediation file must contain a JSON array")

    return [PortfolioRemediation(**item) for item in payload]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="JSON file containing explicit remediation mappings")
    args = parser.parse_args()

    remediations = _load_remediations(args.path)
    with open_connection() as connection:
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
    return 0 if output and all(item["status"] == "READY" for item in output) else 2


if __name__ == "__main__":
    raise SystemExit(main())
