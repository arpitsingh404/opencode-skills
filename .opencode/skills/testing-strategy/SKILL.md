---
name: testing-strategy
description: Test behavior at the cheapest level that catches the failure.
---

# Testing Strategy

Test behavior at the cheapest level that catches the failure.

## When to use
When the task matches this skill's trigger; load it only then — smallest sufficient context.

## Rules
- Unit for logic, integration for contracts, e2e only for critical paths.
- Test edge + error cases, not just the happy path.
- One assertion theme per test; name tests as sentences.
- Flaky test = bug; fix or quarantine, never re-run-and-hope.
- Coverage of risk, not coverage percentage.

## Workflow
1. List behaviors that must not break.
2. Pick cheapest level per behavior.
3. Write failing test, then fix.
4. Run suite; report pass/fail counts.

## Anti-patterns
- Snapshot everything, assert nothing
- E2E tests for pure functions

## Example
Parser: unit tests for malformed input; one e2e for upload flow.
