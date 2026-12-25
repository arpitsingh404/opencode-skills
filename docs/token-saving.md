# Token saving — the three highest-value cuts

From a real audit: cache read 58% of cost (~758k context re-read per call),
103 tool outputs >30KB, output+reasoning 29%.

1. **Fresh session / compact** — one big task per session; `/compact` to
   continue the same task. `opencode.json` ships
   `"compaction": {"auto": true, "prune": true, "reserved": 10000}`.
   Shrinking context ~758k -> ~20k makes each call ~40x cheaper.
2. **Tool output cap + read slices** — cap ~8-10KB (token-guard plugin,
   head+tail). Grep first, read offset/limit, `head`/`tail`. >30KB output
   means the command was too broad; re-run narrower.
3. **Reasoning low + small_model + trim always-on** — low/none reasoning and
   concise output on simple tasks; `small_model` always set (titles,
   summaries, compaction); ~10 core skills per project via
   `./install.sh --core`, rest on trigger; unused MCP/LSP off — skill/agent/
   MCP lists cost tokens every turn.

Measure: `python3 scripts/token-audit.py` (always-on overhead + big files),
`scripts/token-counter.py`. Skill: token-waste-audit. Command: /tokens.
