---
name: subagent-orchestration
description: Delegate self-contained work; keep main context clean.
---

# Subagent Orchestration

Delegate self-contained work; keep main context clean.

## When to use
Long, multi-step, or parallelizable work; research sweeps.

## Rules
- Brief must be self-contained: goal, inputs, constraints, output format.
- One subagent = one deliverable; parallelize independent ones.
- Main agent synthesizes; never forward raw child dumps.
- Children report: done / failed / blocked + evidence, one screen.

## Workflow
1. Split work into independent briefs.
2. Spawn together; continue own work meanwhile.
3. Verify child claims before reporting to user.

## Anti-patterns
- Delegating trivial one-step tasks
- Briefs missing IDs/paths ("the file we discussed")
- Polling instead of waiting for handoff

## Example
9 README upgrades → 1 brief, main context stays free for user.
