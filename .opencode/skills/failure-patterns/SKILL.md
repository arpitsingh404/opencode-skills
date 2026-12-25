---
name: failure-patterns
description: Recognize known failure shapes early; stop loops before they burn tokens.
---

# Failure Patterns

**When:** Errors, retries, blocked sites, invalid credentials.

## Rules
1. State the goal in one line before acting.
2. Use the smallest sufficient context; search before reading, read before asking.
3. Prefer reversible, verifiable steps; check evidence before claiming done.
4. Record only durable outcomes; discard transient noise.
5. If a step fails twice with no new information, change strategy or escalate — never loop.

## Workflow
1. **Frame** — goal, constraints, budget (tokens/time/calls).
2. **Gather** — cheapest high-signal source first; batch independent calls.
3. **Act** — one clear step; keep intermediate state in notes, not in chat.
4. **Verify** — read back / test / cite; compare against goal.
5. **Distill** — save the reusable rule or fact; delete scratch.

## Anti-patterns
- Dumping whole files/logs into context.
- Re-asking what memory already holds.
- Retrying identical calls hoping for a different result.
- Long explanations when a result + one-line evidence suffices.

## Example
Bad: read 40 files, summarize all, ask user what they wanted.
Good: search names → read 2 relevant slices → answer result-first → save one durable note.
