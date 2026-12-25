---
name: token-waste-audit
description: Audit token waste (cache read, tool outputs, reasoning) and apply the three highest-value cuts.
---

# Token Waste Audit

Real audit lesson: cache read was 58% of cost (~758k context re-read on
1,001 calls), 103 tool outputs >30KB (~4.8M tokens), output+reasoning 29%.
Fix in this order — biggest cut first.

## Cut 1 — Fresh session / compact (biggest, ~95% of cache cost)
- One big task = one session. Task done -> new session, do not keep chatting
  in a huge context "just in case".
- Same task must continue -> `/compact` before context grows; keep decisions,
  IDs, paths, open items (see context-compression). ~758k -> ~20k context
  makes each call ~40x cheaper and replies faster.
- Enable auto-compaction + prune in opencode.json:
  `"compaction": {"auto": true, "prune": true, "reserved": 10000}`.
- Warn the user when context is bloated; offer compact/fresh session with a
  one-line state handoff instead of silently burning cache reads.

## Cut 2 — Tool output cap + read slices (stops regrowth)
- Hard cap tool output at ~8-10KB. token-guard plugin enforces 10KB
  (head+tail kept, middle dropped). Never dump HTML/PDF/logs raw.
- Read slices: grep first, then offset/limit around the match. Bash:
  `head`/`tail`/`grep -n | head`, `--max`, specific fields, counts not lists.
- A >30KB output is a bug in the command, not information. Re-run narrower.
- Summarize a big result in one line; drop the raw dump from working memory.

## Cut 3 — Reasoning low + small_model + trim always-on
- Simple tasks: low/none reasoning variant, concise output, result first.
  Reserve high reasoning for genuinely hard turns.
- Always set `small_model` (titles, summaries, compaction) — never let the
  main model do cheap turns.
- Trim always-on config: skill/agent/MCP lists cost tokens every turn.
  Keep ~10 core skills enabled per project (`./install.sh --core`), load the
  rest on trigger only. Disable unused MCP servers and LSP if unneeded.
- Shorter AGENTS.md/instructions: rules only, no essays.

## Audit workflow
1. Break cost down: cache read / input / output / reasoning, share %.
2. Count tool outputs >30KB and the largest ones; name the commands.
3. Check config: small_model set? compaction on? how many skills/MCP always-on?
4. Report the three cuts with estimated saving each; apply config fixes
   (compaction, caps, small_model) immediately, ask before deleting skills.
5. Re-measure after: `python3 scripts/token-audit.py`, token-counter.py.

## Anti-patterns
- One endless session for every task (cache read compounds per call)
- Reading whole files/logs "for context"; 900KB read outputs
- High reasoning + long output for a one-line answer
- All 69 skills + every MCP enabled in every project
