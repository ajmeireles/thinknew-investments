from investment_ledger.portfolio_integrity import (
    PortfolioIntegrityFinding,
    audit_portfolio_integrity,
)


class _Result:
    def fetchall(self):
        return [
            (
                "portfolio-1",
                "tenant-1",
                None,
                "account-1",
                ["MISSING_SUBJECT"],
            ),
            (
                "portfolio-2",
                "tenant-2",
                "subject-2",
                "account-2",
                ["SUBJECT_TENANT_MISMATCH", "ACCOUNT_SUBJECT_MISMATCH"],
            ),
        ]


class _Connection:
    def __init__(self):
        self.queries = []

    def execute(self, query):
        self.queries.append(query)
        return _Result()


def test_portfolio_audit_is_read_only_and_returns_findings() -> None:
    connection = _Connection()

    findings = audit_portfolio_integrity(connection)

    assert findings == [
        PortfolioIntegrityFinding(
            portfolio_id="portfolio-1",
            tenant_id="tenant-1",
            subject_id=None,
            financial_account_id="account-1",
            issues=("MISSING_SUBJECT",),
        ),
        PortfolioIntegrityFinding(
            portfolio_id="portfolio-2",
            tenant_id="tenant-2",
            subject_id="subject-2",
            financial_account_id="account-2",
            issues=("SUBJECT_TENANT_MISMATCH", "ACCOUNT_SUBJECT_MISMATCH"),
        ),
    ]
    assert len(connection.queries) == 1
    assert connection.queries[0].lstrip().startswith("WITH")
    assert "UPDATE " not in connection.queries[0].upper()
    assert "DELETE " not in connection.queries[0].upper()
