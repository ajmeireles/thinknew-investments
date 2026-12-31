import pytest

from investment_ledger.external_adapter import (
    ExternalSyncAdapter,
    RemoteReversalRequest,
    RemoteReversalResult,
)


class FakeAdapter:
    provider_code = "fake"

    def request_reversal(self, request):
        assert request.provider == self.provider_code
        return RemoteReversalResult(
            status="REQUESTED",
            remote_request_id="fake-request-001",
        )

    def get_reversal_status(self, external_record_id):
        assert external_record_id == "fake-record-001"
        return RemoteReversalResult(status="REVERSED")


def test_adapter_contract_normalizes_request_and_result():
    adapter: ExternalSyncAdapter = FakeAdapter()
    request = RemoteReversalRequest(
        provider="fake",
        external_record_id="fake-record-001",
        reason="User requested correction",
        requested_by="test-user",
    )

    requested = adapter.request_reversal(request)
    confirmed = adapter.get_reversal_status(request.external_record_id)

    assert requested.status == "REQUESTED"
    assert requested.remote_request_id == "fake-request-001"
    assert confirmed.status == "REVERSED"


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"provider": "", "external_record_id": "id", "reason": "reason"}, "provider"),
        (
            {"provider": "fake", "external_record_id": "", "reason": "reason"},
            "external_record_id",
        ),
        (
            {"provider": "fake", "external_record_id": "id", "reason": ""},
            "reason",
        ),
    ],
)
def test_reversal_request_requires_audit_fields(kwargs, message):
    with pytest.raises(ValueError, match=message):
        RemoteReversalRequest(**kwargs)


def test_failed_result_requires_error():
    with pytest.raises(ValueError, match="error"):
        RemoteReversalResult(status="FAILED")


def test_reversed_result_rejects_error():
    with pytest.raises(ValueError, match="cannot contain"):
        RemoteReversalResult(status="REVERSED", error="unexpected")
