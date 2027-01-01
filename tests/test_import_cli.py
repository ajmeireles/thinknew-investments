from pathlib import Path
from unittest.mock import MagicMock

import pytest

from investment_ledger import cli


FIXTURE = Path(__file__).parent / "fixtures" / "trade_republic_minimal.csv"


@pytest.mark.parametrize("missing", ["tenant", "portfolio"])
def test_import_requires_context(monkeypatch, missing):
    args = ["import-trade-republic", "--file", str(FIXTURE)]
    if missing == "tenant":
        args += ["--portfolio-id", "portfolio"]
    else:
        args += ["--tenant-id", "tenant"]
    monkeypatch.setattr("sys.argv", args)
    connect = MagicMock()
    monkeypatch.setattr(cli, "open_connection", connect)
    with pytest.raises(SystemExit, match=f"--{missing}-id is required"):
        cli.main()
    connect.assert_not_called()


def test_dry_run_needs_no_database(monkeypatch):
    monkeypatch.setattr(
        "sys.argv", ["import-trade-republic", "--file", str(FIXTURE), "--dry-run"]
    )
    connect = MagicMock()
    monkeypatch.setattr(cli, "open_connection", connect)
    assert cli.main() == 0
    connect.assert_not_called()


def test_import_forwards_context(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        [
            "import-trade-republic", "--file", str(FIXTURE),
            "--tenant-id", "tenant", "--portfolio-id", "portfolio",
        ],
    )
    connect = MagicMock()
    connection = connect.return_value.__enter__.return_value
    migrate = MagicMock(return_value=[])
    importer = MagicMock(return_value={"inserted": True})
    monkeypatch.setattr(cli, "open_connection", connect)
    monkeypatch.setattr(cli, "apply_migrations", migrate)
    monkeypatch.setattr(cli, "import_trade_republic", importer)
    assert cli.main() == 0
    importer.assert_called_once_with(
        connection,
        tenant_id="tenant",
        portfolio_id="portfolio",
        source_content=FIXTURE.read_bytes(),
        source_filename=FIXTURE.name,
    )
