"""Synthetic controls only; no real user, mail, or credentials."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1]), *sys.path]):
    from scripts.workos_qa_helpers import (
        QAError, enrollment_secret, ephemeral_password, totp, verification_code,
    )

SECRET = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"


def mail(auth="mx.cloudflare.net; dmarc=pass header.from=workos.dev",
         sender="welcome@workos.dev", recipient="auth@qa.thinknew.pt",
         body="Your code is 123456", subject="[STAGING] Verify your email"):
    return (
        f"Authentication-Results: {auth}\r\n"
        f"From: {sender}\r\nTo: {recipient}\r\nSubject: {subject}\r\n"
        f"Content-Type: text/plain; charset=utf-8\r\n\r\n{body}\r\n"
    ).encode()


class QAHelpersTest(unittest.TestCase):
    def test_passwords(self):
        self.assertNotEqual(ephemeral_password(), ephemeral_password())
        self.assertGreaterEqual(len(ephemeral_password()), 32)

    def test_rfc_6238_vector(self):
        self.assertEqual(totp(SECRET, 59), "287082")

    def test_uri(self):
        uri = "otpauth://totp/ThinkNew:auth%40qa.thinknew.pt?secret=" + SECRET
        self.assertEqual(enrollment_secret(uri), SECRET)
        for wrong in [uri.replace("auth%40qa", "other%40qa"), uri + "&digits=8",
                      uri + "&secret=" + SECRET]:
            with self.assertRaises(QAError):
                enrollment_secret(wrong)

    def test_mail(self):
        self.assertEqual(verification_code(mail(), 101, 100, 102), "123456")

    def test_mail_with_mx_comments(self):
        raw = mail(auth="mx.cloudflare.net; spf=pass (sender (nested) verified) "
                        "smtp.mailfrom=workos.dev; dmarc=pass (p=reject; test) header.from=workos.dev")
        self.assertEqual(verification_code(raw, 101, 100, 102), "123456")

    def test_rejects_stale_or_future(self):
        for receipt, start, now in [(99, 100, 102), (103, 100, 102), (101, 100, 702)]:
            with self.assertRaises(QAError):
                verification_code(mail(), receipt, start, now)

    def test_rejects_wrong_auth_or_identity(self):
        for raw in [
            mail(auth="mx.cloudflare.net; dmarc=fail header.from=workos.dev"),
            mail(auth="other.example; dmarc=pass header.from=workos.dev\r\n"
                      "Authentication-Results: mx.cloudflare.net; dmarc=pass header.from=workos.dev"),
            mail(auth="mx.cloudflare.net; dmarc=pass header.from=evil.invalid"),
            mail(auth="mx.cloudflare.net; dmarc=pass header.from=evil.invalid (header.from=workos.dev)"),
            mail(auth="mx.cloudflare.net; dmarc=pass (unterminated header.from=workos.dev"),
            mail(auth="mx.cloudflare.net; dmarc=pass header.from=workos.dev header.from=evil.invalid"),
            mail(auth="mx.cloudflare.net; dmarc=pass header.from=workos.dev; dmarc=fail header.from=workos.dev"),
            mail(sender="welcome@workos.dev.evil.invalid"),
            mail(recipient="other@example.invalid"),
            mail(subject="Verify your email"),
            mail(body="Your code is 123456 or 654321"),
        ]:
            with self.assertRaises(QAError):
                verification_code(raw, 101, 100, 102)


if __name__ == "__main__":
    unittest.main()
