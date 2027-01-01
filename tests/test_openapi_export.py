import json
import subprocess
import sys
from pathlib import Path

from investment_ledger.http_api import app


def test_export_contract(tmp_path):
    script = Path(__file__).resolve().parents[1] / "scripts/export_openapi.py"
    subprocess.run([sys.executable, str(script), str(tmp_path)], check=True)
    raw = (tmp_path / "openapi.json").read_bytes()
    assert json.loads(raw) == app.openapi()
    subprocess.run([sys.executable, str(script), str(tmp_path)], check=True)
    assert raw == (tmp_path / "openapi.json").read_bytes()
    page = (tmp_path / "index.html").read_text()
    for path in ("/health", "/v1/capabilities", "/v1/session"):
        assert path in page
    operation = json.loads(raw)["paths"]["/v1/session"]["get"]
    assert {"200", "401", "403", "503"} <= set(operation["responses"])
    assert operation["security"]
