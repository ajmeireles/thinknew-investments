from investment_ledger.portfolio_remediation import (
    PortfolioRemediation,
    RemediationValidation,
    remediation_is_complete,
    validate_portfolio_remediations,
)


class _Result:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class _Connection:
    def __init__(self, rows):
        self.rows = iter(rows)
        self.queries = []

    def execute(self, query, params):
        self.queries.append((query, params))
        return _Result(next(self.rows))


def _mapping():
    return PortfolioRemediation(
        portfolio_id="portfolio-1",
        tenant_id="tenant-1",
        subject_id="subject-1",
        financial_account_id="account-1",
        evidence="broker statement 2023-12",
        reason="Correct legacy ownership",
    )


def test_dry_run_accepts_matching_explicit_mapping() -> None:
    connection = _Connection(
        [
            (
                "portfolio-1",
                "tenant-1",
                "subject-1",
                "tenant-1",
                "account-1",
                "tenant-1",
                "subject-1",
            )
        ]
    )

    results = validate_portfolio_remediations(connection, [_mapping()])

    assert results == [
        RemediationValidation("portfolio-1", "READY", ())
    ]
    assert len(connection.queries) == 1
    assert "SELECT" in connection.queries[0][0]
    assert "UPDATE" not in connection.queries[0][0].upper()
    assert "DELETE" not in connection.queries[0][0].upper()
    assert remediation_is_complete(results)


def test_dry_run_blocks_cross_tenant_mapping() -> None:
    connection = _Connection(
        [
            (
                "portfolio-1",
                "tenant-1",
                "subject-1",
                "tenant-2",
                "account-1",
                "tenant-1",
                "subject-1",
            )
        ]
    )

    results = validate_portfolio_remediations(connection, [_mapping()])

    assert results[0].status == "BLOCKED"
    assert results[0].issues == ("SUBJECT_TENANT_MISMATCH",)
    assert not remediation_is_complete(results)


def test_dry_run_rejects_duplicate_and_missing_evidence() -> None:
    connection = _Connection([])
    mapping = _mapping()
    incomplete = PortfolioRemediation(
        portfolio_id=mapping.portfolio_id,
        tenant_id=mapping.tenant_id,
        subject_id=mapping.subject_id,
        financial_account_id=mapping.financial_account_id,
        evidence="",
        reason=mapping.reason,
    )

    results = validate_portfolio_remediations(connection, [incomplete, incomplete])

    assert results[0].status == "BLOCKED"
    assert "MISSING_EVIDENCE" in results[0].issues
    assert results[1].issues == ("DUPLICATE_PORTFOLIO_MAPPING", "MISSING_EVIDENCE")
    assert len(connection.queries) == 0
