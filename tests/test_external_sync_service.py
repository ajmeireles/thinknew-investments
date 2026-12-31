from unittest.mock import patch

import pytest

from investment_ledger.external_adapter import RemoteReversalResult
from investment_ledger.external_sync_service import (
    refresh_external_reversal,
    request_external_reversal,
)


class FakeResult:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class FakeConnection:
    def __init__(self, row):
        self.row = row

    def execute(self, _query, _params):
        return FakeResult(self.row)


class FakeAdapter:
    provider_code = "fake"

    def __init__(self, request_result=None, status_result=None):
        self.request_result = request_result
        self.status_result = status_result
        self.requests = []

    def request_reversal(self, request):
        self.requests.append(request)
        if isinstance(self.request_result, Exception):
            raise self.request_result
        return self.request_result

    def get_reversal_status(self, external_record_id):
        assert external_record_id == "fake-record-001"
        if isinstance(self.status_result, Exception):
            raise self.status_result
        return self.status_result


SYNC_ROW = ("event-001", "fake", "fake-record-001", "REQUESTED")


def test_request_orchestration_records_adapter_result():
    adapter = FakeAdapter(
        request_result=RemoteReversalResult(
            status="REQUESTED",
            remote_request_id="fake-request-001",
        )
    )
    connection = FakeConnection(SYNC_ROW)

    with patch(
        "investment_ledger.external_sync_service.record_external_reversal",
        return_value={"status": "REQUESTED"},
    ) as record:
        result = request_external_reversal(
            connection,
            external_sync_record_id="sync-001",
            adapter=adapter,
            reason="User requested correction",
            requested_by="test-user",
        )

    assert result == {"status": "REQUESTED"}
    assert adapter.requests[0].external_record_id == "fake-record-001"
    record.assert_called_once()
    assert record.call_args.kwargs["remote_request_id"] == "fake-request-001"


def test_provider_exception_becomes_failed_without_voiding_event():
    adapter = FakeAdapter(request_result=RuntimeError("provider unavailable"))
    connection = FakeConnection(SYNC_ROW)

    with patch(
        "investment_ledger.external_sync_service.record_external_reversal",
        return_value={"status": "FAILED", "event_voided": False},
    ) as record:
        result = request_external_reversal(
            connection,
            external_sync_record_id="sync-001",
            adapter=adapter,
            reason="User requested correction",
            requested_by="test-user",
        )

    assert result["status"] == "FAILED"
    assert result["event_voided"] is False
    assert record.call_args.kwargs["error"] == "provider unavailable"


def test_refresh_keeps_pending_provider_status_without_overwriting_audit():
    adapter = FakeAdapter(
        status_result=RemoteReversalResult(status="REQUESTED")
    )
    connection = FakeConnection(SYNC_ROW)

    with patch(
        "investment_ledger.external_sync_service.record_external_reversal"
    ) as record:
        result = refresh_external_reversal(
            connection,
            external_sync_record_id="sync-001",
            adapter=adapter,
            confirmation_reason="Provider status check",
        )

    assert result == {
        "external_sync_record_id": "sync-001",
        "status": "REQUESTED",
        "event_voided": False,
        "updated": False,
    }
    record.assert_not_called()


def test_adapter_provider_must_match_sync_record():
    adapter = FakeAdapter()
    adapter.provider_code = "other"

    with pytest.raises(ValueError, match="does not match"):
        request_external_reversal(
            FakeConnection(SYNC_ROW),
            external_sync_record_id="sync-001",
            adapter=adapter,
            reason="Correction",
            requested_by="test-user",
        )
