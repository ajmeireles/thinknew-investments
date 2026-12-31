from investment_ledger.ingestion.api import JsonApiAdapter
from investment_ledger.ingestion.contracts import require_source_adapter


def test_json_api_adapter_is_transport_neutral() -> None:
    adapter = JsonApiAdapter(
        source_code="example_broker",
        normalizer=lambda record: {
            "source_transaction_id": record["id"],
            "event_type": record["type"],
        },
    )

    assert require_source_adapter(adapter).source_kind == "BROKER_API"
    assert adapter.normalize(
        {"transactions": [{"id": "api-1", "type": "BUY"}]}
    ) == [{"source_transaction_id": "api-1", "event_type": "BUY"}]


def test_json_api_adapter_rejects_invalid_envelope() -> None:
    adapter = JsonApiAdapter(
        source_code="example_broker",
        normalizer=lambda record: record,
    )

    try:
        adapter.normalize({"transactions": {"id": "api-1"}})
    except ValueError as exc:
        assert "list" in str(exc)
    else:
        raise AssertionError("invalid API envelope was accepted")
