---
name: debugging
description: Reproduce, isolate, hypothesize, verify — in that order, once each.
---

# Debugging

Reproduce, isolate, hypothesize, verify — in that order, once each.

## When to use
When the task matches this skill's trigger; load it only then — smallest sufficient context.

## Rules
- No fix before a reliable reproduction.
- Bisect: halve the search space (input, commit, code path) each step.
- Read the actual error; quote it, don't paraphrase from memory.
- Change one variable at a time; note each result.
- Fix root cause; add a regression test or note why not.

## Workflow
1. Reproduce minimally.
2. Isolate smallest failing case.
3. Hypothesis -> cheapest test.
4. Fix, re-run repro + neighbors.

## Anti-patterns
- Shotgun changes until it 'works'
- Debugging from memory of the code instead of the code

## Example
500 error: reproduce with curl, check logs tail, isolate route, fix null check.
