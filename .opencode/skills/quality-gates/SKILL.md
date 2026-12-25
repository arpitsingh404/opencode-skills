---
name: quality-gates
description: Define pass/fail checks before building; ship only through the gate.
---

# Quality Gates

Define pass/fail checks before building; ship only through the gate.

## When to use
When the task matches this skill's trigger; load it only then — smallest sufficient context.

## Rules
- Write acceptance criteria before implementation, not after.
- Gate = automated check where possible: test, lint, typecheck, smoke run.
- One gate per risk: correctness, performance, security, UX.
- Failing gate = fix or explicitly waive with reason; never silently skip.
- Keep gates fast; slow gates get bypassed.

## Workflow
1. List criteria from the request.
2. Map each to a check.
3. Build, run checks, fix failures.
4. Report gate results with the deliverable.

## Anti-patterns
- 'Looks good' as the only check
- Adding gates after shipping to justify it

## Example
Form feature: submits valid, rejects invalid, error shown — 3 checks before done.
