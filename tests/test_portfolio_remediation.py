from uuid import UUID

import pytest

from investment_ledger.portfolio_remediation import (
    PortfolioRemediation,
    RemediationValidation,
    parse_remediation_payload,
    remediation_is_complete,
    validate_portfolio_remediations,
)


PORTFOLIO_ID = UUID("00000000-0000-0000-0000-000000000001")
TENANT_ID = UUID("00000000-0000-0000-0000-000000000002")
SUBJECT_ID = UUID("00000000-0000-0000-0000-000000000003")
ACCOUNT_ID = UUID("00000000-0000-0000-0000-000000000004")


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
        portfolio_id=PORTFOLIO_ID,
        tenant_id=TENANT_ID,
        subject_id=SUBJECT_ID,
        financial_account_id=ACCOUNT_ID,
        evidence="broker statement 2023-12",
        reason="Correct legacy ownership",
    )


def _row(subject_tenant_id=TENANT_ID, account_tenant_id=TENANT_ID, account_subject_id=SUBJECT_ID):
    return (
        PORTFOLIO_ID,
        TENANT_ID,
        SUBJECT_ID,
        subject_tenant_id,
        ACCOUNT_ID,
        account_tenant_id,
        account_subject_id,
    )


def test_dry_run_accepts_matching_explicit_mapping() -> None:
    connection = _Connection([_row()])

    results = validate_portfolio_remediations(connection, [_mapping()])

    assert results == [RemediationValidation(PORTFOLIO_ID, "READY", ())]
    assert len(connection.queries) == 1
    assert "SELECT" in connection.queries[0][0]
    assert "UPDATE" not in connection.queries[0][0].upper()
    assert "DELETE" not in connection.queries[0][0].upper()
    assert remediation_is_complete(results)


@pytest.mark.parametrize(
    ("row", "issue"),
    [
        (None, "PORTFOLIO_NOT_FOUND"),
        (_row(subject_tenant_id=UUID("00000000-0000-0000-0000-000000000005")), "SUBJECT_TENANT_MISMATCH"),
        (_row(account_tenant_id=UUID("00000000-0000-0000-0000-000000000005")), "ACCOUNT_TENANT_MISMATCH"),
        (_row(account_subject_id=UUID("00000000-0000-0000-0000-000000000005")), "ACCOUNT_SUBJECT_MISMATCH"),
    ],
)
def test_dry_run_blocks_invalid_relationships(row, issue) -> None:
    connection = _Connection([row])

    results = validate_portfolio_remediations(connection, [_mapping()])

    assert results[0].status == "BLOCKED"
    assert issue in results[0].issues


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


def test_parser_normalizes_uuid_and_rejects_extra_fields() -> None:
    payload = [
        {
            "portfolio_id": str(PORTFOLIO_ID).upper(),
            "tenant_id": str(TENANT_ID),
            "subject_id": str(SUBJECT_ID),
            "financial_account_id": str(ACCOUNT_ID),
            "evidence": "statement",
            "reason": "reviewed",
        }
    ]

    parsed = parse_remediation_payload(payload)

    assert parsed[0].portfolio_id == PORTFOLIO_ID
    with pytest.raises(ValueError, match="exactly"):
        parse_remediation_payload([{**payload[0], "unexpected": "value"}])


@pytest.mark.parametrize(
    "payload",
    [
        [],
        ["not an object"],
        [None],
        [{"portfolio_id": "not-a-uuid"}],
    ],
)
def test_parser_rejects_invalid_structure_before_database_access(payload) -> None:
    with pytest.raises((TypeError, ValueError)):
        parse_remediation_payload(payload)
