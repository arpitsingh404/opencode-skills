---
name: verification-first
description: Verify before claiming; evidence over confidence.
---

# Verification First

Verify before claiming; evidence over confidence.

## When to use
Any "done", price, date, status, or external effect.

## Rules
- Read back after write; check live state after action.
- Prices/dates/status: source + timestamp or say unverified.
- Unknown outcome ≠ success; inspect before retrying.
- Report partial progress honestly.

## Workflow
1. Act. 2. Read back / re-check. 3. Report with evidence.

## Anti-patterns
- "Posted!" without live link check
- Retry before checking if first attempt worked
- Stale search result as current fact

## Example
Push → read SHA back → then say done.
