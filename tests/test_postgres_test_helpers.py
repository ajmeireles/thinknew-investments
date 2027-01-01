from types import SimpleNamespace

import pytest

from postgres_test_helpers import (
    require_connected_test_database,
    require_destructive_test_database,
    reset_public_schema,
)


LOCAL = "postgresql://localhost/investments_test"


@pytest.fixture(autouse=True)
def authorize_test_database(monkeypatch):
    monkeypatch.setenv("ALLOW_DESTRUCTIVE_TEST_DB", "1")
    monkeypatch.delenv("PGHOSTADDR", raising=False)
    monkeypatch.delenv("PGSERVICE", raising=False)


@pytest.mark.parametrize("host", ["localhost", "127.0.0.1", "[::1]"])
def test_explicit_local_test_database_is_allowed(host):
    assert require_destructive_test_database(
        f"postgresql://{host}/investments_test"
    )["dbname"] == "investments_test"


@pytest.mark.parametrize(
    "url",
    [
        "postgresql://localhost/investments",
        "postgresql://db.example/investments_test",
        "postgresql:///investments_test",
        LOCAL + "?hostaddr=192.0.2.1",
        LOCAL + "?service=unexpected",
    ],
)
def test_unsafe_database_configuration_is_rejected(url):
    with pytest.raises(RuntimeError):
        require_destructive_test_database(url)


@pytest.mark.parametrize(
    ("variable", "value"),
    [
        ("ALLOW_DESTRUCTIVE_TEST_DB", "0"),
        ("PGHOSTADDR", "192.0.2.1"),
        ("PGSERVICE", "unexpected"),
    ],
)
def test_unsafe_environment_is_rejected(monkeypatch, variable, value):
    monkeypatch.setenv(variable, value)
    with pytest.raises(RuntimeError):
        require_destructive_test_database(LOCAL)


@pytest.mark.parametrize(
    ("database", "address"),
    [("investments", "127.0.0.1"), ("investments_test", "192.0.2.1")],
)
def test_reset_rejects_mismatched_actual_connection(database, address):
    def forbidden_execute(_statement):
        pytest.fail("destructive SQL was attempted")

    connection = SimpleNamespace(
        info=SimpleNamespace(dbname=database, hostaddr=address),
        execute=forbidden_execute,
    )
    with pytest.raises(RuntimeError):
        reset_public_schema(connection, LOCAL)


def test_connected_disposable_database_is_allowed():
    require_connected_test_database(
        SimpleNamespace(info=SimpleNamespace(dbname="investments_test", hostaddr="127.0.0.1"))
    )
