from pathlib import Path

from langchain_tool_call_sanitizer.sanitizer import extract_tool_call_chunks
from langchain_tool_call_sanitizer.replay import load_transcript_payload


def test_extract_tool_calls_from_nested_tool_calls_list() -> None:
    payload = {
        "tool_calls": [
            {
                "id": "call-a",
                "index": 0,
                "function": {
                    "name": "alpha",
                    "arguments": '{"value":1}'
                }
            },
            {
                "id": "call-b",
                "index": 1,
                "function": {
                    "name": "beta",
                    "arguments": '{"value":2}'
                }
            }
        ]
    }

    chunks = extract_tool_call_chunks(payload)

    assert [chunk.call_id for chunk in chunks] == ["call-a", "call-b"]
    assert [chunk.name for chunk in chunks] == ["alpha", "beta"]


def test_load_transcript_payload_from_json_fixture() -> None:
    fixture_path = Path(__file__).parent / "fixtures" / "mixed_tool_calls.json"

    payload = load_transcript_payload(str(fixture_path))

    assert isinstance(payload, list)
    assert payload[0]["id"] == "call-valid"
