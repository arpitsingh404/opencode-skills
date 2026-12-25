---
name: rate-limiting
description: Per-user rate limits and abuse guards for bots and APIs.
---

# Rate Limiting

Per-user rate limits and abuse guards for bots and APIs.

## Rules
- Sliding window per numeric user ID; reply once with a slow-down message, react 🙈.
- Allowlist first, rate limit second — strangers get silence, friends get a limit.
- Separate limits for cheap commands vs expensive tasks (agent runs, shell).
- Queue per chat so one user cannot starve others; /stop always bypasses the queue.
- Make limits env-tunable; 0 disables only when deliberate.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
