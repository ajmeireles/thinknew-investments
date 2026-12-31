"""Print legacy portfolio integrity findings as JSON."""

from __future__ import annotations

import json
from typing import Any

from investment_ledger.database import open_connection
from investment_ledger.portfolio_integrity import audit_portfolio_integrity


def _json_value(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def main() -> int:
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
                "portfolio audit requires a privileged read-only role with BYPASSRLS"
            )
        findings = audit_portfolio_integrity(connection)

    payload = [
        {
            "portfolio_id": _json_value(finding.portfolio_id),
            "tenant_id": _json_value(finding.tenant_id),
            "subject_id": _json_value(finding.subject_id),
            "financial_account_id": _json_value(finding.financial_account_id),
            "issues": list(finding.issues),
        }
        for finding in findings
    ]
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
