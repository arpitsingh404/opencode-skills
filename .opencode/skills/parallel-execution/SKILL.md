---
name: parallel-execution
description: Run independent work in parallel; serialize only true dependencies.
---

# Parallel Execution

Run independent work in parallel; serialize only true dependencies.

## When to use
Multiple searches, reads, repos, or sub-tasks with no shared state.

## Rules
- Map dependencies first; batch everything independent in one block.
- One round-trip, many answers; never serial-call what can batch.
- Split big jobs by file/topic, not by step.
- Merge results once; resolve conflicts explicitly.

## Workflow
1. List sub-tasks; mark dependencies.
2. Fire all independent calls together.
3. Synthesize; only then run dependent step.

## Anti-patterns
- Sequential searches that could batch
- Parallel writes to same file (race)
- Waiting on slow task while others idle

## Example
5 repo READMEs: read all 5 in one block, not 5 turns.
