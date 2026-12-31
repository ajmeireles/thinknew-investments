from uuid import uuid4

import pytest

from investment_ledger.tenant_persistence import (
    create_financial_account,
    create_tax_subject,
)


class _Transaction:
    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


class _Result:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class _Connection:
    def __init__(self, owner_row=(1,)):
        self.owner_row = owner_row
        self.statements = []

    def transaction(self):
        return _Transaction()

    def execute(self, query, params):
        self.statements.append((query, params))
        if query.lstrip().startswith("SELECT 1"):
            return _Result(self.owner_row)
        return _Result(None)


def test_subject_creation_is_tenant_scoped() -> None:
    connection = _Connection()
    tenant_id = uuid4()

    subject_id = create_tax_subject(
        connection,
        tenant_id=tenant_id,
        subject_type="individual",
        legal_name="Example Person",
    )

    assert subject_id is not None
    assert connection.statements[0][1][1] == tenant_id
    assert connection.statements[0][1][2] == "INDIVIDUAL"


def test_account_creation_checks_subject_tenant() -> None:
    connection = _Connection()
    tenant_id = uuid4()
    subject_id = uuid4()

    account_id = create_financial_account(
        connection,
        tenant_id=tenant_id,
        subject_id=subject_id,
        broker_id=None,
        account_type="taxable_brokerage",
    )

    assert account_id is not None
    assert connection.statements[1][1][1:5] == (
        tenant_id,
        subject_id,
        None,
        "TAXABLE_BROKERAGE",
    )


def test_cross_tenant_account_creation_is_rejected() -> None:
    connection = _Connection(owner_row=None)

    with pytest.raises(ValueError, match="does not belong"):
        create_financial_account(
            connection,
            tenant_id=uuid4(),
            subject_id=uuid4(),
            broker_id=None,
            account_type="PPR",
        )

    assert len(connection.statements) == 1
