from langchain_tool_call_sanitizer.sanitizer import sanitize_tool_calls


def test_preserves_valid_sibling_when_another_item_is_malformed() -> None:
    payload = [
        {
            "id": "call-valid",
            "index": 0,
            "function": {
                "name": "search_docs",
                "arguments": '{"query":"langchain"}'
            }
        },
        {
            "id": "call-bad",
            "index": 1,
            "function": {
                "arguments": '{"city": "SF"'
            }
        }
    ]

    result = sanitize_tool_calls(payload, finalize=True)

    assert [call.status for call in result.calls] == ["valid", "invalid"]
    assert result.calls[0].name == "search_docs"
    assert result.calls[0].args_json == {"query": "langchain"}
    assert result.calls[1].error == "missing function name"


def test_keeps_partial_arguments_pending_until_finalize() -> None:
    payload = [
        {
            "id": "call-weather",
            "index": 0,
            "function": {
                "name": "get_weather",
                "arguments": '{"city": "San'
            }
        }
    ]

    result = sanitize_tool_calls(payload, finalize=False)

    assert len(result.calls) == 1
    assert result.calls[0].status == "pending"
    assert result.calls[0].args_json is None


def test_merges_fragmented_chunks_before_parsing() -> None:
    payload = [
        {
            "id": "call-merge",
            "index": 0,
            "function": {
                "name": "lookup_user",
                "arguments": '{"user": '
            }
        },
        {
            "id": "call-merge",
            "index": 0,
            "function": {
                "arguments": '"alice"}'
            }
        }
    ]

    result = sanitize_tool_calls(payload, finalize=True)

    assert len(result.calls) == 1
    assert result.calls[0].status == "valid"
    assert result.calls[0].args_json == {"user": "alice"}


def test_marks_missing_identity_as_invalid_on_finalize() -> None:
    payload = [
        {
            "function": {
                "name": "get_weather",
                "arguments": '{"city":"SF"}'
            }
        }
    ]

    result = sanitize_tool_calls(payload, finalize=True)

    assert len(result.calls) == 1
    assert result.calls[0].status == "invalid"
    assert result.calls[0].error == "missing id and index"
