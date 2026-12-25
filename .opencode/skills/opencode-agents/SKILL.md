---
name: opencode-agents
description: Design primary agents and subagents with least-privilege permissions.
---

# Opencode Agents

Design primary agents and subagents with least-privilege permissions.

## Rules
Agents live in `.opencode/agents/<name>.md`; filename is the name, frontmatter sets description/mode/permission, body is the prompt.
- Primary agents (Tab to switch): build, plan. Subagents: spawned via task for isolated work.
- Give each agent one job, a tight prompt, and only the tools it needs (read-only reviewer: edit/bash deny).
- Route cheap work to a small model agent, hard reasoning to the main model.
- Never let a subagent widen scope; it returns a summary, not a dump.

## Anti-patterns
- Copying config you do not understand
- Enabling everything by default
- Putting secrets in the repo
