import hashlib
import importlib
import json
from pathlib import Path

import pytest


@pytest.fixture
def publication(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    return importlib.import_module("publish_api_docs")


class FakeR2:
    def __init__(self):
        self.objects = {}
        self.writes = []
        self.private = True

    def check_private(self):
        if not self.private:
            raise RuntimeError("Not private")

    def get(self, key):
        return self.objects.get(key)

    def put(self, key, body):
        self.writes.append(key)
        self.objects[key] = body


SCHEMA = b'{"openapi":"3.1.0"}\n'
DIGEST = hashlib.sha256(SCHEMA).hexdigest()
COMMIT = "a" * 40


def test_publish_and_repeat_without_overwriting_history(publication):
    r2 = FakeR2()
    publication.publish(r2, SCHEMA, DIGEST, COMMIT)
    prefix = f"investments/history/{COMMIT}/"
    assert r2.objects[prefix + "openapi.json"] == SCHEMA
    assert r2.objects["investments/openapi.json"] == SCHEMA
    assert json.loads(r2.objects["investments/manifest.json"])["sha256"] == DIGEST
    assert r2.objects[prefix + "manifest.json"] == r2.objects["investments/manifest.json"]
    r2.writes.clear()
    publication.publish(r2, SCHEMA, DIGEST, COMMIT)
    assert not r2.writes


def test_reject_conflicting_history(publication):
    r2 = FakeR2()
    r2.objects[f"investments/history/{COMMIT}/openapi.json"] = b"wrong"
    with pytest.raises(RuntimeError):
        publication.publish(r2, SCHEMA, DIGEST, COMMIT)
    assert not r2.writes


def test_privacy_and_digest_fail_closed(publication):
    r2 = FakeR2()
    with pytest.raises(ValueError):
        publication.publish(r2, SCHEMA, "0" * 64, COMMIT)
    r2.private = False
    with pytest.raises(RuntimeError):
        publication.publish(r2, SCHEMA, DIGEST, COMMIT)
    assert not r2.writes


def test_existing_manifest_mismatch(publication):
    r2 = FakeR2()
    r2.objects[f"investments/history/{COMMIT}/manifest.json"] = b"{}"
    with pytest.raises(RuntimeError):
        publication.publish(r2, SCHEMA, DIGEST, COMMIT)
    assert not r2.writes


def test_digest_validation(publication):
    assert publication.verify(DIGEST + "\n", SCHEMA)
    assert not publication.verify(DIGEST, SCHEMA + b" ")
    assert not publication.verify("invalid", SCHEMA)
