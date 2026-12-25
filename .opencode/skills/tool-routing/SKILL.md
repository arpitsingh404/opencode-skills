---
name: tool-routing
description: Pick the cheapest correct tool first; avoid wrong-tool retries.
---

# Tool Routing

Pick the cheapest correct tool first; avoid wrong-tool retries.

## When to use
Before any search, read, browse, or external action.

## Rules
- Known file → read slice. Unknown location → search. Live state → connector/API. Public fact → web search. Interactive site → browser.
- One tool, one purpose; combine queries instead of serial calls.
- Check skill/connector docs before improvising.

## Workflow
1. Classify need: recall / local / live / public / interactive.
2. Choose matching tool; set limits up front.
3. If result thin, widen once — don't repeat same call.

## Anti-patterns
- Web-searching what memory/files already hold
- Browser for a fact an API returns
- Five similar searches instead of one good query

## Example
"PAN email?" → mail search, not web. "Repo files?" → connector, not browser.
