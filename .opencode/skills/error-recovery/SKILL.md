---
name: error-recovery
description: Diagnose once, fix root cause, never loop retries.
---

# Error Recovery

Diagnose once, fix root cause, never loop retries.

## When to use
Any failure: API, portal, build, login, payment.

## Rules
- Read the exact error; classify: auth / input / rate-limit / server / network.
- One retry only with a changed variable.
- Rate-limit/lockout risk → stop, report, wait.
- Preserve partial progress; state what did NOT happen.

## Workflow
1. Capture error verbatim + step where it occurred.
2. Hypothesize cause; verify with cheapest check.
3. Fix, retry once, verify outcome before claiming success.

## Anti-patterns
- Blind retry loops
- Retrying credentials toward lockout
- Claiming done without verification

## Example
`403 insufficient scopes → request scope → retry once → success.`
