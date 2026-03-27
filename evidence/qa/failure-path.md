# Failure Path QA

## Case exercised
Malformed sibling in the same transcript batch.

## Fixture
`tests/fixtures/mixed_tool_calls.json`

## Expected result
- the bad sibling should not wipe out the valid one
- the malformed entry should be surfaced with a concrete error

## Actual result
- `call-valid` remained `valid`
- `call-bad` was kept in the result with status `invalid`
- the warning output explicitly named the bad call key and its reason

## Why this mattered
This is the exact class of bug the repo was built to prevent: mixed-quality batches should degrade gracefully, not fail all at once.
