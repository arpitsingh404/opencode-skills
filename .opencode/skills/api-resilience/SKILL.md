---
name: api-resilience
description: Retries, backoff, flood control, timeouts and circuit breaking for external APIs.
---

# Api Resilience

Retries, backoff, flood control, timeouts and circuit breaking for external APIs.

## Rules
- Exponential backoff with jitter; cap total wait; retry only idempotent or safe calls.
- Honour 429 retry_after exactly — fighting flood control extends the ban.
- Timeout every call; a hung dependency must not hang the agent.
- Circuit-break after repeated failures, half-open probe before full retry.
- Log status + latency, never secrets or full payloads.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
