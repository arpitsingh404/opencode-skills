---
name: context-compression
description: Compress long context into dense state without losing decisions.
---

# Context Compression

Compress long context into dense state without losing decisions.

## When to use
History > ~50% window, handoffs, session restarts.

## Rules
- Keep: decisions, IDs, numbers, preferences, open items, file paths.
- Drop: greetings, retries, raw dumps, superseded drafts.
- Mark uncertainty explicitly; never compress a guess into a fact.
- Preserve exact identifiers character-for-character.

## Workflow
1. Extract state table: done / pending / blocked / facts.
2. One line per item; link files instead of pasting content.
3. Verify IDs/numbers against source before dropping original.

## Anti-patterns
- Summarizing from memory without checking IDs
- Keeping narrative, dropping numbers
- "As discussed above" with no actual state

## Example
`Sem5: email 19Dec + followup 23Dec, no reply. Jansunwai 40014726066633. Next: wait reply.`

## When (do not wait for full)
- Big task finished -> fresh session with a one-line state handoff.
- Same task, context growing -> compact early; every extra call re-reads
  the whole cached context, so late compaction pays the waste many times.
