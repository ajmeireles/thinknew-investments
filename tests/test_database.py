import pytest

from investment_ledger.database import get_database_url, set_read_only_transaction


def test_database_url_is_required():
    with pytest.raises(RuntimeError, match="DATABASE_URL is required"):
        get_database_url({})


def test_database_url_must_be_postgresql():
    with pytest.raises(ValueError, match="PostgreSQL URL"):
        get_database_url({"DATABASE_URL": "sqlite:///local.db"})


def test_database_url_is_returned_without_transformation():
    url = "postgresql://user:secret@example.test:5432/investments"
    assert get_database_url({"DATABASE_URL": url}) == url


def test_read_only_transaction_is_explicit():
    class Connection:
        def __init__(self):
            self.statements = []

        def execute(self, statement):
            self.statements.append(statement)

    connection = Connection()
    set_read_only_transaction(connection)

    assert connection.statements == ["SET TRANSACTION READ ONLY"]
