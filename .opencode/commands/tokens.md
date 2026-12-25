---
description: /tokens — Audit token waste and apply the three highest-value cuts
---

Audit token waste in this session/config (use the token-waste-audit skill).
Report cost share: cache read / input / output / reasoning; count tool
outputs >30KB; check small_model, compaction, always-on skills/MCP.
Then apply, biggest first:
1. Fresh session per big task / compact to continue (cache read is #1 cost).
2. Tool output cap 8-10KB, read slices, grep first, head/tail.
3. Reasoning low + concise output, small_model set, trim always-on to ~10
   core skills (install.sh --core), unused MCP/LSP off.
Give estimated saving per cut. Run scripts/token-audit.py if available.
