from uuid import UUID

from investment_ledger.portfolio_remediation import (
    PortfolioRemediation,
    validate_portfolio_remediations,
)


TENANT_ID = UUID("00000000-0000-0000-0000-000000000001")
OTHER_TENANT_ID = UUID("00000000-0000-0000-0000-000000000002")
PORTFOLIO_ID = UUID("00000000-0000-0000-0000-000000000003")
SUBJECT_ID = UUID("00000000-0000-0000-0000-000000000004")
ACCOUNT_ID = UUID("00000000-0000-0000-0000-000000000005")


class _Result:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class _Connection:
    def __init__(self, row):
        self.row = row
        self.calls = 0

    def execute(self, _query, _params):
        self.calls += 1
        return _Result(self.row)


def _mapping(**overrides):
    values = {
        "portfolio_id": PORTFOLIO_ID,
        "tenant_id": TENANT_ID,
        "subject_id": SUBJECT_ID,
        "financial_account_id": ACCOUNT_ID,
        "evidence": "integration evidence",
        "reason": "reviewed mapping",
    }
    values.update(overrides)
    return PortfolioRemediation(**values)


def _row(subject_id=SUBJECT_ID, account_id=ACCOUNT_ID, portfolio_tenant=TENANT_ID):
    return (
        PORTFOLIO_ID,
        portfolio_tenant,
        subject_id,
        TENANT_ID if subject_id is not None else None,
        account_id,
        TENANT_ID if account_id is not None else None,
        SUBJECT_ID,
    )


def test_unknown_subject_is_blocked():
    result = validate_portfolio_remediations(_Connection(_row(subject_id=None)), [_mapping()])[0]
    assert result.status == "BLOCKED"
    assert result.issues == ("SUBJECT_NOT_FOUND",)


def test_unknown_financial_account_is_blocked():
    result = validate_portfolio_remediations(_Connection(_row(account_id=None)), [_mapping()])[0]
    assert result.status == "BLOCKED"
    assert result.issues == ("FINANCIAL_ACCOUNT_NOT_FOUND",)


def test_wrong_portfolio_tenant_is_blocked():
    result = validate_portfolio_remediations(
        _Connection(_row(portfolio_tenant=OTHER_TENANT_ID)),
        [_mapping()],
    )[0]
    assert result.status == "BLOCKED"
    assert result.issues == ("PORTFOLIO_TENANT_MISMATCH",)


def test_missing_reason_is_blocked_before_database_access():
    connection = _Connection(_row())
    result = validate_portfolio_remediations(
        connection,
        [_mapping(reason="")],
    )[0]
    assert result.status == "BLOCKED"
    assert result.issues == ("MISSING_REASON",)
    assert connection.calls == 0
