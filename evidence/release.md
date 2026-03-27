# Release Evidence

## Release command set

```bash
python3 -m pytest tests
python3 -m pip install -e .
toolcall-sanitize tests/fixtures/mixed_tool_calls.json
bash scripts/run-guards.sh
```

## Captured release output
- CLI output snapshot: `evidence/qa/cli-output.json`
- Current happy-path fixture proves one `valid` call survives while one malformed sibling becomes `invalid`
- Current test suite count at release time: `6 passed`

## What shipped
- a sanitizer core that assembles and classifies tool-call fragments
- a CLI that replays JSON / JSONL transcript input
- fixture-driven regression coverage for valid, pending, invalid, and merged chunk cases
- a fresh Python package scaffold with a public command entrypoint

## Scope check
- no web UI
- no hosted APIs
- no full LangChain integration package
- no tool execution layer

## Public demo statement
This release proves one narrow but high-value workflow: replay a malformed tool-call transcript locally, preserve the valid sibling, and report the broken sibling explicitly instead of silently dropping the whole batch.
