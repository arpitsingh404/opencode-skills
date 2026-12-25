---
name: token-economy
description: Budget tokens like money: smallest sufficient context, every time.
---

# Token Economy

Budget tokens like money: smallest sufficient context, every time.

## When to use
Any task with files, logs, search results, or long history.

## Rules
- Estimate cost before loading: file size, result count, history length.
- Prefer: search snippet > slice > section > full file > whole repo.
- Cap outputs: `head`, limits, filters, `--max`, specific fields.
- Batch independent calls in one block.
- Stop when answer is known; extra confirmation is waste.
- Reuse prior results; reference, don't re-fetch.

## Workflow
1. Define the exact question to answer.
2. Pick cheapest source that can answer it.
3. Load minimal slice; expand only if insufficient.
4. Record finding in one line; drop raw dump from working memory.

## Anti-patterns
- Reading entire files "for context"
- Dumping full logs when last 50 lines matter
- Re-running a search to "double-check" unchanged data

## Example
Bad: read 4,000-line log. Good: `grep -i error log | tail -20`.

## Hard caps (audit-proven)
- Context: fresh session per big task, compact to continue — re-reading a
  huge cached context every call dwarfs all other costs.
- Tool output <= ~8-10KB; >30KB means the command was too broad.
- Reasoning/output sized to the task; small model for cheap turns.
