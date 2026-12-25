---
name: risk-assessment
description: Score likelihood x impact, mitigate the top risk, accept the rest consciously.
---

# Risk Assessment

Score likelihood x impact, mitigate the top risk, accept the rest consciously.

## When to use
When the task matches this skill's trigger; load it only then — smallest sufficient context.

## Rules
- Name risks before acting: data loss, cost, lock-in, user harm, time.
- Rate L/M/H likelihood and impact; only HxH gets a mitigation plan.
- Prefer reversible actions; make irreversible ones explicit + confirmed.
- Cheapest mitigation first: backup, dry-run, feature flag, small batch.
- State residual risk in one line when reporting done.

## Workflow
1. List what could go wrong.
2. Score, sort.
3. Mitigate top 1-2, monitor the rest.
4. Proceed; note accepted risks.

## Anti-patterns
- Treating all risks as equal
- Mitigating exotic risks while ignoring the likely one

## Example
Bulk delete: dry-run count first (likely risk), then delete in batches with log.
