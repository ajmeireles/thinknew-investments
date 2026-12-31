import pytest

from investment_ledger.database import get_database_url


def test_database_url_is_required():
    with pytest.raises(RuntimeError, match="DATABASE_URL is required"):
        get_database_url({})


def test_database_url_must_be_postgresql():
    with pytest.raises(ValueError, match="PostgreSQL URL"):
        get_database_url({"DATABASE_URL": "sqlite:///local.db"})


def test_database_url_is_returned_without_transformation():
    url = "postgresql://user:secret@example.test:5432/investments"
    assert get_database_url({"DATABASE_URL": url}) == url
