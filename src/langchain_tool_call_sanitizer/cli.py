from __future__ import annotations

import argparse
import json
import sys

from langchain_tool_call_sanitizer.replay import load_transcript_payload
from langchain_tool_call_sanitizer.sanitizer import sanitize_tool_calls


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="toolcall-sanitize")
    parser.add_argument("input", nargs="?", help="Path to a JSON or JSONL transcript fixture")
    parser.add_argument("--no-finalize", action="store_true", help="Keep incomplete calls in pending state")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    stdin_text = None if args.input else sys.stdin.read()
    payload = load_transcript_payload(args.input, stdin_text)
    result = sanitize_tool_calls(payload, finalize=not args.no_finalize)

    serialized = {
        "calls": [
            {
                "id": call.id,
                "index": call.index,
                "name": call.name,
                "argsText": call.args_text,
                "argsJson": call.args_json,
                "status": call.status,
                "error": call.error,
            }
            for call in result.calls
        ],
        "warnings": result.warnings,
    }
    print(json.dumps(serialized, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
