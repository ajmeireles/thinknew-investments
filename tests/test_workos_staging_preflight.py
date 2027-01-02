"""Offline regression checks for the non-mutating Staging preflight."""

import importlib.util
import io
import json
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import Mock

SPEC = importlib.util.spec_from_file_location(
    "staging_preflight", Path(__file__).resolve().parents[1] / "scripts/workos_staging_preflight.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
KEY = "sk_test_rw_synthetic"


def fixture(data):
    response = Mock(status=200)
    response.__enter__ = Mock(return_value=response)
    response.__exit__ = Mock(return_value=False)
    response.read.return_value = json.dumps(data).encode()
    opener = Mock()
    opener.open.return_value = response
    return opener


class PreflightTests(unittest.TestCase):
    def test_existing_qa(self):
        opener = fixture({"data": [{"email": MODULE.QA_EMAIL, "id": "user_synthetic"}]})
        self.assertIn("exists", MODULE.preflight(KEY, opener))
        request = opener.open.call_args.args[0]
        self.assertEqual(request.method, "GET")
        self.assertEqual(request.full_url, MODULE.ENDPOINT + "?email=auth%40qa.thinknew.pt&limit=2")
        self.assertEqual(request.get_header("Authorization"), "Bearer " + KEY)

    def test_no_qa_yet(self):
        self.assertIn("not yet registered", MODULE.preflight(KEY, fixture({"data": []})))

    def test_refuse_missing_or_nonstaging_key(self):
        for key in ("", "sk_live_synthetic", "sk_test_bad\nkey"):
            opener = Mock()
            with self.assertRaises(MODULE.PreflightError):
                MODULE.preflight(key, opener)
            opener.open.assert_not_called()

    def test_unexpected_identity_fails_without_exposing_email(self):
        opener = fixture({"data": [{"email": "other@example.invalid"}]})
        with self.assertRaises(MODULE.PreflightError) as caught:
            MODULE.preflight(KEY, opener)
        self.assertNotIn("other@example.invalid", str(caught.exception))

    def test_http_errors_do_not_expose_provider_body(self):
        for status in (302, 401, 403, 429, 500):
            opener = Mock()
            opener.open.side_effect = urllib.error.HTTPError(
                MODULE.ENDPOINT, status, KEY, {}, io.BytesIO(KEY.encode())
            )
            with self.assertRaises(MODULE.PreflightError) as caught:
                MODULE.preflight(KEY, opener)
            self.assertIn(str(status), str(caught.exception))
            self.assertNotIn(KEY, str(caught.exception))

    def test_redirect_handler_refuses_redirect(self):
        self.assertIsNone(MODULE.NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.invalid"))

    def test_malformed_response_fails(self):
        for data in ({}, {"data": None}, {"data": [None]}, {"data": [{"email": MODULE.QA_EMAIL}]*2}):
            with self.assertRaises(MODULE.PreflightError):
                MODULE.preflight(KEY, fixture(data))


if __name__ == "__main__":
    unittest.main()
