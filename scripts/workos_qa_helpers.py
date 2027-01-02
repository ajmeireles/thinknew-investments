"""Offline primitives for the isolated WorkOS Staging QA runner.

Nothing in this module contacts a provider, persists credentials or prints OTPs.
The calling runner must enforce the protected environment and trusted mail source.
"""
import base64
import hashlib
import hmac
import re
import secrets
from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

QA_EMAIL = "auth@qa.thinknew.pt"
MAX_MAIL_BYTES = 65536


class QAError(Exception):
    """Fixed, non-sensitive failure reason."""


def ephemeral_password():
    return "Qa9!" + secrets.token_urlsafe(32)


def totp(secret, timestamp):
    try:
        if not re.fullmatch(r"[A-Z2-7]{16,128}", secret):
            raise ValueError
        key = base64.b32decode(secret + "=" * (-len(secret) % 8))
        counter = int(timestamp) // 30
        digest = hmac.new(key, counter.to_bytes(8, "big"), hashlib.sha1).digest()
        offset = digest[-1] & 15
        value = int.from_bytes(digest[offset:offset + 4], "big") & 0x7fffffff
        return f"{value % 1000000:06d}"
    except (ValueError, OverflowError, TypeError):
        raise QAError("Invalid TOTP material.") from None


def enrollment_secret(uri):
    """Accept only a TOTP enrollment with the dedicated account label."""
    try:
        parsed = urlsplit(uri)
        from urllib.parse import unquote
        label = unquote(parsed.path[1:])
        fields = parse_qs(parsed.query, strict_parsing=True)
        if (
            parsed.scheme != "otpauth" or parsed.netloc != "totp"
            or parsed.fragment or label.rsplit(":", 1)[-1] != QA_EMAIL
            or fields.get("algorithm", ["SHA1"]) != ["SHA1"]
            or fields.get("digits", ["6"]) != ["6"]
            or fields.get("period", ["30"]) != ["30"]
            or len(fields.get("secret", [])) != 1
        ):
            raise ValueError
        secret = fields["secret"][0]
        totp(secret, 0)
        return secret
    except (ValueError, QAError, TypeError):
        raise QAError("Unexpected QA enrollment URI.") from None


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "head"):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "head"):
            self.hidden = max(0, self.hidden - 1)

    def handle_data(self, data):
        if not self.hidden:
            self.text.append(data)


def validate_authentication_results(value):
    """Bounded RFC 8601 subset: balanced comments, unquoted tokens only.

    Comments never contribute properties or separators. Quoted values and
    unsupported syntax fail closed; this is not a general RFC 8601 parser.
    """
    clean = []
    depth = 0
    escaped = False
    for char in value:
        if depth:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if not depth:
                    clean.append(" ")
        elif char == "(":
            depth = 1
        elif char in ')"\\':
            raise ValueError
        else:
            clean.append(char)
    if depth or escaped:
        raise ValueError
    parts = "".join(clean).split(";")
    if parts[0].strip().lower() != "mx.cloudflare.net":
        raise ValueError
    dmarc = [p.strip().lower() for p in parts[1:] if re.match(r"\s*dmarc\s*=", p, re.IGNORECASE)]
    if len(dmarc) != 1:
        raise ValueError
    tokens = dmarc[0].split()
    if not tokens or tokens[0] != "dmarc=pass":
        raise ValueError
    properties = tokens[1:]
    if not all(re.fullmatch(r"[a-z0-9_-]+\.[a-z0-9_-]+=[a-z0-9_.@+-]+", p) for p in properties):
        raise ValueError
    names = [p.split("=", 1)[0] for p in properties]
    if len(names) != len(set(names)) or "header.from=workos.dev" not in properties:
        raise ValueError


def verification_code(raw, received_at, requested_at, now):
    """Parse fresh MIME from the dedicated Cloudflare MX path.

    The caller must supply trusted receipt metadata from the isolated worker,
    not dates from message headers. Deliberately rejects unsupported or ambiguous
    authentication-result formats. No fallback to a later header.
    """
    if not isinstance(raw, bytes) or len(raw) > MAX_MAIL_BYTES:
        raise QAError("Invalid QA mail size.")
    if not requested_at <= received_at <= now or now - received_at > 600:
        raise QAError("Stale or unrelated QA mail.")
    try:
        message = BytesParser(policy=policy.default).parsebytes(raw)
        if message.defects:
            raise ValueError
        sender = message.get_all("From", [])
        recipient = message.get_all("To", [])
        if len(sender) != 1 or len(recipient) != 1:
            raise ValueError
        if len(sender[0].addresses) != 1 or sender[0].addresses[0].domain.lower() != "workos.dev":
            raise ValueError
        if [a.addr_spec.lower() for a in recipient[0].addresses] != [QA_EMAIL]:
            raise ValueError
        subject = str(message.get("Subject", ""))
        if not subject.startswith("[STAGING]"):
            raise ValueError
        results = message.get_all("Authentication-Results", [])
        if not results:
            raise ValueError
        validate_authentication_results(str(results[0]))
        codes = set()
        for part in message.walk():
            if part.get_content_disposition() == "attachment":
                continue
            if part.get_content_type() not in ("text/plain", "text/html"):
                continue
            content = part.get_content()
            if part.get_content_type() == "text/html":
                parser = VisibleText()
                parser.feed(content)
                content = " ".join(parser.text)
            codes.update(re.findall(r"(?<!\d)\d{6}(?!\d)", content, re.ASCII))
        if len(codes) != 1:
            raise ValueError
        return codes.pop()
    except (ValueError, TypeError, AttributeError, LookupError):
        raise QAError("Untrusted or ambiguous QA verification email.") from None
