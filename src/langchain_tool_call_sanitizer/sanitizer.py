from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any


CallStatus = str


@dataclass(slots=True)
class ToolCallChunk:
    raw: dict[str, Any]
    args_fragment: str = ""
    call_id: str | None = None
    index: int | None = None
    name: str | None = None


@dataclass(slots=True)
class SanitizedCall:
    args_json: dict[str, Any] | list[Any] | None
    args_text: str
    error: str | None
    id: str | None
    index: int | None
    name: str | None
    raw: list[dict[str, Any]] = field(default_factory=list)
    status: CallStatus = "pending"


@dataclass(slots=True)
class SanitizerResult:
    calls: list[SanitizedCall]
    warnings: list[str]


def _escape_control_chars_in_json_strings(text: str) -> str:
    result: list[str] = []
    in_string = False
    escaped = False

    for character in text:
        if in_string:
            if escaped:
                result.append(character)
                escaped = False
                continue

            if character == "\\":
                result.append(character)
                escaped = True
                continue

            if character == '"':
                result.append(character)
                in_string = False
                continue

            if character == "\n":
                result.append("\\n")
                continue
            if character == "\r":
                result.append("\\r")
                continue
            if character == "\t":
                result.append("\\t")
                continue

            result.append(character)
            continue

        result.append(character)
        if character == '"':
            in_string = True

    return "".join(result)


def _safe_parse_json(raw: str) -> Any:
    content = raw.strip()

    if not content:
        raise ValueError("missing arguments")

    if content.startswith("```json"):
        content = content[7:]
    elif content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    attempts = [content]
    attempts.append(re.sub(r",\s*}", "}", content))
    attempts[-1] = re.sub(r",\s*]", "]", attempts[-1])
    attempts.append("\n".join(line for line in attempts[-1].splitlines() if not line.strip().startswith("//")))
    attempts.append(re.sub(r"(?<!\\)\\(?![\"\\/bfnrtu])", r"\\\\", attempts[-1]))
    attempts.append(_escape_control_chars_in_json_strings(attempts[-1]))

    last_error: Exception | None = None
    for attempt in attempts:
        try:
            return json.loads(attempt)
        except json.JSONDecodeError as error:
            last_error = error

    raise ValueError(str(last_error) if last_error else "invalid JSON")


def _coerce_index(value: Any) -> int | None:
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    return None


def _coerce_chunk(item: Any) -> ToolCallChunk | None:
    if not isinstance(item, dict):
        return None

    if isinstance(item.get("tool_calls"), list):
        return None

    function_candidate = item.get("function")
    function_payload: dict[str, Any] = function_candidate if isinstance(function_candidate, dict) else {}
    args_fragment = item.get("args")
    if args_fragment is None:
        args_fragment = item.get("arguments")
    if args_fragment is None:
        args_fragment = function_payload.get("arguments")

    name = item.get("name")
    if name is None:
        name = function_payload.get("name")

    call_id = item.get("id") or item.get("call_id")
    index = _coerce_index(item.get("index"))

    if call_id is None and index is None and name is None and args_fragment is None:
        return None

    return ToolCallChunk(
        raw=item,
        args_fragment="" if args_fragment is None else str(args_fragment),
        call_id=None if call_id is None else str(call_id),
        index=index,
        name=None if name is None else str(name),
    )


def extract_tool_call_chunks(payload: Any) -> list[ToolCallChunk]:
    chunks: list[ToolCallChunk] = []

    if isinstance(payload, list):
        for item in payload:
            if isinstance(item, dict) and isinstance(item.get("tool_calls"), list):
                chunks.extend(extract_tool_call_chunks(item["tool_calls"]))
                continue

            chunk = _coerce_chunk(item)
            if chunk is not None:
                chunks.append(chunk)
        return chunks

    if not isinstance(payload, dict):
        return chunks

    for key in ("tool_calls", "delta", "output", "items"):
        nested = payload.get(key)
        if nested is None:
            continue
        nested_chunks = extract_tool_call_chunks(nested)
        if nested_chunks:
            chunks.extend(nested_chunks)

    chunk = _coerce_chunk(payload)
    if chunk is not None:
        chunks.append(chunk)

    return chunks


def _group_key(chunk: ToolCallChunk, sequence: int) -> str:
    if chunk.call_id:
        return f"id:{chunk.call_id}"
    if chunk.index is not None:
        return f"index:{chunk.index}"
    return f"anonymous:{sequence}"


def sanitize_tool_calls(payload: Any, *, finalize: bool = True) -> SanitizerResult:
    chunks = extract_tool_call_chunks(payload)
    grouped: dict[str, list[ToolCallChunk]] = {}

    for sequence, chunk in enumerate(chunks):
        grouped.setdefault(_group_key(chunk, sequence), []).append(chunk)

    calls: list[SanitizedCall] = []
    warnings: list[str] = []

    for key, group in grouped.items():
        merged_args = "".join(chunk.args_fragment for chunk in group)
        call_id = next((chunk.call_id for chunk in group if chunk.call_id), None)
        index = next((chunk.index for chunk in group if chunk.index is not None), None)
        name = next((chunk.name for chunk in group if chunk.name), None)

        error: str | None = None
        status: CallStatus = "pending"
        args_json: dict[str, Any] | list[Any] | None = None

        if call_id is None and index is None:
            error = "missing id and index"
            status = "invalid" if finalize else "pending"
        elif not name:
            error = "missing function name"
            status = "invalid" if finalize else "pending"
        elif not merged_args.strip():
            error = "missing arguments"
            status = "invalid" if finalize else "pending"
        else:
            try:
                parsed_args = _safe_parse_json(merged_args)
            except ValueError as exc:
                error = str(exc)
                status = "invalid" if finalize else "pending"
            else:
                if isinstance(parsed_args, (dict, list)):
                    args_json = parsed_args
                    status = "valid"
                else:
                    error = "arguments must decode to an object or list"
                    status = "invalid" if finalize else "pending"

        if status != "valid":
            warnings.append(f"{key}: {error or 'unclassified tool call'}")

        calls.append(
            SanitizedCall(
                args_json=args_json,
                args_text=merged_args,
                error=error,
                id=call_id,
                index=index,
                name=name,
                raw=[chunk.raw for chunk in group],
                status=status,
            )
        )

    calls.sort(key=lambda call: (call.index is None, call.index if call.index is not None else 10**9, call.id or ""))
    return SanitizerResult(calls=calls, warnings=warnings)
