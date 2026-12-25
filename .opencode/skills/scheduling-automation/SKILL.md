---
name: scheduling-automation
description: Reminders, cron-style jobs and delayed tasks inside agents and bots.
---

# Scheduling Automation

Reminders, cron-style jobs and delayed tasks inside agents and bots.

## Rules
- Parse human durations (10m, 2h, 1d) into absolute timestamps; store absolute, display relative.
- Persist schedule with state so restarts do not lose reminders; fire overdue ones once on boot.
- One scheduler thread, short tick, due-items removed before sending (no double-fire).
- Idempotent job bodies: a retry must not send twice or charge twice.
- Show pending jobs (/reminders) — invisible schedules become surprises.

## Anti-patterns
- Enabling everything by default
- Putting secrets in the repo
- Claiming done without verifying the result
