# Happy Path QA

## Commands exercised

```bash
python3 -m pytest tests
python3 -m pip install -e .
toolcall-sanitize tests/fixtures/mixed_tool_calls.json
```

## Expected result
- the valid sibling survives
- the malformed sibling becomes `invalid`
- the CLI prints a normalized JSON report

## Actual result
- test suite passed: `6 passed`
- the CLI emitted one `valid` call and one `invalid` call
- `call-valid` kept `argsJson` as `{"query": "langchain"}`
- `call-bad` stayed in the output and was marked `invalid` instead of disappearing
- the exact CLI output was captured in `evidence/qa/cli-output.json`
