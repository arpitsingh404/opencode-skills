# AGENTS.md
Standing instructions for OpenCode in this repo.
- Smallest sufficient context: grep first, read slices, cap output.
- Load a skill only when its trigger matches.
- Verify with evidence before saying done. Result first, tight output.
- Secrets via env vars only; never commit tokens.
- Build/test commands for your project go here.
- Fresh session per big task; compact to continue. Tool output <=10KB: grep first, read slices, head/tail.
- Reasoning/output sized to task; small model for cheap turns; ~10 core skills always-on, rest on trigger.
