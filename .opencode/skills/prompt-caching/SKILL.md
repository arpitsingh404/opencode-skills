---
name: prompt-caching
description: Structure prompts so stable prefix caches; volatile tail stays small.
---

# Prompt Caching

Structure prompts so stable prefix caches; volatile tail stays small.

## When to use
Repeated system prompts, long instructions, multi-turn agents.

## Rules
- Stable first: role, rules, skills, examples. Volatile last: user msg, tool results.
- Never put timestamps/IDs/random data in the prefix.
- Keep tool definitions and skill text byte-identical across turns.
- Reference files by path; paste content only when it changes.

## Workflow
1. Split prompt: static prefix / dynamic suffix.
2. Freeze prefix wording; version it.
3. Append only delta each turn.

## Anti-patterns
- Reformatting instructions every turn (cache miss)
- Date/time at top of system prompt
- Pasting full history when summary + delta suffices

## Example
Same 4k-token rules cached → each turn pays only for new message.
