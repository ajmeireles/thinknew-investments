"""Offline tests for mail-only QA; never call a real provider."""
import datetime
import io
import json
import os
import pathlib
import tempfile
import sys
import unittest
import urllib.error
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

with patch.object(sys, "path", [str(pathlib.Path(__file__).resolve().parents[1]), *sys.path]):
    from scripts import workos_qa_email_probe as probe


class MailProbeTests(unittest.TestCase):
    def setUp(self):
        self.env = {"GITHUB_RUN_ID": "123", "GITHUB_RUN_ATTEMPT": "1",
                    "GITHUB_REF": "refs/heads/main", "GITHUB_EVENT_NAME": "workflow_dispatch",
                    "QA_CLEANUP_AUTHORIZED": "true", "WORKOS_STAGING_API_KEY": "sk_test_fixture"}
        self.envpatch = patch.dict(os.environ, self.env)
        self.envpatch.start()
        self.addCleanup(self.envpatch.stop)

    def test_receive_retries_only_empty_and_checks_receipt(self):
        error = urllib.error.HTTPError(probe.INBOX, 404, "empty", {}, None)
        with patch.object(probe, "verification_code", return_value="123456") as parse:
            calls = iter([error, {"received_ms": 1001, "raw": "synthetic"}])

            def request(url, token, body, **kwargs):
                self.assertEqual(url, probe.INBOX)
                self.assertEqual(body, {"since": 1000, "run_id": "123", "run_attempt": "1"})
                value = next(calls)
                if isinstance(value, Exception):
                    raise value
                return value

            self.assertEqual(probe.receive("fixture", 1000, request=request,
                                           sleep=lambda _: None, now=lambda: 2), "123456")
            parse.assert_called_once_with(b"synthetic", 1.001, 1.0, 2)

    def test_receive_rejects_stale_and_denied_without_parsing(self):
        with patch.object(probe, "verification_code") as parse:
            with self.assertRaises(ValueError):
                probe.receive("fixture", 1000, request=lambda *a, **k: {"received_ms": 999, "raw": "old"},
                              now=lambda: 2)
            def denied(*a, **k):
                raise urllib.error.HTTPError(probe.INBOX, 401, "denied", {}, None)
            with self.assertRaises(urllib.error.HTTPError):
                probe.receive("fixture", 1000, request=denied, sleep=lambda _: self.fail("unexpected retry"))
            parse.assert_not_called()

    def test_main_sends_then_confirms_only_run_owned_identity(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"RUNNER_TEMP": folder}):
            now = datetime.datetime.now(datetime.UTC)
            pathlib.Path(folder, "workos-qa-guard.json").write_text(json.dumps({
                "marker": "QA-123-1", "start": now.timestamp() - 1
            }))
            unverified = {"email": probe.QA_EMAIL, "first_name": "ThinkNew", "last_name": "QA-123-1",
                          "id": "user_fixture", "created_at": now.isoformat(), "email_verified": False}
            confirmed = {**unverified, "email_verified": True}
            code = "123456"
            with (patch.object(probe, "lookup", return_value=None),
                  patch.object(probe, "oidc", return_value="fixture"),
                  patch.object(probe, "receive", return_value=code),
                  patch.object(probe, "json_request", side_effect=[unverified, {"user": unverified}, {"user": confirmed}]) as call,
                  redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO())):
                self.assertEqual(probe.main(), 0)
                self.assertNotIn(code, out.getvalue())
                self.assertIn("accepted code received", out.getvalue())
                self.assertEqual(call.call_args_list[0].args[2]["email"], probe.QA_EMAIL)
                self.assertTrue(call.call_args_list[1].args[0].endswith("/user_fixture/email_verification/send"))
                self.assertTrue(call.call_args_list[2].args[0].endswith("/user_fixture/email_verification/confirm"))
                self.assertEqual(call.call_args_list[2].args[2], {"code": code})

    def test_guard_refuses_existing_qa_or_wrong_environment(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"RUNNER_TEMP": folder}):
            pathlib.Path(folder, "workos-qa-guard.json").write_text(json.dumps({"marker": "QA-123-1", "start": 0}))
            with patch.object(probe, "lookup", return_value={"email": probe.QA_EMAIL}), patch.object(probe, "json_request") as call, redirect_stderr(io.StringIO()):
                self.assertEqual(probe.main(), 1)
                call.assert_not_called()
            with patch.dict(os.environ, {"GITHUB_REF": "refs/heads/other"}), patch.object(probe, "json_request") as call, redirect_stderr(io.StringIO()):
                self.assertEqual(probe.main(), 1)
                call.assert_not_called()


if __name__ == "__main__":
    unittest.main()
